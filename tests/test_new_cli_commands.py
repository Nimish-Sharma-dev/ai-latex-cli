"""CLI integration tests for new production commands."""

from pathlib import Path
from typer.testing import CliRunner
from src.cli.main import app

runner = CliRunner()


def test_cli_convert_and_lint(tmp_path: Path):
    md_file = tmp_path / "doc.md"
    md_file.write_text("# Sample\n\nHello **world**.", encoding="utf-8")
    tex_file = tmp_path / "doc.tex"

    res_conv = runner.invoke(app, ["convert", str(md_file), "--output", str(tex_file)])
    assert res_conv.exit_code == 0
    assert tex_file.exists()

    res_lint = runner.invoke(app, ["lint", str(tex_file), "--json"])
    assert res_lint.exit_code == 0
    assert '"is_valid": true' in res_lint.stdout.lower()


def test_cli_deps_and_complexity(tmp_path: Path):
    (tmp_path / "requirements.txt").write_text("pytest>=8.0.0\n", encoding="utf-8")
    (tmp_path / "app.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")

    res_deps = runner.invoke(app, ["deps", str(tmp_path), "--json"])
    assert res_deps.exit_code == 0
    assert "pytest" in res_deps.stdout

    res_comp = runner.invoke(app, ["complexity", str(tmp_path), "--json"])
    assert res_comp.exit_code == 0
    assert "quality_grade" in res_comp.stdout


def test_cli_export_and_render(tmp_path: Path):
    tex_file = tmp_path / "sample.tex"
    tex_file.write_text(r"\documentclass{article}\begin{document}\section{Hi}Text\end{document}", encoding="utf-8")
    html_out = tmp_path / "sample.html"

    res_exp = runner.invoke(app, ["export", str(tex_file), "--format", "html", "--output", str(html_out)])
    assert res_exp.exit_code == 0
    assert html_out.exists()

    tpl_file = tmp_path / "tpl.tex"
    tpl_file.write_text("Hello {{ name }}", encoding="utf-8")
    res_ren = runner.invoke(app, ["render", str(tpl_file), "--var", "name=World"])
    assert res_ren.exit_code == 0
    assert "Hello World" in res_ren.stdout
