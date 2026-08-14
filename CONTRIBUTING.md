# Contributing Guide

Thank you for your interest in contributing to the AI-Powered Business Intelligence Platform.

## Development Setup

1. Fork and clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```
3. Install development dependencies:
   ```bash
   pip install -e ".[dev]"
   pre-commit install
   ```

## Code Standards

- **Style**: Follow PEP 8, enforced by Black and isort
- **Type Hints**: Use type annotations for function signatures
- **Documentation**: Include docstrings for public functions and classes
- **Testing**: Write tests for new features

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes with clear commit messages
3. Ensure all tests pass: `make test`
4. Format code: `make format`
5. Update documentation if needed
6. Submit PR with description of changes

## Commit Message Format

```
type: short description

Longer description if needed.
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

## Questions?

Open an issue for discussion before major changes.
