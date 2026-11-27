"""
Plagiarism Checker — Detects duplicate/near-duplicate content within a LaTeX
document and across a corpus of .tex files using n-gram fingerprinting.
"""

import re
import hashlib
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class PlagiarismMatch:
    """A detected similarity match."""
    source_file: str
    target_file: str
    similarity: float
    matched_ngrams: int
    total_ngrams: int
    snippet: str = ""


@dataclass
class PlagiarismReport:
    """Report of plagiarism/duplicate content analysis."""
    files_scanned: int = 0
    matches: list = field(default_factory=list)
    self_duplicates: list = field(default_factory=list)
    max_similarity: float = 0.0
    is_clean: bool = True

    @property
    def summary(self) -> str:
        return (
            f"Scanned {self.files_scanned} files | "
            f"{len(self.matches)} cross-file matches | "
            f"{len(self.self_duplicates)} self-duplicates | "
            f"Max similarity: {self.max_similarity:.1%}"
        )


class PlagiarismChecker:
    """N-gram fingerprint based plagiarism and duplicate content detector."""

    def __init__(self, ngram_size: int = 5, threshold: float = 0.3):
        self.ngram_size = ngram_size
        self.threshold = threshold

    def check_file(self, tex_path: Path) -> PlagiarismReport:
        """Check a single .tex file for internal duplication."""
        report = PlagiarismReport(files_scanned=1)
        if not tex_path.exists():
            return report

        text = tex_path.read_text(encoding="utf-8", errors="replace")
        sections = self._split_sections(text)

        for i, (name_a, text_a) in enumerate(sections):
            for j, (name_b, text_b) in enumerate(sections):
                if j <= i:
                    continue
                sim = self._compute_similarity(text_a, text_b)
                if sim >= self.threshold:
                    report.self_duplicates.append(
                        PlagiarismMatch(
                            source_file=f"{tex_path.name}::{name_a}",
                            target_file=f"{tex_path.name}::{name_b}",
                            similarity=sim,
                            matched_ngrams=0,
                            total_ngrams=0,
                            snippet=text_a[:120].strip(),
                        )
                    )
                    report.max_similarity = max(report.max_similarity, sim)

        report.is_clean = len(report.self_duplicates) == 0
        return report

    def check_corpus(self, tex_files: list) -> PlagiarismReport:
        """Check a list of .tex files for cross-file similarity."""
        report = PlagiarismReport(files_scanned=len(tex_files))
        fingerprints = {}

        for fpath in tex_files:
            p = Path(fpath)
            if not p.exists():
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
            clean = self._clean_text(text)
            fingerprints[str(p)] = self._compute_fingerprints(clean)

        paths = list(fingerprints.keys())
        for i, path_a in enumerate(paths):
            for j, path_b in enumerate(paths):
                if j <= i:
                    continue
                fp_a = fingerprints[path_a]
                fp_b = fingerprints[path_b]
                if not fp_a or not fp_b:
                    continue
                common = fp_a & fp_b
                total = fp_a | fp_b
                sim = len(common) / len(total) if total else 0.0
                if sim >= self.threshold:
                    report.matches.append(
                        PlagiarismMatch(
                            source_file=path_a,
                            target_file=path_b,
                            similarity=sim,
                            matched_ngrams=len(common),
                            total_ngrams=len(total),
                        )
                    )
                    report.max_similarity = max(report.max_similarity, sim)

        report.is_clean = len(report.matches) == 0
        return report

    def _clean_text(self, text: str) -> str:
        """Strip LaTeX commands and normalize whitespace."""
        text = re.sub(r"\\[a-zA-Z]+\{[^}]*\}", " ", text)
        text = re.sub(r"\\[a-zA-Z]+", " ", text)
        text = re.sub(r"[{}$%&~^]", " ", text)
        text = re.sub(r"\s+", " ", text).strip().lower()
        return text

    def _compute_fingerprints(self, text: str) -> set:
        """Compute set of n-gram hashes."""
        words = text.split()
        if len(words) < self.ngram_size:
            return set()
        hashes = set()
        for i in range(len(words) - self.ngram_size + 1):
            gram = " ".join(words[i : i + self.ngram_size])
            hashes.add(hashlib.md5(gram.encode()).hexdigest())
        return hashes

    def _split_sections(self, text: str) -> list:
        """Split a LaTeX document into named sections."""
        parts = re.split(r"\\section\{([^}]+)\}", text)
        sections = []
        if len(parts) < 2:
            return [("document", text)]
        for i in range(1, len(parts), 2):
            name = parts[i].strip()
            body = parts[i + 1] if i + 1 < len(parts) else ""
            if len(body.split()) > 20:
                sections.append((name, body))
        return sections

    def _compute_similarity(self, text_a: str, text_b: str) -> float:
        """Jaccard similarity between two text blocks."""
        fp_a = self._compute_fingerprints(self._clean_text(text_a))
        fp_b = self._compute_fingerprints(self._clean_text(text_b))
        if not fp_a or not fp_b:
            return 0.0
        common = fp_a & fp_b
        total = fp_a | fp_b
        return len(common) / len(total) if total else 0.0
