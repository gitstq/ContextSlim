"""
Text content compressor.

Handles general text compression including whitespace
optimization, template extraction, and importance-based summarization.
"""

import re
import math
from typing import Optional, List, Tuple, Dict
from contextslim.compressors.base import BaseCompressor
from contextslim.models import Message, ContentType


class TextCompressor(BaseCompressor):
    """Compressor for plain text and markdown content."""

    name = "text_slim"
    description = "Compress text via whitespace optimization, dedup, and smart summarization"
    content_types = [ContentType.TEXT, ContentType.MARKDOWN, ContentType.MIXED]

    def __init__(self, config=None):
        self._max_lines = config.truncation_max_lines if config else 50
        self._target_ratio = config.summarization_target_ratio if config else 0.4

    def can_compress(self, content: str) -> bool:
        """Text compressor can handle any content."""
        return len(content) > 0

    def compress(self, content: str, message: Optional[Message] = None) -> Tuple[str, float]:
        """Compress text content using multiple strategies."""
        original_len = len(content)
        result = content

        # Strategy 1: Remove excessive whitespace
        result = self._optimize_whitespace(result)

        # Strategy 2: Remove redundant lines (near-duplicates)
        result = self._deduplicate_lines(result)

        # Strategy 3: Extract key sentences for long text
        result = self._extract_key_content(result)

        # Strategy 4: Truncate if still too long
        result = self._smart_truncate(result)

        reduction = 1.0 - (len(result) / original_len) if original_len > 0 else 0.0
        return result.strip(), max(0.0, reduction)

    def _optimize_whitespace(self, text: str) -> str:
        """Optimize whitespace in text."""
        # Replace multiple spaces with single space (preserve newlines)
        text = re.sub(r'[^\S\n]{3,}', ' ', text)
        # Collapse multiple blank lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove trailing whitespace per line
        text = '\n'.join(line.rstrip() for line in text.split('\n'))
        return text

    def _deduplicate_lines(self, text: str) -> str:
        """Remove near-duplicate consecutive lines."""
        lines = text.split('\n')
        seen = set()
        result = []
        for line in lines:
            normalized = line.strip().lower()
            if not normalized:
                result.append(line)
                continue
            # Check for near-duplicate
            is_dup = False
            for prev in seen:
                if self._line_similarity(normalized, prev) > 0.9:
                    is_dup = True
                    break
            if not is_dup:
                seen.add(normalized)
                result.append(line)
        return '\n'.join(result)

    def _line_similarity(self, a: str, b: str) -> float:
        """Calculate simple similarity between two lines."""
        if not a or not b:
            return 0.0
        if a == b:
            return 1.0
        # Simple character-level Jaccard similarity
        set_a = set(a.split())
        set_b = set(b.split())
        if not set_a or not set_b:
            return 0.0
        intersection = len(set_a & set_b)
        union = len(set_a | set_b)
        return intersection / union if union > 0 else 0.0

    def _extract_key_content(self, text: str) -> str:
        """Extract key sentences from long text."""
        lines = text.split('\n')
        if len(lines) <= self._max_lines:
            return text

        # Score each line by importance
        scored_lines = []
        for i, line in enumerate(lines):
            score = self._score_line(line, i, len(lines))
            scored_lines.append((i, line, score))

        # Sort by score, keep top lines, maintain order
        target_count = int(len(lines) * self._target_ratio)
        target_count = max(target_count, 10)
        scored_lines.sort(key=lambda x: x[2], reverse=True)
        top_indices = set(idx for idx, _, _ in scored_lines[:target_count])

        # Always keep first and last few lines
        for i in range(min(5, len(lines))):
            top_indices.add(i)
        for i in range(max(0, len(lines) - 3), len(lines)):
            top_indices.add(i)

        result = [lines[i] for i in sorted(top_indices)]
        return '\n'.join(result)

    def _score_line(self, line: str, index: int, total: int) -> float:
        """Score a line's importance for summarization."""
        score = 0.0
        stripped = line.strip()

        if not stripped:
            return 0.0

        # Length score: prefer medium-length lines
        word_count = len(stripped.split())
        if 5 <= word_count <= 30:
            score += 0.3
        elif word_count > 30:
            score += 0.1

        # Position score: prefer beginning and end
        if index < 5:
            score += 0.3
        elif index > total - 5:
            score += 0.2

        # Content indicators
        important_patterns = [
            r'(?i)(error|fail|exception|warning)',  # Error info
            r'(?i)(result|output|return|success)',  # Results
            r'(?i)(summary|conclusion|therefore)',  # Conclusions
            r'(?i)(key|important|critical|note)',  # Emphasis
            r'\d+\.\d+',  # Numbers (metrics/data)
            r'`[^`]+`',  # Code references
            r'\*\*[^*]+\*\*',  # Bold text
        ]
        for pattern in important_patterns:
            if re.search(pattern, stripped):
                score += 0.15

        # Penalize boilerplate
        boilerplate_patterns = [
            r'(?i)^here is',
            r'(?i)^sure,',
            r'(?i)^i will',
            r'(?i)^let me',
            r'(?i)^the following',
        ]
        for pattern in boilerplate_patterns:
            if re.match(pattern, stripped):
                score -= 0.1

        return max(0.0, min(1.0, score))

    def _smart_truncate(self, text: str) -> str:
        """Smart truncate with ellipsis."""
        lines = text.split('\n')
        if len(lines) <= self._max_lines:
            return text
        result = lines[:self._max_lines - 1]
        result.append(f"\n... [{len(lines) - self._max_lines + 1} lines summarized]")
        return '\n'.join(result)

    def estimate_compression(self, content: str) -> float:
        """Estimate compression ratio for text content."""
        if not content:
            return 0.0
        lines = content.split('\n')
        blank = sum(1 for l in lines if not l.strip())
        total = len(lines)
        if total == 0:
            return 0.0
        return min(0.4, blank / total * 1.5)
