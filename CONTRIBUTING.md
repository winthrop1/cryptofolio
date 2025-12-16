# Contributing to Crypto Portfolio Tracker

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/crypto-portfolio-tracker.git
   cd crypto-portfolio-tracker
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. **Install pre-commit hooks**
   ```bash
   pre-commit install
   ```

## Running Tests

Run the test suite before submitting any changes:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=crypto_tracker --cov-report=html

# Run specific test file
pytest tests/test_crypto_tracker.py
```

Coverage should remain above 90%.

## Code Style

This project uses:
- **Black** for code formatting (line length: 88)
- **Flake8** for linting
- **mypy** for type checking
- **isort** for import sorting

Before committing, ensure your code passes all checks:

```bash
# Format code
black .

# Check linting
flake8 .

# Type checking
mypy crypto_tracker.py

# Or run pre-commit on all files
pre-commit run --all-files
```

## Submitting Changes

1. **Create a new branch** for your feature or bugfix
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** and commit with clear, descriptive messages
   ```bash
   git commit -m "Add feature: description of what you added"
   ```

3. **Run tests** to ensure everything still works
   ```bash
   pytest
   ```

4. **Push your branch** and create a Pull Request
   ```bash
   git push origin feature/your-feature-name
   ```

## Commit Message Guidelines

- Use present tense ("Add feature" not "Added feature")
- Use imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit first line to 72 characters
- Reference issues and pull requests when relevant

## Code Review Process

All submissions require review. We use GitHub pull requests for this purpose.

## Questions?

Feel free to open an issue for any questions or concerns!
