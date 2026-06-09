"""
JSON content compressor.

Intelligently compacts JSON structures by removing null values,
truncating long strings, collapsing arrays, and removing
non-essential metadata fields.
"""

import json
import re
from typing import Optional, List, Tuple, Dict, Any
from contextslim.compressors.base import BaseCompressor
from contextslim.models import Message, ContentType


# Common non-essential JSON keys that can be safely removed
NON_ESSENTIAL_KEYS = {
    "id", "uuid", "_id", "created_at", "updated_at", "timestamp",
    "metadata", "extra", "debug", "trace_id", "request_id",
    "correlation_id", "span_id", "version", "etag", "cache_control",
}

ESSENTIAL_KEY_PATTERNS = [
    r'error', r'message', r'result', r'data', r'content', r'value',
    r'name', r'title', r'description', r'type', r'status', r'code',
    r'path', r'url', r'link', r'score', r'count', r'total',
]


class JSONCompressor(BaseCompressor):
    """Compressor for JSON structured content."""

    name = "json_compact"
    description = "Compact JSON by removing nulls, truncating strings, and collapsing arrays"
    content_types = [ContentType.JSON]

    def __init__(self, config=None):
        self._keep_keys = set(config.json_keep_keys) if config and config.json_keep_keys else set()
        self._max_depth = config.json_max_depth if config else 10
        self._compact_arrays = config.json_compact_arrays if config else True
        self._remove_nulls = config.json_remove_nulls if config else True
        self._max_string_length = 200
        self._max_array_size = 10

    def can_compress(self, content: str) -> bool:
        """Check if content is valid JSON."""
        content = content.strip()
        return (content.startswith("{") and content.endswith("}")) or \
               (content.startswith("[") and content.endswith("]"))

    def compress(self, content: str, message: Optional[Message] = None) -> Tuple[str, float]:
        """Compress JSON content."""
        try:
            original_len = len(content)
            data = json.loads(content)
            compacted = self._compact(data, depth=0)
            result = json.dumps(compacted, separators=(",", ":"), ensure_ascii=False)
            reduction = 1.0 - (len(result) / original_len) if original_len > 0 else 0.0
            return result, max(0.0, reduction)
        except (json.JSONDecodeError, TypeError, ValueError):
            return content, 0.0

    def _compact(self, data: Any, depth: int = 0) -> Any:
        """Recursively compact a JSON structure."""
        if depth > self._max_depth:
            return data

        if isinstance(data, dict):
            return self._compact_dict(data, depth)
        elif isinstance(data, list):
            return self._compact_array(data, depth)
        elif isinstance(data, str):
            return self._compact_string(data)
        return data

    def _compact_dict(self, data: Dict[str, Any], depth: int) -> Dict[str, Any]:
        """Compact a dictionary."""
        result = {}
        for key, value in data.items():
            # Skip null values if configured
            if self._remove_nulls and value is None:
                continue
            # Skip non-essential keys unless explicitly kept
            if key.lower() in NON_ESSENTIAL_KEYS and key not in self._keep_keys:
                is_essential = any(re.search(p, key, re.IGNORECASE) for p in ESSENTIAL_KEY_PATTERNS)
                if not is_essential:
                    continue
            result[key] = self._compact(value, depth + 1)
        return result

    def _compact_array(self, data: List[Any], depth: int) -> Any:
        """Compact an array."""
        if not data:
            return data
        if self._compact_arrays and len(data) > self._max_array_size:
            # Keep first and last elements, sample middle
            kept = data[:3] + data[-2:]
            return [self._compact(item, depth + 1) for item in kept]
        return [self._compact(item, depth + 1) for item in data]

    def _compact_string(self, data: str) -> str:
        """Compact a long string."""
        if len(data) > self._max_string_length:
            return data[:self._max_string_length] + f"... [{len(data) - self._max_string_length} chars truncated]"
        return data

    def estimate_compression(self, content: str) -> float:
        """Estimate compression ratio for JSON content."""
        if not self.can_compress(content):
            return 0.0
        try:
            data = json.loads(content)
            total_keys = self._count_keys(data)
            null_count = self._count_nulls(data)
            if total_keys == 0:
                return 0.0
            return min(0.6, null_count / total_keys * 2)
        except (json.JSONDecodeError, TypeError):
            return 0.0

    def _count_keys(self, data: Any) -> int:
        """Count total keys in a JSON structure."""
        if isinstance(data, dict):
            return sum(1 + self._count_keys(v) for v in data.values())
        elif isinstance(data, list):
            return sum(self._count_keys(item) for item in data)
        return 0

    def _count_nulls(self, data: Any) -> int:
        """Count null values in a JSON structure."""
        if isinstance(data, dict):
            return sum(
                (1 if v is None else 0) + self._count_nulls(v)
                for v in data.values()
            )
        elif isinstance(data, list):
            return sum(self._count_nulls(item) for item in data)
        return 0
