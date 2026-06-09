"""
Importance scoring engine.

Scores messages and content blocks by their relevance
and importance to the conversation context.
"""

import re
import math
from typing import List, Dict, Optional
from contextslim.models import Message


class ImportanceScorer:
    """Scores message importance for context pruning decisions."""

    # Role importance weights
    ROLE_WEIGHTS = {
        "system": 0.9,
        "user": 0.7,
        "assistant": 0.6,
        "tool": 0.4,
        "function": 0.4,
    }

    # Patterns that indicate important content
    IMPORTANT_PATTERNS = [
        (r'(?i)(error|exception|traceback|stack\s*trace)', 0.3),
        (r'(?i)(warning|warn|caution)', 0.2),
        (r'(?i)(success|complete|done|finished)', 0.15),
        (r'(?i)(result|output|return\s*value)', 0.2),
        (r'(?i)(fix|solution|resolved)', 0.25),
        (r'(?i)(important|key|critical|crucial)', 0.3),
        (r'(?i)(TODO|FIXME|HACK|XXX|NOTE)', 0.2),
        (r'(?i)(summary|conclusion|final)', 0.2),
        (r'\d+\.\d+', 0.1),  # Contains numbers
        (r'```[\s\S]*?```', 0.15),  # Contains code blocks
        (r'`[^`]+`', 0.05),  # Contains inline code
        (r'\*\*[^*]+\*\*', 0.05),  # Contains bold text
        (r'(?:https?://|www\.)\S+', 0.1),  # Contains URLs
    ]

    # Patterns that indicate low-importance content
    LOW_IMPORTANCE_PATTERNS = [
        (r'(?i)^(sure|ok|okay|got it|understood|thanks|thank you)', -0.2),
        (r'(?i)^here (is|are) the', -0.1),
        (r'(?i)^i (will|can|shall|am going to)', -0.1),
        (r'(?i)^let me (check|look|see|find|search)', -0.1),
        (r'(?i)^the (above|following|next|previous)', -0.05),
        (r'(?i)^(yes|no|true|false)$', -0.15),
    ]

    def score_message(self, message: Message, index: int, total: int) -> float:
        """
        Score a message's importance on a 0.0-1.0 scale.
        Higher score = more important = should be preserved.
        """
        score = 0.0

        # Role-based weight
        role_weight = self.ROLE_WEIGHTS.get(message.role, 0.5)
        score += role_weight * 0.3

        # Position-based score (beginning and end are more important)
        position_score = self._position_score(index, total)
        score += position_score * 0.15

        # Content-based scoring
        content_score = self._content_score(message.content)
        score += content_score * 0.4

        # Length-based score (very short or very long messages get adjusted)
        length_score = self._length_score(message.content)
        score += length_score * 0.15

        return max(0.0, min(1.0, score))

    def _position_score(self, index: int, total: int) -> float:
        """Score based on message position in conversation."""
        if total <= 1:
            return 1.0
        normalized = index / (total - 1)
        # Higher score at beginning and end
        return 1.0 - 2.0 * abs(normalized - 0.5)

    def _content_score(self, content: str) -> float:
        """Score content based on important/low-importance patterns."""
        score = 0.0
        for pattern, weight in self.IMPORTANT_PATTERNS:
            if re.search(pattern, content):
                score += weight
        for pattern, weight in self.LOW_IMPORTANCE_PATTERNS:
            if re.search(pattern, content):
                score += weight
        return max(0.0, min(1.0, score))

    def _length_score(self, content: str) -> float:
        """Score based on content length."""
        word_count = len(content.split())
        if word_count == 0:
            return 0.0
        # Medium-length content is most informative
        if 10 <= word_count <= 200:
            return 0.8
        elif 200 < word_count <= 500:
            return 0.6
        elif word_count > 500:
            return 0.4
        else:
            return 0.3

    def rank_messages(self, messages: List[Message]) -> List[tuple]:
        """
        Rank all messages by importance.
        Returns list of (index, message, score) sorted by score descending.
        """
        total = len(messages)
        ranked = []
        for i, msg in enumerate(messages):
            score = self.score_message(msg, i, total)
            ranked.append((i, msg, score))
        ranked.sort(key=lambda x: x[2], reverse=True)
        return ranked

    def filter_by_importance(
        self, messages: List[Message], min_score: float = 0.3
    ) -> List[Message]:
        """Filter messages below importance threshold."""
        total = len(messages)
        return [
            msg for i, msg in enumerate(messages)
            if self.score_message(msg, i, total) >= min_score
        ]
