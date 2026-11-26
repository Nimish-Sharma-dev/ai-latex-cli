"""Antigravity & Cursor IDE Harness package."""

from .engine import AntigravityHarness
from .mcp_server import MCPServer, TOOLS_SPEC
from .installer import install_ide_harness

__all__ = [
    "AntigravityHarness",
    "MCPServer",
    "TOOLS_SPEC",
    "install_ide_harness",
]
