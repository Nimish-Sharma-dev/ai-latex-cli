"""
LaTeX Linter and Validator: Statically analyzes .tex files for correctness,
best practices, and common mistakes. Reports errors that prevent clean
compilation and warnings about style and quality issues.

Pure stdlib — no external dependencies.
"""

import re
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Set, Tuple


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class LintIssue:
    """A single lint finding."""

    severity: str  # "error", "warning", "info"
    rule: str  # e.g., "unmatched-environment", "broken-image"
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    suggestion: Optional[str] = None

    def __str__(self) -> str:
        loc = f"L{self.line}" if self.line is not None else "?"
        if self.column is not None:
            loc += f":{self.column}"
        parts = [f"[{self.severity.upper()}]", f"({self.rule})", f"line {loc}:", self.message]
        if self.suggestion:
            parts.append(f"→ {self.suggestion}")
        return " ".join(parts)


@dataclass
class LintReport:
    """Aggregated result of linting a LaTeX source."""

    errors: List[LintIssue] = field(default_factory=list)
    warnings: List[LintIssue] = field(default_factory=list)
    info: List[LintIssue] = field(default_factory=list)
    score: int = 100  # 0-100, deducting for issues
    is_valid: bool = True  # True if no errors
    summary: str = ""

    # ------------------------------------------------------------------
    def _add(self, issue: LintIssue) -> None:
        """Route an issue to the right bucket."""
        if issue.severity == "error":
            self.errors.append(issue)
        elif issue.severity == "warning":
            self.warnings.append(issue)
        else:
            self.info.append(issue)

    def finalize(self) -> None:
        """Compute derived fields after all issues have been added."""
        self.is_valid = len(self.errors) == 0
        # Score: start at 100, deduct 10 per error, 3 per warning, 1 per info
        penalty = len(self.errors) * 10 + len(self.warnings) * 3 + len(self.info) * 1
        self.score = max(0, 100 - penalty)
        parts: List[str] = []
        parts.append(f"Errors: {len(self.errors)}")
        parts.append(f"Warnings: {len(self.warnings)}")
        parts.append(f"Info: {len(self.info)}")
        parts.append(f"Score: {self.score}/100")
        parts.append("VALID" if self.is_valid else "INVALID")
        self.summary = " | ".join(parts)


# ---------------------------------------------------------------------------
# Deprecated-command mapping
# ---------------------------------------------------------------------------

_DEPRECATED_COMMANDS: Dict[str, str] = {
    r"\bf":  r"\textbf{...} or \bfseries",
    r"\it":  r"\textit{...} or \itshape",
    r"\rm":  r"\textrm{...} or \rmfamily",
    r"\sc":  r"\textsc{...} or \scshape",
    r"\sl":  r"\textsl{...} or \slshape",
    r"\tt":  r"\texttt{...} or \ttfamily",
}

# Pre-compiled regexes used across rules
_RE_BEGIN = re.compile(r"(?<!\\)\\begin\{([^}]+)\}")
_RE_END = re.compile(r"(?<!\\)\\end\{([^}]+)\}")
_RE_LABEL = re.compile(r"\\label\{([^}]+)\}")
_RE_REF = re.compile(r"\\(?:eq)?ref\{([^}]+)\}")
_RE_CITE = re.compile(r"\\cite[tp]?\*?\{([^}]+)\}")
_RE_INCLUDEGRAPHICS = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
_RE_SECTION = re.compile(
    r"\\(section|subsection|subsubsection|paragraph|chapter)\*?\{([^}]*)\}"
)
_RE_CAPTION = re.compile(r"\\caption\s*[\[{]")
_RE_BIBITEM = re.compile(r"\\bibitem\s*(?:\[[^\]]*\])?\{([^}]+)\}")
_RE_COMMENT = re.compile(r"(?<!\\)%.*$")
_RE_PLACEHOLDER = re.compile(
    r"\[TODO\]|\[INSERT|\\lipsum|lorem\s+ipsum|XXX|FIXME",
    re.IGNORECASE,
)
_RE_NON_ASCII = re.compile(r"[^\x00-\x7F]")
_RE_CITE_NO_TILDE = re.compile(r"[^~]\\cite[tp]?\*?\{")
_RE_REF_NO_TILDE = re.compile(r"[^~]\\(?:eq)?ref\{")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _strip_comments(line: str) -> str:
    """Remove LaTeX comments (un-escaped %) from a line."""
    return _RE_COMMENT.sub("", line)


def _is_in_math(line: str, col: int) -> bool:
    """Rough heuristic: return True if *col* sits inside inline math ($...$)."""
    # Count un-escaped $ signs before col
    count = 0
    i = 0
    while i < col and i < len(line):
        if line[i] == "$" and (i == 0 or line[i - 1] != "\\"):
            count += 1
        i += 1
    return count % 2 == 1


def _parse_bib_keys(bib_text: str) -> Set[str]:
    """Extract citation keys from a BibTeX string."""
    return set(re.findall(r"@\w+\s*\{([^,\s]+)", bib_text))


# ---------------------------------------------------------------------------
# Main linter class
# ---------------------------------------------------------------------------

class LaTeXLinter:
    """Statically analyses ``.tex`` files for correctness and best practices.

    Parameters
    ----------
    tex_path : str or Path
        Path to the ``.tex`` file to lint.
    """

    # Common image extensions recognised by LaTeX
    _IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".pdf", ".eps", ".svg", ".bmp", ".tiff")

    def __init__(self, tex_path: str | Path) -> None:
        self.tex_path = Path(tex_path).resolve()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def lint(self) -> LintReport:
        """Lint the file at *self.tex_path* and return a :class:`LintReport`.

        Reads the file, discovers associated ``.bib`` files in the same
        directory (and any referenced via ``\\bibliography{…}``), and runs
        all rules.
        """
        content = self.tex_path.read_text(encoding="utf-8", errors="replace")
        return self.lint_string(content, base_dir=self.tex_path.parent)

    def lint_string(self, tex_content: str, base_dir: Optional[Path] = None) -> LintReport:
        """Lint a LaTeX string directly.

        Parameters
        ----------
        tex_content : str
            The LaTeX source to analyse.
        base_dir : Path or None
            Base directory used to resolve ``\\includegraphics`` paths and
            discover ``.bib`` files.  When *None*, file-system–dependent
            checks are skipped.
        """
        report = LintReport()
        lines = tex_content.splitlines()
        stripped_lines = [_strip_comments(l) for l in lines]

        # Gather bib keys from .bib files and \bibitem commands
        bib_keys = self._collect_bib_keys(tex_content, base_dir)

        # --- Run every rule ---
        self._check_document_env(stripped_lines, report)
        self._check_environments(stripped_lines, report)
        self._check_braces(stripped_lines, report)
        self._check_citations(stripped_lines, bib_keys, report)
        self._check_images(stripped_lines, base_dir, report)
        self._check_labels_refs(stripped_lines, report)
        self._check_long_lines(lines, report)
        self._check_captions(stripped_lines, report)
        self._check_deprecated(stripped_lines, report)
        self._check_empty_sections(stripped_lines, report)
        self._check_placeholders(lines, report)  # check raw lines (incl comments)
        self._check_non_ascii(stripped_lines, report)
        self._check_tilde_before_cite_ref(stripped_lines, report)

        report.finalize()
        return report

    # ------------------------------------------------------------------
    # Bib-key collection
    # ------------------------------------------------------------------

    def _collect_bib_keys(self, tex_content: str, base_dir: Optional[Path]) -> Set[str]:
        """Return all citation keys available from .bib files and \\bibitem."""
        keys: Set[str] = set()

        # \bibitem keys inside the tex source
        keys.update(_RE_BIBITEM.findall(tex_content))

        if base_dir is None:
            return keys

        # Explicit \bibliography{...} references
        bib_names: List[str] = re.findall(r"\\bibliography\{([^}]+)\}", tex_content)
        bib_files: Set[Path] = set()
        for entry in bib_names:
            for name in entry.split(","):
                name = name.strip()
                if not name.endswith(".bib"):
                    name += ".bib"
                candidate = base_dir / name
                if candidate.is_file():
                    bib_files.add(candidate)

        # Also look for any .bib files sitting next to the tex file
        if base_dir.is_dir():
            for f in base_dir.iterdir():
                if f.suffix == ".bib":
                    bib_files.add(f)

        for bib_path in bib_files:
            try:
                bib_text = bib_path.read_text(encoding="utf-8", errors="replace")
                keys.update(_parse_bib_keys(bib_text))
            except OSError:
                pass

        return keys

    # ------------------------------------------------------------------
    # Rule implementations
    # ------------------------------------------------------------------

    # Rule 3: missing \begin{document} / \end{document}
    def _check_document_env(self, lines: List[str], report: LintReport) -> None:
        """Check for the presence of \\begin{document} and \\end{document}."""
        joined = "\n".join(lines)
        if r"\begin{document}" not in joined:
            report._add(LintIssue(
                severity="error",
                rule="missing-document-begin",
                message=r"Missing \begin{document}.",
                suggestion=r"Add \begin{document} after the preamble.",
            ))
        if r"\end{document}" not in joined:
            report._add(LintIssue(
                severity="error",
                rule="missing-document-end",
                message=r"Missing \end{document}.",
                suggestion=r"Add \end{document} at the end of the file.",
            ))

    # Rule 1: unmatched environments
    def _check_environments(self, lines: List[str], report: LintReport) -> None:
        """Detect unmatched \\begin{X} / \\end{Y} pairs."""
        stack: List[Tuple[str, int]] = []  # (env_name, line_number)
        for lineno, line in enumerate(lines, start=1):
            # Process tokens in order of appearance
            tokens: List[Tuple[int, str, str]] = []  # (col, "begin"|"end", env_name)
            for m in _RE_BEGIN.finditer(line):
                tokens.append((m.start(), "begin", m.group(1)))
            for m in _RE_END.finditer(line):
                tokens.append((m.start(), "end", m.group(1)))
            tokens.sort(key=lambda t: t[0])

            for col, kind, env in tokens:
                if kind == "begin":
                    stack.append((env, lineno))
                else:
                    if not stack:
                        report._add(LintIssue(
                            severity="error",
                            rule="unmatched-environment",
                            message=f"\\end{{{env}}} without a matching \\begin{{{env}}}.",
                            line=lineno,
                            column=col + 1,
                        ))
                    else:
                        top_env, top_line = stack[-1]
                        if top_env == env:
                            stack.pop()
                        else:
                            report._add(LintIssue(
                                severity="error",
                                rule="unmatched-environment",
                                message=(
                                    f"\\end{{{env}}} at line {lineno} does not match "
                                    f"\\begin{{{top_env}}} at line {top_line}."
                                ),
                                line=lineno,
                                column=col + 1,
                                suggestion=f"Did you mean \\end{{{top_env}}}?",
                            ))
                            stack.pop()

        for env, lineno in stack:
            report._add(LintIssue(
                severity="error",
                rule="unmatched-environment",
                message=f"\\begin{{{env}}} at line {lineno} is never closed.",
                line=lineno,
                suggestion=f"Add \\end{{{env}}} where appropriate.",
            ))

    # Rule 2: unmatched braces
    def _check_braces(self, lines: List[str], report: LintReport) -> None:
        """Detect unmatched ``{`` / ``}`` accounting for escapes."""
        depth = 0
        for lineno, line in enumerate(lines, start=1):
            for col, ch in enumerate(line):
                if ch in "{}" and (col == 0 or line[col - 1] != "\\"):
                    if ch == "{":
                        depth += 1
                    else:
                        depth -= 1
                    if depth < 0:
                        report._add(LintIssue(
                            severity="error",
                            rule="unmatched-brace",
                            message="Extra closing brace `}` with no matching `{`.",
                            line=lineno,
                            column=col + 1,
                        ))
                        depth = 0  # reset to avoid cascading
        if depth > 0:
            report._add(LintIssue(
                severity="error",
                rule="unmatched-brace",
                message=f"{depth} opening brace(s) `{{` never closed.",
                suggestion="Check for missing `}` near the end of the file.",
            ))

    # Rule 4: undefined \cite keys
    def _check_citations(self, lines: List[str], bib_keys: Set[str], report: LintReport) -> None:
        """Flag \\cite{key} where *key* is not found in any .bib or \\bibitem."""
        if not bib_keys:
            # If no bib sources at all, skip — we can't tell what's defined
            return
        for lineno, line in enumerate(lines, start=1):
            for m in _RE_CITE.finditer(line):
                raw_keys = m.group(1)
                for key in raw_keys.split(","):
                    key = key.strip()
                    if key and key not in bib_keys:
                        report._add(LintIssue(
                            severity="error",
                            rule="undefined-citation",
                            message=f"\\cite{{{key}}} references an undefined key.",
                            line=lineno,
                            column=m.start() + 1,
                            suggestion="Check spelling or add the entry to your .bib file.",
                        ))

    # Rule 5: broken \includegraphics paths
    def _check_images(self, lines: List[str], base_dir: Optional[Path], report: LintReport) -> None:
        """Check that files referenced by \\includegraphics exist on disk."""
        if base_dir is None:
            return
        for lineno, line in enumerate(lines, start=1):
            for m in _RE_INCLUDEGRAPHICS.finditer(line):
                img_path_str = m.group(1).strip()
                # LaTeX may omit extension; try with common extensions
                candidates = [base_dir / img_path_str]
                if not Path(img_path_str).suffix:
                    candidates = [base_dir / (img_path_str + ext) for ext in self._IMAGE_EXTS]
                if not any(c.is_file() for c in candidates):
                    report._add(LintIssue(
                        severity="error",
                        rule="broken-image",
                        message=f"\\includegraphics{{{img_path_str}}} — file not found.",
                        line=lineno,
                        column=m.start() + 1,
                        suggestion=f"Ensure the image exists relative to {base_dir}.",
                    ))

    # Rules 6, 7, 8: labels and refs
    def _check_labels_refs(self, lines: List[str], report: LintReport) -> None:
        """Check duplicate labels, undefined refs, and unreferenced labels."""
        label_defs: Dict[str, List[int]] = {}
        ref_uses: Dict[str, List[int]] = {}

        for lineno, line in enumerate(lines, start=1):
            for m in _RE_LABEL.finditer(line):
                label_defs.setdefault(m.group(1), []).append(lineno)
            for m in _RE_REF.finditer(line):
                ref_uses.setdefault(m.group(1), []).append(lineno)

        # Rule 6: duplicate labels (error)
        for label, locs in label_defs.items():
            if len(locs) > 1:
                report._add(LintIssue(
                    severity="error",
                    rule="duplicate-label",
                    message=f"\\label{{{label}}} defined {len(locs)} times (lines {', '.join(map(str, locs))}).",
                    line=locs[0],
                    suggestion="Each label must be unique.",
                ))

        # Rule 7: undefined refs (warning)
        all_labels = set(label_defs.keys())
        for ref, locs in ref_uses.items():
            if ref not in all_labels:
                for loc in locs:
                    report._add(LintIssue(
                        severity="warning",
                        rule="undefined-ref",
                        message=f"\\ref{{{ref}}} references a label that is not defined.",
                        line=loc,
                        suggestion=f"Add \\label{{{ref}}} or fix the reference.",
                    ))

        # Rule 8: unreferenced labels (warning)
        all_refs = set(ref_uses.keys())
        for label, locs in label_defs.items():
            if label not in all_refs:
                report._add(LintIssue(
                    severity="warning",
                    rule="unreferenced-label",
                    message=f"\\label{{{label}}} is defined but never referenced.",
                    line=locs[0],
                    suggestion="Remove the unused label or add a \\ref.",
                ))

    # Rule 9: long source lines
    def _check_long_lines(self, lines: List[str], report: LintReport, threshold: int = 500) -> None:
        """Flag source lines longer than *threshold* characters."""
        for lineno, line in enumerate(lines, start=1):
            if len(line) > threshold:
                report._add(LintIssue(
                    severity="warning",
                    rule="long-line",
                    message=f"Line is {len(line)} characters long (>{threshold}).",
                    line=lineno,
                    suggestion="Break the line for readability and to avoid overfull boxes.",
                ))

    # Rule 10: missing \caption in figure / table
    def _check_captions(self, lines: List[str], report: LintReport) -> None:
        """Check that figure and table environments contain a \\caption."""
        env_stack: List[Tuple[str, int]] = []
        env_has_caption: Dict[int, bool] = {}
        counter = 0

        for lineno, line in enumerate(lines, start=1):
            for m in _RE_BEGIN.finditer(line):
                env = m.group(1)
                if env in ("figure", "figure*", "table", "table*"):
                    counter += 1
                    env_stack.append((env, lineno))
                    env_has_caption[counter] = False

            if env_stack and _RE_CAPTION.search(line):
                env_has_caption[counter] = True

            for m in _RE_END.finditer(line):
                env = m.group(1)
                if env in ("figure", "figure*", "table", "table*") and env_stack:
                    _, begin_line = env_stack.pop()
                    if not env_has_caption.get(counter, False):
                        report._add(LintIssue(
                            severity="warning",
                            rule="missing-caption",
                            message=f"{env} environment (line {begin_line}) has no \\caption.",
                            line=begin_line,
                            suggestion=f"Add \\caption{{...}} inside the {env} environment.",
                        ))
                    counter -= 1

    # Rule 11: deprecated commands
    def _check_deprecated(self, lines: List[str], report: LintReport) -> None:
        """Flag deprecated font-switching commands."""
        for lineno, line in enumerate(lines, start=1):
            for old_cmd, modern in _DEPRECATED_COMMANDS.items():
                # Match the command followed by a non-alpha char or end of string
                pattern = re.escape(old_cmd) + r"(?![a-zA-Z])"
                for m in re.finditer(pattern, line):
                    report._add(LintIssue(
                        severity="warning",
                        rule="deprecated-command",
                        message=f"Deprecated command `{old_cmd}` used.",
                        line=lineno,
                        column=m.start() + 1,
                        suggestion=f"Use {modern} instead.",
                    ))

    # Rule 12: empty sections
    def _check_empty_sections(self, lines: List[str], report: LintReport) -> None:
        """Flag sections immediately followed by another section with nothing between."""
        prev_section: Optional[Tuple[str, str, int]] = None  # (level, title, lineno)

        for lineno, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            m = _RE_SECTION.match(stripped)
            if m:
                if prev_section is not None:
                    report._add(LintIssue(
                        severity="warning",
                        rule="empty-section",
                        message=f"\\{prev_section[0]}{{{prev_section[1]}}} at line {prev_section[2]} is empty.",
                        line=prev_section[2],
                        suggestion="Add content or remove the empty section.",
                    ))
                prev_section = (m.group(1), m.group(2), lineno)
            else:
                # Non-blank, non-section line resets
                prev_section = None

    # Rule 13: placeholder detection
    def _check_placeholders(self, lines: List[str], report: LintReport) -> None:
        """Detect placeholder / draft markers in the source."""
        for lineno, line in enumerate(lines, start=1):
            for m in _RE_PLACEHOLDER.finditer(line):
                report._add(LintIssue(
                    severity="warning",
                    rule="placeholder",
                    message=f"Placeholder text found: `{m.group()}`.",
                    line=lineno,
                    column=m.start() + 1,
                    suggestion="Replace with real content before publishing.",
                ))

    # Rule 14: non-ASCII outside math mode
    def _check_non_ascii(self, lines: List[str], report: LintReport) -> None:
        """Flag non-ASCII characters that appear outside math mode."""
        for lineno, line in enumerate(lines, start=1):
            for m in _RE_NON_ASCII.finditer(line):
                col = m.start()
                if not _is_in_math(line, col):
                    report._add(LintIssue(
                        severity="warning",
                        rule="non-ascii",
                        message=f"Non-ASCII character '{m.group()}' (U+{ord(m.group()):04X}) outside math mode.",
                        line=lineno,
                        column=col + 1,
                        suggestion="Use a LaTeX command (e.g., \\'{e}) or ensure UTF-8 input encoding.",
                    ))

    # Rule 15: missing ~ before \cite / \ref
    def _check_tilde_before_cite_ref(self, lines: List[str], report: LintReport) -> None:
        """Warn when \\cite or \\ref is not preceded by a non-breaking space ``~``."""
        for lineno, line in enumerate(lines, start=1):
            for m in _RE_CITE_NO_TILDE.finditer(line):
                # Skip if at the very start of the line (nothing precedes)
                if m.start() == 0:
                    continue
                report._add(LintIssue(
                    severity="warning",
                    rule="missing-tilde",
                    message="\\cite not preceded by `~` (non-breaking space).",
                    line=lineno,
                    column=m.start() + 1,
                    suggestion="Use `~\\cite{...}` to prevent a line break before the citation.",
                ))
            for m in _RE_REF_NO_TILDE.finditer(line):
                if m.start() == 0:
                    continue
                report._add(LintIssue(
                    severity="warning",
                    rule="missing-tilde",
                    message="\\ref not preceded by `~` (non-breaking space).",
                    line=lineno,
                    column=m.start() + 1,
                    suggestion="Use `~\\ref{...}` to prevent a line break before the reference.",
                ))


# ---------------------------------------------------------------------------
# Module-level convenience helper
# ---------------------------------------------------------------------------

def lint_tex_file(tex_path: str | Path) -> LintReport:
    """Lint a ``.tex`` file and return a :class:`LintReport`.

    This is a convenience wrapper around :class:`LaTeXLinter`.

    Parameters
    ----------
    tex_path : str or Path
        Path to the ``.tex`` file to lint.

    Returns
    -------
    LintReport
        The aggregated lint results.

    Example
    -------
    >>> report = lint_tex_file("paper.tex")
    >>> print(report.summary)
    """
    return LaTeXLinter(tex_path).lint()
