"""
Antigravity Harness Engine: Programmatic IDE & Agent Harness exposing
prompt analysis, end-to-end deployable project building, AST auditing,
complexity & dependency scanning, 20+ LaTeX report formats, incremental
phase updates, linting, conversion, compilation, and multi-format export.
"""

from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from ..core.prompt_analyzer import PromptAnalyzer
    from ..core.project_coder import ProjectCoder
    from ..core.repo_auditor import RepoAuditor
    from ..core.complexity_analyzer import ComplexityAnalyzer
    from ..core.dependency_scanner import DependencyScanner
    from ..core.report_generator import ReportGenerator
    from ..core.incremental_updater import IncrementalReportUpdater
    from ..core.latex_linter import LaTeXLinter
    from ..core.markdown_converter import MarkdownConverter
    from ..core.export_manager import ExportManager
    from ..core.template_engine import TemplateEngine
    from ..core.compiler import LaTeXCompiler
    from ..core.format_catalog import FormatCatalog
    from ..core.registry_manager import RegistryManager
except ImportError:
    from core.prompt_analyzer import PromptAnalyzer
    from core.project_coder import ProjectCoder
    from core.repo_auditor import RepoAuditor
    from core.complexity_analyzer import ComplexityAnalyzer
    from core.dependency_scanner import DependencyScanner
    from core.report_generator import ReportGenerator
    from core.incremental_updater import IncrementalReportUpdater
    from core.latex_linter import LaTeXLinter
    from core.markdown_converter import MarkdownConverter
    from core.export_manager import ExportManager
    from core.template_engine import TemplateEngine
    from core.compiler import LaTeXCompiler
    from core.format_catalog import FormatCatalog
    from core.registry_manager import RegistryManager


class AntigravityHarness:
    """
    Unified IDE Harness for Cursor, Antigravity, and MCP-compatible agents.
    All methods accept plain Python primitives and return JSON-serializable dicts.
    """

    def __init__(self, workspace_root: str | Path = "."):
        self.workspace_root = Path(workspace_root).resolve()
        self.analyzer = PromptAnalyzer(self.workspace_root)
        self.registry = RegistryManager(self.workspace_root)

    def analyze_prompt(
        self,
        prompt: str,
        format_type: Optional[str] = None,
        headings: Optional[List[str]] = None,
        project_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Analyze a prompt to determine project type, report format, skills, and headings."""
        plan = self.analyzer.analyze(
            prompt,
            explicit_format=format_type,
            explicit_headings=headings,
            explicit_project_type=project_type,
        )
        return plan.to_dict()

    def build_project(
        self,
        prompt: str,
        target_dir: Optional[str] = None,
        format_type: Optional[str] = None,
        headings: Optional[List[str]] = None,
        multi_commit: bool = True,
        generate_report: bool = True,
        output_root: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        End-to-end project builder: analyzes prompt, scaffolds deployable repo
        (DB, API, traffic middleware, ML, frontend, Android Gradle, Docker, tests),
        creates staged Git commits, and optionally generates the LaTeX report.
        """
        out_base = Path(output_root).resolve() if output_root else self.workspace_root
        plan = self.analyzer.analyze(prompt, explicit_format=format_type, explicit_headings=headings)
        coder = ProjectCoder(output_root=out_base)
        code_res = coder.code_project(
            prompt=prompt,
            target_dir_name=target_dir,
            analysis=plan,
            git_init=True,
            multi_commit=multi_commit,
        )

        result: Dict[str, Any] = {"analysis": plan.to_dict(), "project": code_res}

        if generate_report:
            report_gen = ReportGenerator(output_root=out_base / "outputs")
            rep_res = report_gen.generate_report(
                repo_path=code_res["project_dir"],
                format_type=plan.report_format,
                headings=headings,
            )
            result["report"] = rep_res

        return result

    def audit_repository(self, repo_path: str = ".") -> Dict[str, Any]:
        """Run AST repository audit on a local codebase."""
        return RepoAuditor(repo_path).audit()

    def analyze_complexity(self, repo_path: str = ".") -> Dict[str, Any]:
        """Compute cyclomatic/cognitive complexity, Halstead metrics, duplication, and grade."""
        return ComplexityAnalyzer().analyze(repo_path)

    def scan_dependencies(self, repo_path: str = ".", include_sbom: bool = False) -> Dict[str, Any]:
        """Scan multi-ecosystem dependencies, licenses, vulnerabilities, and optional SBOM."""
        scanner = DependencyScanner()
        res = scanner.scan(repo_path)
        if include_sbom:
            res["sbom"] = scanner.generate_sbom(repo_path)
        return res

    def generate_report(
        self,
        repo_path: str = ".",
        format_type: str = "ieee",
        headings: Optional[List[str]] = None,
        author_name: str = "Engineering Research Team",
        institution: str = "Department of Computer Science and Engineering",
        author_email: str = "contact@project-research.org",
        output_root: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate a LaTeX report in any of the 20+ formats, optionally restricted to custom headings."""
        out_dir = Path(output_root).resolve() if output_root else (self.workspace_root / "outputs")
        gen = ReportGenerator(output_root=out_dir)
        return gen.generate_report(
            repo_path=repo_path,
            format_type=format_type,
            author_name=author_name,
            institution=institution,
            author_email=author_email,
            headings=headings,
        )

    def update_report_phase(
        self,
        tex_path: str,
        phase: str,
        summary_text: str,
        papers: Optional[List[str]] = None,
        section_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Incrementally update an existing LaTeX report and references.bib after a project phase."""
        tex_p = Path(tex_path).resolve()
        updater = IncrementalReportUpdater(tex_p.parent)
        return updater.update_phase(
            tex_path=tex_p,
            phase=phase,
            summary_text=summary_text,
            papers=papers,
            section_override=section_override,
        )

    def lint_latex(self, tex_path: str) -> Dict[str, Any]:
        """Statically lint a .tex file and return structured errors, warnings, and score."""
        report = LaTeXLinter(tex_path).lint()
        return {
            "is_valid": report.is_valid,
            "score": report.score,
            "summary": report.summary,
            "errors": [{"rule": i.rule, "message": i.message, "line": i.line, "suggestion": i.suggestion} for i in report.errors],
            "warnings": [{"rule": i.rule, "message": i.message, "line": i.line, "suggestion": i.suggestion} for i in report.warnings],
            "info": [{"rule": i.rule, "message": i.message, "line": i.line, "suggestion": i.suggestion} for i in report.info],
        }

    def convert_markdown(self, markdown_text: str, full_document: bool = True) -> Dict[str, Any]:
        """Convert Markdown text to LaTeX without Pandoc."""
        conv = MarkdownConverter()
        latex = conv.convert(markdown_text) if full_document else conv.convert_fragment(markdown_text)
        return {"latex": latex, "full_document": full_document}

    def export_project(self, target_path: str, export_format: str = "html", output_path: Optional[str] = None) -> Dict[str, Any]:
        """Export a LaTeX file or directory to html, text, docx, overleaf, archive, or manifest."""
        t = Path(target_path).resolve()
        proj_dir = t if t.is_dir() else t.parent
        mgr = ExportManager(proj_dir)
        out_p = Path(output_path).resolve() if output_path else None
        fmt = export_format.lower().strip()

        if fmt == "html":
            res = mgr.export_html(t, out_p)
        elif fmt in ("text", "txt"):
            res = mgr.export_text(t, out_p)
        elif fmt == "docx":
            res = mgr.export_docx_scaffold(t, out_p)
        elif fmt == "overleaf":
            res = mgr.export_overleaf(out_p)
        elif fmt == "archive":
            res = mgr.export_archive(out_p)
        elif fmt == "manifest":
            res = mgr.generate_manifest(out_p)
        else:
            raise ValueError(f"Unsupported export format: {export_format}")

        return {"format": fmt, "output_path": str(res)}

    def compile_latex(self, tex_path: str, compiler: str = "pdflatex", clean: bool = False) -> Dict[str, Any]:
        """Compile a .tex file to PDF (or generate Overleaf bundle if compiler unavailable)."""
        return LaTeXCompiler(preferred_compiler=compiler).compile(tex_path, compiler=compiler, clean=clean)

    def render_template(self, template_string: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Render a Jinja2-like LaTeX template string with context variables."""
        engine = TemplateEngine(template_dirs=[self.workspace_root / "templates"])
        return {"rendered": engine.render_string(template_string, context)}

    def list_formats(self) -> Dict[str, Any]:
        """List all 20+ built-in academic and technical report formats and reference repos."""
        return {
            "formats": [f.to_dict() for f in FormatCatalog.list_formats()],
            "reference_repos": FormatCatalog.get_reference_repos(),
        }

    def manage_registry(
        self,
        action: str,
        kind: str = "skill",
        name: Optional[str] = None,
        source_or_command: Optional[str] = None,
        description: str = "",
        instruction: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List, add, or learn skills, harnesses, and custom LaTeX formats in .latex_ai/registry.json."""
        act = action.lower().strip()
        if act == "learn" and instruction:
            return self.registry.learn(instruction)
        if act == "list":
            if kind == "skill":
                return {"skills": self.registry.list_skills()}
            if kind == "harness":
                return {"harnesses": self.registry.list_harnesses()}
            if kind == "format":
                return {"formats": self.registry.list_formats()}
            return {
                "skills": self.registry.list_skills(),
                "harnesses": self.registry.list_harnesses(),
                "formats": self.registry.list_formats(),
            }
        if act == "add" and name:
            if kind == "skill":
                return self.registry.register_skill(name, source_or_command or "", description)
            if kind == "harness":
                return self.registry.register_harness(name, source_or_command or "pytest", description)
            if kind == "format":
                return self.registry.register_format(name, description or f"Custom format {name}")
        raise ValueError(f"Invalid registry action '{action}' or missing parameters.")
