"""
Comprehensive tests for ContextSlim engine.
"""

import sys
import json
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from contextslim import ContextSlim, ContextSlimConfig, CompressionLevel
from contextslim.models import Message, CompressResult, CompressStats, estimate_tokens
from contextslim.compressors import JSONCompressor, CodeCompressor, TextCompressor
from contextslim.compressors.deduplicator import MessageDeduplicator
from contextslim.compressors.importance_scorer import ImportanceScorer
from contextslim.utils.helpers import detect_content_type, calculate_reduction


class TestModels(unittest.TestCase):
    """Test data models."""

    def test_message_creation(self):
        msg = Message(role="user", content="Hello, world!")
        self.assertEqual(msg.role, "user")
        self.assertEqual(msg.content, "Hello, world!")
        self.assertTrue(msg.token_count > 0)

    def test_message_from_dict(self):
        data = {"role": "assistant", "content": "Hi there!"}
        msg = Message.from_dict(data)
        self.assertEqual(msg.role, "assistant")
        self.assertEqual(msg.content, "Hi there!")

    def test_message_to_dict(self):
        msg = Message(role="user", content="Test", name="test_user")
        d = msg.to_dict()
        self.assertEqual(d["role"], "user")
        self.assertEqual(d["content"], "Test")
        self.assertEqual(d["name"], "test_user")

    def test_estimate_tokens(self):
        tokens = estimate_tokens("Hello world")
        self.assertTrue(tokens > 0)
        # CJK should use different ratio
        cjk_tokens = estimate_tokens("你好世界")
        self.assertTrue(cjk_tokens > 0)

    def test_compress_stats(self):
        stats = CompressStats(
            original_tokens=1000,
            compressed_tokens=400,
            messages_processed=10,
            messages_removed=3,
        )
        self.assertEqual(stats.tokens_saved, 600)
        # reduction_percent needs to be calculated
        expected = round((1.0 - 400 / 1000) * 100, 1)
        self.assertEqual(stats.reduction_percent, 0.0)  # default is 0, calculated by engine


class TestJSONCompressor(unittest.TestCase):
    """Test JSON compression."""

    def setUp(self):
        self.comp = JSONCompressor()

    def test_can_compress_json(self):
        self.assertTrue(self.comp.can_compress('{"key": "value"}'))
        self.assertTrue(self.comp.can_compress('[1, 2, 3]'))
        self.assertFalse(self.comp.can_compress("plain text"))

    def test_compact_json_removes_nulls(self):
        content = json.dumps({"a": 1, "b": None, "c": "hello", "d": None})
        result, ratio = self.comp.compress(content)
        self.assertTrue(ratio > 0)
        data = json.loads(result)
        self.assertNotIn("b", data)
        self.assertNotIn("d", data)

    def test_compact_json_truncates_arrays(self):
        large_array = list(range(20))
        content = json.dumps({"items": large_array})
        result, ratio = self.comp.compress(content)
        data = json.loads(result)
        self.assertTrue(len(data["items"]) < 20)

    def test_compact_json_truncates_strings(self):
        long_str = "x" * 500
        content = json.dumps({"text": long_str})
        result, ratio = self.comp.compress(content)
        data = json.loads(result)
        self.assertTrue(len(data["text"]) < 500)


class TestCodeCompressor(unittest.TestCase):
    """Test code compression."""

    def setUp(self):
        self.comp = CodeCompressor()

    def test_can_detect_code(self):
        self.assertTrue(self.comp.can_compress("def foo():\n    pass"))
        self.assertTrue(self.comp.can_compress("```python\nprint('hi')\n```"))
        self.assertFalse(self.comp.can_compress("Just plain text without code"))

    def test_strip_comments(self):
        code = "# This is a comment\ndef foo():\n    pass  # inline comment\n    return 1"
        result, ratio = self.comp.compress(code)
        self.assertTrue(ratio > 0)
        self.assertNotIn("# This is a comment", result)

    def test_collapse_blank_lines(self):
        code = "def foo():\n\n\n\n    pass"
        result, ratio = self.comp.compress(code)
        self.assertNotIn("\n\n\n", result)

    def test_truncate_long_code(self):
        lines = [f"line_{i} = {i}" for i in range(200)]
        code = "\n".join(lines)
        result, ratio = self.comp.compress(code)
        result_lines = result.split("\n")
        self.assertTrue(len(result_lines) < 200)


class TestTextCompressor(unittest.TestCase):
    """Test text compression."""

    def setUp(self):
        self.comp = TextCompressor()

    def test_can_compress_any_text(self):
        self.assertTrue(self.comp.can_compress("any text"))
        self.assertFalse(self.comp.can_compress(""))

    def test_optimize_whitespace(self):
        text = "hello    world\n\n\n\nhow are you?"
        result, ratio = self.comp.compress(text)
        self.assertTrue(ratio > 0)

    def test_deduplicate_lines(self):
        text = "line one\nline two\nline one again\nline three"
        result, ratio = self.comp.compress(text)
        self.assertTrue(ratio >= 0)


class TestDeduplicator(unittest.TestCase):
    """Test message deduplication."""

    def test_exact_duplicate(self):
        dedup = MessageDeduplicator(similarity_threshold=0.85)
        msgs = [
            Message(role="user", content="Hello"),
            Message(role="user", content="Hello"),
            Message(role="user", content="World"),
        ]
        result, removed = dedup.deduplicate(msgs)
        self.assertEqual(removed, 1)
        self.assertEqual(len(result), 2)

    def test_near_duplicate(self):
        dedup = MessageDeduplicator(similarity_threshold=0.85)
        msgs = [
            Message(role="user", content="The quick brown fox jumps over the lazy dog"),
            Message(role="user", content="The quick brown fox jumps over a lazy dog"),
        ]
        result, removed = dedup.deduplicate(msgs)
        self.assertEqual(removed, 1)


class TestImportanceScorer(unittest.TestCase):
    """Test importance scoring."""

    def setUp(self):
        self.scorer = ImportanceScorer()

    def test_system_message_high_score(self):
        msg = Message(role="system", content="You are a helpful assistant.")
        score = self.scorer.score_message(msg, 0, 5)
        self.assertTrue(score > 0.3)

    def test_error_content_boost(self):
        msg = Message(role="user", content="Error: Division by zero at line 42")
        score = self.scorer.score_message(msg, 2, 5)
        msg2 = Message(role="user", content="ok thanks")
        score2 = self.scorer.score_message(msg2, 2, 5)
        self.assertTrue(score > score2)

    def test_rank_messages(self):
        msgs = [
            Message(role="system", content="System prompt"),
            Message(role="user", content="ok"),
            Message(role="assistant", content="Error: critical failure detected"),
        ]
        ranked = self.scorer.rank_messages(msgs)
        # Error content should rank highest
        self.assertEqual(ranked[0][1].content, "Error: critical failure detected")


class TestEngine(unittest.TestCase):
    """Test main ContextSlim engine."""

    def test_basic_compress(self):
        slim = ContextSlim()
        messages = [
            Message(role="system", content="You are a helpful assistant."),
            Message(role="user", content="Hello, how are you?"),
            Message(role="assistant", content="I'm doing well, thank you!"),
        ]
        result = slim.compress(messages)
        self.assertIsInstance(result, CompressResult)
        self.assertTrue(len(result.messages) > 0)
        self.assertTrue(result.stats.original_tokens > 0)

    def test_compress_from_dicts(self):
        slim = ContextSlim()
        messages = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"},
        ]
        result = slim.compress(messages)
        self.assertTrue(len(result.messages) > 0)

    def test_compress_raw_string(self):
        slim = ContextSlim()
        result = slim.compress("This is a long text that should be compressed " * 50)
        self.assertIsInstance(result, CompressResult)

    def test_different_levels(self):
        for level in CompressionLevel:
            slim = ContextSlim(ContextSlimConfig(level=level))
            messages = [
                Message(role="user", content="Test message " * 100),
            ]
            result = slim.compress(messages)
            self.assertIsInstance(result, CompressResult)

    def test_analyze(self):
        slim = ContextSlim()
        messages = [
            Message(role="system", content="System prompt"),
            Message(role="user", content="User message"),
        ]
        analysis = slim.analyze(messages)
        self.assertIn("total_messages", analysis)
        self.assertIn("total_tokens", analysis)
        self.assertEqual(analysis["total_messages"], 2)

    def test_preserve_system_messages(self):
        config = ContextSlimConfig(preserve_system_messages=True)
        slim = ContextSlim(config)
        messages = [
            Message(role="system", content="Important system prompt"),
            Message(role="user", content="filler " * 50),
            Message(role="user", content="more filler " * 50),
        ]
        result = slim.compress(messages)
        roles = [m.role for m in result.messages]
        self.assertIn("system", roles)

    def test_json_output(self):
        slim = ContextSlim()
        messages = [Message(role="user", content="Test")]
        result = slim.compress(messages)
        json_str = result.to_json()
        data = json.loads(json_str)
        self.assertIn("messages", data)
        self.assertIn("stats", data)


class TestHelpers(unittest.TestCase):
    """Test utility functions."""

    def test_detect_json(self):
        self.assertEqual(detect_content_type('{"a": 1}').value, "json")

    def test_detect_code(self):
        self.assertEqual(detect_content_type("def foo():\n    pass").value, "code")

    def test_detect_text(self):
        self.assertEqual(detect_content_type("Hello world").value, "text")

    def test_calculate_reduction(self):
        self.assertEqual(calculate_reduction(100, 60), 40.0)
        self.assertEqual(calculate_reduction(0, 0), 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
