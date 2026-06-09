"""
Utils package initialization.
"""

from contextslim.utils.helpers import (
    detect_content_type,
    format_token_count,
    calculate_reduction,
    truncate_middle,
    safe_json_parse,
    count_lines,
    extract_code_blocks,
    remove_code_blocks,
)

__all__ = [
    "detect_content_type",
    "format_token_count",
    "calculate_reduction",
    "truncate_middle",
    "safe_json_parse",
    "count_lines",
    "extract_code_blocks",
    "remove_code_blocks",
]
