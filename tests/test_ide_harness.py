"""Tests for AntigravityHarness SDK, MCPServer JSON-RPC protocol, and IDE workspace installer."""

import json
from pathlib import Path

from src.harness.engine import AntigravityHarness
from src.harness.mcp_server import MCPServer
from src.harness.installer import install_ide_harness


def test_harness_end_to_end(tmp_path: Path):
    harness = AntigravityHarness(workspace_root=tmp_path)

    analysis = harness.analyze_prompt("Build a fullstack ML API with IEEE journal report")
    assert analysis["report_format"] == "ieee_journal"
    assert analysis["include_database"] is True

    built = harness.build_project(
        prompt="Build an ML API service with database",
        target_dir="svc-demo",
        format_type="ieee",
        headings=["Introduction", "Proposed Methodology", "Conclusion"],
        multi_commit=True,
        generate_report=True,
        output_root=str(tmp_path),
    )
    assert Path(built["project"]["project_dir"]).exists()
    assert len(built["project"]["commits_created"]) >= 3
    tex_path = Path(built["report"]["tex_path"])
    assert tex_path.exists()

    upd = harness.update_report_phase(
        tex_path=str(tex_path),
        phase="survey",
        summary_text="Completed survey of 8 papers.",
        papers=["Paper A", "Paper B"],
    )
    assert "survey" in upd["phases_completed"]

    lint_res = harness.lint_latex(str(tex_path))
    assert "score" in lint_res

    exp_res = harness.export_project(str(tex_path), export_format="html")
    assert Path(exp_res["output_path"]).exists()


def test_mcp_server_jsonrpc_protocol(tmp_path: Path):
    server = MCPServer(workspace_root=str(tmp_path))

    init_resp = server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert init_resp["result"]["serverInfo"]["name"] == "ai-latex-harness"

    list_resp = server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    tool_names = [t["name"] for t in list_resp["result"]["tools"]]
    assert "analyze_prompt" in tool_names
    assert "build_project" in tool_names
    assert "generate_report" in tool_names
    assert "update_report_phase" in tool_names

    call_resp = server.handle_request({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "analyze_prompt",
            "arguments": {"prompt": "Android Kotlin app with video format report"},
        },
    })
    assert call_resp["result"]["isError"] is False
    payload = json.loads(call_resp["result"]["content"][0]["text"])
    assert payload["project_type"] == "mobile_android"
    assert payload["report_format"] == "video_article"


def test_install_ide_harness(tmp_path: Path):
    res = install_ide_harness(tmp_path)
    assert (tmp_path / ".cursor" / "mcp.json").exists()
    assert (tmp_path / ".cursor" / "rules" / "antigravity-harness.mdc").exists()
    assert (tmp_path / ".agent" / "skills" / "antigravity-project-harness" / "SKILL.md").exists()
    assert res["mcp_server_name"] == "ai-latex-harness"
