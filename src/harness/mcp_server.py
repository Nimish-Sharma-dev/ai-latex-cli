"""
Pure-Python Model Context Protocol (MCP) Stdio Server for Cursor, Antigravity,
and other MCP-compatible IDEs. Exposes AntigravityHarness capabilities as MCP tools.
"""

import json
import sys
from typing import Any, Callable, Dict, List, Optional

from .engine import AntigravityHarness


TOOLS_SPEC: List[Dict[str, Any]] = [
    {
        "name": "analyze_prompt",
        "description": "Analyze a project prompt to determine project type, optimal LaTeX report format, required skills, and headings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "User project description"},
                "format_type": {"type": "string", "description": "Optional report format override (e.g. ieee, video_article, thesis)"},
                "headings": {"type": "array", "items": {"type": "string"}, "description": "Optional custom headings list"},
                "project_type": {"type": "string", "description": "Optional project type override"},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "build_project",
        "description": "Scaffold a complete, deployable repository (DB schemas, FastAPI + traffic middleware, ML pipeline, frontend UI, Android Gradle, Docker, tests, staged Git commits) and optionally generate its LaTeX report.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string"},
                "target_dir": {"type": "string"},
                "format_type": {"type": "string"},
                "headings": {"type": "array", "items": {"type": "string"}},
                "multi_commit": {"type": "boolean", "default": True},
                "generate_report": {"type": "boolean", "default": True},
                "output_root": {"type": "string"},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "audit_repository",
        "description": "Run AST static analysis across a repository to extract modules, classes, functions, LOC, frameworks, and dependencies.",
        "inputSchema": {
            "type": "object",
            "properties": {"repo_path": {"type": "string", "default": "."}},
        },
    },
    {
        "name": "analyze_complexity",
        "description": "Compute Cyclomatic & Cognitive complexity, Halstead metrics, Maintainability Index, duplication, dead code, and A-F grade.",
        "inputSchema": {
            "type": "object",
            "properties": {"repo_path": {"type": "string", "default": "."}},
        },
    },
    {
        "name": "scan_dependencies",
        "description": "Scan multi-ecosystem dependencies, detect licenses, check offline vulnerability advisories, and optionally generate an SPDX-lite SBOM.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo_path": {"type": "string", "default": "."},
                "include_sbom": {"type": "boolean", "default": False},
            },
        },
    },
    {
        "name": "generate_report",
        "description": "Generate a zero-placeholder LaTeX report in any of 20+ formats with 300 DPI diagrams, citations, and optional custom headings.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "repo_path": {"type": "string", "default": "."},
                "format_type": {"type": "string", "default": "ieee"},
                "headings": {"type": "array", "items": {"type": "string"}},
                "author_name": {"type": "string"},
                "institution": {"type": "string"},
                "author_email": {"type": "string"},
                "output_root": {"type": "string"},
            },
        },
    },
    {
        "name": "update_report_phase",
        "description": "Incrementally update an existing LaTeX report and references.bib after completing a phase (research, survey, architecture, implementation, testing, deployment).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tex_path": {"type": "string"},
                "phase": {"type": "string"},
                "summary_text": {"type": "string"},
                "papers": {"type": "array", "items": {"type": "string"}},
                "section_override": {"type": "string"},
            },
            "required": ["tex_path", "phase", "summary_text"],
        },
    },
    {
        "name": "lint_latex",
        "description": "Statically lint a .tex file for unmatched environments/braces, undefined citations, broken image paths, duplicate labels, and placeholders.",
        "inputSchema": {
            "type": "object",
            "properties": {"tex_path": {"type": "string"}},
            "required": ["tex_path"],
        },
    },
    {
        "name": "convert_markdown",
        "description": "Convert Markdown text to LaTeX without Pandoc.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "markdown_text": {"type": "string"},
                "full_document": {"type": "boolean", "default": True},
            },
            "required": ["markdown_text"],
        },
    },
    {
        "name": "export_project",
        "description": "Export a LaTeX project to html, text, docx, overleaf ZIP, archive (.tar.gz), or SHA-256 manifest.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_path": {"type": "string"},
                "export_format": {"type": "string", "default": "html"},
                "output_path": {"type": "string"},
            },
            "required": ["target_path"],
        },
    },
    {
        "name": "compile_latex",
        "description": "Compile a .tex file to PDF using pdflatex/xelatex/latexmk or package an Overleaf bundle.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tex_path": {"type": "string"},
                "compiler": {"type": "string", "default": "pdflatex"},
                "clean": {"type": "boolean", "default": False},
            },
            "required": ["tex_path"],
        },
    },
    {
        "name": "render_template",
        "description": "Render a Jinja2-style LaTeX template string with context variables and LaTeX auto-escaping.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "template_string": {"type": "string"},
                "context": {"type": "object"},
            },
            "required": ["template_string", "context"],
        },
    },
    {
        "name": "list_formats",
        "description": "List all 20+ supported academic, research, conference, university, and technical paper formats.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "manage_registry",
        "description": "List, add, or learn persistent skills, harnesses, and custom LaTeX formats in .latex_ai/registry.json.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["list", "add", "learn"]},
                "kind": {"type": "string", "enum": ["skill", "harness", "format", "all"], "default": "skill"},
                "name": {"type": "string"},
                "source_or_command": {"type": "string"},
                "description": {"type": "string"},
                "instruction": {"type": "string"},
            },
            "required": ["action"],
        },
    },
]


class MCPServer:
    """JSON-RPC 2.0 MCP server dispatching tool calls to AntigravityHarness."""

    PROTOCOL_VERSION = "2024-11-05"

    def __init__(self, workspace_root: str = "."):
        self.harness = AntigravityHarness(workspace_root=workspace_root)
        self._dispatch: Dict[str, Callable[..., Dict[str, Any]]] = {
            "analyze_prompt": self.harness.analyze_prompt,
            "build_project": self.harness.build_project,
            "audit_repository": self.harness.audit_repository,
            "analyze_complexity": self.harness.analyze_complexity,
            "scan_dependencies": self.harness.scan_dependencies,
            "generate_report": self.harness.generate_report,
            "update_report_phase": self.harness.update_report_phase,
            "lint_latex": self.harness.lint_latex,
            "convert_markdown": self.harness.convert_markdown,
            "export_project": self.harness.export_project,
            "compile_latex": self.harness.compile_latex,
            "render_template": self.harness.render_template,
            "list_formats": self.harness.list_formats,
            "manage_registry": self.harness.manage_registry,
        }

    def handle_request(self, req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Processes a single JSON-RPC 2.0 request and returns a response dict (or None for notifications)."""
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}

        # Notifications have no id and expect no response
        if req_id is None and method.startswith("notifications/"):
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": self.PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "ai-latex-harness", "version": "0.2.0"},
                },
            }

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SPEC}}

        if method == "tools/call":
            tool_name = params.get("name", "")
            args = params.get("arguments") or {}
            fn = self._dispatch.get(tool_name)
            if not fn:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
                }
            try:
                res = fn(**args)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(res, indent=2, default=str)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Error executing {tool_name}: {exc}"}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def serve_stdio(self) -> None:
        """Runs the blocking JSON-RPC 2.0 stdio loop."""
        for line in sys.stdin:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
            except json.JSONDecodeError as exc:
                err_resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {exc}"},
                }
                sys.stdout.write(json.dumps(err_resp) + "\n")
                sys.stdout.flush()
                continue

            resp = self.handle_request(req)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def main() -> None:
    """Entrypoint for `ai-latex-mcp` / `python -m harness.mcp_server`."""
    import argparse

    parser = argparse.ArgumentParser(description="Antigravity & Cursor IDE MCP Harness Server")
    parser.add_argument("--workspace", default=".", help="Workspace root directory")
    parser.add_argument("--install", metavar="TARGET_DIR", help="Install Cursor & Antigravity IDE configs into TARGET_DIR")
    args = parser.parse_args()

    if args.install:
        from .installer import install_ide_harness
        installed = install_ide_harness(args.install)
        print(json.dumps(installed, indent=2))
        return

    server = MCPServer(workspace_root=args.workspace)
    server.serve_stdio()


if __name__ == "__main__":
    main()
