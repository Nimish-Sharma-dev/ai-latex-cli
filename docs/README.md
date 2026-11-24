# 📚 Project Documentation Hub (`docs/`)

Welcome to the technical and developer documentation repository for the **AI LaTeX CLI (`latex-ai`)** project.

---

## 🧭 Navigation & Reading Paths

Depending on your role and goals, follow these structured reading tracks:

### 🚀 For Users & Researchers (Getting Started)
1. [`../README.md`](../README.md) — Comprehensive overview, quick start, installation, and zero-cost setup.
2. [`COMMAND_REFERENCE.md`](COMMAND_REFERENCE.md) — Complete manual covering all 17 CLI commands with argument tables, options, and practical examples.
3. [`../templates/README.md`](../templates/README.md) — Guide to the pre-validated LaTeX template catalog and trigger keywords.

### 🛠️ For Developers & System Architects
1. [`ARCHITECTURE.md`](ARCHITECTURE.md) — Deep architectural specification: multi-layer decomposition, multi-provider LLM orchestration, 300 DPI figure generation, BibTeX resolution, and sequence diagrams.
2. [`../src/README.md`](../src/README.md) — Package-level breakdown of the Python source tree.
3. [`../src/core/README.md`](../src/core/README.md) — In-depth guide to the core engine modules (`repo_auditor`, `report_generator`, `project_coder`, `figure_generator`, `citation_manager`, `fs_manager`, `compiler`, `registry_manager`).
4. [`../src/api/README.md`](../src/api/README.md) — Multi-provider AI interface documentation (Antigravity engine, Google Gemini, Groq, Ollama, DeepSeek).
5. [`../src/cli/README.md`](../src/cli/README.md) — Terminal interface design, Typer command architecture, and Rich console styling.

### 🤝 For Contributors & Maintainers
1. [`../CONTRIBUTING.md`](../CONTRIBUTING.md) — Contribution guidelines, local environment setup, code formatting standards, and PR workflows.
2. [`../.github/workflows/README.md`](../.github/workflows/README.md) — Automated CI/CD test matrix and packaging verification.
3. [`../PROJECT_VISION_AND_ROADMAP.md`](../PROJECT_VISION_AND_ROADMAP.md) — Long-term project vision and academic report generation goals.
4. [`../FUTURE_SCOPE.md`](../FUTURE_SCOPE.md) — Architectural roadmap (Overleaf sync, Typst support, multi-modal web auditing).

---

## 📑 Core Documentation Index

| Document | Primary Focus | Target Audience |
| :--- | :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Technical architecture, layered design, sequence diagrams, and quality invariants. | Developers, Architects, Contributors |
| [`COMMAND_REFERENCE.md`](COMMAND_REFERENCE.md) | Exhaustive CLI reference for all 17 commands with options, syntax, and outputs. | All Users, Researchers, Developers |
| [`../templates/README.md`](../templates/README.md) | Base LaTeX templates, placeholder injection markers, and formatting rules. | Template Authors, Academic Writers |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | Development standards, testing procedures, pull request requirements. | Open Source Contributors |
| [`../PROJECT_VISION_AND_ROADMAP.md`](../PROJECT_VISION_AND_ROADMAP.md) | Product vision, VTU/engineering reporting goals, problem statement. | Product Managers, Maintainers |
| [`../FUTURE_SCOPE.md`](../FUTURE_SCOPE.md) | Future capabilities, cloud integration, multi-format rendering. | Community, Research Collaborators |

---

## ✍️ Documentation Standards & Guidelines

When authoring or updating documentation in this repository:

1. **Keep Commands Synchronized:** When modifying command flags or defaults in `src/cli/main.py`, always update `COMMAND_REFERENCE.md` and the root `README.md`.
2. **Explicit Real-World Examples:** Provide realistic terminal commands with concrete domain prompts (e.g. biomedical engineering, deep learning, signal processing).
3. **Structured Tables:** Use Markdown tables for options, configurations, and template mappings.
4. **Visual Diagrams:** Use GitHub-flavored Mermaid diagrams (`sequenceDiagram`, `flowchart TD`) for interaction flows.
5. **No Broken Links:** Ensure all relative Markdown links point to existing valid files.
