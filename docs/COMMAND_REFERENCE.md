# Harness, MCP Tool & CLI Reference

## 1. IDE Workspace Installation

```bash
ai-latex-harness --install /path/to/workspace
```

Writes `.cursor/mcp.json`, `.cursor/rules/antigravity-harness.mdc`, and `.agent/skills/antigravity-project-harness/SKILL.md`.

---

## 2. MCP Tools (`ai-latex-harness` / `ai-latex-mcp`)

All 14 tools are exposed via JSON-RPC 2.0 over stdio and map directly to `AntigravityHarness` methods:

| Tool Name | Required Args | Optional Args | Description |
| :--- | :--- | :--- | :--- |
| `analyze_prompt` | `prompt` | `format_type`, `headings`, `project_type` | Detect project type, report format, skills, and headings. |
| `build_project` | `prompt` | `target_dir`, `format_type`, `headings`, `multi_commit`, `generate_report`, `output_root` | Build deployable repository with staged Git commits and LaTeX report. |
| `audit_repository` | — | `repo_path` | Run AST codebase audit. |
| `analyze_complexity` | — | `repo_path` | Compute Cyclomatic/Cognitive complexity, Halstead metrics, MI, duplication, and grade. |
| `scan_dependencies` | — | `repo_path`, `include_sbom` | Scan manifests, licenses, vulnerabilities, and optional SBOM. |
| `generate_report` | — | `repo_path`, `format_type`, `headings`, `author_name`, `institution`, `author_email`, `output_root` | Generate LaTeX report in any of 21 formats. |
| `update_report_phase` | `tex_path`, `phase`, `summary_text` | `papers`, `section_override` | Incrementally update `.tex` report and `references.bib` after a phase. |
| `lint_latex` | `tex_path` | — | Static LaTeX validation (errors, warnings, 0–100 score). |
| `convert_markdown` | `markdown_text` | `full_document` | Convert Markdown to LaTeX without Pandoc. |
| `export_project` | `target_path` | `export_format`, `output_path` | Export to `html`, `text`, `docx`, `overleaf`, `archive`, or `manifest`. |
| `compile_latex` | `tex_path` | `compiler`, `clean` | Compile `.tex` to PDF or create Overleaf ZIP. |
| `render_template` | `template_string`, `context` | — | Render template string with `TemplateEngine`. |
| `list_formats` | — | — | List all 21 formats and reference template repositories. |
| `manage_registry` | `action` | `kind`, `name`, `source_or_command`, `description`, `instruction` | List, add, or learn skills, harnesses, and formats. |

---

## 3. Optional CLI Wrapper (`latex-ai`)

If invoked from a terminal, `latex-ai` also provides direct commands:
- `analyze`, `build`, `report`, `update-report`, `catalog`
- `audit`, `complexity`, `deps`
- `convert`, `lint`, `compile`, `fix`, `edit`, `table`, `init`, `generate`, `export`, `render`
- `skill add|list`, `harness add|list`, `format add|list`, `learn`, `config`, `list-templates`
