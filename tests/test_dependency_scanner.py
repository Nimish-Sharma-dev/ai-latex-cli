"""Unit tests for DependencyScanner."""

from pathlib import Path
from src.core.dependency_scanner import DependencyScanner


def test_scan_python_and_node_project(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("requests==2.19.0\npydantic>=2.7.0\nunpinned_pkg\n", encoding="utf-8")
    (tmp_path / "package.json").write_text('{"dependencies": {"lodash": "4.17.15"}}', encoding="utf-8")
    (tmp_path / "LICENSE").write_text("MIT License\nPermission is hereby granted, free of charge...", encoding="utf-8")

    scanner = DependencyScanner()
    res = scanner.scan(tmp_path)

    assert res["total_dependencies"] >= 4
    assert "python" in res["dependencies_by_ecosystem"]
    assert "node" in res["dependencies_by_ecosystem"]
    assert res["license"]["type"] == "MIT"
    assert len(res["vulnerabilities"]) >= 1
    assert any("unpinned_pkg" in u for u in res["unconstrained_versions"])


def test_generate_sbom(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("fastapi==0.110.0\n", encoding="utf-8")
    scanner = DependencyScanner()
    sbom = scanner.generate_sbom(tmp_path)
    assert "SPDX" in sbom
    assert "fastapi" in sbom
