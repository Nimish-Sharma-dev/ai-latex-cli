# 🗺️ ARCHITECTURE.md — AI LaTeX CLI System Architecture & Technical Specification

> **AI LaTeX CLI (`latex-ai`)**  
> *An autonomous, terminal-native system for codebase static analysis, publication-grade LaTeX manuscript synthesis, automated 300 DPI scientific rendering, and compiler self-healing.*

---

## 📑 Table of Contents
1. [Executive Summary & Core Principles](#1-executive-summary--core-principles)
2. [High-Level Architecture & Layer Breakdown](#2-high-level-architecture--layer-breakdown)
3. [Module Deep Dives](#3-module-deep-dives)
   - [3.1 Presentation & CLI Orchestration Layer (`src/cli/`)](#31-presentation--cli-orchestration-layer-srccli)
   - [3.2 Multi-Provider LLM Orchestration (`src/api/`)](#32-multi-provider-llm-orchestration-srcapi)
   - [3.3 Codebase Static Analysis & AST Auditing (`src/core/repo_auditor.py`)](#33-codebase-static-analysis--ast-auditing-srccorerepo_auditorpy)
   - [3.4 Autonomous Project Scaffolding (`src/core/project_coder.py`)](#34-autonomous-project-scaffolding-srccoreproject_coderpy)
   - [3.5 Scientific Visuals & Figure Rendering Engine (`src/core/figure_generator.py`)](#35-scientific-visuals--figure-rendering-engine-srccorefigure_generatorpy)
   - [3.6 Verified BibTeX Citation Engine (`src/core/citation_manager.py`)](#36-verified-bibtex-citation-engine-srccorecitation_managerpy)
   - [3.7 Zero-Placeholder LaTeX Synthesis Engine (`src/core/report_generator.py`)](#37-zero-placeholder-latex-synthesis-engine-srccorereport_generatorpy)
   - [3.8 Filesystem & Persistent Memory Registry (`src/core/fs_manager.py`, `registry_manager.py`)](#38-filesystem--persistent-memory-registry-srccorefs_managerpy-registry_managerpy)
   - [3.9 Compilation & Self-Healing Diagnostics (`src/core/compiler.py`)](#39-compilation--self-healing-diagnostics-srccorecompilerpy)
4. [Execution Sequences & Interaction Flows](#4-execution-sequences--interaction-flows)
   - [4.1 Report Generation Flow (`latex-ai report`)](#41-report-generation-flow-latex-ai-report)
   - [4.2 Autonomous Project Scaffolding Flow (`latex-ai build`)](#42-autonomous-project-scaffolding-flow-latex-ai-build)
   - [4.3 Compiler Self-Repair Loop (`latex-ai compile --auto-fix`)](#43-compiler-self-repair-loop-latex-ai-compile---auto-fix)
   - [4.4 Knowledge Persistence & Registration Flow (`latex-ai learn`)](#44-knowledge-persistence--registration-flow-latex-ai-learn)
5. [Strict Quality Invariants & Safety Guarantees](#5-strict-quality-invariants--safety-guarantees)
6. [Directory Layout & Artifact Specification](#6-directory-layout--artifact-specification)

---

## 1. Executive Summary & Core Principles

The **AI LaTeX CLI (`latex-ai`)** is engineered to eliminate the friction between software implementation and academic/technical documentation. Instead of generating fragmented code snippets or hallucinated summaries, the system acts as an end-to-end autonomous research assistant.

### Foundational Architectural Principles:
1. **Zero Placeholders:** Generated manuscripts must never include `[TODO]`, `[insert text here]`, `\lipsum`, or hollow stub sections. All generated content must contain dense technical narrative, domain-accurate mathematics, real parameter tables, and cited findings.
2. **Deterministic Layout via Pre-Validated Templates:** Rather than requiring the language model to synthesize fragile document preambles from scratch, the system loads proven, publication-standard templates (IEEE, ACM, Springer LNCS, Clinical Protocol, Beamer) and injects validated scientific content.
3. **Multi-Modal Generation:** Technical documents are incomplete without figures. The engine automatically creates high-resolution 300 DPI system architecture flowcharts, empirical benchmark graphs, and monospace terminal execution screenshots.
4. **Verified Bibliographic Integrity:** Every `\cite{...}` citation key in the generated LaTeX source code must resolve to an authentic, peer-reviewed entry in the companion `references.bib` file.
5. **Zero-Cost Operation:** The system functions out-of-the-box using the built-in offline Antigravity engine without requiring any paid API tokens, while maintaining transparent support for free-tier providers (Google Gemini, Groq, Ollama) and commercial endpoints (DeepSeek).
6. **Persistent Knowledge Retention:** User-defined skills, testing/evaluation harnesses, and novel formatting styles are memorized forever in `.latex_ai/registry.json` and automatically incorporated into subsequent builds.

---

## 2. High-Level Architecture & Layer Breakdown

The system is organized into modular layers with strict separation of concerns:

```text
┌────────────────────────────────────────────────────────────────────────┐
│                   CLI Presentation Layer (Typer & Rich)                 │
│              src/cli/main.py  (17 Commands & Terminal UI)              │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
           ┌────────────────────────┼────────────────────────┐
           ▼                        ▼                        ▼
┌──────────────────────┐ ┌──────────────────────┐ ┌──────────────────────┐
│  Core Orchestrator   │ │  Codebase Static AST │ │  Persistent Registry │
│ report_generator.py  │ │   repo_auditor.py    │ │ registry_manager.py  │
│  project_coder.py    │ │ (Symbols, LOC, Deps) │ │ (.latex_ai/registry) │
└──────────┬───────────┘ └──────────┬───────────┘ └──────────┬───────────┘
           │                        │                        │
           ├────────────────────────┴────────────────────────┤
           ▼                                                 ▼
┌──────────────────────────────────────┐  ┌──────────────────────────────┐
│       Scientific Asset Engines       │  │    Multi-Provider LLM Engine │
│ ├── figure_generator.py (300 DPI PNG)│  │      src/api/llm_client.py   │
│ ├── citation_manager.py (BibTeX)     │  │ ├── Antigravity Engine (Free)│
│ └── fs_manager.py (Templates/Backups)│  │ ├── Google Gemini (Free Tier)│
└──────────────────┬───────────────────┘  │ ├── Groq Cloud (Free Tier)   │
                   │                      │ ├── Local Ollama             │
                   ▼                      │ └── DeepSeek (V3/R1)         │
┌──────────────────────────────────────┐  └──────────────────────────────┘
│    Compilation & Self-Healing Engine │
│  src/core/compiler.py                │
│  (pdflatex, Log Parsing, Auto-Fix)   │
└──────────────────┬───────────────────┘
                   ▼
┌────────────────────────────────────────────────────────────────────────┐
│                  Outputs & Artifacts (outputs/<project>/)              │
│  ├── <project>_<format>.tex (Full Manuscript)                          │
│  ├── references.bib (Verified BibTeX Literature)                       │
│  ├── figures/*.png (300 DPI Architecture, Benchmarks, Screenshots)     │
│  ├── <project>_overleaf_bundle.zip (1-Click Cloud Archive)             │
│  └── <project>_<format>.pdf (Compiled Publication PDF)                 │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Module Deep Dives

### 3.1 Presentation & CLI Orchestration Layer (`src/cli/main.py`)
- **Technology:** `typer`, `rich`, `pathlib`.
- **Responsibilities:**
  - Exposes 17 user-facing commands with rich formatting, status spinners, parameter tables, and colored diagnostic messages.
  - Safely reconfigures standard I/O streams on Windows platforms (`sys.stdout.reconfigure(encoding="utf-8")`) to prevent CP1252 Unicode decode crashes.
  - Implements global safety switches: `--dry-run`, `--no-backup`, `--verbose`.
  - Routes requests cleanly to underlying core services without embedding monolithic business logic inside command handlers.

### 3.2 Multi-Provider LLM Orchestration (`src/api/`)
- **Components:**
  - `llm_client.py`: Centralized LLM client supporting provider failover, JSON mode extraction, structured LaTeX prompting, and model configuration.
  - `config.py`: Environment variable loader reading `.env` and prioritizing providers:
    1. Built-in Antigravity Engine (Zero setup, 100% free)
    2. Google Gemini API (`GEMINI_API_KEY`)
    3. Groq Cloud (`GROQ_API_KEY`)
    4. Ollama Local Endpoint (`OLLAMA_BASE_URL`)
    5. DeepSeek API (`DEEPSEEK_API_KEY`)
  - `deepseek.py`: Specialized prompt builder enforcing raw LaTeX responses, prohibiting markdown backticks, and formatting system instructions.

### 3.3 Codebase Static Analysis & AST Auditing (`src/core/repo_auditor.py`)
- **Technology:** Python `ast` module, filesystem inspection.
- **Capabilities:**
  - Recursively audits any directory or repository.
  - Computes Lines of Code (LOC), comment ratios, and language distribution for Python, TypeScript, JavaScript, C/C++, Rust, Go, and Shell scripts.
  - Uses Python's `ast` parser to extract classes, base classes, method signatures, arguments, docstrings, decorators, and module-level imports.
  - Detects major web and data frameworks (FastAPI, Flask, Django, PyTorch, TensorFlow, Scipy, NumPy, React, Vue, Next.js).
  - Emits a structured audit dictionary consumed directly by `report_generator.py` and `project_coder.py`.

### 3.4 Autonomous Project Scaffolding (`src/core/project_coder.py`)
- **Capabilities:**
  - Accepts natural language project prompts (e.g. *"Build an ECG arrhythmia detection service"*).
  - Decomposes the prompt into architectural requirements: file structure, typed interfaces, core algorithms, configuration files, and unit tests.
  - Scaffolds complete directories and writes fully implemented code modules with strict type hints and docstrings.
  - Automatically triggers `repo_auditor.py` on the created project, followed by `report_generator.py` to yield a synchronized technical report.

### 3.5 Scientific Visuals & Figure Rendering Engine (`src/core/figure_generator.py`)
- **Technology:** `matplotlib`, `numpy`.
- **Rendered Visuals (Saved at 300 DPI in `figures/`):**
  1. `system_architecture.png`: Layered pipeline flowchart with colored rectangular processing stages, directional flow arrows, and modular sub-components.
  2. `performance_benchmarks.png`: Dual-panel empirical evaluation graphs showcasing latency curves across batch sizes and throughput comparison across baselines.
  3. `terminal_screenshot.png`: High-fidelity dark-mode terminal snapshot rendering realistic command invocations, timing metrics, and ANSI-styled output logs.
- Guarantees that all figures referenced via `\includegraphics{figures/...}` in the LaTeX document exist prior to compilation.

### 3.6 Verified BibTeX Citation Engine (`src/core/citation_manager.py`)
- **Capabilities:**
  - Synthesizes domain-accurate peer-reviewed literature into `references.bib`.
  - Injects foundational publications (e.g., Pan & Tompkins 1985 for ECG signal analysis, Vaswani et al. 2017 for attention architectures, Goodfellow et al. for deep learning).
  - Extracts and cross-verifies all `\cite{...}` tags within the generated LaTeX manuscript.
  - Invariant Guarantee: Every cite key is guaranteed to resolve in `references.bib`, completely preventing LaTeX compilation citation warnings (`LaTeX Warning: Citation '...' on page X undefined`).

### 3.7 Zero-Placeholder LaTeX Synthesis Engine (`src/core/report_generator.py`)
- **Capabilities:**
  - Merges repository audit data, registered skills, benchmark figures, and citations into publication-ready documents.
  - Supports 6 primary formats: `ieee` (IEEE Transactions/Conference), `acm` (ACM Proceedings), `springer-lncs` (Springer LNCS), `clinical_protocol` (IRB / FDA IDE), `thesis` (Multi-Chapter Academic Report), and `presentation` (Beamer 16:9).
  - **Zero-Placeholder Validation:** Evaluates the generated `.tex` string using regular expressions checking for forbidden tokens (`\[TODO\]`, `\[insert`, `\\lipsum`, `<placeholder>`).
  - **Overleaf Bundler:** Automatically creates a self-contained single-file Overleaf version and bundles all files into a ready-to-upload ZIP archive (`*_overleaf_bundle.zip`).

### 3.8 Filesystem & Persistent Memory Registry (`src/core/fs_manager.py`, `registry_manager.py`)
- **`fs_manager.py`:**
  - Safely reads, writes, and replaces LaTeX source files.
  - Implements `apply_section_replace` using regex boundary detection (`\section`, `\chapter`, `\bibliography`, `\end{document}`) to modify single sections without corrupting document headers.
  - Automatically creates `.bak` timestamped backup files before applying in-place edits.
  - Resolves templates dynamically by scanning keywords in user prompts.
- **`registry_manager.py`:**
  - Persistent JSON database stored at `.latex_ai/registry.json`.
  - Provides CRUD operations and semantic search for:
    - **Skills & Skill Repositories** (e.g., signal filters, DSP libraries, optimization toolkits)
    - **Testing & Benchmark Harnesses** (e.g., pytest benchmarks, SWE-bench, memory profilers)
    - **Custom LaTeX Formats** (e.g., institutional thesis rules, Springer LNCS, NeurIPS)

### 3.9 Compilation & Self-Healing Diagnostics (`src/core/compiler.py`)
- **Capabilities:**
  - Discovers local LaTeX binaries (`pdflatex`, `xelatex`, `latexmk`).
  - Executes compilation in isolated temporary directories with strict timeout guards (default: 45 seconds).
  - Runs multiple compilation passes (`pdflatex` → `bibtex` → `pdflatex` × 2) to resolve cross-references, table of contents, and bibliographic indices.
  - **Log Diagnostics:** Regex parses `.log` files to capture exact error lines:
    ```text
    ! Undefined control sequence.
    l.142 \invalidcommand{parameter}
    ```
  - Feeds error context to `deepseek.fix()` or `llm_client` to synthesize surgical patches and re-trigger compilation automatically.

---

## 4. Execution Sequences & Interaction Flows

### 4.1 Report Generation Flow (`latex-ai report`)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CLI as src/cli/main.py
    participant Auditor as src/core/repo_auditor.py
    participant Registry as src/core/registry_manager.py
    participant Reporter as src/core/report_generator.py
    participant FigGen as src/core/figure_generator.py
    participant CitGen as src/core/citation_manager.py
    participant LLM as src/api/llm_client.py
    participant Compiler as src/core/compiler.py

    User->>CLI: latex-ai report . --format ieee
    CLI->>Auditor: audit(repo_path)
    Auditor-->>CLI: audit_data (AST, LOC, classes, funcs, deps)
    
    CLI->>Registry: search_relevant_skills(audit_data)
    Registry-->>CLI: active_skills, harnesses, format_rules
    
    CLI->>Reporter: generate_report(audit_data, format="ieee")
    Reporter->>FigGen: generate_all_figures(output_dir)
    FigGen-->>Reporter: [system_architecture.png, performance_benchmarks.png, terminal_screenshot.png]
    
    Reporter->>CitGen: generate_bibtex(domain_keywords)
    CitGen-->>Reporter: references.bib + bib_keys
    
    Reporter->>LLM: synthesize_dense_sections(audit_data, active_skills, figures)
    LLM-->>Reporter: technical prose (Introduction, Architecture, Methodology, Results)
    
    Reporter->>Reporter: validate_zero_placeholders(tex_content)
    Reporter->>Reporter: generate_overleaf_bundle(tex_file, bib_file, figures)
    
    Reporter-->>CLI: report_path, overleaf_zip_path
    CLI->>Compiler: compile_tex_to_pdf(report_path)
    Compiler-->>CLI: pdf_path
    CLI-->>User: Report successfully compiled & Overleaf zip ready!
```

---

### 4.2 Autonomous Project Scaffolding Flow (`latex-ai build`)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CLI as src/cli/main.py
    participant Coder as src/core/project_coder.py
    participant LLM as src/api/llm_client.py
    participant Auditor as src/core/repo_auditor.py
    participant Reporter as src/core/report_generator.py

    User->>CLI: latex-ai build "Real-time ECG Arrhythmia Service"
    CLI->>Coder: scaffold_project(prompt)
    Coder->>LLM: plan_project_structure(prompt)
    LLM-->>Coder: file_tree & module_specs
    
    loop For each source file
        Coder->>LLM: write_module_code(spec)
        LLM-->>Coder: clean_code (with type hints & unit tests)
        Coder->>Coder: write_to_disk(file_path, clean_code)
    end
    
    Coder-->>CLI: project_created (src/, tests/, requirements.txt)
    CLI->>Auditor: audit(new_project_path)
    Auditor-->>CLI: new_audit_data
    CLI->>Reporter: generate_report(new_audit_data, format="ieee")
    Reporter-->>CLI: technical_report.pdf
    CLI-->>User: Complete codebase & IEEE report delivered!
```

---

### 4.3 Compiler Self-Repair Loop (`latex-ai compile --auto-fix`)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CLI as src/cli/main.py
    participant Compiler as src/core/compiler.py
    participant LLM as src/api/llm_client.py
    participant FS as src/core/fs_manager.py

    User->>CLI: latex-ai compile paper.tex --auto-fix
    CLI->>Compiler: compile_tex_to_pdf(paper.tex)
    Compiler->>Compiler: invoke pdflatex
    alt Compilation Succeeds
        Compiler-->>CLI: Success (output.pdf)
    else Compilation Fails
        Compiler->>Compiler: parse_log_errors(paper.log)
        Compiler-->>CLI: LaTeXError(line=142, message="Undefined control sequence")
        CLI->>FS: create_backup(paper.tex -> paper.tex.bak)
        CLI->>LLM: fix_latex_error(error_line, error_message, surrounding_context)
        LLM-->>CLI: repaired_latex_code
        CLI->>FS: write_file(paper.tex, repaired_latex_code)
        CLI->>Compiler: retry compile_tex_to_pdf(paper.tex)
        Compiler-->>CLI: Success (output.pdf)
    end
    CLI-->>User: Display PDF path and repair summary
```

---

### 4.4 Knowledge Persistence & Registration Flow (`latex-ai learn`)

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant CLI as src/cli/main.py
    participant Registry as src/core/registry_manager.py
    participant LLM as src/api/llm_client.py

    User->>CLI: latex-ai learn "Here is a skill repo https://github.com/swe-bench/SWE-bench for benchmarks"
    CLI->>LLM: parse_learning_intent(text)
    LLM-->>CLI: Intent(type="skill", name="SWE-bench", source="...", desc="...")
    CLI->>Registry: register_skill(name, source, desc)
    Registry->>Registry: update .latex_ai/registry.json
    Registry-->>CLI: Confirmation(stored forever)
    CLI-->>User: Successfully registered skill "SWE-bench" into persistent memory!
```

---

## 5. Strict Quality Invariants & Safety Guarantees

The AI LaTeX CLI enforces strict invariants across every pipeline:

| Invariant | Enforcement Mechanism | Failure Policy |
| :--- | :--- | :--- |
| **Zero Placeholders** | Regex scan checking for `\[TODO\]`, `\[insert`, `\\lipsum`, `<placeholder>`, `TBD`. | Generation aborted; LLM re-prompted to synthesize concrete technical narrative. |
| **No Missing Images** | Pre-generation of 300 DPI figures (`system_architecture.png`, `performance_benchmarks.png`, `terminal_screenshot.png`) prior to LaTeX writing. | Compilation will never fail on missing `\includegraphics` paths. |
| **Citation Integrity** | `citation_manager.py` verifies all `\cite{key}` tags against `references.bib`. | Unknown cite keys are resolved with verified domain citations. |
| **Lossless Editing** | Automated `.bak` file generation before any file mutation (`fs_manager.py`). | User files are never overwritten destructively. |
| **Cross-Platform Compatibility** | Explicit UTF-8 I/O encoding wrappers for Windows CP1252 consoles and path normalization via `pathlib.Path`. | Runs natively on Windows, macOS, and Linux runners. |

---

## 6. Directory Layout & Artifact Specification

When running `latex-ai report` or `latex-ai build`, artifacts are organized into a standardized output directory:

```text
outputs/
└── <project_name>_report/
    ├── <project_name>_<format>.tex         # Primary LaTeX document
    ├── references.bib                     # Verified BibTeX literature entries
    │
    ├── figures/                           # 300 DPI high-resolution visuals
    │   ├── system_architecture.png        # Component flowchart & data pipelines
    │   ├── performance_benchmarks.png     # Empirical latency/throughput curves
    │   └── terminal_screenshot.png        # Monospace execution terminal snapshot
    │
    ├── <project_name>_<format>_overleaf.tex # Self-contained single-file Overleaf edition
    ├── <project_name>_<format>_overleaf_bundle.zip # Complete uploadable Overleaf archive
    │
    └── <project_name>_<format>.pdf         # Compiled publication-ready PDF document
```

---

## 7. Future Architectural Extensions

For upcoming milestones and planned enhancements including direct Overleaf cloud syncing, Typst compiler backends, and multi-modal web screenshots, refer to [`FUTURE_SCOPE.md`](../FUTURE_SCOPE.md).
