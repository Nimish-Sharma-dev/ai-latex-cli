"""
IDE Harness Installer: Generates ready-to-use Cursor (.cursor/mcp.json,
.cursor/rules/antigravity-harness.mdc) and Antigravity (.gemini/skills/...)
configurations in any target workspace.
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, List


CURSOR_RULE_CONTENT = """---
description: Antigravity Project & LaTeX Report Harness Workflow
alwaysApply: true
---

# Antigravity IDE Harness Rules

When asked to build a project, audit a codebase, or generate a LaTeX report/paper:

1. **Analyze First**: Call `analyze_prompt` on the user's request to determine `project_type`, `report_format` (from 20+ formats via `list_formats`), `selected_skills`, and `headings`. Confirm with the user or proceed if clear.
2. **Custom Headings**: If the user specifies report headings, pass `headings=[...]` to `build_project` or `generate_report` so only those sections are generated.
3. **End-to-End Deployable Build**: Call `build_project` to scaffold database schemas, API endpoints, traffic rate-limiting, ML pipelines, frontend UI, Android Gradle builds (if mobile), Dockerfiles, tests, and staged Git commits.
4. **Incremental Phase Updates**: After completing research, literature survey rounds, implementation, or testing, call `update_report_phase` with the phase summary and reviewed `papers` to update the `.tex` manuscript and `references.bib`.
5. **Quality Verification**: Run `lint_latex`, `analyze_complexity`, and `scan_dependencies` before finalizing or exporting (`export_project`).
"""

ANTIGRAVITY_SKILL_CONTENT = """---
name: antigravity-project-harness
description: End-to-end project builder, codebase auditor, and 20+ format LaTeX report harness for IDEs.
---

# Antigravity Project & LaTeX Harness

Use the `ai-latex-harness` MCP server tools (or `AntigravityHarness` Python SDK) for:

1. **Prompt Analysis**: `analyze_prompt(prompt)` -> confirms project type, report format, skills, and headings.
2. **Deployable Project Scaffolding**: `build_project(prompt, headings=..., multi_commit=True)` -> creates DB schemas, FastAPI + rate-limiting middleware, ML pipeline, frontend, Android Gradle builds, Docker, tests, and staged Git commits.
3. **Incremental Report Updates**: `update_report_phase(tex_path, phase, summary_text, papers=[...])` -> updates `.tex` sections and `references.bib` after each research/survey/testing round.
4. **Static Analysis & Linting**: `audit_repository`, `analyze_complexity`, `scan_dependencies`, `lint_latex`.
5. **Multi-Format Export**: `export_project` (HTML5+MathJax, DOCX, Overleaf ZIP, plain text, tar.gz, SHA-256 manifest).
"""


def install_ide_harness(target_workspace: str | Path, python_executable: str | None = None) -> Dict[str, Any]:
    """Writes Cursor and Antigravity MCP + rule/skill files into target_workspace."""
    root = Path(target_workspace).resolve()
    root.mkdir(parents=True, exist_ok=True)
    py_exe = python_executable or sys.executable
    written: List[str] = []

    # 1. Cursor MCP config (.cursor/mcp.json)
    cursor_mcp_path = root / ".cursor" / "mcp.json"
    cursor_mcp_path.parent.mkdir(parents=True, exist_ok=True)
    mcp_payload: Dict[str, Any] = {}
    if cursor_mcp_path.exists():
        try:
            mcp_payload = json.loads(cursor_mcp_path.read_text(encoding="utf-8"))
        except Exception:
            mcp_payload = {}
    mcp_payload.setdefault("mcpServers", {})
    mcp_payload["mcpServers"]["ai-latex-harness"] = {
        "command": py_exe,
        "args": ["-m", "harness.mcp_server", "--workspace", "."],
    }
    cursor_mcp_path.write_text(json.dumps(mcp_payload, indent=2) + "\n", encoding="utf-8")
    written.append(str(cursor_mcp_path))

    # 2. Cursor Rule (.cursor/rules/antigravity-harness.mdc)
    cursor_rule_path = root / ".cursor" / "rules" / "antigravity-harness.mdc"
    cursor_rule_path.parent.mkdir(parents=True, exist_ok=True)
    cursor_rule_path.write_text(CURSOR_RULE_CONTENT, encoding="utf-8")
    written.append(str(cursor_rule_path))

    # 3. Antigravity Skill (.agent/skills/antigravity-project-harness/SKILL.md)
    agy_skill_path = root / ".agent" / "skills" / "antigravity-project-harness" / "SKILL.md"
    agy_skill_path.parent.mkdir(parents=True, exist_ok=True)
    agy_skill_path.write_text(ANTIGRAVITY_SKILL_CONTENT, encoding="utf-8")
    written.append(str(agy_skill_path))

    return {
        "workspace": str(root),
        "files_written": written,
        "mcp_server_name": "ai-latex-harness",
    }
