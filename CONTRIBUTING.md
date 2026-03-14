# Contributing to MindOT

Thank you for considering contributing to MindOT!

## Development Process

1. **Clone the repository**
   ```bash
   git clone -b gamma /mnt/overse/SBST01/vein/GitVein/mindot.git
   cd mindot
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write code
   - Add tests
   - Update documentation

4. **Run tests**
   ```bash
   pytest tests/ -v
   ```

5. **Commit and push**
   ```bash
   git add .
   git commit -m "Add your feature"
   git push origin feature/your-feature-name
   ```

6. **Create a pull request** to gamma branch

## Code Style

- Follow PEP 8
- Use type hints
- Write docstrings for all public functions

## Testing

- All new code must include tests
- Run `pytest tests/` before submitting

## Questions?

Open an issue for questions about contributing.
