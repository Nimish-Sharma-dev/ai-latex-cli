# Core Engines (`src/core/`)

- `prompt_analyzer.py` — Classifies prompts into project type, report format, skills, and headings.
- `format_catalog.py` — Master catalog of 21 academic, research, conference, university, and technical formats.
- `project_coder.py` — End-to-end deployable repository builder (SQL/SQLite, FastAPI + rate-limiting middleware, ML pipeline, frontend UI, Android Gradle, Docker, tests).
- `git_manager.py` — Git initialization and staged multi-commit creation.
- `repo_auditor.py` — AST repository scanner and dependency/LOC analyzer.
- `complexity_analyzer.py` — Cyclomatic/Cognitive complexity, Halstead metrics, Maintainability Index, duplication, and dead-code detection.
- `dependency_scanner.py` — Multi-ecosystem manifest parser, license detector, offline vulnerability checker, and SPDX-lite SBOM generator.
- `report_generator.py` — Zero-placeholder LaTeX report synthesizer with custom heading support.
- `incremental_updater.py` — Phase-based `.tex` and `references.bib` updater.
- `figure_generator.py` — 300 DPI matplotlib architecture diagrams, benchmark charts, and terminal screenshots.
- `citation_manager.py` — Verified BibTeX and embedded bibliography generator.
- `latex_linter.py` — Static LaTeX validator (15+ rules, 0–100 score).
- `markdown_converter.py` — Pure-Python Markdown-to-LaTeX converter.
- `template_engine.py` — Pure-Python template inheritance and filter engine.
- `export_manager.py` — HTML5+MathJax, DOCX, plain text, Overleaf ZIP, `.tar.gz`, and SHA-256 `MANIFEST.json` exporter.
- `compiler.py` — Multi-pass `pdflatex` / `xelatex` / `latexmk` wrapper and log parser.
- `fs_manager.py` — Safe file I/O, backups, and template matching.
- `registry_manager.py` — Persistent `.latex_ai/registry.json` manager for skills, harnesses, and custom formats.
