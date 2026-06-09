"""
Configuration for ContextSlim.

Manages all engine settings including compression strategies,
thresholds, and behavior preferences.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from contextslim.models import CompressionLevel


@dataclass
class ContextSlimConfig:
    """Configuration for the ContextSlim engine."""

    # Compression settings
    level: CompressionLevel = CompressionLevel.BALANCED
    max_context_tokens: int = 128000
    preserve_system_messages: bool = True
    preserve_last_n_messages: int = 2

    # Strategy settings
    enable_dedup: bool = True
    enable_truncation: bool = True
    enable_summarization: bool = True
    enable_json_compact: bool = True
    enable_code_strip: bool = True
    enable_whitespace_removal: bool = True
    enable_template_extraction: bool = True
    enable_importance_scoring: bool = True

    # Thresholds
    dedup_similarity_threshold: float = 0.85
    truncation_max_lines: int = 50
    summarization_target_ratio: float = 0.4
    importance_min_score: float = 0.3

    # JSON compression settings
    json_keep_keys: Optional[List[str]] = None
    json_max_depth: int = 10
    json_compact_arrays: bool = True
    json_remove_nulls: bool = True

    # Code compression settings
    code_keep_comments: bool = False
    code_keep_docstrings: bool = True
    code_max_lines: int = 100

    # Advanced settings
    dry_run: bool = False
    verbose: bool = False
    log_strategies: bool = True

    # Custom rules
    custom_rules: Dict[str, Any] = field(default_factory=dict)

    def get_level_config(self) -> Dict[str, Any]:
        """Get configuration overrides based on compression level."""
        configs = {
            CompressionLevel.LIGHT: {
                "dedup_similarity_threshold": 0.95,
                "truncation_max_lines": 100,
                "summarization_target_ratio": 0.7,
                "importance_min_score": 0.2,
                "code_keep_comments": True,
                "code_max_lines": 200,
            },
            CompressionLevel.BALANCED: {
                "dedup_similarity_threshold": 0.85,
                "truncation_max_lines": 50,
                "summarization_target_ratio": 0.4,
                "importance_min_score": 0.3,
                "code_keep_comments": False,
                "code_max_lines": 100,
            },
            CompressionLevel.AGGRESSIVE: {
                "dedup_similarity_threshold": 0.70,
                "truncation_max_lines": 20,
                "summarization_target_ratio": 0.2,
                "importance_min_score": 0.5,
                "code_keep_comments": False,
                "code_max_lines": 50,
            },
        }
        return configs.get(self.level, {})

    def apply_level_overrides(self):
        """Apply compression level overrides to config."""
        overrides = self.get_level_config()
        for key, value in overrides.items():
            if hasattr(self, key):
                setattr(self, key, value)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize config to dictionary."""
        return {
            "level": self.level.value,
            "max_context_tokens": self.max_context_tokens,
            "preserve_system_messages": self.preserve_system_messages,
            "preserve_last_n_messages": self.preserve_last_n_messages,
            "enable_dedup": self.enable_dedup,
            "enable_truncation": self.enable_truncation,
            "enable_summarization": self.enable_summarization,
            "enable_json_compact": self.enable_json_compact,
            "enable_code_strip": self.enable_code_strip,
            "enable_whitespace_removal": self.enable_whitespace_removal,
            "enable_template_extraction": self.enable_template_extraction,
            "enable_importance_scoring": self.enable_importance_scoring,
            "dedup_similarity_threshold": self.dedup_similarity_threshold,
            "truncation_max_lines": self.truncation_max_lines,
            "summarization_target_ratio": self.summarization_target_ratio,
            "importance_min_score": self.importance_min_score,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContextSlimConfig":
        """Create config from dictionary."""
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)
