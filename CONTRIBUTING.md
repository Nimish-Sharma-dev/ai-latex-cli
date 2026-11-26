# Contributing to AI LaTeX & Project Harness

Contributions are welcome. Follow these standards when submitting pull requests.

## Development Setup

```bash
git clone https://github.com/Nimish-Sharma-dev/ai-latex-cli.git
cd ai-latex-cli
pip install -r requirements.txt
pip install -e .
```

## Code Standards

- **Style**: Follow PEP 8, type-hint public functions and classes, and keep modules self-contained.
- **No Placeholders**: Generated LaTeX documents and scaffolded projects must not contain `[TODO]`, `FIXME`, or `\lipsum`.
- **Python Compatibility**: Maintain compatibility with Python 3.10 through 3.13 (avoid Python 3.12+ f-string backslash expressions).
- **Tests**: Add unit or protocol tests in `tests/` for every new core module, MCP tool, or template.

## Verification Before Pushing

```bash
python -m pytest -v tests/
python -m flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --exclude=.agent,.venv,venv,build,dist
```

## Pull Request Workflow

1. Fork the repository and create a feature branch (`git checkout -b feat/my-change`).
2. Implement changes and add tests.
3. Run `pytest` and `flake8` locally.
4. Open a pull request against `main` with a clear summary of changes.
