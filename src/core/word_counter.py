"""
Word Counter — Counts words, characters, sentences, paragraphs, sections,
figures, tables, citations, and reading time in LaTeX documents.
"""

import re
from pathlib import Path
from dataclasses import dataclass
from typing import Optional


@dataclass
class WordCountReport:
    """Document statistics report."""
    total_words: int = 0
    total_characters: int = 0
    total_sentences: int = 0
    total_paragraphs: int = 0
    total_sections: int = 0
    total_figures: int = 0
    total_tables: int = 0
    total_citations: int = 0
    total_equations: int = 0
    total_pages_estimate: float = 0.0
    reading_time_minutes: float = 0.0

    @property
    def summary(self) -> str:
        return (
            f"{self.total_words:,} words | {self.total_characters:,} chars | "
            f"{self.total_sentences} sentences | "
            f"{self.total_sections} sections | "
            f"{self.total_figures} figures | {self.total_tables} tables | "
            f"{self.total_citations} citations | "
            f"~{self.reading_time_minutes:.0f} min read | "
            f"~{self.total_pages_estimate:.1f} pages"
        )


class WordCounter:
    """Counts document metrics for LaTeX files."""

    WORDS_PER_PAGE = 300
    READING_WPM = 200

    def count(self, tex_path: Path) -> WordCountReport:
        """Count words, figures, tables, etc. in a .tex file."""
        path = Path(tex_path)
        report = WordCountReport()

        if not path.exists():
            return report

        text = path.read_text(encoding="utf-8", errors="replace")
        return self.count_text(text)

    def count_text(self, tex_text: str) -> WordCountReport:
        """Count document metrics from a LaTeX string."""
        report = WordCountReport()

        clean = re.sub(r"(?<!\\)%.*$", "", tex_text, flags=re.MULTILINE)

        report.total_sections = len(re.findall(r"\\(?:section|subsection|subsubsection|chapter)\{", clean))
        report.total_figures = len(re.findall(r"\\begin\{figure", clean))
        report.total_tables = len(re.findall(r"\\begin\{table", clean))
        report.total_citations = len(re.findall(r"\\cite[tp]?\{", clean))
        report.total_equations = len(re.findall(r"\\begin\{(?:equation|align|gather|multline)", clean))
        report.total_equations += len(re.findall(r"\$\$", clean)) // 2
        report.total_equations += len(re.findall(r"\\\[", clean))

        body = self._extract_body(clean)
        body = re.sub(r"\\begin\{[^}]*\}.*?\\end\{[^}]*\}", " ", body, flags=re.DOTALL)
        body = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", body)
        body = re.sub(r"\\[a-zA-Z]+", " ", body)
        body = re.sub(r"[{}$\\~^]", " ", body)
        body = re.sub(r"\s+", " ", body).strip()

        words = body.split()
        report.total_words = len(words)
        report.total_characters = len(body.replace(" ", ""))

        sentences = re.split(r"[.!?]+", body)
        report.total_sentences = len([s for s in sentences if s.strip()])

        paras = re.split(r"\n\s*\n|\\\\par\\b", clean)
        report.total_paragraphs = len([p for p in paras if p.strip()])

        report.total_pages_estimate = round(report.total_words / self.WORDS_PER_PAGE, 1)
        report.reading_time_minutes = round(report.total_words / self.READING_WPM, 1)

        return report

    def _extract_body(self, text: str) -> str:
        """Extract content between \\begin{document} and \\end{document}."""
        match = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", text, re.DOTALL)
        return match.group(1) if match else text
