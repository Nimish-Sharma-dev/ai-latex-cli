"""
Cross-Reference Checker — Validates all \\ref, \\label, \\eqref, \\pageref,
\\autoref, and \\hyperref links in a LaTeX document.
"""

import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class RefIssue:
    """A detected cross-reference problem."""
    ref_key: str
    severity: str
    rule: str
    message: str
    line: int = 0


@dataclass
class CrossRefReport:
    """Full cross-reference validation report."""
    total_labels: int = 0
    total_refs: int = 0
    issues: list = field(default_factory=list)
    undefined_refs: list = field(default_factory=list)
    unused_labels: list = field(default_factory=list)
    duplicate_labels: list = field(default_factory=list)
    is_valid: bool = True
    score: int = 100

    @property
    def summary(self) -> str:
        return (
            f"{self.total_labels} labels, {self.total_refs} references | "
            f"{len(self.undefined_refs)} undefined, "
            f"{len(self.unused_labels)} unused, "
            f"{len(self.duplicate_labels)} duplicates | "
            f"Score: {self.score}/100"
        )


class CrossReferenceChecker:
    """Validates label-reference consistency in LaTeX documents."""

    LABEL_RE = re.compile(r"\\label\{([^}]+)\}")
    REF_RE = re.compile(r"\\(?:ref|eqref|pageref|autoref|cref|Cref|nameref)\{([^}]+)\}")
    HYPERREF_RE = re.compile(r"\\hyperref\[([^\]]+)\]")

    def check(self, tex_path: Path) -> CrossRefReport:
        """Check cross-references in a .tex file."""
        report = CrossRefReport()
        path = Path(tex_path)

        if not path.exists():
            report.is_valid = False
            report.score = 0
            report.issues.append(
                RefIssue("N/A", "error", "FILE_NOT_FOUND", f"File not found: {tex_path}")
            )
            return report

        text = path.read_text(encoding="utf-8", errors="replace")
        lines = text.splitlines()

        labels = {}
        for i, line in enumerate(lines, 1):
            for m in self.LABEL_RE.finditer(line):
                key = m.group(1)
                if key in labels:
                    report.duplicate_labels.append(key)
                    report.issues.append(
                        RefIssue(key, "error", "DUPLICATE_LABEL",
                                 f"Duplicate \\label{{{key}}} (first at L{labels[key]}, also at L{i})", line=i)
                    )
                labels[key] = i

        refs = {}
        for i, line in enumerate(lines, 1):
            for m in self.REF_RE.finditer(line):
                key = m.group(1)
                refs.setdefault(key, []).append(i)
            for m in self.HYPERREF_RE.finditer(line):
                key = m.group(1)
                refs.setdefault(key, []).append(i)

        report.total_labels = len(labels)
        report.total_refs = sum(len(v) for v in refs.values())

        for key, line_nums in refs.items():
            if key not in labels:
                report.undefined_refs.append(key)
                report.issues.append(
                    RefIssue(key, "error", "UNDEFINED_REF",
                             f"\\ref{{{key}}} used but never defined with \\label", line=line_nums[0])
                )

        ref_keys = set(refs.keys())
        for key in labels:
            if key not in ref_keys:
                report.unused_labels.append(key)
                report.issues.append(
                    RefIssue(key, "warning", "UNUSED_LABEL",
                             f"\\label{{{key}}} defined but never referenced", line=labels[key])
                )

        errors = len([i for i in report.issues if i.severity == "error"])
        warnings = len([i for i in report.issues if i.severity == "warning"])
        report.score = max(0, 100 - errors * 15 - warnings * 5)
        report.is_valid = errors == 0

        return report

    def check_text(self, tex_text: str) -> CrossRefReport:
        """Check cross-references in a LaTeX string."""
        import tempfile
        with tempfile.NamedTemporaryFile(mode="w", suffix=".tex", delete=False, encoding="utf-8") as f:
            f.write(tex_text)
            tmp_path = Path(f.name)
        try:
            return self.check(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)
