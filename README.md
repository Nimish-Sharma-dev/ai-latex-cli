# AI LaTeX CLI (`latex-ai`)

[![CI Test Suite](https://github.com/Nimish-Sharma-dev/ai-latex-cli/actions/workflows/main-ci.yml/badge.svg)](https://github.com/Nimish-Sharma-dev/ai-latex-cli/actions/workflows/main-ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Terminal-native CLI for static codebase auditing, end-to-end project scaffolding, multi-format LaTeX report generation, static LaTeX linting, and document export. Runs offline by default using the built-in Antigravity synthesis engine, with optional support for Gemini, Groq, Ollama, and DeepSeek.

---

## Installation

Requires Python 3.10+ and a LaTeX distribution (`pdflatex`, `xelatex`, or `latexmk`) for local PDF compilation.

```bash
git clone https://github.com/Nimish-Sharma-dev/ai-latex-cli.git
cd ai-latex-cli

pip install -r requirements.txt
pip install -e .

latex-ai --help
```

### Provider Configuration

`latex-ai` runs offline out of the box with no API keys required. To use an external or local LLM provider, copy `.env.example` to `.env` and set `LLM_PROVIDER`:

```ini
LLM_PROVIDER=antigravity   # antigravity | gemini | groq | ollama | deepseek

GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.0-flash

GROQ_API_KEY=
GROQ_MODEL=llama-3.3-70b-versatile

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

DEEPSEEK_API_KEY=
```

Verify active configuration:

```bash
latex-ai config
```

---

## Core Capabilities

| Module | Purpose |
| :--- | :--- |
| `PromptAnalyzer` | Detects project type (`fullstack_web`, `api_service`, `ml_pipeline`, `mobile_android`, `cli_tool`, `research_paper`), target format, skills, and headings from a prompt. |
| `ProjectCoder` | Scaffolds deployable repositories with SQLite/SQL schemas, FastAPI endpoints, token-bucket rate-limiting middleware, ML pipelines, frontend UI, Android Gradle/Kotlin builds, Dockerfiles, tests, and staged Git commits. |
| `RepoAuditor` | Walks source trees and parses Python ASTs to extract classes, functions, imports, dependencies, frameworks, LOC, and Git metadata. |
| `ComplexityAnalyzer` | Computes Cyclomatic Complexity, Cognitive Complexity, Halstead metrics, Maintainability Index, duplicate blocks, dead-code candidates, and an A–F quality grade. |
| `DependencyScanner` | Parses Python, Node, Rust, Go, Java, Ruby, and .NET manifests; detects licenses; checks offline vulnerability heuristics; and generates SPDX-lite SBOMs. |
| `ReportGenerator` | Generates complete LaTeX manuscripts with 300 DPI matplotlib diagrams, terminal screenshots, `references.bib`, and optional custom heading filtering. |
| `IncrementalReportUpdater` | Updates existing `.tex` reports and `references.bib` incrementally as project phases (`research`, `survey`, `architecture`, `implementation`, `testing`, `deployment`) complete. |
| `LaTeXLinter` | Static validator checking unmatched environments/braces, undefined `\cite`, broken `\includegraphics` paths, duplicate/unused labels, deprecated macros, and placeholders. |
| `MarkdownConverter` | Pure-Python Markdown-to-LaTeX converter (headings, lists, GFM tables, code blocks, links, math passthrough) without Pandoc. |
| `TemplateEngine` | Pure-Python template engine supporting `extends`, `block`, `super()`, `include`, conditionals, loops, filters, and LaTeX auto-escaping. |
| `ExportManager` | Exports LaTeX projects to HTML5 (with MathJax), plain text, OOXML `.docx`, Overleaf ZIP bundles, `.tar.gz` archives, and SHA-256 `MANIFEST.json`. |
| `RegistryManager` | Persists custom skills, evaluation harnesses, and LaTeX formats in `.latex_ai/registry.json`. |

---

## CLI Command Reference

### Project Analysis & Scaffolding

```bash
# Inspect detected project type, format, skills, and default headings
latex-ai analyze "Build a fullstack ML ECG service with FastAPI and IEEE report"

# Scaffold a deployable repository + Git commits + LaTeX report
latex-ai build "Real-time ECG arrhythmia API with SQLite and dashboard" --format ieee --yes

# Restrict generated report sections to specific headings
latex-ai build "Android Kotlin heart-rate tracker" --headings "Introduction,System Architecture,Results" --yes
```

### Auditing, Complexity & Dependencies

```bash
# AST repository audit
latex-ai audit .
latex-ai audit /path/to/repo --json

# Cyclomatic/Cognitive complexity, Halstead metrics, duplication, and dead code
latex-ai complexity .
latex-ai complexity . --json

# Dependency, license, vulnerability scan, and SPDX-lite SBOM
latex-ai deps .
latex-ai deps . --sbom
```

### Report Generation & Incremental Updates

```bash
# List all 20+ supported academic and technical formats
latex-ai catalog

# Generate a report for an existing repository
latex-ai report . --format ieee --author "Jane Doe" --inst "Department of CSE"

# Generate only specified headings
latex-ai report . --format vtu_report --headings "Introduction,Literature Survey,System Design,Conclusion"

# Incrementally update a report after completing a phase
latex-ai update-report outputs/my_report/my_report.tex \
  --phase survey \
  --summary "Reviewed 12 transformer architectures for biosignal classification." \
  --papers "Attention Is All You Need,Pan-Tompkins QRS Detection"
```

### LaTeX Authoring, Linting, Conversion & Export

```bash
# Convert Markdown to LaTeX (no Pandoc required)
latex-ai convert notes.md --output paper.tex

# Lint a .tex file
latex-ai lint paper.tex

# Compile and auto-fix errors
latex-ai compile paper.tex --auto-fix
latex-ai fix paper.tex

# Edit or insert tables
latex-ai edit paper.tex "Expand the methodology section" --section Methodology
latex-ai table paper.tex "Compare latency and accuracy across 4 models"

# Render template with TemplateEngine
latex-ai render templates/standard_article.tex --var title="My Paper" --output out.tex

# Export to HTML, plain text, DOCX, Overleaf ZIP, tar.gz, or MANIFEST.json
latex-ai export paper.tex --format html
latex-ai export paper.tex --format docx
latex-ai export outputs/my_report --format overleaf
latex-ai export outputs/my_report --format manifest
```

### Persistent Registry (`skill`, `harness`, `format`, `learn`)

```bash
latex-ai learn "Register skill https://github.com/swe-bench/SWE-bench for automated evaluation"
latex-ai skill add "biosignal-dsp" "https://github.com/example/biosignal-dsp" --desc "ECG filter library"
latex-ai skill list
latex-ai harness add "unit-bench" "pytest tests/ --benchmark-only" --type benchmark
latex-ai harness list
latex-ai format add "neurips" --class article --margin 1.0in --columns onecolumn
latex-ai format list
```

---

## Supported Report & Paper Formats

Run `latex-ai catalog` to view all 21 built-in formats:

- **Research Papers:** `ieee` (IEEE Conference), `ieee_journal` (IEEE Transactions), `acm` (ACM SIGCONF), `springer-lncs`, `elsevier`, `springer_nature`, `arxiv`
- **Literature Reviews:** `imrad`, `prisma` (PRISMA Systematic Review), `survey`
- **University & Technical Reports:** `report` (VTU / University Major Project Report), `thesis`, `proposal`, `technical_report`, `lab_report`, `case_study`, `github_docs`, `software_design`
- **Conference Submissions:** `poster` (Poster / Extended Abstract), `presentation` (Beamer 16:9), `video_article`

---

## Project Structure

```text
ai-latex-cli/
├── .github/workflows/main-ci.yml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── COMMAND_REFERENCE.md
│   └── README.md
├── src/
│   ├── api/
│   │   ├── config.py
│   │   ├── deepseek.py
│   │   └── llm_client.py
│   ├── cli/
│   │   └── main.py
│   └── core/
│       ├── citation_manager.py
│       ├── compiler.py
│       ├── complexity_analyzer.py
│       ├── dependency_scanner.py
│       ├── export_manager.py
│       ├── figure_generator.py
│       ├── format_catalog.py
│       ├── fs_manager.py
│       ├── git_manager.py
│       ├── incremental_updater.py
│       ├── latex_linter.py
│       ├── markdown_converter.py
│       ├── project_coder.py
│       ├── prompt_analyzer.py
│       ├── registry_manager.py
│       ├── repo_auditor.py
│       ├── report_generator.py
│       └── template_engine.py
├── templates/
├── tests/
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
