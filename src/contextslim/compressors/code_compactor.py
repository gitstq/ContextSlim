"""
Code content compressor.

Strips comments, blank lines, and compresses code blocks
while preserving essential structure and docstrings.
"""

import re
from typing import Optional, List, Tuple
from contextslim.compressors.base import BaseCompressor
from contextslim.models import Message, ContentType


# Common code block patterns
CODE_FENCE_RE = re.compile(r'```[\w]*\n', re.MULTILINE)
COMMENT_PATTERNS = {
    "python": [
        (re.compile(r'#.*$', re.MULTILINE), None),
        (re.compile(r'""".*?"""', re.DOTALL), None),
        (re.compile(r"'''.*?'''", re.DOTALL), None),
    ],
    "javascript": [
        (re.compile(r'//.*$', re.MULTILINE), None),
        (re.compile(r'/\*.*?\*/', re.DOTALL), None),
    ],
    "go": [
        (re.compile(r'//.*$', re.MULTILINE), None),
        (re.compile(r'/\*.*?\*/', re.DOTALL), None),
    ],
    "rust": [
        (re.compile(r'//.*$', re.MULTILINE), None),
        (re.compile(r'/\*.*?\*/', re.DOTALL), None),
    ],
    "java": [
        (re.compile(r'//.*$', re.MULTILINE), None),
        (re.compile(r'/\*.*?\*/', re.DOTALL), None),
    ],
    "css": [
        (re.compile(r'/\*.*?\*/', re.DOTALL), None),
    ],
    "default": [
        (re.compile(r'//.*$', re.MULTILINE), None),
        (re.compile(r'#.*$', re.MULTILINE), None),
        (re.compile(r'/\*.*?\*/', re.DOTALL), None),
    ],
}

# Language detection patterns
LANG_DETECT_PATTERNS = [
    (re.compile(r'^\s*def\s+\w+', re.MULTILINE), "python"),
    (re.compile(r'^\s*(import|from)\s+\w+', re.MULTILINE), "python"),
    (re.compile(r'^\s*(const|let|var|function|class)\s+', re.MULTILINE), "javascript"),
    (re.compile(r'^\s*func\s+\w+', re.MULTILINE), "go"),
    (re.compile(r'^\s*fn\s+\w+', re.MULTILINE), "rust"),
    (re.compile(r'^\s*(public|private|protected)\s+', re.MULTILINE), "java"),
    (re.compile(r'^\s*[.#]\w+.*\{', re.MULTILINE), "css"),
]


class CodeCompressor(BaseCompressor):
    """Compressor for code content."""

    name = "code_strip"
    description = "Strip comments, blank lines, and compress code blocks"
    content_types = [ContentType.CODE]

    def __init__(self, config=None):
        self._keep_comments = config.code_keep_comments if config else False
        self._keep_docstrings = config.code_keep_docstrings if config else True
        self._max_lines = config.code_max_lines if config else 100

    def can_compress(self, content: str) -> bool:
        """Check if content looks like code."""
        indicators = 0
        # Check for code fences
        if "```" in content:
            indicators += 2
        # Check for common code patterns
        code_patterns = [
            r'function\s+\w+\s*\(', r'def\s+\w+\s*\(', r'class\s+\w+',
            r'const\s+\w+\s*=', r'import\s+\w+', r'from\s+\w+\s+import',
            r'if\s*\(', r'for\s*\(', r'while\s*\(',
            r'public\s+static\s+void', r'fn\s+\w+',
            r'\bpass\b', r'\breturn\b', r'\byield\b',
        ]
        for pattern in code_patterns:
            if re.search(pattern, content):
                indicators += 1
        return indicators >= 1

    def compress(self, content: str, message: Optional[Message] = None) -> Tuple[str, float]:
        """Compress code content."""
        original_len = len(content)
        result = content

        # Detect language
        language = self._detect_language(content)

        # Strip code fences
        result = self._strip_fences(result)

        # Remove comments (unless configured to keep)
        if not self._keep_comments:
            result = self._strip_comments(result, language)

        # Remove excessive blank lines
        result = self._collapse_blank_lines(result)

        # Truncate long code
        result = self._truncate_lines(result)

        # Trim trailing whitespace per line
        result = self._trim_lines(result)

        reduction = 1.0 - (len(result) / original_len) if original_len > 0 else 0.0
        return result.strip(), max(0.0, reduction)

    def _detect_language(self, content: str) -> str:
        """Detect programming language from content."""
        for pattern, lang in LANG_DETECT_PATTERNS:
            if pattern.search(content):
                return lang
        return "default"

    def _strip_fences(self, content: str) -> str:
        """Remove markdown code fences."""
        return CODE_FENCE_RE.sub('', content).replace('```', '')

    def _strip_comments(self, content: str, language: str) -> str:
        """Strip comments based on detected language."""
        patterns = COMMENT_PATTERNS.get(language, COMMENT_PATTERNS["default"])
        result = content
        for pattern, _ in patterns:
            # Preserve docstrings if configured
            if self._keep_docstrings and pattern.pattern in ['""".*?"""', "'''.*?'''"]:
                continue
            result = pattern.sub('', result)
        return result

    def _collapse_blank_lines(self, content: str) -> str:
        """Collapse consecutive blank lines to single blank line."""
        return re.sub(r'\n{3,}', '\n\n', content)

    def _truncate_lines(self, content: str) -> str:
        """Truncate code to max lines."""
        lines = content.split('\n')
        if len(lines) <= self._max_lines:
            return content
        kept = lines[:self._max_lines - 1]
        kept.append(f"... [{len(lines) - self._max_lines + 1} lines truncated]")
        return '\n'.join(kept)

    def _trim_lines(self, content: str) -> str:
        """Trim trailing whitespace from each line."""
        return '\n'.join(line.rstrip() for line in content.split('\n'))

    def estimate_compression(self, content: str) -> float:
        """Estimate compression ratio for code content."""
        if not self.can_compress(content):
            return 0.0
        lines = content.split('\n')
        blank_lines = sum(1 for line in lines if not line.strip())
        comment_lines = sum(1 for line in lines if line.strip().startswith(('#', '//', '/*')))
        total = len(lines)
        if total == 0:
            return 0.0
        return min(0.5, (blank_lines + comment_lines) / total)
