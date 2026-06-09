"""
Compressor package initialization.
"""

from contextslim.compressors.base import BaseCompressor, CompressorRegistry
from contextslim.compressors.json_compactor import JSONCompressor
from contextslim.compressors.code_compactor import CodeCompressor
from contextslim.compressors.text_compactor import TextCompressor
from contextslim.compressors.deduplicator import MessageDeduplicator
from contextslim.compressors.importance_scorer import ImportanceScorer


def create_default_registry(config=None) -> CompressorRegistry:
    """Create a compressor registry with all default compressors."""
    registry = CompressorRegistry()
    registry.register(JSONCompressor(config))
    registry.register(CodeCompressor(config))
    registry.register(TextCompressor(config))
    return registry


__all__ = [
    "BaseCompressor",
    "CompressorRegistry",
    "JSONCompressor",
    "CodeCompressor",
    "TextCompressor",
    "MessageDeduplicator",
    "ImportanceScorer",
    "create_default_registry",
]
