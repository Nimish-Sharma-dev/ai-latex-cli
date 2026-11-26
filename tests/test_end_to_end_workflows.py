"""Unit & integration tests for FormatCatalog, PromptAnalyzer, ProjectCoder, GitManager, and IncrementalReportUpdater."""

import subprocess
from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app
from src.core.format_catalog import FormatCatalog
from src.core.prompt_analyzer import PromptAnalyzer
from src.core.project_coder import ProjectCoder
from src.core.report_generator import ReportGenerator
from src.core.incremental_updater import IncrementalReportUpdater

runner = CliRunner()


def test_format_catalog_has_at_least_20_formats_and_templates():
    formats = FormatCatalog.list_formats()
    assert len(formats) >= 20
    templates_dir = Path("templates")
    for spec in formats:
        assert (templates_dir / spec.template_file).exists(), f"Missing template: {spec.template_file}"


def test_prompt_analyzer_detects_types_formats_and_headings():
    analyzer = PromptAnalyzer()

    p1 = analyzer.analyze("Build an Android Kotlin ECG monitor app with video format report")
    assert p1.project_type == "mobile_android"
    assert p1.include_android_gradle is True
    assert p1.report_format == "video_article"

    p2 = analyzer.analyze(
        "Build a fullstack ML fraud detection dashboard with database",
        explicit_headings=["Introduction", "Proposed Methodology", "Results"],
    )
    assert p2.include_database is True
    assert p2.include_api is True
    assert p2.include_frontend is True
    assert p2.include_ml is True
    assert p2.headings == ["Introduction", "Proposed Methodology", "Results"]


def test_project_coder_fullstack_and_multicommit(tmp_path: Path):
    coder = ProjectCoder(output_root=tmp_path)
    res = coder.code_project(
        "Build a fullstack ML analytics portal with database and API",
        target_dir_name="demo-portal",
        git_init=True,
        multi_commit=True,
    )
    proj = Path(res["project_dir"])
    assert (proj / "sql" / "schema.sql").exists()
    assert (proj / "src" / "database.py").exists()
    assert (proj / "src" / "middleware.py").exists()
    assert (proj / "src" / "ml_pipeline.py").exists()
    assert (proj / "frontend" / "index.html").exists()
    assert (proj / "Dockerfile").exists()
    assert len(res["commits_created"]) >= 3

    git_log = subprocess.run(["git", "log", "--oneline"], cwd=str(proj), capture_output=True, text=True)
    assert git_log.returncode == 0
    assert len(git_log.stdout.strip().splitlines()) >= 3


def test_project_coder_android_gradle(tmp_path: Path):
    coder = ProjectCoder(output_root=tmp_path)
    res = coder.code_project("Create an Android mobile app for heart rate tracking", target_dir_name="hr-android")
    proj = Path(res["project_dir"])
    assert (proj / "settings.gradle.kts").exists()
    assert (proj / "app" / "build.gradle.kts").exists()
    assert (proj / "app" / "src" / "main" / "AndroidManifest.xml").exists()
    assert (proj / "app" / "src" / "main" / "java" / "com" / "antigravity" / "app" / "MainActivity.kt").exists()


def test_report_with_custom_headings_and_incremental_update(tmp_path: Path):
    sample_repo = tmp_path / "sample_repo"
    sample_repo.mkdir()
    (sample_repo / "app.py").write_text("def hello():\n    return 'world'\n", encoding="utf-8")

    gen = ReportGenerator(output_root=tmp_path / "outputs")
    res = gen.generate_report(
        repo_path=sample_repo,
        format_type="ieee_journal",
        headings=["Introduction", "Literature Survey", "Conclusion"],
    )
    tex_path = Path(res["tex_path"])
    tex_content = tex_path.read_text(encoding="utf-8")
    assert r"\section{Introduction}" in tex_content
    assert r"\section{Literature Survey}" in tex_content
    assert r"\section{Conclusion}" in tex_content
    assert r"\section{Discussion}" not in tex_content

    updater = IncrementalReportUpdater(tex_path.parent)
    upd = updater.update_phase(
        tex_path,
        phase="survey",
        summary_text="Reviewed 12 transformer papers on clinical NLP.",
        papers=["Attention Is All You Need", "ClinicalBERT Pretraining"],
    )
    assert "survey" in upd["phases_completed"]
    assert len(upd["papers_added"]) == 2
    assert "Phase Update: Survey" in tex_path.read_text(encoding="utf-8")
    assert "ClinicalBERT Pretraining" in (tex_path.parent / "references.bib").read_text(encoding="utf-8")


def test_cli_analyze_catalog_and_update_report(tmp_path: Path):
    res_cat = runner.invoke(app, ["catalog"])
    assert res_cat.exit_code == 0
    assert "video_article" in res_cat.stdout

    res_an = runner.invoke(app, ["analyze", "Build an ML API with Springer LNCS report", "--json"])
    assert res_an.exit_code == 0
    assert "springer-lncs" in res_an.stdout

    tex = tmp_path / "paper.tex"
    tex.write_text(r"\documentclass{article}\begin{document}\section{Literature Survey}Init.\end{document}", encoding="utf-8")
    res_upd = runner.invoke(app, ["update-report", str(tex), "--phase", "survey", "--summary", "Survey complete", "--papers", "Paper One"])
    assert res_upd.exit_code == 0
    assert "Survey complete" in tex.read_text(encoding="utf-8")
