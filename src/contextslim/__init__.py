# ContextSlim - Lightweight AI Context Intelligent Slimming Engine
# Zero-dependency pure Python AI context compression engine

__version__ = "1.0.0"
__author__ = "gitstq"

from contextslim.engine import ContextSlim
from contextslim.models import (
    CompressResult,
    CompressStats,
    Message,
    MessageType,
    CompressionLevel,
)
from contextslim.config import ContextSlimConfig

__all__ = [
    "ContextSlim",
    "ContextSlimConfig",
    "CompressResult",
    "CompressStats",
    "Message",
    "MessageType",
    "CompressionLevel",
]
