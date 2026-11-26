# AI LaTeX & Project Harness (`ai-latex-harness`)

[![CI Test Suite](https://github.com/Nimish-Sharma-dev/ai-latex-cli/actions/workflows/main-ci.yml/badge.svg)](https://github.com/Nimish-Sharma-dev/ai-latex-cli/actions/workflows/main-ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

IDE and agent harness for **Cursor**, **Antigravity**, and any **MCP (Model Context Protocol)** compatible environment. Provides an offline-capable stdio MCP server (`ai-latex-harness`) and Python SDK (`AntigravityHarness`) for end-to-end deployable project generation, static codebase auditing, 20+ LaTeX report formats, incremental phase updates, static LaTeX linting, and multi-format export.

---

## Installation & IDE Setup

Requires Python 3.10+. A LaTeX distribution (`pdflatex`, `xelatex`, or `latexmk`) is optional for local PDF compilation (Overleaf ZIP bundles are always generated as fallback).

```bash
git clone https://github.com/Nimish-Sharma-dev/ai-latex-cli.git
cd ai-latex-cli

pip install -r requirements.txt
pip install -e .
```

### Attach Harness to Any Cursor or Antigravity Workspace

Run the installer pointing at your target workspace:

```bash
ai-latex-harness --install /path/to/your/workspace
```

This writes:
- `.cursor/mcp.json` — registers the `ai-latex-harness` stdio MCP server for Cursor.
- `.cursor/rules/antigravity-harness.mdc` — Cursor agent rules for prompt analysis, custom headings, deployable builds, and incremental report updates.
- `.agent/skills/antigravity-project-harness/SKILL.md` — Antigravity skill definition.

This repository already includes `.cursor/mcp.json`, `.cursor/rules/antigravity-harness.mdc`, and `skills/antigravity-project-harness/SKILL.md` out of the box.

---

## MCP Tools Exposed to IDEs

| MCP Tool | Underlying Module | Purpose |
| :--- | :--- | :--- |
| `analyze_prompt` | `PromptAnalyzer` | Detects project type (`fullstack_web`, `api_service`, `ml_pipeline`, `mobile_android`, `cli_tool`, `research_paper`), target format, skills, and headings. |
| `build_project` | `ProjectCoder` + `GitManager` | Scaffolds SQLite/SQL schemas, FastAPI + rate-limiting middleware, ML pipelines, frontend UI, Android Gradle/Kotlin builds, Dockerfiles, tests, staged Git commits, and LaTeX report. |
| `audit_repository` | `RepoAuditor` | Parses source trees and Python ASTs for modules, classes, functions, imports, dependencies, frameworks, LOC, and Git metadata. |
| `analyze_complexity` | `ComplexityAnalyzer` | Computes Cyclomatic/Cognitive complexity, Halstead metrics, Maintainability Index, duplicate blocks, dead-code candidates, and A–F grade. |
| `scan_dependencies` | `DependencyScanner` | Parses Python, Node, Rust, Go, Java, Ruby, and .NET manifests; detects licenses; checks offline vulnerability heuristics; generates SPDX-lite SBOMs. |
| `generate_report` | `ReportGenerator` | Generates LaTeX manuscripts in 20+ formats with 300 DPI matplotlib diagrams, terminal screenshots, `references.bib`, and optional custom `headings`. |
| `update_report_phase` | `IncrementalReportUpdater` | Updates existing `.tex` reports and `references.bib` incrementally after `research`, `survey`, `architecture`, `implementation`, `testing`, or `deployment`. |
| `lint_latex` | `LaTeXLinter` | Static validator checking unmatched environments/braces, undefined `\cite`, broken `\includegraphics`, duplicate/unused labels, deprecated macros, and placeholders. |
| `convert_markdown` | `MarkdownConverter` | Pure-Python Markdown-to-LaTeX converter (no Pandoc required). |
| `export_project` | `ExportManager` | Exports to HTML5+MathJax, plain text, OOXML `.docx`, Overleaf ZIP, `.tar.gz`, and SHA-256 `MANIFEST.json`. |
| `compile_latex` | `LaTeXCompiler` | Compiles `.tex` to PDF via `pdflatex`/`xelatex`/`latexmk`. |
| `render_template` | `TemplateEngine` | Pure-Python template engine (`extends`, `block`, `super()`, `include`, loops, filters, LaTeX auto-escaping). |
| `list_formats` | `FormatCatalog` | Lists all 21 built-in academic and technical report formats and reference template repositories. |
| `manage_registry` | `RegistryManager` | Lists, adds, or learns persistent skills, harnesses, and custom LaTeX formats in `.latex_ai/registry.json`. |

---

## Programmatic Python SDK (`AntigravityHarness`)

```python
from harness import AntigravityHarness

h = AntigravityHarness(workspace_root=".")

# 1. Analyze prompt & confirm project type / format / headings
plan = h.analyze_prompt("Build an ML ECG API with IEEE report")

# 2. Scaffold deployable repo with staged Git commits + LaTeX report
res = h.build_project(
    prompt="Build an ML ECG API with database and dashboard",
    format_type="ieee",
    headings=["Introduction", "Proposed Methodology", "Results", "Conclusion"],
    multi_commit=True,
)

# 3. Incrementally update report after literature survey
h.update_report_phase(
    tex_path=res["report"]["tex_path"],
    phase="survey",
    summary_text="Reviewed 12 transformer architectures for biosignal classification.",
    papers=["Attention Is All You Need", "Pan-Tompkins QRS Detection"],
)
```

---

## Supported Report & Paper Formats

21 built-in formats are available via `list_formats`:

- **Research Papers:** `ieee`, `ieee_journal`, `acm`, `springer-lncs`, `elsevier`, `springer_nature`, `arxiv`
- **Literature Reviews:** `imrad`, `prisma`, `survey`
- **University & Technical Reports:** `report` (VTU / Major Project Report), `thesis`, `proposal`, `technical_report`, `lab_report`, `case_study`, `github_docs`, `software_design`
- **Conference Submissions:** `poster`, `presentation` (Beamer 16:9), `video_article`

---

## Project Structure

```text
ai-latex-cli/
├── .cursor/
│   ├── mcp.json
│   └── rules/antigravity-harness.mdc
├── .github/workflows/main-ci.yml
├── skills/antigravity-project-harness/SKILL.md
├── src/
│   ├── api/                 # LLM provider config & Antigravity offline engine
│   ├── cli/                 # Optional Typer CLI wrapper (latex-ai)
│   ├── core/                # Auditors, builders, converters, linters, exporters
│   └── harness/             # AntigravityHarness SDK, stdio MCP server, IDE installer
├── templates/               # 20+ LaTeX templates
├── tests/                   # Pytest unit, workflow, and MCP protocol tests
├── MANIFEST.in
├── requirements.txt
└── setup.py
```

---

## Testing & Verification

```bash
python -m pytest -v tests/
python -m flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics --exclude=.agent,.venv,venv,build,dist
```

---

## License

MIT License. See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
