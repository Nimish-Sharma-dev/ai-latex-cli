"""
Document Differ — Compares two LaTeX documents and produces a structured
diff report with section-level and line-level change tracking.
"""

import difflib
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SectionDiff:
    """Diff for a single section."""
    section_name: str
    status: str  # added, removed, modified, unchanged
    additions: int = 0
    deletions: int = 0
    diff_lines: list = field(default_factory=list)


@dataclass
class DocumentDiffReport:
    """Full diff report between two LaTeX documents."""
    file_a: str = ""
    file_b: str = ""
    sections: list = field(default_factory=list)
    total_additions: int = 0
    total_deletions: int = 0
    similarity_ratio: float = 1.0
    has_changes: bool = False

    @property
    def summary(self) -> str:
        modified = len([s for s in self.sections if s.status == "modified"])
        added = len([s for s in self.sections if s.status == "added"])
        removed = len([s for s in self.sections if s.status == "removed"])
        return (
            f"+{self.total_additions} -{self.total_deletions} lines | "
            f"{modified} modified, {added} added, {removed} removed sections | "
            f"Similarity: {self.similarity_ratio:.1%}"
        )


class DocumentDiffer:
    """Compares LaTeX documents at section and line level."""

    SECTION_RE = re.compile(r"\\(?:section|subsection|chapter)\{([^}]+)\}")

    def diff(self, file_a: Path, file_b: Path) -> DocumentDiffReport:
        """Compare two .tex files and return a structured diff report."""
        report = DocumentDiffReport(file_a=str(file_a), file_b=str(file_b))

        if not Path(file_a).exists() or not Path(file_b).exists():
            report.has_changes = True
            return report

        text_a = Path(file_a).read_text(encoding="utf-8", errors="replace")
        text_b = Path(file_b).read_text(encoding="utf-8", errors="replace")

        lines_a = text_a.splitlines(keepends=True)
        lines_b = text_b.splitlines(keepends=True)

        # Overall similarity
        matcher = difflib.SequenceMatcher(None, lines_a, lines_b)
        report.similarity_ratio = matcher.ratio()

        # Line-level stats
        diff_lines = list(difflib.unified_diff(lines_a, lines_b, lineterm=""))
        report.total_additions = sum(1 for l in diff_lines if l.startswith("+") and not l.startswith("+++"))
        report.total_deletions = sum(1 for l in diff_lines if l.startswith("-") and not l.startswith("---"))
        report.has_changes = report.total_additions > 0 or report.total_deletions > 0

        # Section-level diff
        sections_a = self._extract_sections(text_a)
        sections_b = self._extract_sections(text_b)

        all_names = list(dict.fromkeys(list(sections_a.keys()) + list(sections_b.keys())))

        for name in all_names:
            body_a = sections_a.get(name, "")
            body_b = sections_b.get(name, "")

            if not body_a and body_b:
                status = "added"
            elif body_a and not body_b:
                status = "removed"
            elif body_a == body_b:
                status = "unchanged"
            else:
                status = "modified"

            sec_lines_a = body_a.splitlines(keepends=True)
            sec_lines_b = body_b.splitlines(keepends=True)
            sec_diff = list(difflib.unified_diff(sec_lines_a, sec_lines_b, lineterm=""))
            adds = sum(1 for l in sec_diff if l.startswith("+") and not l.startswith("+++"))
            dels = sum(1 for l in sec_diff if l.startswith("-") and not l.startswith("---"))

            report.sections.append(SectionDiff(
                section_name=name,
                status=status,
                additions=adds,
                deletions=dels,
                diff_lines=sec_diff[:50],
            ))

        return report

    def diff_text(self, text_a: str, text_b: str) -> str:
        """Return a unified diff string."""
        lines_a = text_a.splitlines(keepends=True)
        lines_b = text_b.splitlines(keepends=True)
        return "".join(difflib.unified_diff(lines_a, lines_b, fromfile="before", tofile="after"))

    def _extract_sections(self, text: str) -> dict:
        """Extract sections from LaTeX text."""
        parts = self.SECTION_RE.split(text)
        sections = {}
        if len(parts) < 2:
            sections["preamble"] = text
            return sections
        sections["preamble"] = parts[0]
        for i in range(1, len(parts), 2):
            name = parts[i].strip()
            body = parts[i + 1] if i + 1 < len(parts) else ""
            sections[name] = body
        return sections
