# GitHub Actions CI/CD Workflows

`main-ci.yml` runs on every push and pull request to `main`:

1. **Lint & Code Style**: Runs `flake8` for syntax errors and undefined names (`E9,F63,F7,F82`).
2. **Test Matrix**: Runs across `ubuntu-latest` and `windows-latest` on Python `3.10`, `3.11`, `3.12`, and `3.13`:
   - Installs package in editable mode (`pip install -e .`)
   - Verifies installed entrypoints (`latex-ai --help`)
   - Executes `python -m pytest -v --tb=short tests/`
3. **Package Build**: Builds sdist and wheel via `python -m build` and validates distributions with `twine check dist/*`.
