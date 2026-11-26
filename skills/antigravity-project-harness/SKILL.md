---
name: antigravity-project-harness
description: End-to-end project builder, codebase auditor, and 20+ format LaTeX report harness for Cursor and Antigravity IDEs.
---

# Antigravity Project & LaTeX Harness

Use the `ai-latex-harness` MCP server tools (or `AntigravityHarness` Python SDK) for:

1. **Prompt Analysis**: `analyze_prompt(prompt)` -> confirms project type, report format, skills, and headings.
2. **Deployable Project Scaffolding**: `build_project(prompt, headings=..., multi_commit=True)` -> creates DB schemas, FastAPI + rate-limiting middleware, ML pipeline, frontend, Android Gradle builds, Docker, tests, and staged Git commits.
3. **Incremental Report Updates**: `update_report_phase(tex_path, phase, summary_text, papers=[...])` -> updates `.tex` sections and `references.bib` after each research/survey/testing round.
4. **Static Analysis & Linting**: `audit_repository`, `analyze_complexity`, `scan_dependencies`, `lint_latex`.
5. **Multi-Format Export**: `export_project` (HTML5+MathJax, DOCX, Overleaf ZIP, plain text, tar.gz, SHA-256 manifest).
