"""
Data models for ContextSlim.

Defines all data structures used throughout the engine including
messages, compression results, statistics, and configuration enums.
"""

import json
import time
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional, List, Dict, Any


class MessageType(Enum):
    """Types of messages in an AI conversation."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"
    FUNCTION = "function"


class CompressionLevel(Enum):
    """Compression intensity levels."""
    LIGHT = "light"        # ~20-30% reduction, minimal semantic loss
    BALANCED = "balanced"  # ~40-60% reduction, good balance
    AGGRESSIVE = "aggressive"  # ~60-80% reduction, more aggressive pruning


class ContentType(Enum):
    """Types of content that can be compressed."""
    TEXT = "text"
    JSON = "json"
    CODE = "code"
    MARKDOWN = "markdown"
    MIXED = "mixed"


@dataclass
class Message:
    """Represents a single message in a conversation."""
    role: str
    content: str
    name: Optional[str] = None
    tool_call_id: Optional[str] = None
    token_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.token_count:
            self.token_count = estimate_tokens(self.content)

    def to_dict(self) -> Dict[str, Any]:
        d = {"role": self.role, "content": self.content}
        if self.name:
            d["name"] = self.name
        if self.tool_call_id:
            d["tool_call_id"] = self.tool_call_id
        return d

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Message":
        return cls(
            role=data.get("role", "user"),
            content=data.get("content", ""),
            name=data.get("name"),
            tool_call_id=data.get("tool_call_id"),
        )

    def __repr__(self):
        preview = self.content[:50].replace("\n", " ")
        return f"Message(role={self.role}, tokens={self.token_count}, preview='{preview}...')"


@dataclass
class CompressStats:
    """Statistics about a compression operation."""
    original_tokens: int = 0
    compressed_tokens: int = 0
    reduction_percent: float = 0.0
    messages_processed: int = 0
    messages_removed: int = 0
    compression_time_ms: float = 0.0
    strategies_used: List[str] = field(default_factory=list)
    content_types_found: Dict[str, int] = field(default_factory=dict)

    @property
    def tokens_saved(self) -> int:
        return self.original_tokens - self.compressed_tokens

    @property
    def efficiency_ratio(self) -> float:
        if self.compression_time_ms == 0:
            return 0.0
        return self.tokens_saved / (self.compression_time_ms / 1000)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def summary(self) -> str:
        return (
            f"  Original Tokens:    {self.original_tokens:,}\n"
            f"  Compressed Tokens:  {self.compressed_tokens:,}\n"
            f"  Tokens Saved:       {self.tokens_saved:,} ({self.reduction_percent:.1f}%)\n"
            f"  Messages Processed: {self.messages_processed}\n"
            f"  Messages Removed:    {self.messages_removed}\n"
            f"  Compression Time:   {self.compression_time_ms:.1f}ms\n"
            f"  Strategies Used:    {', '.join(self.strategies_used) if self.strategies_used else 'None'}"
        )


@dataclass
class CompressResult:
    """Result of a compression operation."""
    messages: List[Message]
    stats: CompressStats
    compressed_context: str = ""
    original_context: str = ""
    level: CompressionLevel = CompressionLevel.BALANCED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "messages": [m.to_dict() for m in self.messages],
            "stats": self.stats.to_dict(),
            "level": self.level.value,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    def summary(self) -> str:
        lines = [
            "=" * 50,
            "  ContextSlim Compression Report",
            "=" * 50,
            self.stats.summary(),
            "-" * 50,
        ]
        return "\n".join(lines)

    @property
    def is_effective(self) -> bool:
        """Check if compression achieved meaningful reduction."""
        return self.stats.reduction_percent >= 10.0


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for a text string.
    Uses a heuristic: ~4 characters per token for English,
    ~2 characters per token for CJK text.
    """
    if not text:
        return 0
    cjk_count = 0
    total = len(text)
    for ch in text:
        if '\u4e00' <= ch <= '\u9fff' or '\u3040' <= ch <= '\u30ff' or '\uac00' <= ch <= '\ud7af':
            cjk_count += 1
    non_cjk = total - cjk_count
    return int(cjk_count / 1.5 + non_cjk / 4)
