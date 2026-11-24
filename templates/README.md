# `templates/` — Pre-Validated Academic & Technical LaTeX Templates

This directory houses the standard base `.tex` template catalog used by the **AI LaTeX CLI (`latex-ai`)** for rapid document scaffolding and publication report generation.

---

## 💡 Core Philosophy: Pre-Validated Injection

The central engineering principle is **deterministic template injection over unconstrained LLM synthesis**:
Instead of requiring an LLM to guess complex document class declarations, geometry margins, font settings, and package preambles (which frequently triggers subtle syntax errors and compilation crashes), `latex-ai` loads a battle-tested, pre-compiled template and injects validated scientific narrative into designated placeholders.

---

## 📚 Complete Template Catalog

| Template File | Trigger Keywords | Document Class | Primary Target |
| :--- | :--- | :--- | :--- |
| **`ieee_paper.tex`** | `ieee`, `conference`, `embc`, `tbme`, `transactions` | `\documentclass[10pt,journal,compsoc]{IEEEtran}` | IEEE Transactions and double-column conference papers |
| **`acm_paper.tex`** | `acm`, `sigconf`, `proceedings`, `association` | `\documentclass[sigconf]{acmart}` | Official ACM Conference Proceedings |
| **`springer-lncs.tex`** | `springer`, `lncs`, `lecture notes` | `\documentclass{llncs}` | Springer Lecture Notes in Computer Science |
| **`clinical_protocal.tex`** | `clinical`, `protocol`, `trial`, `rct`, `irb`, `ide` | `\documentclass[11pt,a4paper]{article}` | IRB & FDA Clinical Study Protocols & Regulatory IDE Filings |
| **`project_report.tex`** | `project report`, `thesis`, `dissertation`, `capstone` | `\documentclass[12pt,a4paper]{report}` | Comprehensive multi-chapter engineering thesis & capstone reports |
| **`presentation.tex`** | `slides`, `presentation`, `beamer`, `deck`, `defense` | `\documentclass[aspectratio=169]{beamer}` | 16:9 widescreen modern Beamer presentation deck |
| **`standard_article.tex`** | `article`, `essay`, `report`, `standard`, `paper` | `\documentclass[11pt,a4paper]{article}` | General technical whitepapers, essays, and preprints |

---

## 🏷️ Standard Placeholder Markers

Templates use standardized substitution markers allowing `src/core/fs_manager.py` and `src/core/report_generator.py` to inject content safely:

| Marker | Description |
| :--- | :--- |
| `<<<DOCUMENT_TITLE>>>` | Title of the paper or document |
| `<<<AUTHOR_NAME>>>` | Author(s) name |
| `<<<INSTITUTION_NAME>>>` | Academic institution or company affiliation |
| `<<<AUTHOR_EMAIL>>>` | Contact email address |
| `<<<ABSTRACT_CONTENT>>>` | Dense technical abstract summary |
| `<<<KEYWORDS>>>` | Comma-separated keyword list |
| `<<<SECTION_INTRODUCTION>>>` | Problem statement, background, and contributions |
| `<<<SECTION_METHODOLOGY>>>` | Architecture, data processing, and algorithms |
| `<<<SECTION_RESULTS>>>` | Empirical evaluation and discussion |
| `<<<SECTION_CONCLUSION>>>` | Summary and future work |

---

## 🧠 Dynamic Format Memory & Registration

In addition to static files in `templates/`, the system supports **dynamic format registration**:

```bash
# Register a custom format via CLI
latex-ai add-format "neurips" --template-file templates/standard_article.tex --document-class article --margin 1.0in --desc "NeurIPS conference layout"

# Or teach the system via natural language
latex-ai learn "Here is a new Springer LNCS two column format with 1.2in margin and llncs document class"
```

All registered formats are persisted in `.latex_ai/registry.json` and become immediately available for selection:
```bash
latex-ai report . --format neurips
```

---

## 🛠️ Adding a New Base Template

1. Create `<template_name>.tex` in `templates/`.
2. Ensure the template compiles without errors:
   ```bash
   pdflatex -interaction=nonstopmode <template_name>.tex
   ```
3. Include standard packages (`amsmath`, `graphicx`, `booktabs`, `hyperref`, `cite`, `microtype`).
4. Register the trigger keywords in `templates/intents.json` and `src/core/fs_manager.py`.
5. Add a unit test verifying template discovery in `tests/test_fs_manager.py`.
