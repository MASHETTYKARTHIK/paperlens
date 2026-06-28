# Contributing to PaperLens Offline

Thank you for your interest in contributing to PaperLens Offline! This document outlines the process for contributing to the project and helps maintain the high quality of the codebase.

## Code of Conduct

By participating in this project, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

## Getting Started

1. Fork the repository and create your branch from `main`.
2. Ensure you have Python 3.10+ installed.
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Install `pre-commit` to ensure your code passes basic checks before committing:
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## Development Environment Setup

We recommend using a virtual environment (e.g., `venv` or `conda`) to manage dependencies.

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
```

## Making Changes

- Create a feature branch (e.g., `feature/add-new-model-support`).
- Ensure all new features or bug fixes are accompanied by tests.
- We use `ruff` and `black` for formatting and linting, and `mypy` for static type checking.
- Document any new features or API changes in the respective markdown files.

## Testing

Run the test suite using `pytest`:

```bash
pytest
```

Ensure your code meets the minimum coverage requirements. We strive for >80% coverage.

## Pull Requests

1. Commit your changes with a descriptive commit message.
2. Push your branch to your fork.
3. Open a Pull Request (PR) against the `main` branch of this repository.
4. Ensure the CI pipeline passes.
5. Address any feedback from maintainers.

## Issue Tracking

If you find a bug or have a feature request, please check the existing issues before creating a new one. When reporting an issue, provide as much detail as possible, including steps to reproduce.
