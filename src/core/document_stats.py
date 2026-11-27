"""
Document Stats — Generates readability metrics, Flesch-Kincaid scores,
vocabulary richness, and structural quality grades for LaTeX documents.
"""

import re
import math
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
from collections import Counter


@dataclass
class ReadabilityReport:
    """Readability and quality metrics for a LaTeX document."""
    flesch_reading_ease: float = 0.0
    flesch_kincaid_grade: float = 0.0
    gunning_fog_index: float = 0.0
    vocabulary_richness: float = 0.0
    unique_words: int = 0
    total_words: int = 0
    avg_sentence_length: float = 0.0
    avg_word_length: float = 0.0
    most_common_words: list = None
    reading_level: str = "Unknown"
    quality_grade: str = "B"

    def __post_init__(self):
        if self.most_common_words is None:
            self.most_common_words = []

    @property
    def summary(self) -> str:
        return (
            f"Flesch: {self.flesch_reading_ease:.1f} | "
            f"FK Grade: {self.flesch_kincaid_grade:.1f} | "
            f"Fog: {self.gunning_fog_index:.1f} | "
            f"Vocab Richness: {self.vocabulary_richness:.2%} | "
            f"Level: {self.reading_level} | Grade: {self.quality_grade}"
        )


class DocumentStats:
    """Computes readability and quality statistics for LaTeX documents."""

    STOP_WORDS = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
        "has", "have", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "can", "shall", "it", "its", "this", "that",
        "these", "those", "not", "as", "if", "than", "so", "no", "we", "our",
    }

    def analyze(self, tex_path: Path) -> ReadabilityReport:
        """Analyze a .tex file for readability metrics."""
        path = Path(tex_path)
        if not path.exists():
            return ReadabilityReport()
        text = path.read_text(encoding="utf-8", errors="replace")
        return self.analyze_text(text)

    def analyze_text(self, tex_text: str) -> ReadabilityReport:
        """Analyze LaTeX text for readability metrics."""
        report = ReadabilityReport()

        body = self._extract_body(tex_text)
        clean = self._strip_latex(body)

        words = re.findall(r"[a-zA-Z]+", clean.lower())
        if not words:
            return report

        sentences = [s.strip() for s in re.split(r"[.!?]+", clean) if s.strip()]
        num_sentences = max(len(sentences), 1)
        num_words = len(words)
        num_syllables = sum(self._count_syllables(w) for w in words)
        complex_words = [w for w in words if self._count_syllables(w) >= 3 and w not in self.STOP_WORDS]

        report.total_words = num_words
        unique = set(words) - self.STOP_WORDS
        report.unique_words = len(unique)

        content_words = [w for w in words if w not in self.STOP_WORDS]
        report.vocabulary_richness = len(set(content_words)) / max(len(content_words), 1)

        report.avg_sentence_length = num_words / num_sentences
        report.avg_word_length = sum(len(w) for w in words) / num_words

        report.flesch_reading_ease = round(
            206.835 - 1.015 * (num_words / num_sentences) - 84.6 * (num_syllables / num_words), 1
        )

        report.flesch_kincaid_grade = round(
            0.39 * (num_words / num_sentences) + 11.8 * (num_syllables / num_words) - 15.59, 1
        )

        report.gunning_fog_index = round(
            0.4 * ((num_words / num_sentences) + 100 * (len(complex_words) / num_words)), 1
        )

        word_freq = Counter(content_words)
        report.most_common_words = [w for w, _ in word_freq.most_common(15)]

        fre = report.flesch_reading_ease
        if fre >= 60:
            report.reading_level = "Standard"
        elif fre >= 30:
            report.reading_level = "Academic"
        elif fre >= 10:
            report.reading_level = "Specialized"
        else:
            report.reading_level = "Expert"

        grade = report.flesch_kincaid_grade
        if 10 <= grade <= 16:
            report.quality_grade = "A"
        elif 8 <= grade <= 18:
            report.quality_grade = "B"
        else:
            report.quality_grade = "C"

        return report

    def _extract_body(self, text: str) -> str:
        match = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", text, re.DOTALL)
        return match.group(1) if match else text

    def _strip_latex(self, text: str) -> str:
        text = re.sub(r"\\begin\{(?:equation|align|gather|multline|figure|table)[*]?\}.*?\\end\{(?:equation|align|gather|multline|figure|table)[*]?\}", " ", text, flags=re.DOTALL)
        text = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", text)
        text = re.sub(r"\\[a-zA-Z]+", " ", text)
        text = re.sub(r"[{}$\\~^%&]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def _count_syllables(self, word: str) -> int:
        word = word.lower()
        if len(word) <= 3:
            return 1
        word = re.sub(r"(?:es|ed|e)$", "", word) or word
        vowels = re.findall(r"[aeiouy]+", word)
        return max(len(vowels), 1)
