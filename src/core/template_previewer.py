"""
Template Previewer — Generates preview metadata and structure summaries
for LaTeX templates, showing sections, packages, and document class details.
"""

import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TemplatePreview:
    """Preview metadata for a LaTeX template."""
    template_name: str
    document_class: str = "article"
    class_options: list = field(default_factory=list)
    packages: list = field(default_factory=list)
    sections: list = field(default_factory=list)
    has_bibliography: bool = False
    has_toc: bool = False
    has_abstract: bool = False
    has_appendix: bool = False
    placeholder_count: int = 0
    estimated_pages: int = 1
    column_mode: str = "onecolumn"
    font_size: str = "10pt"

    @property
    def summary(self) -> str:
        return (
            f"Class: {self.document_class} [{', '.join(self.class_options)}] | "
            f"{len(self.packages)} packages | "
            f"{len(self.sections)} sections | "
            f"{self.column_mode} | {self.font_size}"
        )


class TemplatePreviewer:
    """Generates structural previews for LaTeX templates."""

    def preview(self, template_path: Path) -> TemplatePreview:
        """Generate a preview of a LaTeX template."""
        path = Path(template_path)
        preview = TemplatePreview(template_name=path.stem)

        if not path.exists():
            return preview

        text = path.read_text(encoding="utf-8", errors="replace")
        return self.preview_text(text, path.stem)

    def preview_text(self, tex_text: str, name: str = "template") -> TemplatePreview:
        """Generate a preview from a LaTeX string."""
        preview = TemplatePreview(template_name=name)

        cls_match = re.search(r"\\documentclass(?:\[([^\]]*)\])?\{(\w+)\}", tex_text)
        if cls_match:
            opts = cls_match.group(1) or ""
            preview.document_class = cls_match.group(2)
            preview.class_options = [o.strip() for o in opts.split(",") if o.strip()]

            for opt in preview.class_options:
                if opt.endswith("pt"):
                    preview.font_size = opt
                if opt == "twocolumn":
                    preview.column_mode = "twocolumn"

        for m in re.finditer(r"\\usepackage(?:\[([^\]]*)\])?\{([^}]+)\}", tex_text):
            pkg = m.group(2).strip()
            preview.packages.append(pkg)

        for m in re.finditer(r"\\(?:section|chapter)\{([^}]+)\}", tex_text):
            preview.sections.append(m.group(1).strip())

        preview.has_bibliography = bool(re.search(r"\\bibliography\{|\\printbibliography|\\begin\{thebibliography\}", tex_text))
        preview.has_toc = bool(re.search(r"\\tableofcontents", tex_text))
        preview.has_abstract = bool(re.search(r"\\begin\{abstract\}", tex_text))
        preview.has_appendix = bool(re.search(r"\\appendix|\\begin\{appendices\}", tex_text))

        preview.placeholder_count = len(re.findall(r"\{\{[^}]+\}\}|<<[^>]+>>|YOUR_|PLACEHOLDER|TODO", tex_text, re.IGNORECASE))

        return preview

    def preview_all(self, template_dir: Path) -> list:
        """Preview all templates in a directory."""
        results = []
        path = Path(template_dir)
        if not path.is_dir():
            return results
        for tex_file in sorted(path.glob("*.tex")):
            results.append(self.preview(tex_file))
        return results

    def compare_templates(self, path_a: Path, path_b: Path) -> dict:
        """Compare two templates and show differences."""
        a = self.preview(path_a)
        b = self.preview(path_b)

        pkgs_a = set(a.packages)
        pkgs_b = set(b.packages)

        return {
            "template_a": a.template_name,
            "template_b": b.template_name,
            "class_a": a.document_class,
            "class_b": b.document_class,
            "packages_only_a": sorted(pkgs_a - pkgs_b),
            "packages_only_b": sorted(pkgs_b - pkgs_a),
            "packages_common": sorted(pkgs_a & pkgs_b),
            "sections_a": a.sections,
            "sections_b": b.sections,
        }
