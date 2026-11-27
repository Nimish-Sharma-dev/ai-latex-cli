"""
Glossary Manager — Manages glossary entries, acronyms, and nomenclature
for LaTeX documents using the glossaries package.
"""

import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class GlossaryEntry:
    """A single glossary or acronym entry."""
    key: str
    name: str
    description: str
    entry_type: str = "glossary"  # glossary, acronym, symbol
    symbol: str = ""
    first_use: str = ""
    sort_key: str = ""


class GlossaryManager:
    """Manages glossary entries and acronyms for LaTeX documents."""

    def __init__(self):
        self.entries: list = []

    def add_entry(self, key: str, name: str, description: str, entry_type: str = "glossary", symbol: str = "") -> GlossaryEntry:
        """Add a glossary or acronym entry."""
        entry = GlossaryEntry(
            key=key, name=name, description=description,
            entry_type=entry_type, symbol=symbol, sort_key=name.lower()
        )
        self.entries.append(entry)
        return entry

    def add_acronym(self, key: str, short: str, long: str) -> GlossaryEntry:
        """Add an acronym entry."""
        return self.add_entry(key, short, long, entry_type="acronym")

    def generate_preamble(self) -> str:
        """Generate the LaTeX preamble for glossary definitions."""
        lines = [
            r"\usepackage[acronym,toc]{glossaries}",
            r"\makeglossaries",
            "",
        ]

        glossary_entries = [e for e in self.entries if e.entry_type == "glossary"]
        acronym_entries = [e for e in self.entries if e.entry_type == "acronym"]
        symbol_entries = [e for e in self.entries if e.entry_type == "symbol"]

        for entry in sorted(glossary_entries, key=lambda e: e.sort_key):
            lines.append(
                f"\\newglossaryentry{{{entry.key}}}{{name={{{entry.name}}},description={{{entry.description}}}}}"
            )

        if acronym_entries:
            lines.append("")
            for entry in sorted(acronym_entries, key=lambda e: e.sort_key):
                lines.append(
                    f"\\newacronym{{{entry.key}}}{{{entry.name}}}{{{entry.description}}}"
                )

        if symbol_entries:
            lines.append("")
            for entry in sorted(symbol_entries, key=lambda e: e.sort_key):
                lines.append(
                    f"\\newglossaryentry{{{entry.key}}}{{name={{{entry.symbol}}},description={{{entry.description}}},type=symbols}}"
                )

        return "\n".join(lines)

    def generate_printglossary(self) -> str:
        """Generate the \\printglossary commands for the document body."""
        lines = [r"\printglossary[title=Glossary]"]
        if any(e.entry_type == "acronym" for e in self.entries):
            lines.append(r"\printglossary[type=\acronymtype,title=List of Acronyms]")
        return "\n".join(lines)

    def extract_from_tex(self, tex_text: str) -> list:
        """Extract existing glossary entries from a .tex document."""
        extracted = []

        for m in re.finditer(r"\\newglossaryentry\{(\w+)\}\{name=\{([^}]+)\},\s*description=\{([^}]+)\}\}", tex_text):
            extracted.append(GlossaryEntry(
                key=m.group(1), name=m.group(2), description=m.group(3), entry_type="glossary"
            ))

        for m in re.finditer(r"\\newacronym\{(\w+)\}\{([^}]+)\}\{([^}]+)\}", tex_text):
            extracted.append(GlossaryEntry(
                key=m.group(1), name=m.group(2), description=m.group(3), entry_type="acronym"
            ))

        self.entries.extend(extracted)
        return extracted

    def find_undefined_usage(self, tex_text: str) -> list:
        """Find \\gls{} or \\acrshort{} references without definitions."""
        defined_keys = {e.key for e in self.entries}
        used_keys = set(re.findall(r"\\(?:gls|Gls|GLS|acrshort|acrlong|acrfull)\{(\w+)\}", tex_text))
        return sorted(used_keys - defined_keys)
