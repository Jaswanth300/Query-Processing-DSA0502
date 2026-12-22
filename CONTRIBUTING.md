# Contributing

Thank you for helping improve this course repository.

## Ways to Contribute

- Improve explanations and examples
- Fix bugs or edge cases
- Add tests for existing operators
- Add practical exercises
- Improve type hints or documentation

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
```

## Change Guidelines

- Keep examples beginner-friendly and focused.
- Use Python 3.10-compatible syntax.
- Prefer the standard library unless a dependency is essential.
- Add or update tests for behavior changes.
- Update `README.md` or relevant documentation for public API changes.
- Avoid collecting or storing personal or sensitive data.

## Pull Requests

Clearly describe the problem, implementation, and test coverage. Keep unrelated changes out of the same pull request.
