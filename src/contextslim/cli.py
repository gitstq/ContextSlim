#!/usr/bin/env python3
"""
ContextSlim CLI - Lightweight AI Context Intelligent Slimming Engine

Usage:
    contextslim compress <input_file_or_text> [--level LEVEL] [--output OUTPUT]
    contextslim analyze <input_file_or_text>
    contextslim demo
    contextslim version

Commands:
    compress    Compress context from file or stdin/text
    analyze     Analyze context without compressing
    demo        Run a demonstration with sample data
    version     Show version information
"""

import sys
import json
import argparse
from pathlib import Path

# Add src to path for direct execution
sys.path.insert(0, str(Path(__file__).parent.parent))

from contextslim import ContextSlim, ContextSlimConfig, CompressionLevel


def cmd_compress(args):
    """Handle compress command."""
    config = ContextSlimConfig()
    if args.level:
        config.level = CompressionLevel(args.level)

    slim = ContextSlim(config)

    # Read input
    input_text = _read_input(args.input)
    if not input_text:
        print("Error: No input provided", file=sys.stderr)
        sys.exit(1)

    # Try to parse as JSON messages array
    try:
        data = json.loads(input_text)
        if isinstance(data, list):
            result = slim.compress(data, level=config.level)
        else:
            result = slim.compress(str(data), level=config.level)
    except (json.JSONDecodeError, TypeError):
        result = slim.compress(input_text, level=config.level)

    # Output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(result.to_json())
        print(f"Compressed output saved to: {args.output}")
    elif args.json:
        print(result.to_json())
    else:
        print(result.summary())
        print()
        print("Compressed messages:")
        print("-" * 50)
        for msg in result.messages:
            preview = msg.content[:100].replace('\n', '\\n')
            print(f"  [{msg.role}] ({msg.token_count} tokens): {preview}...")


def cmd_analyze(args):
    """Handle analyze command."""
    slim = ContextSlim()
    input_text = _read_input(args.input)
    if not input_text:
        print("Error: No input provided", file=sys.stderr)
        sys.exit(1)

    try:
        data = json.loads(input_text)
        analysis = slim.analyze(data)
    except (json.JSONDecodeError, TypeError):
        analysis = slim.analyze(input_text)

    print(json.dumps(analysis, indent=2, ensure_ascii=False))


def cmd_demo(args):
    """Run a demonstration with sample data."""
    print("=" * 60)
    print("  ContextSlim Demo - AI Context Compression Engine")
    print("=" * 60)
    print()

    # Sample conversation with various content types
    sample_messages = [
        {
            "role": "system",
            "content": "You are a helpful coding assistant. Answer questions about programming concisely and accurately. When showing code, use appropriate formatting."
        },
        {
            "role": "user",
            "content": "Can you help me debug this Python function that's supposed to calculate fibonacci numbers but returns wrong results?"
        },
        {
            "role": "assistant",
            "content": "Sure, I'd be happy to help! Let me look at your code and identify the issue."
        },
        {
            "role": "user",
            "content": "Here's my code:\n```python\ndef fibonacci(n):\n    # Calculate fibonacci number\n    if n == 0:\n        return 0\n    elif n == 1:\n        return 1\n    else:\n        return fibonacci(n-1) + fibonacci(n-2)\n\n# Test\nfor i in range(10):\n    print(f\"fib({i}) = {fibonacci(i)}\")\n```\nThe results seem correct for small numbers but it's very slow for large inputs."
        },
        {
            "role": "assistant",
            "content": "I can see the issue! Your recursive implementation has exponential time complexity O(2^n). For large inputs, this becomes extremely slow. Here's an optimized version using memoization:\n```python\nfrom functools import lru_cache\n\n@lru_cache(maxsize=None)\ndef fibonacci(n):\n    if n == 0:\n        return 0\n    elif n == 1:\n        return 1\n    return fibonacci(n-1) + fibonacci(n-2)\n```\nThis brings it down to O(n) time complexity."
        },
        {
            "role": "user",
            "content": "That's great! Can you also show me an iterative version?"
        },
        {
            "role": "assistant",
            "content": "Of course! Here's an iterative version that's even more efficient:\n```python\ndef fibonacci_iterative(n):\n    if n == 0:\n        return 0\n    a, b = 0, 1\n    for _ in range(2, n + 1):\n        a, b = b, a + b\n    return b\n```\nThis uses O(1) space and O(n) time."
        },
        {
            "role": "user",
            "content": "Here's some benchmark data I collected:\n```json\n{\n    \"results\": [\n        {\"n\": 10, \"recursive\": 0.001, \"memoized\": 0.0001, \"iterative\": 0.00001},\n        {\"n\": 20, \"recursive\": 0.05, \"memoized\": 0.0001, \"iterative\": 0.00001},\n        {\"n\": 30, \"recursive\": 1.2, \"memoized\": 0.0002, \"iterative\": 0.00002},\n        {\"n\": 35, \"recursive\": 15.8, \"memoized\": 0.0002, \"iterative\": 0.00003},\n        {\"n\": 40, \"recursive\": 245.3, \"memoized\": 0.0003, \"iterative\": 0.00003}\n    ],\n    \"unit\": \"seconds\",\n    \"timestamp\": \"2026-06-09T10:30:00Z\",\n    \"metadata\": {\"python_version\": \"3.12\", \"platform\": \"linux\"}\n}\n```"
        },
        {
            "role": "assistant",
            "content": "Excellent benchmark data! The results clearly show the dramatic difference in performance. The recursive version becomes impractical beyond n=35, while both memoized and iterative versions remain fast. For production code, I'd recommend the iterative version as it uses constant space."
        },
        {
            "role": "user",
            "content": "Thanks for the help! This is exactly what I needed."
        },
        {
            "role": "assistant",
            "content": "You're welcome! Let me know if you need any further assistance with your fibonacci implementation or any other coding questions."
        },
    ]

    # Test all compression levels
    for level in CompressionLevel:
        print(f"\n--- Compression Level: {level.value.upper()} ---")
        slim = ContextSlim(ContextSlimConfig(level=level))
        result = slim.compress(sample_messages, level=level)
        print(result.summary())
        print(f"  Effective: {result.is_effective}")
        print()

    # Show analysis
    print("\n--- Context Analysis ---")
    slim = ContextSlim()
    analysis = slim.analyze(sample_messages)
    print(f"  Total Messages:    {analysis['total_messages']}")
    print(f"  Total Tokens:      {analysis['total_tokens']:,}")
    print(f"  Content Types:     {analysis['content_types']}")
    print(f"  Role Distribution: {analysis['role_distribution']}")
    print(f"  Avg Importance:    {analysis['avg_importance_score']}")
    print(f"  Compressors:       {', '.join(analysis['available_compressors'])}")


def cmd_version(args):
    """Show version information."""
    from contextslim import __version__
    print(f"ContextSlim v{__version__}")
    print("Lightweight AI Context Intelligent Slimming Engine")
    print("Zero Dependencies | Pure Python | Cross-Platform")


def _read_input(input_source: str) -> str:
    """Read input from file or stdin."""
    if input_source and input_source != "-":
        path = Path(input_source)
        if path.exists():
            return path.read_text(encoding='utf-8')
        else:
            # Treat as raw text
            return input_source
    else:
        return sys.stdin.read()


def main():
    parser = argparse.ArgumentParser(
        prog="contextslim",
        description="ContextSlim - Lightweight AI Context Intelligent Slimming Engine",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # compress
    compress_parser = subparsers.add_parser("compress", help="Compress context")
    compress_parser.add_argument("input", nargs="?", default="-", help="Input file or text")
    compress_parser.add_argument("--level", "-l", choices=["light", "balanced", "aggressive"],
                                  default="balanced", help="Compression level")
    compress_parser.add_argument("--output", "-o", help="Output file path")
    compress_parser.add_argument("--json", "-j", action="store_true", help="Output as JSON")

    # analyze
    analyze_parser = subparsers.add_parser("analyze", help="Analyze context")
    analyze_parser.add_argument("input", nargs="?", default="-", help="Input file or text")

    # demo
    subparsers.add_parser("demo", help="Run demonstration")

    # version
    subparsers.add_parser("version", help="Show version")

    args = parser.parse_args()

    if args.command == "compress":
        cmd_compress(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "demo":
        cmd_demo(args)
    elif args.command == "version":
        cmd_version(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
