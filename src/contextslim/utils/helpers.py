"""
Utility functions for ContextSlim.

Provides content detection, token estimation, and helper functions.
"""

import re
import json
from typing import Optional, List
from contextslim.models import ContentType


# Content type detection patterns
JSON_PATTERN = re.compile(r'^\s*[\[{].*[\]}\]]\s*$', re.DOTALL)
CODE_INDICATORS = [
    re.compile(r'```[\w]*\n'),
    re.compile(r'\b(function|def|class|const|let|var|import|from|return|if|for|while)\b'),
    re.compile(r'[{}();]\s*$'),
    re.compile(r'\b(public|private|protected|static|void|int|string|bool)\b'),
    re.compile(r'\b(pass|break|continue|yield|raise|async|await)\b'),
    re.compile(r'\w+\s*=\s*[\'"].*[\'"]\s*$'),  # variable assignment
]
MARKDOWN_INDICATORS = [
    re.compile(r'^#{1,6}\s'),
    re.compile(r'\*\*[^*]+\*\*'),
    re.compile(r'^\s*[-*+]\s'),
    re.compile(r'^\s*\d+\.\s'),
    re.compile(r'\[.+\]\(.+\)'),
]


def detect_content_type(content: str) -> ContentType:
    """Detect the type of content for optimal compression strategy."""
    if not content or not content.strip():
        return ContentType.TEXT

    stripped = content.strip()

    # Check JSON
    if JSON_PATTERN.match(stripped):
        try:
            json.loads(stripped)
            return ContentType.JSON
        except (json.JSONDecodeError, ValueError):
            pass

    # Check code
    code_score = 0
    for pattern in CODE_INDICATORS:
        if pattern.search(content):
            code_score += 1
    if code_score >= 1:
        return ContentType.CODE

    # Check markdown
    md_score = 0
    for pattern in MARKDOWN_INDICATORS:
        if pattern.search(content):
            md_score += 1
    if md_score >= 2:
        return ContentType.MARKDOWN

    return ContentType.TEXT


def format_token_count(count: int) -> str:
    """Format token count with comma separators."""
    return f"{count:,}"


def calculate_reduction(original: int, compressed: int) -> float:
    """Calculate reduction percentage."""
    if original == 0:
        return 0.0
    return (1.0 - compressed / original) * 100


def truncate_middle(text: str, max_len: int = 100) -> str:
    """Truncate text from the middle, keeping start and end."""
    if len(text) <= max_len:
        return text
    half = (max_len - 3) // 2
    return text[:half] + "..." + text[-half:]


def safe_json_parse(text: str) -> Optional[dict]:
    """Safely parse JSON text, returning None on failure."""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None


def count_lines(text: str) -> int:
    """Count non-empty lines in text."""
    return sum(1 for line in text.split('\n') if line.strip())


def extract_code_blocks(text: str) -> List[str]:
    """Extract code blocks from markdown text."""
    pattern = re.compile(r'```[\w]*\n(.*?)```', re.DOTALL)
    return pattern.findall(text)


def remove_code_blocks(text: str) -> str:
    """Remove code blocks from markdown text."""
    pattern = re.compile(r'```[\w]*\n.*?```', re.DOTALL)
    return pattern.sub('[code block]', text)
