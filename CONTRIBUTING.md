# Contributing to ContextSlim

Thank you for your interest in contributing to ContextSlim! This document provides guidelines for contributing.

## Development Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/gitstq/ContextSlim.git
   cd ContextSlim
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   ```

3. Run tests:
   ```bash
   python -m pytest tests/
   ```

## Code Style

- Follow PEP 8 conventions
- Use type hints where applicable
- Keep functions focused and small
- Add docstrings to all public functions and classes
- Maximum line length: 100 characters

## Commit Messages

Follow the Angular commit convention:

- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation updates
- `refactor:` Code refactoring
- `test:` Test additions/updates
- `chore:` Maintenance tasks

## Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Ensure all tests pass
5. Commit with conventional commit message
6. Push to your fork (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## Issue Reporting

When reporting issues, please include:
- Python version
- ContextSlim version
- Minimal reproducible example
- Expected vs actual behavior
- Any error messages or stack traces

## Feature Requests

Feature requests are welcome! Please open an issue with:
- Clear description of the proposed feature
- Use case / motivation
- Any examples or references

Thank you for your contributions!
