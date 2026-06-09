"""
Message deduplication engine.

Detects and removes near-duplicate messages in conversation
history using multiple similarity metrics.
"""

import re
from typing import List, Tuple, Optional
from contextslim.models import Message


class MessageDeduplicator:
    """Deduplicates messages in conversation history."""

    def __init__(self, similarity_threshold: float = 0.85):
        self._threshold = similarity_threshold
        self._seen_hashes: List[int] = []
        self._seen_signatures: List[str] = []

    def deduplicate(self, messages: List[Message]) -> Tuple[List[Message], int]:
        """
        Remove near-duplicate messages from the list.
        Returns (deduplicated_messages, removed_count).
        """
        result = []
        removed = 0
        for msg in messages:
            if self._is_duplicate(msg):
                removed += 1
            else:
                self._record(msg)
                result.append(msg)
        return result, removed

    def _is_duplicate(self, msg: Message) -> bool:
        """Check if a message is a near-duplicate of any seen message."""
        content = msg.content.strip()
        if not content:
            return True  # Empty messages are duplicates

        # Quick hash check
        content_hash = hash(content)
        if content_hash in self._seen_hashes:
            return True

        # Signature similarity check
        sig = self._extract_signature(content)
        for seen_sig in self._seen_signatures:
            if self._signature_similarity(sig, seen_sig) >= self._threshold:
                return True

        return False

    def _record(self, msg: Message):
        """Record a message as seen."""
        content = msg.content.strip()
        self._seen_hashes.append(hash(content))
        self._seen_signatures.append(self._extract_signature(content))

    def _extract_signature(self, text: str) -> str:
        """Extract a normalized signature from text."""
        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text.lower().strip())
        # Remove common filler words
        filler_words = {
            'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'shall', 'can',
            'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
            'as', 'into', 'through', 'during', 'before', 'after', 'above',
            'below', 'between', 'out', 'off', 'over', 'under', 'again',
            'further', 'then', 'once', 'here', 'there', 'when', 'where',
            'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more',
            'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only',
            'own', 'same', 'so', 'than', 'too', 'very', 'just', 'because',
            'but', 'and', 'or', 'if', 'while', 'that', 'this', 'it',
            'i', 'me', 'my', 'we', 'our', 'you', 'your', 'he', 'him',
            'his', 'she', 'her', 'they', 'them', 'their', 'what', 'which',
        }
        words = [w for w in text.split() if w not in filler_words and len(w) > 1]
        return ' '.join(words)

    def _signature_similarity(self, sig_a: str, sig_b: str) -> float:
        """Calculate Jaccard similarity between two signatures."""
        if not sig_a or not sig_b:
            return 0.0
        words_a = set(sig_a.split())
        words_b = set(sig_b.split())
        if not words_a or not words_b:
            return 0.0
        intersection = len(words_a & words_b)
        union = len(words_a | words_b)
        return intersection / union if union > 0 else 0.0

    def reset(self):
        """Reset the deduplicator state."""
        self._seen_hashes.clear()
        self._seen_signatures.clear()
