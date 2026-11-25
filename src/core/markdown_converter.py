"""
Markdown-to-LaTeX Converter: Converts Markdown content into valid LaTeX
documents or fragments. Pure-Python implementation — no Pandoc or external
binaries required.

Supported Markdown features:
  - ATX headings (# through ####)
  - Inline formatting: bold, italic, strikethrough, inline code
  - Ordered and unordered lists with nesting (up to 3 levels)
  - Fenced code blocks with optional language tag
  - Block quotes
  - GFM pipe tables with column alignment
  - Images and hyperlinks
  - Horizontal rules
  - LaTeX math passthrough ($...$ and $$...$$)
  - Special character escaping (outside code/math regions)
"""

import re
from pathlib import Path
from typing import List, Optional, Tuple


# ---------------------------------------------------------------------------
# LaTeX preamble template
# ---------------------------------------------------------------------------

_PREAMBLE = r"""\documentclass[11pt,a4paper]{article}

% --- Encoding & Geometry ---
\usepackage[utf8]{inputenc}
\usepackage[margin=1in]{geometry}

% --- Math ---
\usepackage{amsmath}

% --- Graphics ---
\usepackage{graphicx}

% --- Tables ---
\usepackage{booktabs}

% --- Hyperlinks ---
\usepackage[colorlinks=true,linkcolor=blue,urlcolor=blue,citecolor=blue]{hyperref}

% --- Code Listings ---
\usepackage{listings}
\usepackage{xcolor}
\lstset{
  basicstyle=\ttfamily\small,
  breaklines=true,
  frame=single,
  numbers=left,
  numberstyle=\tiny\color{gray},
  keywordstyle=\color{blue},
  commentstyle=\color{green!60!black},
  stringstyle=\color{red!70!black},
  showstringspaces=false,
  tabsize=4
}

% --- Strikethrough ---
\usepackage[normalem]{ulem}
"""

# Characters that must be escaped in normal LaTeX prose.
# Order matters: backslash first so we don't double-escape.
_LATEX_SPECIAL_CHARS = [
    ("\\", r"\textbackslash{}"),
    ("&", r"\&"),
    ("%", r"\%"),
    ("$", r"\$"),
    ("#", r"\#"),
    ("_", r"\_"),
    ("{", r"\{"),
    ("}", r"\}"),
    ("~", r"\textasciitilde{}"),
    ("^", r"\textasciicircum{}"),
]


class MarkdownConverter:
    """Converts Markdown text to LaTeX.

    This converter handles common Markdown constructs — headings, inline
    formatting, lists, code blocks, tables, images, links, block-quotes,
    horizontal rules — and translates them into idiomatic LaTeX.  Math
    expressions (``$...$`` and ``$$...$$``) pass through unchanged.

    Usage::

        converter = MarkdownConverter()
        latex_document = converter.convert("# Hello\\n\\nWorld")
        latex_body = converter.convert_fragment("**bold** text")
    """

    # ------------------------------------------------------------------
    # Heading mapping
    # ------------------------------------------------------------------
    _HEADING_COMMANDS = {
        1: "section",
        2: "subsection",
        3: "subsubsection",
        4: "paragraph",
    }

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def __init__(self) -> None:
        """Initialise the converter (stateless — no configuration required)."""
        pass

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def convert(self, md_text: str) -> str:
        """Convert Markdown to a **complete** LaTeX document with preamble.

        Args:
            md_text: Markdown source text.

        Returns:
            A full LaTeX document string ready for compilation.
        """
        body = self._convert_body(md_text)
        return (
            _PREAMBLE
            + "\n\\begin{document}\n\n"
            + body
            + "\n\\end{document}\n"
        )

    def convert_fragment(self, md_text: str) -> str:
        """Convert Markdown to a LaTeX **fragment** (body content only).

        No ``\\documentclass``, no preamble, no ``\\begin{document}``
        wrapper — just the converted body content suitable for inclusion
        inside an existing LaTeX document.

        Args:
            md_text: Markdown source text.

        Returns:
            LaTeX body content string.
        """
        return self._convert_body(md_text)

    # ------------------------------------------------------------------
    # Internal: top-level dispatcher
    # ------------------------------------------------------------------

    def _convert_body(self, md_text: str) -> str:
        """Parse *md_text* and return LaTeX body content."""
        if not md_text or not md_text.strip():
            return ""

        # Normalise line endings
        md_text = md_text.replace("\r\n", "\n").replace("\r", "\n")

        lines = md_text.split("\n")
        output_lines: List[str] = []
        i = 0

        while i < len(lines):
            line = lines[i]

            # --- fenced code block ---
            if re.match(r"^(`{3,}|~{3,})", line):
                block, i = self._parse_code_block(lines, i)
                output_lines.append(block)
                continue

            # --- display math ($$) ---
            if line.strip().startswith("$$"):
                block, i = self._parse_display_math(lines, i)
                output_lines.append(block)
                continue

            # --- table ---
            if self._is_table_start(lines, i):
                block, i = self._parse_table(lines, i)
                output_lines.append(block)
                continue

            # --- block quote ---
            if re.match(r"^\s*>", line):
                block, i = self._parse_blockquote(lines, i)
                output_lines.append(block)
                continue

            # --- unordered list ---
            if re.match(r"^(\s*)([-*+])\s+", line):
                block, i = self._parse_list(lines, i, ordered=False)
                output_lines.append(block)
                continue

            # --- ordered list ---
            if re.match(r"^(\s*)\d+[.)]\s+", line):
                block, i = self._parse_list(lines, i, ordered=True)
                output_lines.append(block)
                continue

            # --- heading ---
            m = re.match(r"^(#{1,4})\s+(.*)", line)
            if m:
                level = len(m.group(1))
                title = self._convert_inline(m.group(2).strip())
                cmd = self._HEADING_COMMANDS.get(level, "paragraph")
                output_lines.append(f"\\{cmd}{{{title}}}")
                i += 1
                continue

            # --- horizontal rule ---
            if re.match(r"^\s*([-*_])\s*\1\s*\1[\s\-*_]*$", line) and len(line.strip()) >= 3:
                output_lines.append(r"\noindent\rule{\linewidth}{0.4pt}")
                i += 1
                continue

            # --- image (standalone line) ---
            m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line)
            if m:
                alt, path = m.group(1), m.group(2)
                output_lines.append(self._make_figure(alt, path))
                i += 1
                continue

            # --- blank line → paragraph break ---
            if line.strip() == "":
                output_lines.append("")
                i += 1
                continue

            # --- normal paragraph line ---
            output_lines.append(self._convert_inline(line))
            i += 1

        return "\n".join(output_lines)

    # ------------------------------------------------------------------
    # Inline formatting
    # ------------------------------------------------------------------

    def _convert_inline(self, text: str) -> str:
        """Apply inline Markdown→LaTeX transformations to *text*.

        Processing order:
          1. Protect math spans and inline code from escaping.
          2. Escape special LaTeX characters in prose.
          3. Convert inline Markdown (bold, italic, strikethrough, images,
             links).
        """
        if not text:
            return ""

        # 1. Extract math & code spans so they are not escaped.
        text, placeholders = self._protect_spans(text)

        # 2. Escape special characters in the remaining prose.
        text = self._escape_latex(text)

        # 3. Inline formatting (order matters: bold+italic before bold/italic)
        # Bold + italic  ***text***  or  ___text___
        text = re.sub(
            r"\*\*\*(.+?)\*\*\*|___(.+?)___",
            lambda m: r"\textbf{\textit{" + (m.group(1) or m.group(2)) + "}}",
            text,
        )
        # Bold  **text**  or  __text__
        text = re.sub(
            r"\*\*(.+?)\*\*|__(.+?)__",
            lambda m: r"\textbf{" + (m.group(1) or m.group(2)) + "}",
            text,
        )
        # Italic  *text*  or  _text_
        text = re.sub(
            r"\*(.+?)\*|(?<!\w)_(.+?)_(?!\w)",
            lambda m: r"\textit{" + (m.group(1) or m.group(2)) + "}",
            text,
        )
        # Strikethrough  ~~text~~ (tilde may already be escaped to \textasciitilde{})
        text = re.sub(
            r"(?:~~|\\textasciitilde\{\}\\textasciitilde\{\})(.+?)(?:~~|\\textasciitilde\{\}\\textasciitilde\{\})",
            lambda m: r"\sout{" + m.group(1) + "}",
            text,
        )
        # Image  ![alt](path)  — inline occurrence
        text = re.sub(
            r"!\[([^\]]*)\]\(([^)]+)\)",
            lambda m: r"\includegraphics[width=0.8\linewidth]{" + m.group(2) + "}",
            text,
        )
        # Link  [text](url)
        text = re.sub(
            r"\[([^\]]+)\]\(([^)]+)\)",
            lambda m: r"\href{" + m.group(2) + "}{" + m.group(1) + "}",
            text,
        )

        # 4. Restore protected spans.
        text = self._restore_spans(text, placeholders)

        return text

    # ------------------------------------------------------------------
    # Math & code span protection
    # ------------------------------------------------------------------

    @staticmethod
    def _protect_spans(text: str) -> Tuple[str, List[str]]:
        """Replace inline math and code spans with numbered placeholders.

        Returns the modified text and a list of original span strings.
        """
        placeholders: List[str] = []

        def _sub(m: re.Match) -> str:
            idx = len(placeholders)
            placeholders.append(m.group(0))
            return f"\x00SPAN{idx}\x00"

        # Inline code  `...`
        text = re.sub(r"`([^`]+)`", lambda m: _sub_code(m, placeholders), text)

        # Display math  $$...$$  (may appear inline)
        text = re.sub(r"\$\$.+?\$\$", _sub, text, flags=re.DOTALL)
        # Inline math  $...$
        text = re.sub(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", _sub, text)

        return text, placeholders

    @staticmethod
    def _restore_spans(text: str, placeholders: List[str]) -> str:
        """Put protected spans back in place."""
        for idx, original in enumerate(placeholders):
            text = text.replace(f"\x00SPAN{idx}\x00", original)
        return text

    # ------------------------------------------------------------------
    # LaTeX character escaping
    # ------------------------------------------------------------------

    @staticmethod
    def _escape_latex(text: str) -> str:
        """Escape characters that are special in LaTeX.

        Does NOT touch content inside placeholder markers (those were
        already pulled out by ``_protect_spans``).
        """
        for char, replacement in _LATEX_SPECIAL_CHARS:
            text = text.replace(char, replacement)
        return text

    # ------------------------------------------------------------------
    # Fenced code blocks
    # ------------------------------------------------------------------

    def _parse_code_block(self, lines: List[str], start: int) -> Tuple[str, int]:
        """Parse a fenced code block starting at *start*.

        Returns the LaTeX ``lstlisting`` environment and the index of
        the next line after the block.
        """
        fence_match = re.match(r"^(`{3,}|~{3,})(.*)", lines[start])
        fence_char = fence_match.group(1)[0]
        fence_len = len(fence_match.group(1))
        language = fence_match.group(2).strip()

        i = start + 1
        code_lines: List[str] = []
        while i < len(lines):
            # Closing fence must use the same character and be at least as long.
            close = re.match(r"^(`{3,}|~{3,})\s*$", lines[i])
            if close and close.group(1)[0] == fence_char and len(close.group(1)) >= fence_len:
                i += 1
                break
            code_lines.append(lines[i])
            i += 1

        code_body = "\n".join(code_lines)

        lang_option = ""
        if language:
            # Map common short names to lstlisting language identifiers.
            lang_map = {
                "py": "Python", "python": "Python",
                "js": "JavaScript", "javascript": "JavaScript",
                "ts": "TypeScript", "typescript": "TypeScript",
                "cpp": "C++", "c++": "C++", "c": "C",
                "java": "Java", "rb": "Ruby", "ruby": "Ruby",
                "go": "Go", "rs": "Rust", "rust": "Rust",
                "sh": "bash", "bash": "bash", "zsh": "bash",
                "sql": "SQL", "html": "HTML", "xml": "XML",
                "css": "HTML",  # lstlisting has no CSS; HTML is closest
                "json": "Python",  # reasonable fallback for brace-heavy
                "latex": "[La]TeX", "tex": "[La]TeX",
                "r": "R", "matlab": "Matlab", "perl": "Perl",
                "php": "PHP", "swift": "Swift",
                "kotlin": "Java",  # close enough for highlighting
                "scala": "Java",
            }
            mapped = lang_map.get(language.lower(), language)
            lang_option = f"language={mapped}"

        if lang_option:
            result = f"\\begin{{lstlisting}}[{lang_option}]\n{code_body}\n\\end{{lstlisting}}"
        else:
            result = f"\\begin{{lstlisting}}\n{code_body}\n\\end{{lstlisting}}"

        return result, i

    # ------------------------------------------------------------------
    # Display math blocks
    # ------------------------------------------------------------------

    def _parse_display_math(self, lines: List[str], start: int) -> Tuple[str, int]:
        """Parse a ``$$...$$`` display math block (possibly multi-line).

        Returns the raw math block (passed through unchanged) and the
        index of the next line.
        """
        # Check if opening and closing $$ are on the same line.
        stripped = lines[start].strip()
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            return stripped, start + 1

        # Multi-line: collect until closing $$.
        collected = [lines[start]]
        i = start + 1
        while i < len(lines):
            collected.append(lines[i])
            if lines[i].strip().endswith("$$"):
                i += 1
                break
            i += 1

        return "\n".join(collected), i

    # ------------------------------------------------------------------
    # Block quotes
    # ------------------------------------------------------------------

    def _parse_blockquote(self, lines: List[str], start: int) -> Tuple[str, int]:
        """Parse consecutive ``> ...`` lines into a LaTeX ``quote`` environment."""
        quote_lines: List[str] = []
        i = start
        while i < len(lines) and re.match(r"^\s*>", lines[i]):
            content = re.sub(r"^\s*>\s?", "", lines[i])
            quote_lines.append(self._convert_inline(content))
            i += 1

        body = "\n".join(quote_lines)
        return f"\\begin{{quote}}\n{body}\n\\end{{quote}}", i

    # ------------------------------------------------------------------
    # Lists (ordered & unordered, nested)
    # ------------------------------------------------------------------

    def _parse_list(
        self, lines: List[str], start: int, ordered: bool
    ) -> Tuple[str, int]:
        """Parse a Markdown list (ordered or unordered) with nesting.

        Handles up to 3 levels of nesting.  Returns the LaTeX environment
        and the index of the next line after the list.
        """
        result_parts: List[str] = []
        stack: List[Tuple[int, bool]] = []  # (indent_level, is_ordered)
        i = start

        while i < len(lines):
            line = lines[i]

            # Unordered item
            m_ul = re.match(r"^(\s*)([-*+])\s+(.*)", line)
            # Ordered item
            m_ol = re.match(r"^(\s*)\d+[.)]\s+(.*)", line)

            if not m_ul and not m_ol:
                # Continuation or blank line inside list?
                if line.strip() == "":
                    # Peek ahead: if the next line is still a list item, include blank.
                    if i + 1 < len(lines) and re.match(r"^\s*([-*+]|\d+[.)])\s+", lines[i + 1]):
                        i += 1
                        continue
                break

            if m_ul:
                indent = len(m_ul.group(1))
                content = m_ul.group(3)
                is_ordered = False
            else:
                indent = len(m_ol.group(1))
                content = m_ol.group(2)
                is_ordered = True

            # Determine nesting level (0, 1, 2) based on indent.
            level = min(indent // 2, 2)

            # Close deeper environments.
            while stack and stack[-1][0] > level:
                _, was_ordered = stack.pop()
                env = "enumerate" if was_ordered else "itemize"
                result_parts.append(f"\\end{{{env}}}")

            # Open new environment if needed.
            if not stack or stack[-1][0] < level:
                env = "enumerate" if is_ordered else "itemize"
                stack.append((level, is_ordered))
                result_parts.append(f"\\begin{{{env}}}")
            elif stack and stack[-1][1] != is_ordered:
                # Same level but different list type — close old, open new.
                _, was_ordered = stack.pop()
                env_old = "enumerate" if was_ordered else "itemize"
                result_parts.append(f"\\end{{{env_old}}}")
                env_new = "enumerate" if is_ordered else "itemize"
                stack.append((level, is_ordered))
                result_parts.append(f"\\begin{{{env_new}}}")

            result_parts.append(f"  \\item {self._convert_inline(content)}")
            i += 1

        # Close remaining environments.
        while stack:
            _, was_ordered = stack.pop()
            env = "enumerate" if was_ordered else "itemize"
            result_parts.append(f"\\end{{{env}}}")

        return "\n".join(result_parts), i

    # ------------------------------------------------------------------
    # Tables
    # ------------------------------------------------------------------

    def _is_table_start(self, lines: List[str], idx: int) -> bool:
        """Return *True* if lines[idx] starts a GFM pipe table.

        A table needs at least a header row followed by a separator row.
        """
        if idx + 1 >= len(lines):
            return False
        if "|" not in lines[idx]:
            return False
        sep = lines[idx + 1].strip()
        return bool(re.match(r"^\|?(\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$", sep))

    def _parse_table(self, lines: List[str], start: int) -> Tuple[str, int]:
        """Parse a GFM pipe table into a LaTeX ``tabular`` with ``booktabs``."""
        # --- header row ---
        header_cells = self._split_table_row(lines[start])

        # --- separator row (determines alignment) ---
        sep_cells = self._split_table_row(lines[start + 1])
        alignments = []
        for cell in sep_cells:
            cell = cell.strip()
            if cell.startswith(":") and cell.endswith(":"):
                alignments.append("c")
            elif cell.endswith(":"):
                alignments.append("r")
            else:
                alignments.append("l")

        # Ensure alignment list matches header count.
        while len(alignments) < len(header_cells):
            alignments.append("l")

        # --- data rows ---
        data_rows: List[List[str]] = []
        i = start + 2
        while i < len(lines):
            line = lines[i].strip()
            if not line or "|" not in line:
                break
            data_rows.append(self._split_table_row(lines[i]))
            i += 1

        # --- build LaTeX ---
        col_spec = " ".join(alignments)
        parts: List[str] = [
            f"\\begin{{table}}[htbp]",
            f"\\centering",
            f"\\begin{{tabular}}{{{col_spec}}}",
            "\\toprule",
        ]

        header_tex = " & ".join(
            self._convert_inline(c) for c in header_cells
        )
        parts.append(f"{header_tex} \\\\")
        parts.append("\\midrule")

        for row in data_rows:
            # Pad row to match header length.
            while len(row) < len(header_cells):
                row.append("")
            row_tex = " & ".join(self._convert_inline(c) for c in row[: len(header_cells)])
            parts.append(f"{row_tex} \\\\")

        parts.append("\\bottomrule")
        parts.append("\\end{tabular}")
        parts.append("\\end{table}")

        return "\n".join(parts), i

    @staticmethod
    def _split_table_row(line: str) -> List[str]:
        """Split a pipe-delimited table row into cell contents."""
        line = line.strip()
        if line.startswith("|"):
            line = line[1:]
        if line.endswith("|"):
            line = line[:-1]
        return [cell.strip() for cell in line.split("|")]

    # ------------------------------------------------------------------
    # Figures / Images
    # ------------------------------------------------------------------

    @staticmethod
    def _make_figure(alt: str, path: str) -> str:
        """Create a LaTeX ``figure`` float for an image."""
        parts = [
            "\\begin{figure}[htbp]",
            "  \\centering",
            f"  \\includegraphics[width=0.8\\linewidth]{{{path}}}",
        ]
        if alt:
            # Minimal escaping for caption (avoid breaking LaTeX).
            safe_alt = alt.replace("\\", "").replace("{", "").replace("}", "")
            parts.append(f"  \\caption{{{safe_alt}}}")
        parts.append("\\end{figure}")
        return "\n".join(parts)


# ------------------------------------------------------------------
# Private helper used by _protect_spans
# ------------------------------------------------------------------

def _sub_code(m: re.Match, placeholders: List[str]) -> str:
    """Replace an inline code span with a placeholder and store the
    LaTeX ``\\texttt{...}`` representation in *placeholders*."""
    code = m.group(1)
    # Escape special chars inside code for LaTeX \texttt{}.
    safe_code = code
    for char, repl in _LATEX_SPECIAL_CHARS:
        safe_code = safe_code.replace(char, repl)
    latex = r"\texttt{" + safe_code + "}"
    idx = len(placeholders)
    placeholders.append(latex)
    return f"\x00SPAN{idx}\x00"


# ------------------------------------------------------------------
# Module-level convenience function
# ------------------------------------------------------------------

def markdown_to_latex(md_text: str, full_document: bool = True) -> str:
    """Convert Markdown text to LaTeX.

    This is a convenience wrapper around :class:`MarkdownConverter`.

    Args:
        md_text:       The Markdown source text.
        full_document: If *True* (default), returns a complete LaTeX document
                       with preamble.  If *False*, returns only the body
                       content fragment.

    Returns:
        The resulting LaTeX string.
    """
    converter = MarkdownConverter()
    if full_document:
        return converter.convert(md_text)
    return converter.convert_fragment(md_text)
