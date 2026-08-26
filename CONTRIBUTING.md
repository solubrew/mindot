# Contributing to MindOT

Thank you for considering contributing to MindOT!

## How to Contribute

### Reporting Bugs
1. Check existing issues first
2. Create a new issue with:
   - Clear title
   - Steps to reproduce
   - Expected vs actual behavior

### Suggesting Features
1. Open a discussion first
2. Describe the feature
3. Explain use cases

### Pull Requests
1. Fork the repo
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `pytest tests/`
5. Commit with clear messages
6. Push to your fork
7. Submit a PR to gamma branch

## Development Setup

```bash
git clone -b gamma /mnt/overse/SBST01/vein/GitVein/mindot.git
cd mindot
pip install -e .
pip install pytest pytest-cov
```

## Testing

Run tests with:
```bash
pytest tests/ -v --cov=src
```

## Code Style

- Follow PEP 8
- Use type hints
- Write docstrings for public functions

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
