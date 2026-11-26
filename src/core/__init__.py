"""Core modules package."""
from .fs_manager import FileSystemManager
from .compiler import LaTeXCompiler
from .repo_auditor import RepoAuditor
from .figure_generator import FigureGenerator
from .citation_manager import CitationManager
from .project_coder import ProjectCoder
from .report_generator import ReportGenerator
from .registry_manager import RegistryManager
from .markdown_converter import MarkdownConverter, markdown_to_latex
from .dependency_scanner import DependencyScanner
from .complexity_analyzer import ComplexityAnalyzer
from .latex_linter import LaTeXLinter, LintReport, LintIssue, lint_tex_file
from .template_engine import TemplateEngine, render_template
from .export_manager import ExportManager
from .format_catalog import FormatCatalog, PaperFormatSpec, FORMAT_CATALOG
from .prompt_analyzer import PromptAnalyzer, PromptAnalysis
from .git_manager import GitManager
from .incremental_updater import IncrementalReportUpdater

__all__ = [
    "FileSystemManager",
    "LaTeXCompiler",
    "RepoAuditor",
    "FigureGenerator",
    "CitationManager",
    "ProjectCoder",
    "ReportGenerator",
    "RegistryManager",
    "MarkdownConverter",
    "markdown_to_latex",
    "DependencyScanner",
    "ComplexityAnalyzer",
    "LaTeXLinter",
    "LintReport",
    "LintIssue",
    "lint_tex_file",
    "TemplateEngine",
    "render_template",
    "ExportManager",
    "FormatCatalog",
    "PaperFormatSpec",
    "FORMAT_CATALOG",
    "PromptAnalyzer",
    "PromptAnalysis",
    "GitManager",
    "IncrementalReportUpdater",
]
