# GitHub Actions CI/CD Workflows

`main-ci.yml` triggers on push/PR to `main` and on version tags (`v*`).

## Pipeline

```
lint ──> test ──> package ──> publish (tags only)
```

### 1. Lint & Static Analysis
- **flake8** — blocks on syntax errors and undefined names (`E9,F63,F7,F82`).
- **flake8 style** — reports complexity and line-length warnings (non-blocking).
- **isort** — checks import ordering against `black` profile (non-blocking).
- **black** — checks formatting at 120 char line width (non-blocking).
- **mypy** — static type checking on `src/` (non-blocking).

### 2. Test Matrix
Runs across **ubuntu-latest**, **windows-latest**, and **macos-latest** on Python **3.10 – 3.13** (macOS limited to 3.12 & 3.13 to save runner minutes):
- Installs package in editable mode (`pip install -e .`).
- Verifies CLI entrypoint (`latex-ai --help`).
- Runs `pytest` with **coverage** (`--cov`) and **JUnit XML** reporting.
- Uploads coverage report (ubuntu/3.12) and test results as artifacts.

### 3. Build & Verify Package
- Builds sdist and wheel via `python -m build`.
- Validates distributions with `twine check dist/*`.
- Uploads `dist/` as build artifacts (retained 30 days).

### 4. Publish to PyPI
- Runs **only** on version tags (`v*`), after the package job passes.
- Uses PyPI trusted publishing (OIDC, no token needed).
- Requires a `pypi` GitHub environment to be configured.

## Features
- **Concurrency control** — redundant runs on the same branch/PR are auto-cancelled.
- **Minimal permissions** — `contents: read` by default; `id-token: write` only for publishing.
- **pip caching** — speeds up dependency installs across all jobs.
