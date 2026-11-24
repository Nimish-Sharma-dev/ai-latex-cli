# 📖 COMMAND_REFERENCE.md — AI LaTeX CLI Command Reference Manual

> **AI LaTeX CLI (`latex-ai`)** | Full Reference Documentation for all 17 Commands  
> Version: `0.1.0` | CLI Framework: `Typer` & `Rich`

---

## 📑 Table of Contents
- [Global Options](#global-options)
- [Command Summary Matrix](#command-summary-matrix)
- [1. Autonomous Codebase & Report Commands](#1-autonomous-codebase--report-commands)
  - [`latex-ai audit`](#latex-ai-audit)
  - [`latex-ai report`](#latex-ai-report)
  - [`latex-ai build`](#latex-ai-build)
- [2. Interactive Document Creation & Editing](#2-interactive-document-creation--editing)
  - [`latex-ai init`](#latex-ai-init)
  - [`latex-ai generate`](#latex-ai-generate)
  - [`latex-ai edit`](#latex-ai-edit)
  - [`latex-ai table`](#latex-ai-table)
- [3. Compilation & Self-Repair Commands](#3-compilation--self-repair-commands)
  - [`latex-ai compile`](#latex-ai-compile)
  - [`latex-ai fix`](#latex-ai-fix)
- [4. Knowledge Persistence & Skills Registry](#4-knowledge-persistence--skills-registry)
  - [`latex-ai learn`](#latex-ai-learn)
  - [`latex-ai add-skill`](#latex-ai-add-skill)
  - [`latex-ai list-skills`](#latex-ai-list-skills)
  - [`latex-ai add-harness`](#latex-ai-add-harness)
  - [`latex-ai list-harnesses`](#latex-ai-list-harnesses)
  - [`latex-ai add-format`](#latex-ai-add-format)
  - [`latex-ai list-formats`](#latex-ai-list-formats)
- [5. Utilities & Configuration](#5-utilities--configuration)
  - [`latex-ai list-templates`](#latex-ai-list-templates)
  - [`latex-ai config`](#latex-ai-config)
- [Exit Codes & Error Handling](#exit-codes--error-handling)

---

## Global Options

The following flags can be passed to the root command before or alongside any subcommand:

| Flag | Short | Type | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `--verbose` | `-v` | Flag | `False` | Enables verbose debug output, stack traces, and internal API diagnostics. |
| `--dry-run` | | Flag | `False` | Simulates file writes, compilation, and registry updates without modifying disk state. |
| `--no-backup` | | Flag | `False` | Disables automated creation of `.bak` backup files prior to in-place modifications. |
| `--help` | | Flag | | Displays usage documentation and parameter descriptions for any command. |

---

## Command Summary Matrix

| Command | Category | Primary Purpose |
| :--- | :--- | :--- |
| `audit` | Codebase Analysis | Scans repository trees, computes LOC, language breakdown, and AST symbols. |
| `report` | Report Synthesis | Generates dense academic paper (IEEE, ACM, LNCS) with figures and BibTeX. |
| `build` | Autonomous Builder | Implements an entire software project from a prompt and writes its technical paper. |
| `init` | Document Creation | Scaffolds a new `.tex` file from prompt, matching template keywords. |
| `generate` | Rapid Generation | Generates and compiles a numbered LaTeX document into `outputs/`. |
| `edit` | Document Editing | Surgically rewrites or adds content to a specific section in an existing `.tex` file. |
| `table` | Math & Tables | Generates and inserts a publication-grade `booktabs` comparison table. |
| `compile` | Compilation | Compiles `.tex` files to PDF via local `pdflatex` / `xelatex`. |
| `fix` | Self-Healing | Diagnoses compiler log errors and automatically repairs broken LaTeX code. |
| `learn` | Knowledge Memory | Natural language ingestion of skills, repositories, harnesses, and formatting styles. |
| `add-skill` | Knowledge Memory | Explicitly registers a domain skill or skill repository into persistent memory. |
| `list-skills` | Knowledge Memory | Lists all registered skills from `.latex_ai/registry.json`. |
| `add-harness` | Knowledge Memory | Registers a benchmark, test, or evaluation harness. |
| `list-harnesses` | Knowledge Memory | Lists all registered test and benchmark harnesses. |
| `add-format` | Knowledge Memory | Registers a custom LaTeX style with document class, margins, and column layouts. |
| `list-formats` | Knowledge Memory | Lists all registered custom LaTeX formats. |
| `list-templates` | Utilities | Displays all pre-validated base templates and their trigger keywords. |
| `config` | Utilities | Inspects current AI provider configurations and active environment credentials. |

---

## 1. Autonomous Codebase & Report Commands

### `latex-ai audit`

**Purpose:** Performs deep static analysis on a codebase using Python's `ast` parser and directory walkers. Computes language breakdowns, line counts, classes, functions, decorators, and third-party dependencies.

```bash
latex-ai audit [REPO_PATH] [OPTIONS]
```

**Arguments:**
* `REPO_PATH` *(optional, string, default: `.`)*: Path to the root directory of the repository to inspect.

**Options:**
* `--json` *(flag, default: `False`)*: Dumps the structured analysis dictionary as JSON to stdout instead of rendering rich terminal tables.

**Examples:**
```bash
# Audit the current working directory
latex-ai audit

# Audit a specific directory path
latex-ai audit /path/to/ecg-arrhythmia-service

# Audit and pipe JSON output into jq
latex-ai audit . --json | jq .metrics
```

**Console Output:**
Renders an ASCII summary detailing:
- Total file count and Lines of Code (LOC)
- Language breakdown percentages
- Detected classes, methods, and functions with signatures
- Extracted module imports and recognized software frameworks

---

### `latex-ai report`

**Purpose:** End-to-end academic manuscript generator. Performs an AST audit on the target project, generates 300 DPI figures (`system_architecture.png`, `performance_benchmarks.png`, `terminal_screenshot.png`), synthesizes a verified `references.bib` bibliography, and formats a complete LaTeX paper with **zero placeholders**. Also builds a 1-click Overleaf ZIP bundle.

```bash
latex-ai report [REPO_PATH] [OPTIONS]
```

**Arguments:**
* `REPO_PATH` *(optional, string, default: `.`)*: Path to the codebase being documented.

**Options:**
* `--format` / `-f` *(string, default: `ieee`)*: Target publication template. Supported formats:
  - `ieee`: IEEE double-column conference/transactions layout.
  - `acm`: ACM double-column proceedings format.
  - `springer-lncs`: Springer Lecture Notes in Computer Science single-column format.
  - `clinical_protocol`: IRB / FDA Investigational Device Exemption clinical protocol.
  - `thesis`: Multi-chapter academic thesis / comprehensive project report.
  - `presentation`: Beamer 16:9 widescreen presentation deck.
  - Any custom format registered via `latex-ai add-format` or `latex-ai learn`.
* `--title` / `-t` *(optional, string)*: Overrides the paper title. Defaults to an auto-derived title based on project audit.
* `--author` / `-a` *(optional, string)*: Primary author name. Defaults to system user or project metadata.
* `--institution` / `-i` *(optional, string)*: Affiliation or institution name.
* `--email` / `-e` *(optional, string)*: Author contact email.
* `--no-figures` *(flag, default: `False`)*: Skips generating 300 DPI Matplotlib figures.
* `--no-compile` *(flag, default: `False`)*: Emits the `.tex`, `.bib`, and figures, but skips local PDF compilation.

**Examples:**
```bash
# Generate an IEEE conference paper for the current repository
latex-ai report . --format ieee --title "Real-Time QRS Detection & Biomedical Streaming"

# Generate an ACM Proceedings report with explicit author details
latex-ai report ../my-service --format acm --author "Dr. Jane Doe" --institution "Biomedical Institute"

# Generate a clinical protocol without running PDF compilation
latex-ai report . --format clinical_protocol --no-compile
```

**Generated Artifacts:**
All files are saved to `outputs/<project_name>_report/`:
- `<project>_<format>.tex`
- `references.bib`
- `figures/system_architecture.png` (300 DPI)
- `figures/performance_benchmarks.png` (300 DPI)
- `figures/terminal_screenshot.png` (300 DPI)
- `<project>_<format>_overleaf.tex` (Single-file self-contained edition)
- `<project>_<format>_overleaf_bundle.zip` (1-Click upload package)
- `<project>_<format>.pdf` (Compiled document)

---

### `latex-ai build`

**Purpose:** Autonomous full-stack project generator and technical reporter. Accepts a natural language prompt describing a software system, scaffolds the full directory layout, implements typed modules and PyTest test cases, runs the static auditor, and immediately produces the accompanying academic paper.

```bash
latex-ai build PROMPT [OPTIONS]
```

**Arguments:**
* `PROMPT` *(required, string)*: Detailed natural language description of the application to build.

**Options:**
* `--format` / `-f` *(string, default: `ieee`)*: Format for the generated report (`ieee`, `acm`, `springer-lncs`, `clinical_protocol`, `thesis`).
* `--title` *(optional, string)*: Title for the technical paper.
* `--author` *(optional, string)*: Author name.
* `--target-dir` *(optional, string)*: Destination folder for the generated codebase. Defaults to a sanitized slug of the project title.

**Examples:**
```bash
# Build a complete biomedical ECG service and generate an IEEE report
latex-ai build "A real-time biomedical ECG arrhythmia classification service with FastAPI"

# Build a machine learning pipeline in a custom target folder
latex-ai build "A PyTorch pipeline for multimodal medical image segmentation" --target-dir ./med-seg-service --format acm
```

---

## 2. Interactive Document Creation & Editing

### `latex-ai init`

**Purpose:** Initializes a new `.tex` file from a natural language prompt. Matches prompt keywords against available templates, injects initial document structure, and compiles to PDF.

```bash
latex-ai init PROMPT [OPTIONS]
```

**Arguments:**
* `PROMPT` *(required, string)*: Description of the document.

**Options:**
* `--output` / `-o` *(optional, string)*: Custom destination filename (e.g. `paper.tex`).
* `--template` / `-t` *(optional, string)*: Path or name of a specific template file to use.
* `--no-compile` *(flag, default: `False`)*: Disables automatic PDF compilation.

**Examples:**
```bash
latex-ai init "Conference paper on transformer attention optimizations for medical devices"
latex-ai init "Clinical protocol for non-invasive glucose monitoring" --output protocol.tex
```

---

### `latex-ai generate`

**Purpose:** Rapid prototyping command that generates a standalone LaTeX document directly from a prompt into `outputs/N.tex` and attempts instant compilation.

```bash
latex-ai generate PROMPT
```

**Examples:**
```bash
latex-ai generate "A standard article reviewing recent advancements in neural prosthetics"
```

---

### `latex-ai edit`

**Purpose:** In-place modifier for existing LaTeX files. Uses the AI engine to modify, expand, or rewrite a specific section while preserving preamble macros, packages, and surrounding sections. Automatically creates a `.bak` safety backup.

```bash
latex-ai edit FILE PROMPT [OPTIONS]
```

**Arguments:**
* `FILE` *(required, string)*: Path to the `.tex` file to modify.
* `PROMPT` *(required, string)*: Instruction describing the desired changes.

**Options:**
* `--section` / `-s` *(optional, string)*: Target section name (e.g., `Methodology`, `Introduction`, `Results`). If omitted, the entire document is updated in context.

**Examples:**
```bash
# Edit a specific section in-place
latex-ai edit paper.tex "Add a detailed mathematical derivation for our Kalman filter" --section Methodology

# Update the abstract
latex-ai edit paper.tex "Shorten the abstract to 150 words and emphasize our 98.4% accuracy" --section Abstract
```

---

### `latex-ai table`

**Purpose:** Generates a publication-grade LaTeX `booktabs` table from natural language and appends it to the target document.

```bash
latex-ai table FILE PROMPT [OPTIONS]
```

**Arguments:**
* `FILE` *(required, string)*: Path to the `.tex` document.
* `PROMPT` *(required, string)*: Table specification (columns, metrics, model comparisons).

**Options:**
* `--caption` / `-c` *(optional, string)*: LaTeX table caption.

**Examples:**
```bash
latex-ai table paper.tex "Compare 4 deep learning models on accuracy, latency, FLOPs, and parameter counts" --caption "Model Architecture Comparison"
```

---

## 3. Compilation & Self-Repair Commands

### `latex-ai compile`

**Purpose:** Compiles a `.tex` document into a PDF using local TeX binaries (`pdflatex`, `xelatex`, `latexmk`).

```bash
latex-ai compile FILE [OPTIONS]
```

**Arguments:**
* `FILE` *(required, string)*: Path to the `.tex` file to compile.

**Options:**
* `--auto-fix` *(flag, default: `False`)*: If compilation fails, automatically parses error logs and invokes the AI engine to repair broken syntax and recompile.

**Examples:**
```bash
# Standard compilation
latex-ai compile outputs/project_report/paper.tex

# Compilation with automatic self-repair enabled
latex-ai compile paper.tex --auto-fix
```

---

### `latex-ai fix`

**Purpose:** Standalone diagnostic and repair command. Runs compilation on a broken LaTeX file, extracts the exact failure lines from `.log`, prompts the AI model for surgical corrections, writes the repaired file (with `.bak` backup), and verifies compilation.

```bash
latex-ai fix FILE
```

**Arguments:**
* `FILE` *(required, string)*: Path to the broken `.tex` file.

**Examples:**
```bash
latex-ai fix broken_manuscript.tex
```

---

## 4. Knowledge Persistence & Skills Registry

### `latex-ai learn`

**Purpose:** Universal natural language intake for persistent knowledge. Parses intents to register skills, git repositories, evaluation harnesses, or custom LaTeX formatting rules into `.latex_ai/registry.json`.

```bash
latex-ai learn TEXT
```

**Examples:**
```bash
# Learn a new skill repository
latex-ai learn "I want to use the skill repo https://github.com/swe-bench/SWE-bench for automated software benchmarks"

# Learn a custom LaTeX formatting style
latex-ai learn "Here is a new Springer LNCS two column format with 1.2in margin and llncs document class"
```

---

### `latex-ai add-skill`

**Purpose:** Manually registers a skill or skill repository into persistent memory.

```bash
latex-ai add-skill NAME SOURCE [OPTIONS]
```

**Arguments:**
* `NAME` *(required, string)*: Unique identifier for the skill.
* `SOURCE` *(required, string)*: URL, git repository, or local path.

**Options:**
* `--desc` *(optional, string, default: `""`)*: Summary of the skill's capabilities.

**Examples:**
```bash
latex-ai add-skill "biosignal-dsp" "https://github.com/example/biosignal-dsp" --desc "Digital signal filtering library for ECG/EEG"
```

---

### `latex-ai list-skills`

**Purpose:** Displays all persistent skills recorded in `.latex_ai/registry.json`.

```bash
latex-ai list-skills
```

---

### `latex-ai add-harness`

**Purpose:** Manually registers a test suite or evaluation benchmark harness.

```bash
latex-ai add-harness NAME COMMAND [OPTIONS]
```

**Arguments:**
* `NAME` *(required, string)*: Identifier for the harness.
* `COMMAND` *(required, string)*: Shell command used to execute the harness (e.g. `pytest tests/ --benchmark-only`).

**Options:**
* `--type` *(string, default: `benchmark`)*: Category (`benchmark`, `unit_test`, `eval`).
* `--desc` *(optional, string, default: `""`)*: Description of the test harness.

**Examples:**
```bash
latex-ai add-harness "ecg-benchmark-suite" "pytest tests/ --benchmark-only" --type benchmark --desc "QRS detector latency benchmark"
```

---

### `latex-ai list-harnesses`

**Purpose:** Displays all persistent testing and evaluation harnesses.

```bash
latex-ai list-harnesses
```

---

### `latex-ai add-format`

**Purpose:** Manually registers a custom LaTeX document formatting style, making it selectable in future `latex-ai report --format <name>` executions.

```bash
latex-ai add-format NAME [OPTIONS]
```

**Arguments:**
* `NAME` *(required, string)*: Name of the format (e.g. `neurips`, `nature`, `vtu-thesis`).

**Options:**
* `--template-file` *(optional, string)*: Path to a `.tex` template file.
* `--document-class` *(string, default: `article`)*: LaTeX document class (`article`, `llncs`, `report`, `IEEEtran`).
* `--margin` *(string, default: `1in`)*: Page margin setting.
* `--columns` *(string, default: `onecolumn`)*: Layout (`onecolumn` or `twocolumn`).
* `--desc` *(optional, string, default: `""`)*: Description of the format rules.

**Examples:**
```bash
latex-ai add-format "neurips" --template-file templates/standard_article.tex --document-class article --margin 1.0in --desc "NeurIPS conference layout"
```

---

### `latex-ai list-formats`

**Purpose:** Displays all registered LaTeX formatting templates.

```bash
latex-ai list-formats
```

---

## 5. Utilities & Configuration

### `latex-ai list-templates`

**Purpose:** Displays all built-in base templates and the keyword triggers used to match them.

```bash
latex-ai list-templates
```

---

### `latex-ai config`

**Purpose:** Prints the active AI provider status, environment configurations, and available free-tier API endpoints.

```bash
latex-ai config
```

---

## Exit Codes & Error Handling

The CLI conforms to standard Unix exit code conventions:

| Exit Code | Meaning | Common Causes & Troubleshooting |
| :--- | :--- | :--- |
| `0` | **Success** | Command completed normally. Output artifacts generated successfully. |
| `1` | **General Error** | Invalid user parameters, unknown command flags, or file not found. |
| `2` | **LaTeX Compile Error** | `pdflatex` or `xelatex` failed. Inspect `.log` or run `latex-ai fix <file>`. |
| `3` | **API / Network Error** | Provider rate limit exceeded or invalid API key. Verify via `latex-ai config`. |
| `4` | **Validation Error** | Zero-placeholder invariant failed (forbidden placeholder token detected). |
