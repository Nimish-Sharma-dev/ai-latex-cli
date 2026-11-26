# IDE & Agent Harness (`src/harness/`)

- `engine.py` — `AntigravityHarness` programmatic Python SDK returning JSON-serializable results.
- `mcp_server.py` — Pure-Python JSON-RPC 2.0 stdio MCP server (`ai-latex-harness` / `ai-latex-mcp`) exposing 14 tools to Cursor, Antigravity, and MCP clients.
- `installer.py` — `install_ide_harness(target_workspace)` generates `.cursor/mcp.json`, `.cursor/rules/antigravity-harness.mdc`, and `.agent/skills/antigravity-project-harness/SKILL.md`.
