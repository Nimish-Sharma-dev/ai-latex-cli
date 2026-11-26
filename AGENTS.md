# Antigravity Persistent Knowledge & Reporting Rules

## 1. Automatic Memory for Skills, Repositories, and Harnesses
Whenever the user mentions a skill, a repository of skills, or a testing/evaluation harness:
1. **Store Forever**: Register it into `.latex_ai/registry.json` via `RegistryManager` (`manage_registry` MCP tool or `AntigravityHarness.manage_registry`).
2. **Auto-Invocation**: Automatically recognize any registered skill or harness during project building, auditing, and report generation.

## 2. Dynamic LaTeX Formatting Memory
Whenever the user specifies a new LaTeX formatting style (custom margins, two-column layouts, Springer LNCS, NeurIPS, Nature, Beamer themes, university thesis guidelines):
1. **Store Forever**: Save the template into `templates/<format_name>.tex` and register its formatting rules in `.latex_ai/registry.json`.
2. **Auto-Selectable**: Make the new format immediately selectable in `generate_report`, `build_project`, and `FormatCatalog` lookups.

## 3. Strict Quality Invariants for Reports
1. **Zero Placeholders**: Never output `[TODO]`, `[insert text here]`, `\lipsum`, or `<placeholder>` in any LaTeX document.
2. **Real Visuals & Screenshots**: Include generated 300 DPI architecture diagrams, benchmark charts, and terminal screenshots in `figures/`.
3. **Verified Citations**: Include real BibTeX entries in `references.bib` matching all `\cite{...}` tags.
