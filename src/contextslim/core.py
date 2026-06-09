"""
ContextSlim - Lightweight AI Context Intelligent Slimming Engine

A zero-dependency pure Python engine for intelligently compressing
AI conversation context, tool outputs, and document chunks to
reduce token usage while preserving semantic integrity.

Usage:
    from contextslim import ContextSlim

    slim = ContextSlim()
    result = slim.compress(messages)
    print(result.summary())
"""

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
