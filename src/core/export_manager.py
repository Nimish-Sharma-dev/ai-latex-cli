"""
Export Manager: Multi-format export and packaging for LaTeX projects.

Supports Overleaf bundles, HTML export, plain text, DOCX scaffolding (valid OOXML),
project archives (.tar.gz), and manifest generation (SHA-256 checksums).

All exports use stdlib only — no pandoc, no python-docx, no third-party libraries.
"""

import hashlib
import json
import os
import re
import tarfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from xml.etree.ElementTree import Element, SubElement, tostring


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_text(path: Path) -> str:
    """Read file content, trying UTF-8 first then Latin-1 as fallback."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")


def _sha256(path: Path) -> str:
    """Return hex SHA-256 digest for a file."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _classify_file(rel: str) -> str:
    """Classify a file into a role string for manifest generation."""
    lower = rel.lower()
    if lower.endswith((".tex",)):
        return "source"
    if lower.endswith((".bib",)):
        return "bibliography"
    if lower.endswith((".png", ".jpg", ".jpeg", ".gif", ".svg", ".pdf", ".eps")):
        return "figure"
    if lower.endswith((".pdf",)) and "output" in lower:
        return "output"
    if lower.endswith((".sty", ".cls", ".bst")):
        return "style"
    if lower.endswith((".log", ".aux", ".bbl", ".blg", ".toc", ".out", ".fls", ".fdb_latexmk")):
        return "auxiliary"
    return "other"


# ---------------------------------------------------------------------------
# LaTeX → HTML helpers
# ---------------------------------------------------------------------------

_MATHJAX_CDN = (
    '<script id="MathJax-script" async '
    'src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>'
)

_HTML_CSS = """\
body{max-width:48em;margin:2em auto;padding:0 1em;font-family:Georgia,serif;line-height:1.6;color:#222}
h1,h2,h3,h4{margin-top:1.4em}
pre,code{font-family:'Courier New',monospace;background:#f5f5f5;padding:2px 4px;border-radius:3px}
pre{padding:1em;overflow-x:auto}
table{border-collapse:collapse;margin:1em 0}
th,td{border:1px solid #ccc;padding:6px 12px;text-align:left}
th{background:#f0f0f0}
img{max-width:100%;height:auto}
blockquote{border-left:4px solid #ccc;margin:1em 0;padding:0.5em 1em;color:#555}
a{color:#1a0dab}
.math{font-style:normal}
"""


def _html_escape(text: str) -> str:
    """Escape &, <, > for HTML (but not inside already-converted tags)."""
    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")
    return text


# ---------------------------------------------------------------------------
# OOXML (DOCX) constants
# ---------------------------------------------------------------------------

_WNAMESPACE = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_RNAMESPACE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
_WPREFIX = "w"

_CONTENT_TYPES_XML = """\
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml"
    ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>
"""

_ROOT_RELS_XML = """\
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1"
    Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
    Target="word/document.xml"/>
</Relationships>
"""

_WORD_RELS_XML = """\
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
</Relationships>
"""


# ---------------------------------------------------------------------------
# ExportManager
# ---------------------------------------------------------------------------

class ExportManager:
    """Handles multi-format export and packaging of LaTeX projects.

    Supported exports:
        - Overleaf bundle (ZIP with inlined \\input/\\include)
        - HTML (basic LaTeX → HTML with MathJax)
        - Plain text (LaTeX → readable ASCII)
        - DOCX scaffold (valid Office Open XML)
        - Project archive (.tar.gz)
        - Manifest (SHA-256 file listing)

    All methods are pure-stdlib; no external binaries or third-party packages
    are required.
    """

    def __init__(self, project_dir: str | Path):
        """Initialise the export manager for a project directory.

        Args:
            project_dir: Root directory of the LaTeX project.

        Raises:
            FileNotFoundError: If *project_dir* does not exist.
        """
        self.project_dir = Path(project_dir).resolve()
        if not self.project_dir.is_dir():
            raise FileNotFoundError(f"Project directory not found: {self.project_dir}")

    # ------------------------------------------------------------------
    # 1. Overleaf Bundle
    # ------------------------------------------------------------------

    def export_overleaf(self, output_path: Path | None = None) -> Path:
        """Create an Overleaf-ready ZIP bundle.

        All ``\\input{}`` and ``\\include{}`` directives in ``.tex`` files are
        inlined into a single ``main.tex``.  The bundle also contains all
        ``.bib`` files, the ``figures/`` directory, and a ``latexmkrc`` config.

        Args:
            output_path: Destination ZIP path.  Defaults to
                ``<project_dir>/export/overleaf_bundle.zip``.

        Returns:
            Path to the created ZIP file.
        """
        if output_path is None:
            output_path = self.project_dir / "export" / "overleaf_bundle.zip"
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Find the main tex file (prefer main.tex, else first .tex found)
        main_tex = self._find_main_tex()
        inlined = self._inline_inputs(main_tex)

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # Write inlined main.tex
            zf.writestr("main.tex", inlined)

            # Add all .bib files
            for bib in self.project_dir.rglob("*.bib"):
                arcname = bib.relative_to(self.project_dir).as_posix()
                zf.write(bib, arcname)

            # Add figures/ directory
            figures_dir = self.project_dir / "figures"
            if figures_dir.is_dir():
                for fig in figures_dir.rglob("*"):
                    if fig.is_file():
                        arcname = fig.relative_to(self.project_dir).as_posix()
                        zf.write(fig, arcname)

            # Add latexmkrc
            latexmkrc_content = (
                "# latexmkrc — generated by ai-latex-cli ExportManager\n"
                "$pdflatex = 'pdflatex -interaction=nonstopmode -synctex=1 %O %S';\n"
                "$pdf_mode = 1;\n"
                "$bibtex_use = 2;\n"
                "$clean_ext = 'synctex.gz';\n"
            )
            zf.writestr("latexmkrc", latexmkrc_content)

        return output_path

    # ------------------------------------------------------------------
    # 2. HTML Export
    # ------------------------------------------------------------------

    def export_html(self, tex_path: str | Path, output_path: Path | None = None) -> Path:
        """Convert a LaTeX document to a self-contained HTML5 page.

        Parsing covers sections, basic inline formatting, lists, images,
        hyperlinks, tables, and math (preserved for MathJax rendering).

        Args:
            tex_path: Path to the ``.tex`` file to convert.
            output_path: Destination HTML path.  Defaults to the same
                basename with ``.html`` extension in ``<project_dir>/export/``.

        Returns:
            Path to the generated HTML file.
        """
        tex_path = Path(tex_path).resolve()
        if not tex_path.exists():
            raise FileNotFoundError(f"TeX file not found: {tex_path}")

        if output_path is None:
            output_path = self.project_dir / "export" / (tex_path.stem + ".html")
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        raw = _read_text(tex_path)
        body_html = self._latex_to_html(raw)

        # Try to extract title
        title_match = re.search(r"\\title\{([^}]*)\}", raw)
        title = title_match.group(1) if title_match else tex_path.stem

        html = (
            "<!DOCTYPE html>\n"
            '<html lang="en">\n<head>\n'
            '<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f"<title>{_html_escape(title)}</title>\n"
            f"<style>\n{_HTML_CSS}</style>\n"
            f"{_MATHJAX_CDN}\n"
            "</head>\n<body>\n"
            f"{body_html}\n"
            "</body>\n</html>\n"
        )

        output_path.write_text(html, encoding="utf-8")
        return output_path

    # ------------------------------------------------------------------
    # 3. Plain Text Export
    # ------------------------------------------------------------------

    def export_text(self, tex_path: str | Path, output_path: Path | None = None) -> Path:
        """Strip LaTeX markup and produce clean readable plain text.

        Args:
            tex_path: Path to the ``.tex`` file to convert.
            output_path: Destination text path.  Defaults to
                ``<project_dir>/export/<stem>.txt``.

        Returns:
            Path to the generated text file.
        """
        tex_path = Path(tex_path).resolve()
        if not tex_path.exists():
            raise FileNotFoundError(f"TeX file not found: {tex_path}")

        if output_path is None:
            output_path = self.project_dir / "export" / (tex_path.stem + ".txt")
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        raw = _read_text(tex_path)
        text = self._latex_to_text(raw)

        output_path.write_text(text, encoding="utf-8")
        return output_path

    # ------------------------------------------------------------------
    # 4. DOCX Scaffolding
    # ------------------------------------------------------------------

    def export_docx_scaffold(self, tex_path: str | Path, output_path: Path | None = None) -> Path:
        """Generate a minimal but valid ``.docx`` file from a LaTeX source.

        The resulting file is an Office Open XML package (ZIP) containing
        ``[Content_Types].xml``, ``_rels/.rels``, ``word/_rels/document.xml.rels``,
        and ``word/document.xml``.  Sections map to Word heading styles, and
        bold / italic inline formatting is preserved.

        Args:
            tex_path: Path to the ``.tex`` file to convert.
            output_path: Destination ``.docx`` path.  Defaults to
                ``<project_dir>/export/<stem>.docx``.

        Returns:
            Path to the generated ``.docx`` file.
        """
        tex_path = Path(tex_path).resolve()
        if not tex_path.exists():
            raise FileNotFoundError(f"TeX file not found: {tex_path}")

        if output_path is None:
            output_path = self.project_dir / "export" / (tex_path.stem + ".docx")
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        raw = _read_text(tex_path)
        document_xml = self._build_docx_document_xml(raw)

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", _CONTENT_TYPES_XML.strip())
            zf.writestr("_rels/.rels", _ROOT_RELS_XML.strip())
            zf.writestr("word/_rels/document.xml.rels", _WORD_RELS_XML.strip())
            zf.writestr("word/document.xml", document_xml)

        return output_path

    # ------------------------------------------------------------------
    # 5. Project Archive
    # ------------------------------------------------------------------

    def export_archive(self, output_path: Path | None = None) -> Path:
        """Create a ``.tar.gz`` archive of the entire project directory.

        The archive preserves the directory structure relative to the project
        root.  Build artefacts in ``export/`` are excluded.

        Args:
            output_path: Destination archive path.  Defaults to
                ``<project_dir>/export/<dirname>.tar.gz``.

        Returns:
            Path to the created archive.
        """
        if output_path is None:
            output_path = self.project_dir / "export" / (self.project_dir.name + ".tar.gz")
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with tarfile.open(output_path, "w:gz") as tar:
            for item in sorted(self.project_dir.rglob("*")):
                if item.is_file():
                    rel = item.relative_to(self.project_dir)
                    # Skip the export directory itself to avoid recursion
                    if rel.parts and rel.parts[0] == "export":
                        continue
                    tar.add(item, arcname=rel.as_posix())

        return output_path

    # ------------------------------------------------------------------
    # 6. Manifest Generator
    # ------------------------------------------------------------------

    def generate_manifest(self, output_path: Path | None = None) -> Path:
        """Generate a ``MANIFEST.json`` listing every file in the project.

        Each entry contains the relative path, size in bytes, SHA-256
        checksum, and an inferred role (source, figure, bibliography,
        output, style, auxiliary, other).

        Args:
            output_path: Destination manifest path.  Defaults to
                ``<project_dir>/MANIFEST.json``.

        Returns:
            Path to the generated manifest file.
        """
        if output_path is None:
            output_path = self.project_dir / "MANIFEST.json"
        output_path = Path(output_path).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        entries: List[Dict[str, Any]] = []
        for item in sorted(self.project_dir.rglob("*")):
            if item.is_file():
                rel = item.relative_to(self.project_dir).as_posix()
                entries.append({
                    "path": rel,
                    "size_bytes": item.stat().st_size,
                    "sha256": _sha256(item),
                    "role": _classify_file(rel),
                })

        manifest = {
            "project": self.project_dir.name,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "total_files": len(entries),
            "files": entries,
        }

        output_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        return output_path

    # ==================================================================
    # Private helpers
    # ==================================================================

    # --- Overleaf helpers ----------------------------------------------

    def _find_main_tex(self) -> Path:
        """Locate the main .tex file in the project directory.

        Prefers ``main.tex`` at the root; falls back to the first ``.tex``
        file containing ``\\begin{document}``, then to the first ``.tex``
        file found alphabetically.

        Raises:
            FileNotFoundError: If no ``.tex`` file exists in the project.
        """
        candidate = self.project_dir / "main.tex"
        if candidate.exists():
            return candidate

        tex_files = sorted(self.project_dir.rglob("*.tex"))
        if not tex_files:
            raise FileNotFoundError("No .tex files found in project directory")

        # Prefer one with \begin{document}
        for tf in tex_files:
            content = _read_text(tf)
            if r"\begin{document}" in content:
                return tf

        return tex_files[0]

    def _inline_inputs(self, tex_path: Path) -> str:
        """Recursively inline ``\\input{}`` and ``\\include{}`` references.

        Args:
            tex_path: Root ``.tex`` file.

        Returns:
            The fully-inlined LaTeX source as a string.
        """
        content = _read_text(tex_path)
        base_dir = tex_path.parent

        def _resolve(match: re.Match) -> str:
            ref = match.group(1)
            # \include does not take .tex extension; \input may or may not
            ref_path = base_dir / ref
            if not ref_path.suffix:
                ref_path = ref_path.with_suffix(".tex")
            if ref_path.exists():
                return _read_text(ref_path)
            return match.group(0)  # leave unresolved if file missing

        # Process \input{...} and \include{...} (non-greedy brace match)
        pattern = re.compile(r"\\(?:input|include)\{([^}]+)\}")
        # Iterate to handle nested includes (up to 10 levels deep)
        for _ in range(10):
            new_content = pattern.sub(_resolve, content)
            if new_content == content:
                break
            content = new_content

        return content

    # --- LaTeX → HTML helpers ------------------------------------------

    def _latex_to_html(self, latex: str) -> str:
        """Convert LaTeX source to HTML body content.

        This is a best-effort conversion; it handles the most common
        constructs but does not aim to be a full LaTeX parser.
        """
        # Extract body between \begin{document} ... \end{document}
        body_match = re.search(
            r"\\begin\{document\}(.*?)\\end\{document\}", latex, re.DOTALL
        )
        text = body_match.group(1) if body_match else latex

        # Remove common preamble commands that may remain
        text = re.sub(r"\\(?:maketitle|tableofcontents|clearpage|newpage)\b", "", text)

        # --- Protect math before escaping ---
        math_store: List[str] = []

        def _store_math(m: re.Match) -> str:
            idx = len(math_store)
            math_store.append(m.group(0))
            return f"\x00MATH{idx}\x00"

        # Display math: \[ ... \] and equation environments
        text = re.sub(r"\\\[.*?\\\]", _store_math, text, flags=re.DOTALL)
        text = re.sub(
            r"\\begin\{(?:equation|align|gather|multline)\*?\}.*?"
            r"\\end\{(?:equation|align|gather|multline)\*?\}",
            _store_math, text, flags=re.DOTALL,
        )
        # $$ ... $$
        text = re.sub(r"\$\$.+?\$\$", _store_math, text, flags=re.DOTALL)
        # Inline math $ ... $ (not escaped \$)
        text = re.sub(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", _store_math, text)

        # HTML-escape the remaining text
        text = _html_escape(text)

        # --- Structural conversions ---

        # Title / author / date
        title_m = re.search(r"\\title\{([^}]*)\}", text)
        if title_m:
            text = text.replace(title_m.group(0), f"<h1>{title_m.group(1)}</h1>")
        author_m = re.search(r"\\author\{([^}]*)\}", text)
        if author_m:
            text = text.replace(author_m.group(0), f'<p class="author">{author_m.group(1)}</p>')
        text = re.sub(r"\\date\{[^}]*\}", "", text)

        # Sections
        text = re.sub(r"\\section\*?\{([^}]*)\}", r"<h2>\1</h2>", text)
        text = re.sub(r"\\subsection\*?\{([^}]*)\}", r"<h3>\1</h3>", text)
        text = re.sub(r"\\subsubsection\*?\{([^}]*)\}", r"<h4>\1</h4>", text)
        text = re.sub(r"\\paragraph\*?\{([^}]*)\}", r"<h5>\1</h5>", text)

        # Inline formatting
        text = re.sub(r"\\textbf\{([^}]*)\}", r"<strong>\1</strong>", text)
        text = re.sub(r"\\textit\{([^}]*)\}", r"<em>\1</em>", text)
        text = re.sub(r"\\emph\{([^}]*)\}", r"<em>\1</em>", text)
        text = re.sub(r"\\texttt\{([^}]*)\}", r"<code>\1</code>", text)
        text = re.sub(r"\\underline\{([^}]*)\}", r"<u>\1</u>", text)

        # Hyperlinks
        text = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r'<a href="\1">\2</a>', text)
        text = re.sub(r"\\url\{([^}]*)\}", r'<a href="\1">\1</a>', text)

        # Images
        text = re.sub(
            r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}",
            r'<img src="\1" alt="figure">',
            text,
        )

        # Figures (strip the environment, keep content)
        text = re.sub(r"\\begin\{figure\}\*?(?:\[[^\]]*\])?", '<div class="figure">', text)
        text = re.sub(r"\\end\{figure\}\*?", "</div>", text)
        text = re.sub(r"\\caption\{([^}]*)\}", r'<p class="caption">\1</p>', text)
        text = re.sub(r"\\label\{[^}]*\}", "", text)
        text = re.sub(r"\\centering", "", text)

        # Tables — convert tabular environments
        text = self._convert_tabular_to_html(text)
        text = re.sub(r"\\begin\{table\}\*?(?:\[[^\]]*\])?", '<div class="table-wrapper">', text)
        text = re.sub(r"\\end\{table\}\*?", "</div>", text)

        # Lists
        text = re.sub(r"\\begin\{itemize\}", "<ul>", text)
        text = re.sub(r"\\end\{itemize\}", "</ul>", text)
        text = re.sub(r"\\begin\{enumerate\}", "<ol>", text)
        text = re.sub(r"\\end\{enumerate\}", "</ol>", text)
        text = re.sub(r"\\item\s*", "<li>", text)

        # Block quotes
        text = re.sub(r"\\begin\{quote\}", "<blockquote>", text)
        text = re.sub(r"\\end\{quote\}", "</blockquote>", text)

        # Verbatim
        text = re.sub(r"\\begin\{verbatim\}", "<pre>", text)
        text = re.sub(r"\\end\{verbatim\}", "</pre>", text)

        # Footnotes — inline
        text = re.sub(r"\\footnote\{([^}]*)\}", r' <sup>[\1]</sup>', text)

        # Remove remaining \begin{...} / \end{...}
        text = re.sub(r"\\begin\{[^}]*\}(?:\[[^\]]*\])?", "", text)
        text = re.sub(r"\\end\{[^}]*\}", "", text)

        # Remove misc commands
        text = re.sub(r"\\(?:usepackage|documentclass|bibliographystyle|bibliography)(?:\[[^\]]*\])?\{[^}]*\}", "", text)
        text = re.sub(r"\\(?:vspace|hspace|vfill|hfill|noindent|bigskip|medskip|smallskip)\b\*?(?:\{[^}]*\})?", "", text)
        text = re.sub(r"\\(?:ref|cite|pageref|eqref)\{[^}]*\}", "[ref]", text)

        # Remove any remaining simple commands \command
        text = re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})*", "", text)

        # --- Restore math ---
        for idx, raw_math in enumerate(math_store):
            # Determine display vs inline
            stripped = raw_math.strip()
            if stripped.startswith("$$") or stripped.startswith("\\[") or stripped.startswith("\\begin"):
                replacement = f'<div class="math">\\({stripped}\\)</div>'
            else:
                replacement = f'<span class="math">\\({stripped}\\)</span>'
            text = text.replace(f"\x00MATH{idx}\x00", replacement)

        # --- Paragraph breaks ---
        # Convert double newlines to <p> boundaries
        paragraphs = re.split(r"\n{2,}", text.strip())
        processed: List[str] = []
        for para in paragraphs:
            stripped = para.strip()
            if not stripped:
                continue
            # Don't wrap block-level elements in <p>
            if re.match(r"<(?:h[1-6]|ul|ol|div|table|pre|blockquote)", stripped):
                processed.append(stripped)
            else:
                processed.append(f"<p>{stripped}</p>")
        text = "\n\n".join(processed)

        # Clean up excessive whitespace inside tags
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text

    @staticmethod
    def _convert_tabular_to_html(text: str) -> str:
        """Convert ``\\begin{tabular}...\\end{tabular}`` to HTML ``<table>``."""
        pattern = re.compile(
            r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", re.DOTALL
        )

        def _tabular_to_table(m: re.Match) -> str:
            body = m.group(1)
            # Remove \hline, \toprule, \midrule, \bottomrule
            body = re.sub(r"\\(?:hline|toprule|midrule|bottomrule)\b", "", body)
            rows = [r.strip() for r in body.split("\\\\") if r.strip()]

            html_rows: List[str] = []
            for i, row in enumerate(rows):
                cells = [c.strip() for c in row.split("&")]
                tag = "th" if i == 0 else "td"
                cells_html = "".join(f"<{tag}>{c}</{tag}>" for c in cells)
                html_rows.append(f"  <tr>{cells_html}</tr>")

            return "<table>\n" + "\n".join(html_rows) + "\n</table>"

        return pattern.sub(_tabular_to_table, text)

    # --- LaTeX → plain text helpers ------------------------------------

    @staticmethod
    def _latex_to_text(latex: str) -> str:
        """Convert LaTeX source to clean readable plain text."""
        # Extract body
        body_match = re.search(
            r"\\begin\{document\}(.*?)\\end\{document\}", latex, re.DOTALL
        )
        text = body_match.group(1) if body_match else latex

        # Remove comments
        text = re.sub(r"(?<!\\)%.*", "", text)

        # Sections → plain text headings
        text = re.sub(r"\\section\*?\{([^}]*)\}", r"\n\n=== \1 ===\n", text)
        text = re.sub(r"\\subsection\*?\{([^}]*)\}", r"\n\n--- \1 ---\n", text)
        text = re.sub(r"\\subsubsection\*?\{([^}]*)\}", r"\n\n· \1 ·\n", text)
        text = re.sub(r"\\paragraph\*?\{([^}]*)\}", r"\n\1: ", text)

        # Title / author
        text = re.sub(r"\\title\{([^}]*)\}", r"\n\1\n" + "=" * 40 + "\n", text)
        text = re.sub(r"\\author\{([^}]*)\}", r"Author: \1\n", text)
        text = re.sub(r"\\date\{([^}]*)\}", r"Date: \1\n", text)

        # Inline formatting
        text = re.sub(r"\\textbf\{([^}]*)\}", r"*\1*", text)
        text = re.sub(r"\\textit\{([^}]*)\}", r"_\1_", text)
        text = re.sub(r"\\emph\{([^}]*)\}", r"_\1_", text)
        text = re.sub(r"\\texttt\{([^}]*)\}", r"`\1`", text)
        text = re.sub(r"\\underline\{([^}]*)\}", r"\1", text)

        # Hyperlinks → text (URL)
        text = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r"\2 (\1)", text)
        text = re.sub(r"\\url\{([^}]*)\}", r"\1", text)

        # Items → bullets
        text = re.sub(r"\\item\s*", "  • ", text)

        # Footnotes
        text = re.sub(r"\\footnote\{([^}]*)\}", r" [\1]", text)

        # Citations / refs
        text = re.sub(r"\\(?:cite|ref|pageref|eqref)\{([^}]*)\}", r"[\1]", text)

        # Strip images
        text = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", r"[Figure: \1]", text)

        # Remove environments
        text = re.sub(r"\\begin\{[^}]*\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", "", text)
        text = re.sub(r"\\end\{[^}]*\}", "", text)

        # Remove remaining commands (preamble, misc)
        text = re.sub(r"\\(?:maketitle|tableofcontents|clearpage|newpage|noindent)\b", "", text)
        text = re.sub(r"\\(?:usepackage|documentclass|bibliographystyle|bibliography)(?:\[[^\]]*\])?\{[^}]*\}", "", text)
        text = re.sub(r"\\(?:label|caption)\{([^}]*)\}", r"\1", text)
        text = re.sub(r"\\(?:vspace|hspace)\*?\{[^}]*\}", "", text)
        text = re.sub(r"\\(?:vfill|hfill|bigskip|medskip|smallskip|centering)\b", "", text)

        # Remove any remaining \commands
        text = re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})*", "", text)

        # Remove leftover braces
        text = re.sub(r"[{}]", "", text)

        # Clean up whitespace
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n[ \t]+", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = text.strip() + "\n"

        return text

    # --- DOCX helpers --------------------------------------------------

    def _build_docx_document_xml(self, latex: str) -> str:
        """Build ``word/document.xml`` content from LaTeX source.

        Returns a valid OOXML document string with section headings,
        paragraphs, and bold/italic runs.
        """
        W = _WNAMESPACE

        # Extract body
        body_match = re.search(
            r"\\begin\{document\}(.*?)\\end\{document\}", latex, re.DOTALL
        )
        body = body_match.group(1) if body_match else latex

        # Remove comments
        body = re.sub(r"(?<!\\)%.*", "", body)

        # Remove commands we don't handle
        body = re.sub(r"\\(?:maketitle|tableofcontents|clearpage|newpage|noindent|centering)\b", "", body)
        body = re.sub(r"\\(?:label|caption)\{[^}]*\}", "", body)
        body = re.sub(r"\\begin\{[^}]*\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", "", body)
        body = re.sub(r"\\end\{[^}]*\}", "", body)
        body = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]*\}", "", body)

        # Build document element tree
        elements: List[Tuple[str, str]] = []  # (style, text)

        # Extract title
        title_m = re.search(r"\\title\{([^}]*)\}", body)
        if title_m:
            elements.append(("Title", title_m.group(1)))
            body = body.replace(title_m.group(0), "")

        # Extract author
        author_m = re.search(r"\\author\{([^}]*)\}", body)
        if author_m:
            elements.append(("Subtitle", author_m.group(1)))
            body = body.replace(author_m.group(0), "")

        # Remove \date
        body = re.sub(r"\\date\{[^}]*\}", "", body)

        # Split into blocks by section commands and double newlines
        section_pattern = re.compile(
            r"(\\(?:section|subsection|subsubsection|paragraph)\*?\{[^}]*\})"
        )
        parts = section_pattern.split(body)

        for part in parts:
            part = part.strip()
            if not part:
                continue

            # Check if this is a section heading
            sec_m = re.match(r"\\(section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}", part)
            if sec_m:
                level_map = {
                    "section": "Heading1",
                    "subsection": "Heading2",
                    "subsubsection": "Heading3",
                    "paragraph": "Heading4",
                }
                elements.append((level_map[sec_m.group(1)], sec_m.group(2)))
            else:
                # Regular paragraphs
                paragraphs = re.split(r"\n{2,}", part)
                for para in paragraphs:
                    para = para.strip()
                    if para:
                        elements.append(("Normal", para))

        # Build XML
        doc = Element("w:document")
        doc.set("xmlns:w", W)
        doc.set("xmlns:r", _RNAMESPACE)
        xml_body = SubElement(doc, "w:body")

        for style, content in elements:
            p = SubElement(xml_body, "w:p")

            # Paragraph properties with style
            pPr = SubElement(p, "w:pPr")
            pStyle = SubElement(pPr, "w:pStyle")
            pStyle.set("w:val", style)

            # Parse inline formatting and create runs
            self._add_docx_runs(p, content)

        # Serialise
        xml_decl = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        raw_xml = tostring(doc, encoding="unicode")
        return xml_decl + raw_xml

    @staticmethod
    def _add_docx_runs(paragraph_elem: Element, text: str) -> None:
        """Add ``<w:r>`` elements to a ``<w:p>`` element, handling bold/italic.

        Parses ``\\textbf{}``, ``\\textit{}``, ``\\emph{}`` and plain text
        segments and adds the appropriate run properties.
        """
        W = _WNAMESPACE
        # Tokenise into (text, bold, italic) chunks
        chunks: List[Tuple[str, bool, bool]] = []

        # Pattern to find \textbf{...}, \textit{...}, \emph{...}
        inline_pattern = re.compile(r"\\(textbf|textit|emph)\{([^}]*)\}")

        pos = 0
        for m in inline_pattern.finditer(text):
            # Add plain text before this match
            if m.start() > pos:
                plain = text[pos:m.start()]
                plain = re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})*", "", plain)
                plain = re.sub(r"[{}]", "", plain)
                if plain.strip():
                    chunks.append((plain, False, False))

            cmd = m.group(1)
            inner = m.group(2)
            inner = re.sub(r"[{}]", "", inner)
            if cmd == "textbf":
                chunks.append((inner, True, False))
            else:  # textit or emph
                chunks.append((inner, False, True))

            pos = m.end()

        # Remaining text
        if pos < len(text):
            plain = text[pos:]
            plain = re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})*", "", plain)
            plain = re.sub(r"[{}]", "", plain)
            if plain.strip():
                chunks.append((plain, False, False))

        # If nothing parsed, add the raw text
        if not chunks:
            cleaned = re.sub(r"\\[a-zA-Z]+\*?(?:\{[^}]*\})*", "", text)
            cleaned = re.sub(r"[{}]", "", cleaned).strip()
            if cleaned:
                chunks.append((cleaned, False, False))

        for content, bold, italic in chunks:
            r = SubElement(paragraph_elem, "w:r")
            if bold or italic:
                rPr = SubElement(r, "w:rPr")
                if bold:
                    SubElement(rPr, "w:b")
                if italic:
                    SubElement(rPr, "w:i")
            t = SubElement(r, "w:t")
            t.set("xml:space", "preserve")
            t.text = content
