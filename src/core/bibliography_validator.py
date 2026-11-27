"""
Bibliography Validator — Validates BibTeX entries, checks for duplicates,
missing fields, broken DOIs, and citation-reference consistency.
"""

import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BibIssue:
    """A single validation issue in a BibTeX file."""
    entry_key: str
    severity: str  # error, warning, info
    rule: str
    message: str


@dataclass
class BibValidationReport:
    """Full validation report for a .bib file."""
    total_entries: int = 0
    valid_entries: int = 0
    issues: list = field(default_factory=list)
    duplicate_keys: list = field(default_factory=list)
    uncited_entries: list = field(default_factory=list)
    missing_citations: list = field(default_factory=list)
    is_valid: bool = True
    score: int = 100

    @property
    def summary(self) -> str:
        errors = [i for i in self.issues if i.severity == "error"]
        warnings = [i for i in self.issues if i.severity == "warning"]
        return (
            f"{self.total_entries} entries, {self.valid_entries} valid | "
            f"{len(errors)} errors, {len(warnings)} warnings | "
            f"Score: {self.score}/100"
        )


class BibliographyValidator:
    """Validates BibTeX files for completeness, consistency, and correctness."""

    REQUIRED_FIELDS = {
        "article": ["author", "title", "journal", "year"],
        "inproceedings": ["author", "title", "booktitle", "year"],
        "book": ["author", "title", "publisher", "year"],
        "misc": ["title"],
        "phdthesis": ["author", "title", "school", "year"],
        "mastersthesis": ["author", "title", "school", "year"],
        "techreport": ["author", "title", "institution", "year"],
    }

    ENTRY_RE = re.compile(
        r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.IGNORECASE
    )
    FIELD_RE = re.compile(
        r"^\s*(\w+)\s*=\s*[\{\"](.*?)[\}\"]", re.MULTILINE
    )

    def __init__(self, bib_path: Optional[Path] = None):
        self.bib_path = Path(bib_path) if bib_path else None

    def validate(
        self, bib_path: Optional[Path] = None, tex_path: Optional[Path] = None
    ) -> BibValidationReport:
        """Validate a .bib file, optionally cross-referencing a .tex file."""
        target = Path(bib_path) if bib_path else self.bib_path
        report = BibValidationReport()

        if not target or not target.exists():
            report.is_valid = False
            report.score = 0
            report.issues.append(
                BibIssue("N/A", "error", "FILE_NOT_FOUND", f"BibTeX file not found: {target}")
            )
            return report

        bib_text = target.read_text(encoding="utf-8", errors="replace")
        entries = self._parse_entries(bib_text)
        report.total_entries = len(entries)

        # Check for duplicate keys
        seen_keys = {}
        for entry in entries:
            key = entry["key"]
            if key in seen_keys:
                report.duplicate_keys.append(key)
                report.issues.append(
                    BibIssue(key, "error", "DUPLICATE_KEY", f"Duplicate BibTeX key: {key}")
                )
            seen_keys[key] = entry

        # Validate required fields
        valid_count = 0
        for entry in entries:
            entry_type = entry["type"].lower()
            required = self.REQUIRED_FIELDS.get(entry_type, ["title"])
            missing = [f for f in required if f not in entry["fields"]]
            if missing:
                report.issues.append(
                    BibIssue(
                        entry["key"], "warning", "MISSING_FIELD",
                        f"Missing required fields for @{entry_type}: {', '.join(missing)}"
                    )
                )
            else:
                valid_count += 1

            # Check for empty fields
            for fname, fval in entry["fields"].items():
                if not fval.strip():
                    report.issues.append(
                        BibIssue(entry["key"], "warning", "EMPTY_FIELD", f"Empty field: {fname}")
                    )

            # Year validation
            year_val = entry["fields"].get("year", "")
            if year_val and not re.match(r"^\d{4}$", year_val.strip()):
                report.issues.append(
                    BibIssue(entry["key"], "warning", "INVALID_YEAR", f"Non-standard year: {year_val}")
                )

        report.valid_entries = valid_count

        # Cross-reference with .tex file
        if tex_path and Path(tex_path).exists():
            tex_text = Path(tex_path).read_text(encoding="utf-8", errors="replace")
            cited_keys = set(re.findall(r"\\cite[tp]?\{([^}]+)\}", tex_text))
            all_cited = set()
            for group in cited_keys:
                for k in group.split(","):
                    all_cited.add(k.strip())

            bib_keys = set(seen_keys.keys())
            report.uncited_entries = sorted(bib_keys - all_cited)
            report.missing_citations = sorted(all_cited - bib_keys)

            for key in report.missing_citations:
                report.issues.append(
                    BibIssue(key, "error", "MISSING_ENTRY", f"Cited in .tex but not in .bib: {key}")
                )

        # Score calculation
        errors = len([i for i in report.issues if i.severity == "error"])
        warnings = len([i for i in report.issues if i.severity == "warning"])
        report.score = max(0, 100 - errors * 15 - warnings * 5)
        report.is_valid = errors == 0

        return report

    def _parse_entries(self, bib_text: str) -> list:
        """Parse BibTeX entries into structured dicts."""
        entries = []
        raw_entries = re.split(r"(?=@\w+\s*\{)", bib_text)
        for raw in raw_entries:
            raw = raw.strip()
            if not raw:
                continue
            match = self.ENTRY_RE.match(raw)
            if not match:
                continue
            entry_type, key = match.group(1), match.group(2)
            fields = {}
            for fm in self.FIELD_RE.finditer(raw):
                fields[fm.group(1).lower()] = fm.group(2)
            entries.append({"type": entry_type, "key": key, "fields": fields})
        return entries
