"""
ContextSlim Engine - Core compression engine.

Orchestrates all compressors and strategies to intelligently
compress AI conversation context.
"""

import time
from typing import List, Optional, Dict, Any, Union
from contextslim.models import (
    Message, CompressResult, CompressStats,
    CompressionLevel, MessageType, ContentType,
)
from contextslim.config import ContextSlimConfig
from contextslim.compressors import (
    create_default_registry, CompressorRegistry,
    MessageDeduplicator, ImportanceScorer,
)
from contextslim.utils.helpers import detect_content_type


class ContextSlim:
    """
    Main ContextSlim engine.

    Intelligently compresses AI conversation context to reduce
    token usage while preserving semantic integrity.

    Usage:
        slim = ContextSlim()
        result = slim.compress(messages)
        print(result.summary())
    """

    def __init__(self, config: Optional[ContextSlimConfig] = None):
        self._config = config or ContextSlimConfig()
        self._config.apply_level_overrides()
        self._registry = create_default_registry(self._config)
        self._deduplicator = MessageDeduplicator(
            similarity_threshold=self._config.dedup_similarity_threshold
        )
        self._scorer = ImportanceScorer()
        self._stats_history: List[CompressStats] = []

    @property
    def config(self) -> ContextSlimConfig:
        return self._config

    @property
    def registry(self) -> CompressorRegistry:
        return self._registry

    def compress(
        self,
        messages: Union[List[Message], List[Dict[str, Any]], str],
        level: Optional[CompressionLevel] = None,
    ) -> CompressResult:
        """
        Compress a list of messages or raw context string.

        Args:
            messages: List of Message objects, dicts (role/content), or raw string
            level: Override compression level for this operation

        Returns:
            CompressResult with compressed messages and statistics
        """
        start_time = time.time()

        # Override level if specified
        if level:
            self._config.level = level
            self._config.apply_level_overrides()

        # Normalize input to Message list
        if isinstance(messages, str):
            messages = [Message(role="user", content=messages)]
        elif isinstance(messages, list) and messages and isinstance(messages[0], dict):
            messages = [Message.from_dict(m) for m in messages]

        # Calculate original token count
        original_tokens = sum(m.token_count for m in messages)
        original_context = "\n".join(m.content for m in messages)

        # Execute compression pipeline
        compressed_messages = self._run_pipeline(messages)

        # Calculate compressed token count
        compressed_tokens = sum(m.token_count for m in compressed_messages)
        compressed_context = "\n".join(m.content for m in compressed_messages)

        # Build statistics
        elapsed_ms = (time.time() - start_time) * 1000
        stats = CompressStats(
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            reduction_percent=self._calc_reduction(original_tokens, compressed_tokens),
            messages_processed=len(messages),
            messages_removed=len(messages) - len(compressed_messages),
            compression_time_ms=elapsed_ms,
            strategies_used=self._get_active_strategies(),
            content_types_found=self._count_content_types(messages),
        )

        result = CompressResult(
            messages=compressed_messages,
            stats=stats,
            compressed_context=compressed_context,
            original_context=original_context,
            level=self._config.level,
        )

        self._stats_history.append(stats)
        return result

    def _run_pipeline(self, messages: List[Message]) -> List[Message]:
        """Run the full compression pipeline."""
        result = list(messages)

        # Step 1: Preserve system messages and last N messages
        preserved = self._extract_preserved(result)
        workable = [m for m in result if m not in preserved]

        # Step 2: Deduplicate messages
        if self._config.enable_dedup:
            self._deduplicator.reset()
            workable, dedup_count = self._deduplicator.deduplicate(workable)

        # Step 3: Score and filter by importance
        if self._config.enable_importance_scoring:
            workable = self._scorer.filter_by_importance(
                workable, min_score=self._config.importance_min_score
            )

        # Step 4: Compress individual message content
        workable = self._compress_messages(workable)

        # Step 5: Reassemble with preserved messages
        result = self._reassemble(preserved, workable, messages)

        return result

    def _extract_preserved(self, messages: List[Message]) -> List[Message]:
        """Extract messages that should be preserved from compression."""
        preserved = []

        if self._config.preserve_system_messages:
            preserved.extend(m for m in messages if m.role == "system")

        if self._config.preserve_last_n_messages > 0:
            n = self._config.preserve_last_n_messages
            # Get last N non-system messages
            non_system = [m for m in messages if m.role != "system"]
            preserved.extend(non_system[-n:])

        return preserved

    def _compress_messages(self, messages: List[Message]) -> List[Message]:
        """Compress individual message content using appropriate compressors."""
        result = []
        for msg in messages:
            compressed_content = self._compress_content(msg.content)
            result.append(Message(
                role=msg.role,
                content=compressed_content,
                name=msg.name,
                tool_call_id=msg.tool_call_id,
                metadata=msg.metadata,
            ))
        return result

    def _compress_content(self, content: str) -> str:
        """Compress a single content string using the best available compressor."""
        if not content or not content.strip():
            return content

        # Find applicable compressors
        applicable = self._registry.get_applicable(content)
        if not applicable:
            return content

        # Use the best compressor (highest estimated compression)
        best_compressor = None
        best_estimate = 0.0
        for compressor in applicable:
            estimate = compressor.estimate_compression(content)
            if estimate > best_estimate:
                best_estimate = estimate
                best_compressor = compressor

        if best_compressor and best_estimate > 0.05:
            compressed, ratio = best_compressor.compress(content)
            if ratio > 0.05:  # Only apply if meaningful reduction
                return compressed

        return content

    def _reassemble(
        self, preserved: List[Message], compressed: List[Message], original: List[Message]
    ) -> List[Message]:
        """Reassemble the final message list."""
        result = []
        preserved_set = {id(m) for m in preserved}

        # Add non-preserved compressed messages in original order
        for msg in original:
            if id(msg) in preserved_set:
                if msg not in result:
                    result.append(msg)
            else:
                # Find corresponding compressed message
                for cmsg in compressed:
                    if cmsg.role == msg.role and cmsg.name == msg.name:
                        if cmsg not in result:
                            result.append(cmsg)
                        break

        return result

    def _calc_reduction(self, original: int, compressed: int) -> float:
        """Calculate reduction percentage."""
        if original == 0:
            return 0.0
        return round((1.0 - compressed / original) * 100, 1)

    def _get_active_strategies(self) -> List[str]:
        """Get list of active compression strategies."""
        strategies = []
        if self._config.enable_dedup:
            strategies.append("dedup")
        if self._config.enable_truncation:
            strategies.append("truncation")
        if self._config.enable_summarization:
            strategies.append("summarization")
        if self._config.enable_json_compact:
            strategies.append("json_compact")
        if self._config.enable_code_strip:
            strategies.append("code_strip")
        if self._config.enable_whitespace_removal:
            strategies.append("whitespace")
        if self._config.enable_importance_scoring:
            strategies.append("importance_scoring")
        return strategies

    def _count_content_types(self, messages: List[Message]) -> Dict[str, int]:
        """Count content types in messages."""
        counts: Dict[str, int] = {}
        for msg in messages:
            ct = detect_content_type(msg.content)
            counts[ct.value] = counts.get(ct.value, 0) + 1
        return counts

    def compress_raw(self, text: str, level: Optional[CompressionLevel] = None) -> CompressResult:
        """
        Compress a raw text string directly.
        Convenience method for simple use cases.
        """
        return self.compress(text, level=level)

    def analyze(self, messages: Union[List[Message], List[Dict[str, Any]], str]) -> Dict[str, Any]:
        """
        Analyze messages without compressing.
        Returns detailed analysis of content types, token distribution, etc.
        """
        if isinstance(messages, str):
            messages = [Message(role="user", content=messages)]
        elif isinstance(messages, list) and messages and isinstance(messages[0], dict):
            messages = [Message.from_dict(m) for m in messages]

        total_tokens = sum(m.token_count for m in messages)
        content_types = {}
        role_distribution = {}
        importance_scores = []

        for i, msg in enumerate(messages):
            ct = detect_content_type(msg.content)
            content_types[ct.value] = content_types.get(ct.value, 0) + 1
            role_distribution[msg.role] = role_distribution.get(msg.role, 0) + 1
            score = self._scorer.score_message(msg, i, len(messages))
            importance_scores.append(score)

        avg_importance = sum(importance_scores) / len(importance_scores) if importance_scores else 0

        return {
            "total_messages": len(messages),
            "total_tokens": total_tokens,
            "content_types": content_types,
            "role_distribution": role_distribution,
            "avg_importance_score": round(avg_importance, 3),
            "available_compressors": self._registry.list_compressors(),
            "config": self._config.to_dict(),
        }

    def get_stats_history(self) -> List[Dict[str, Any]]:
        """Get history of all compression operations."""
        return [s.to_dict() for s in self._stats_history]

    def reset(self):
        """Reset engine state."""
        self._deduplicator.reset()
        self._stats_history.clear()
