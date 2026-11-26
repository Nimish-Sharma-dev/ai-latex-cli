# 🚀 AI LaTeX CLI & Autonomous Project Reporter (`latex-ai`)

[![CI Test Suite](https://github.com/Nimish-Sharma-dev/ai-latex-cli/actions/workflows/main-ci.yml/badge.svg)](https://github.com/Nimish-Sharma-dev/ai-latex-cli/actions/workflows/main-ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![API Cost](https://img.shields.io/badge/API%20Cost-%240%20(100%25%20Free%20Tier)-brightgreen.svg)](#2-zero-cost-ai-configuration)
[![Overleaf Ready](https://img.shields.io/badge/Overleaf-1--Click%20Import-green.svg)](#-overleaf-export--single-file-builds)

> **Autonomous terminal-native document engine, codebase static auditor, and publication-ready LaTeX paper synthesizer.**  
> Powered by the Antigravity offline engine, Google Gemini, Groq, Ollama, and DeepSeek.

Eliminate the headache of LaTeX boilerplate, package conflicts, manual bibliographies, or missing figure paths. With `latex-ai`, you can audit any repository, generate complete academic reports with **zero placeholders**, scaffold working software codebases from natural language, render 300 DPI architecture and benchmark diagrams, and compile verified PDFs with automated error self-repair.

---

## 📑 Table of Contents
- [✨ Key Capabilities](#-key-capabilities)
- [🏗️ System Architecture](#️-system-architecture)
- [⚡ Quick Start & Installation](#-quick-start--installation)
  - [1. Installation](#1-installation)
  - [2. Zero-Cost AI Configuration](#2-zero-cost-ai-configuration)
- [💻 Core Workflows & Command Reference](#-core-workflows--command-reference)
  - [1. Audit Any Codebase (`latex-ai audit`)](#1-audit-any-codebase-latex-ai-audit)
  - [2. Generate Publication Reports (`latex-ai report`)](#2-generate-publication-reports-latex-ai-report)
  - [3. Autonomous Project Builder (`latex-ai build`)](#3-autonomous-project-builder-latex-ai-build)
  - [4. Persistent Memory & Skills (`latex-ai learn`)](#4-persistent-memory--skills-latex-ai-learn)
  - [5. Interactive Document Editing & Tables](#5-interactive-document-editing--tables)
  - [6. Compilation & Self-Healing Diagnostics](#6-compilation--self-healing-diagnostics)
- [🎨 Supported Academic & Technical Templates](#-supported-academic--technical-templates)
- [📦 Overleaf Export & Single-File Builds](#-overleaf-export--single-file-builds)
- [🧠 Persistent Registry (`.latex_ai/registry.json`)](#-persistent-registry-latex_airegistryjson)
- [📁 Project Structure](#-project-structure)
- [🧪 Running Tests & Quality Verification](#-running-tests--quality-verification)
- [🤝 Contributing](#-contributing)
- [📜 License](#-license)

---

## ✨ Key Capabilities

* 🔍 **AST Codebase Auditing:** Recursively parses directory trees, extracts class definitions, function signatures, docstrings, imports, dependencies, and calculates precise language line counts (Python, TypeScript, JavaScript, C/C++, Rust, Go).
* 📄 **Zero-Placeholder Guarantee:** Strict quality invariant — never produces `[TODO]`, `[insert text here]`, `\lipsum`, or empty sections. Every generated report contains dense technical prose, mathematical formulations, and domain-accurate tables.
* 📊 **Automated 300 DPI Visuals:** Generates publication-ready system architecture flowcharts, empirical benchmark graphs (latency, throughput, memory), and realistic monospace terminal execution screenshots directly into `figures/`.
* 📚 **Verified BibTeX Citations:** Synthesizes domain-relevant peer-reviewed literature into `references.bib` and ensures every `\cite{...}` citation key in the LaTeX source matches a real bibliographic entry.
* 🛠️ **Autonomous Full-Stack Builder:** Prompts can scaffold entire projects (modules, type hints, Pydantic schemas, unit tests) and immediately synthesize the accompanying technical paper.
* 🧠 **Persistent Memory System:** Automatically stores skills, testing harnesses, and custom formatting rules forever in `.latex_ai/registry.json`.
* 💰 **100% Free AI Execution:** Runs out-of-the-box using the built-in Antigravity engine with zero API keys required, or with free-tier providers (Google Gemini, Groq, Ollama, DeepSeek).
* 🩺 **Automated LaTeX Self-Healing:** Catches `pdflatex` / `xelatex` compiler errors, parses terminal logs down to the exact offending line, and automatically diagnoses and repairs syntax errors.
* 🔄 **Pure-Python Markdown-to-LaTeX (`latex-ai convert`):** Converts GFM tables, nested lists, math passthrough, code blocks, and images to LaTeX with zero Pandoc dependency.
* 🛡️ **Supply-Chain & Dependency Auditing (`latex-ai deps`):** Multi-ecosystem manifest scanner (Python, Node, Rust, Go, Java, Ruby, .NET) with license detection, vulnerability heuristics, and SPDX-lite SBOM export.
* 📊 **AST Code Complexity & Quality Grading (`latex-ai complexity`):** Computes Cyclomatic & Cognitive complexity, Halstead metrics, Maintainability Index, code duplication, and dead code candidates.
* ✅ **Static LaTeX Linter (`latex-ai lint`):** Validates environments, braces, citations, figure paths, duplicate labels, and typography rules with a 0–100 quality score.
* 🧩 **Template Inheritance Engine (`latex-ai render`):** Pure-Python Jinja2-style `extends`, `block`, `include`, loops, conditionals, and LaTeX auto-escaping.
* 📦 **Multi-Format Export Manager (`latex-ai export`):** Exports LaTeX projects to HTML5+MathJax, plain text, valid OOXML `.docx`, Overleaf ZIP bundles, `.tar.gz` archives, and SHA-256 `MANIFEST.json`.
* 🧭 **Prompt Analyzer & Pre-Decision (`latex-ai analyze`):** Inspects prompts to determine project type (`fullstack_web`, `api_service`, `ml_pipeline`, `mobile_android`, `cli_tool`, `research_paper`), optimal format, skills, and target headings before building.
* 📚 **20+ Academic & Technical Format Catalog (`latex-ai catalog`):** Supports IEEE Conference & Journal, ACM, Springer LNCS, Elsevier, Springer Nature, arXiv, IMRaD, PRISMA, Survey, VTU Report, Thesis, Proposal, Technical/Lab/Case Study, GitHub Docs, Software Design, Poster, Beamer Slides, and Video Article.
* 🔁 **Incremental Phase Report Updates (`latex-ai update-report`):** Updates existing LaTeX manuscripts and `references.bib` incrementally after each research, survey, implementation, or evaluation phase.
* 🔀 **Deployable End-to-End Repos & Staged Git Commits:** `latex-ai build` scaffolds SQLite/SQL schemas, FastAPI + token-bucket traffic middleware, ML pipelines, responsive frontends, Android Gradle builds, Dockerfiles, and staged multi-commit Git history.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User([User Prompt / CLI]) --> CLI[src/cli/main.py]
    
    subgraph Presentation & Routing
        CLI --> |latex-ai audit| Auditor[src/core/repo_auditor.py]
        CLI --> |latex-ai report| Reporter[src/core/report_generator.py]
        CLI --> |latex-ai build| Builder[src/core/project_coder.py]
        CLI --> |latex-ai compile/fix| Compiler[src/core/compiler.py]
        CLI --> |latex-ai learn/skill/format| Registry[src/core/registry_manager.py]
    end

    subgraph Intelligence Layer
        Reporter & Builder & CLI --> LLM[src/api/llm_client.py]
        LLM --> |Offline / Zero Key| Antigravity[Built-in Antigravity Engine]
        LLM --> |Free Tier| Gemini[Google Gemini API]
        LLM --> |Free Tier| Groq[Groq Llama-3 API]
        LLM --> |Local GPU| Ollama[Local Ollama Models]
        LLM --> |Optional| DeepSeek[DeepSeek V3 / R1]
    end

    subgraph Asset & Content Synthesis
        Reporter --> FigGen[src/core/figure_generator.py]
        Reporter --> CitGen[src/core/citation_manager.py]
        Reporter --> FS[src/core/fs_manager.py]
        FigGen --> FigOutput[300 DPI Architecture, Benchmarks & Terminal Screenshots]
        CitGen --> BibOutput[references.bib with Verified Literature]
        FS --> Templates[templates/ IEEE, ACM, LNCS, Clinical Protocol, Beamer]
    end

    subgraph Output Generation
        Reporter --> OutputTeX[outputs/project_report.tex]
        Reporter --> OverleafZip[outputs/project_overleaf_bundle.zip]
        Compiler --> OutputPDF[outputs/project_report.pdf]
    end
```

---

## ⚡ Quick Start & Installation

### 1. Installation

Requires **Python 3.10+** and a LaTeX distribution (`pdflatex` or `xelatex` from TeX Live, MiKTeX, or MacTeX).

```bash
# Clone the repository
git clone https://github.com/Nimish-Sharma-dev/ai-latex-cli.git
cd ai-latex-cli

# Install dependencies and CLI binary in editable mode
pip install -r requirements.txt
pip install -e .

# Verify installation
latex-ai --help
```

### 2. Zero-Cost AI Configuration

By default, `latex-ai` operates immediately using the **built-in Antigravity engine** with **zero configuration and zero API keys required**.

If you wish to use cloud free-tier providers or local models:
```bash
cp .env.example .env
```
Edit `.env` to configure your preferred free provider:
```ini
# Primary Provider: antigravity (default, 100% free offline), gemini, groq, ollama, or deepseek
DEFAULT_LLM_PROVIDER=antigravity

# Google Gemini (Free Tier: 15 RPM / 1M TPM)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Groq Cloud (Free Tier: 30 RPM / ultra-fast inference)
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile

# Ollama (100% Local & Free)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# DeepSeek (Optional)
DEEPSEEK_API_KEY=your_deepseek_api_key_here
```

Check your active provider anytime:
```bash
latex-ai config
```

---

## 💻 Core Workflows & Command Reference

### 1. Audit Any Codebase (`latex-ai audit`)
Inspects any software repository to extract file hierarchies, AST symbols, classes, functions, docstrings, and language breakdowns.

```bash
# Audit the current repository
latex-ai audit .

# Audit an external project and output structured JSON
latex-ai audit /path/to/project --json
```

**Audit Output Example:**
```text
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Codebase Static Audit: ecg-service                             ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
• Total Files: 18 | Total Lines of Code: 2,480
• Languages: Python (88%), Shell (7%), YAML (5%)
• Key Classes: RealtimeQRSDetector, BiosignalStreamer, PanTompkinsFilter
• Key Functions: extract_rr_intervals, compute_hrv_metrics, stream_samples
• Dependencies: fastapi, pydantic, numpy, scipy, pytest
```

---

### 2. Generate Publication Reports (`latex-ai report`)
Scans a target repository and synthesizes a dense academic paper formatted in IEEE, ACM, Springer LNCS, University Thesis, or Clinical Protocol styles.

```bash
# Generate an IEEE double-column conference report
latex-ai report . --format ieee --title "Real-Time QRS Detection & Biosignal Pipeline"

# Generate an ACM Proceedings report
latex-ai report /path/to/project --format acm --author "Dr. Jane Doe"

# Generate Springer LNCS format without compiling to PDF
latex-ai report . --format springer-lncs --no-compile
```

**What Gets Generated in `outputs/<project>_report/`:**
1. `<project>_<format>.tex` — Full dense LaTeX manuscript with equations and tables.
2. `references.bib` — Verified BibTeX citations matching all `\cite{...}` tags.
3. `figures/system_architecture.png` — 300 DPI flowchart of modules and data pipelines.
4. `figures/performance_benchmarks.png` — Empirical benchmark plots (latency, throughput).
5. `figures/terminal_screenshot.png` — Realistic ANSI-rendered terminal execution screenshot.
6. `<project>_<format>_overleaf_bundle.zip` — Ready for 1-click import into Overleaf.
7. `<project>_<format>.pdf` — Compiled PDF document.

---

### 3. Autonomous Project Builder (`latex-ai build`)
Scaffolds a complete software application from natural language, implements modular code with type hints, creates unit tests, runs the auditor, and produces a published LaTeX report.

```bash
latex-ai build "A real-time biomedical ECG arrhythmia classification service with FastAPI"
```

**Autonomous Execution Pipeline:**
```text
[1/4] Scaffolding application architecture and directory layout...
[2/4] Generating typed modules, signal processing algorithms, and unit tests...
[3/4] Running AST repository auditor across generated source files...
[4/4] Synthesizing 300 DPI figures, verified citations, and IEEE LaTeX report...
[Done] Project code ready in src/ and report compiled in outputs/!
```

---

### 4. Persistent Memory & Skills (`latex-ai learn`)
Register skills, skill repositories, testing harnesses, and custom LaTeX templates. Everything is stored persistently in `.latex_ai/registry.json` and automatically incorporated into future code generation and LaTeX reports.

#### Universal Natural Language Intake:
```bash
# Register an external skill repository
latex-ai learn "I want to register the skill repo https://github.com/swe-bench/SWE-bench for automated software evaluation"

# Register a new custom LaTeX format
latex-ai learn "Here is a new Springer LNCS two column format with 1.2in margin and llncs document class"
```

#### Dedicated Management Commands:
```bash
# Manage skills
latex-ai add-skill "biosignal-dsp" "https://github.com/example/biosignal-dsp" --desc "ECG/EEG digital filter library"
latex-ai list-skills

# Manage evaluation harnesses
latex-ai add-harness "ecg-benchmark-suite" "pytest tests/ --benchmark-only" --type benchmark --desc "QRS latency suite"
latex-ai list-harnesses

# Manage custom LaTeX styles
latex-ai add-format "neurips" --template-file templates/standard_article.tex --document-class article --margin 1.0in
latex-ai list-formats
```

---

### 5. Interactive Document Editing & Tables

```bash
# Initialize a new document from prompt (auto-detects template)
latex-ai init "Conference paper on transformer attention optimizations for medical devices"

# Edit a specific section in-place (creates automated .bak safety backup)
latex-ai edit paper.tex "Add a paragraph explaining our Pan-Tompkins derivative filter" --section Methodology

# Generate and insert a publication-grade booktabs comparison table
latex-ai table paper.tex "Compare 4 deep learning models on sensitivity, specificity, latency, and memory" --caption "Model Performance"
```

---

### 6. Compilation & Self-Healing Diagnostics

```bash
# Compile a document to PDF with automated error detection
latex-ai compile paper.tex

# Compile with automatic self-repair enabled
latex-ai compile paper.tex --auto-fix

# Manually diagnose and repair a broken LaTeX document
latex-ai fix broken_paper.tex
```

When compilation fails, `latex-ai`:
1. Parses the raw `.log` output to isolate line numbers and specific LaTeX errors (`Undefined control sequence`, `Missing $ inserted`, `File not found`).
2. Sends the exact failing code snippet and compiler diagnostics to the AI engine.
3. Applies targeted corrections without disturbing surrounding sections.
4. Retries compilation until a clean PDF is achieved.

---

## 🎨 Supported Academic & Technical Templates

Check all available templates with `latex-ai list-templates`:

| Template File | Keywords / Trigger Prompts | Target Use Case |
| :--- | :--- | :--- |
| `ieee_paper.tex` | `ieee`, `conference`, `embc`, `tbme`, `transactions` | Double-column IEEE Transactions and conference papers |
| `acm_paper.tex` | `acm`, `sigconf`, `proceedings`, `association` | Double-column official ACM Proceedings layout |
| `springer-lncs.tex`| `springer`, `lncs`, `lecture notes` | Springer Lecture Notes in Computer Science format |
| `clinical_protocal.tex` | `clinical`, `protocol`, `trial`, `rct`, `irb`, `ide` | IRB / FDA Investigational Protocol & Clinical Trials |
| `project_report.tex` | `project report`, `thesis`, `dissertation`, `capstone` | Multi-chapter engineering thesis with title page, TOC, and figures |
| `presentation.tex` | `slides`, `presentation`, `beamer`, `deck`, `talk` | 16:9 widescreen modern Beamer presentation deck |
| `standard_article.tex` | `article`, `essay`, `report`, `standard`, `paper` | Single-column technical whitepaper and preprints |

---

## 📦 Overleaf Export & Single-File Builds

Every document generated by `latex-ai report` and `latex-ai generate` is packaged for seamless cloud editing:

1. **Standalone Directory:** Includes all `.tex` sources, `references.bib`, and high-resolution `figures/`.
2. **Self-Contained Overleaf Edition:** A unified single-file LaTeX document embedding bibliography via `filecontents` and vector drawings for instant drag-and-drop compilation.
3. **Overleaf Zip Archive (`*_overleaf_bundle.zip`):** A pre-packaged ZIP containing all assets, ready for 1-click import at [Overleaf.com](https://www.overleaf.com).

---

## 🧠 Persistent Registry (`.latex_ai/registry.json`)

The system retains memory across sessions. When skills, repositories, or LaTeX layouts are learned, they are structured into `.latex_ai/registry.json`:

```json
{
  "version": "1.0.0",
  "skills": {
    "biomedical-signal-filtering": {
      "identifier": "biomedical-signal-filtering",
      "source": "https://github.com/example/biosignal-dsp",
      "description": "Digital signal processing filter library for ECG and EEG"
    }
  },
  "harnesses": {
    "ecg-benchmark-suite": {
      "identifier": "ecg-benchmark-suite",
      "command": "pytest tests/ --benchmark-only",
      "type": "benchmark"
    }
  },
  "formats": {
    "springer-lncs": {
      "identifier": "springer-lncs",
      "template_file": "springer-lncs.tex",
      "styling_rules": {
        "document_class": "llncs",
        "margin": "1.2in",
        "columns": "onecolumn"
      }
    }
  }
}
```

Whenever `latex-ai report` or `latex-ai build` is invoked, the registry is scanned to automatically cite, benchmark, and incorporate known domain skills.

---

## 📁 Project Structure

```text
ai-latex-cli/
├── .github/
│   └── workflows/
│       ├── main-ci.yml           # Cross-platform GitHub Actions CI matrix
│       └── README.md             # CI workflow documentation
│
├── docs/
│   ├── ARCHITECTURE.md          # Comprehensive system architecture & data flows
│   ├── COMMAND_REFERENCE.md     # Detailed reference manual for all 17 CLI commands
│   └── README.md                # Documentation guide and index
│
├── src/
│   ├── api/
│   │   ├── config.py            # Environment configuration & provider settings
│   │   ├── llm_client.py        # Multi-provider AI interface (Antigravity, Gemini, Groq, Ollama)
│   │   ├── deepseek.py          # DeepSeek client & prompt templates
│   │   └── README.md
│   │
│   ├── cli/
│   │   ├── main.py              # Typer CLI application entry point (all commands)
│   │   └── README.md
│   │
│   ├── core/
│   │   ├── fs_manager.py        # File system operations, backups, and template selector
│   │   ├── compiler.py          # pdflatex compiler wrapper & log error parser
│   │   ├── repo_auditor.py      # AST repository parser & code metrics analyzer
│   │   ├── figure_generator.py  # 300 DPI architecture, benchmark & screenshot generator
│   │   ├── citation_manager.py  # Verified BibTeX synthesis & reference resolution
│   │   ├── project_coder.py     # Autonomous project scaffolding engine
│   │   ├── report_generator.py  # Dense LaTeX report synthesizer (zero placeholders)
│   │   ├── registry_manager.py  # Persistent memory registry (.latex_ai/registry.json)
│   │   ├── markdown_converter.py# Pure-Python Markdown-to-LaTeX converter
│   │   ├── dependency_scanner.py# Multi-ecosystem dependency, license & SBOM scanner
│   │   ├── complexity_analyzer.py# AST cyclomatic/cognitive complexity & Halstead metrics
│   │   ├── latex_linter.py      # Static LaTeX validator & 15+ lint rules
│   │   ├── template_engine.py   # Pure-Python template inheritance & filter engine
│   │   ├── export_manager.py    # Multi-format exporter (HTML, DOCX, Text, Overleaf, Manifest)
│   │   └── README.md
│   │
│   ├── __init__.py
│   └── README.md
│
├── tests/
│   ├── test_auditor.py          # AST auditor unit tests
│   ├── test_cli.py              # CLI command invocation & argument parsing tests
│   ├── test_compiler.py         # LaTeX compilation & error diagnostic tests
│   ├── test_deepseek.py         # LLM prompt construction & mocking tests
│   ├── test_figure_generator.py # Matplotlib 300 DPI figure rendering tests
│   ├── test_fs_manager.py       # Template resolution & section replacement tests
│   ├── test_registry.py         # Persistent registry CRUD & search tests
│   └── test_report_generator.py # End-to-end report generation & placeholder validation
│
├── templates/
│   ├── ieee_paper.tex           # IEEE conference / journal template
│   ├── acm_paper.tex            # ACM conference proceedings template
│   ├── springer-lncs.tex        # Springer LNCS template
│   ├── clinical_protocal.tex    # IRB / Clinical Trial Protocol template
│   ├── project_report.tex       # Multi-chapter academic thesis report
│   ├── presentation.tex         # Beamer 16:9 presentation slides
│   ├── standard_article.tex     # Standard technical article
│   ├── intents.json             # Keyword-to-template intent mapping
│   └── README.md
│
├── .env.example                 # Sample environment variables
├── .gitignore                   # Git ignore rules
├── CONTRIBUTING.md              # Contributor guide & development standards
├── FUTURE_SCOPE.md              # Roadmap & upcoming features
├── PROJECT_VISION_AND_ROADMAP.md # High-level design vision & problem statement
├── requirements.txt             # Runtime Python dependencies
└── setup.py                     # Setuptools packaging & console entry point
```

---

## 🧪 Running Tests & Quality Verification

Run the complete test suite locally:
```bash
# Run pytest with traceback summary
python -m pytest tests/

# Run with coverage report
python -m pytest --cov=src tests/
```

Verify package compilation and CLI installation:
```bash
pip install -e .
latex-ai --help
```

---

## 🤝 Contributing

Contributions are welcome! Please review [CONTRIBUTING.md](CONTRIBUTING.md) for our code standards, test requirements, and pull request guidelines.

1. Fork the repository.
2. Create your feature branch (`git checkout -b feat/my-new-feature`).
3. Commit your changes (`git commit -m "feat(core): add new capability"`).
4. Run tests (`python -m pytest tests/`).
5. Push to the branch (`git push origin feat/my-new-feature`).
6. Open a Pull Request.

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for details. Free for academic, personal, and commercial applications.
