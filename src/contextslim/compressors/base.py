"""
Base compressor interface and registry.

All compressors inherit from BaseCompressor and implement the
compress() method for specific content types.
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Tuple
from contextslim.models import Message, ContentType


class BaseCompressor(ABC):
    """Abstract base class for all compressors."""

    name: str = "base"
    description: str = ""
    content_types: List[ContentType] = []

    @abstractmethod
    def compress(self, content: str, message: Optional[Message] = None) -> Tuple[str, float]:
        """
        Compress content and return (compressed_content, reduction_ratio).
        reduction_ratio is between 0.0 and 1.0, where 1.0 means 100% reduction.
        """
        pass

    @abstractmethod
    def can_compress(self, content: str) -> bool:
        """Check if this compressor can handle the given content."""
        pass

    def estimate_compression(self, content: str) -> float:
        """Estimate potential compression ratio without actually compressing."""
        return 0.0


class CompressorRegistry:
    """Registry for managing available compressors."""

    def __init__(self):
        self._compressors: List[BaseCompressor] = []

    def register(self, compressor: BaseCompressor):
        """Register a compressor."""
        self._compressors.append(compressor)

    def get_compressor(self, name: str) -> Optional[BaseCompressor]:
        """Get a compressor by name."""
        for c in self._compressors:
            if c.name == name:
                return c
        return None

    def get_applicable(self, content: str) -> List[BaseCompressor]:
        """Get all compressors that can handle the given content."""
        return [c for c in self._compressors if c.can_compress(content)]

    def list_compressors(self) -> List[str]:
        """List all registered compressor names."""
        return [c.name for c in self._compressors]

    @property
    def compressors(self) -> List[BaseCompressor]:
        return self._compressors
