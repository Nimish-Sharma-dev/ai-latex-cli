"""
Table Generator — Generates publication-ready LaTeX tables from CSV, JSON,
dictionaries, and dataframe-like structures with booktabs styling.
"""

import csv
import json
import io
import re
from pathlib import Path
from typing import Optional, Union


class TableGenerator:
    """Generates LaTeX tables from structured data sources."""

    STYLES = {
        "booktabs": {
            "top": r"\toprule",
            "mid": r"\midrule",
            "bottom": r"\bottomrule",
            "packages": [r"\usepackage{booktabs}"],
        },
        "basic": {
            "top": r"\hline",
            "mid": r"\hline",
            "bottom": r"\hline",
            "packages": [],
        },
        "longtable": {
            "top": r"\toprule",
            "mid": r"\midrule",
            "bottom": r"\bottomrule",
            "packages": [r"\usepackage{booktabs}", r"\usepackage{longtable}"],
        },
    }

    def __init__(self, style: str = "booktabs"):
        self.style = style if style in self.STYLES else "booktabs"

    def from_csv(self, csv_path: Path, caption: Optional[str] = None, label: Optional[str] = None) -> str:
        """Generate a LaTeX table from a CSV file."""
        path = Path(csv_path)
        if not path.exists():
            return f"% Error: CSV file not found: {csv_path}"
        with open(path, encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        if not rows:
            return "% Error: Empty CSV file"
        headers = rows[0]
        data = rows[1:]
        return self._build_table(headers, data, caption, label)

    def from_json(self, json_path: Path, caption: Optional[str] = None, label: Optional[str] = None) -> str:
        """Generate a LaTeX table from a JSON array of objects."""
        path = Path(json_path)
        if not path.exists():
            return f"% Error: JSON file not found: {json_path}"
        with open(path, encoding="utf-8") as f:
            records = json.load(f)
        if not records or not isinstance(records, list):
            return "% Error: JSON must be an array of objects"
        headers = list(records[0].keys())
        data = [[str(r.get(h, "")) for h in headers] for r in records]
        return self._build_table(headers, data, caption, label)

    def from_dict(self, headers: list, rows: list, caption: Optional[str] = None, label: Optional[str] = None) -> str:
        """Generate a LaTeX table from headers list and rows list of lists."""
        str_rows = [[str(cell) for cell in row] for row in rows]
        return self._build_table(headers, str_rows, caption, label)

    def from_string(self, csv_string: str, caption: Optional[str] = None, label: Optional[str] = None) -> str:
        """Generate a LaTeX table from a CSV-formatted string."""
        reader = csv.reader(io.StringIO(csv_string))
        rows = list(reader)
        if not rows:
            return "% Error: Empty data"
        headers = rows[0]
        data = rows[1:]
        return self._build_table(headers, data, caption, label)

    def _escape_latex(self, text: str) -> str:
        """Escape special LaTeX characters."""
        replacements = {
            "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
            "_": r"\_", "{": r"\{", "}": r"\}",
        }
        for char, escaped in replacements.items():
            text = text.replace(char, escaped)
        return text

    def _build_table(self, headers: list, data: list, caption: Optional[str], label: Optional[str]) -> str:
        """Build the final LaTeX table string."""
        s = self.STYLES[self.style]
        ncols = len(headers)
        col_spec = "l" + "c" * (ncols - 1) if ncols > 1 else "l"

        lines = []
        if self.style == "longtable":
            lines.append(f"\\begin{{longtable}}{{{col_spec}}}")
        else:
            lines.append("\\begin{table}[htbp]")
            lines.append("\\centering")
            lines.append(f"\\begin{{tabular}}{{{col_spec}}}")

        lines.append(s["top"])

        escaped_headers = [f"\\textbf{{{self._escape_latex(h)}}}" for h in headers]
        lines.append(" & ".join(escaped_headers) + " \\\\")
        lines.append(s["mid"])

        for row in data:
            padded = row + [""] * (ncols - len(row))
            escaped = [self._escape_latex(cell) for cell in padded[:ncols]]
            lines.append(" & ".join(escaped) + " \\\\")

        lines.append(s["bottom"])

        if self.style == "longtable":
            if caption:
                lines.append(f"\\caption{{{self._escape_latex(caption)}}}")
            if label:
                lines.append(f"\\label{{{label}}}")
            lines.append("\\end{longtable}")
        else:
            lines.append("\\end{tabular}")
            if caption:
                lines.append(f"\\caption{{{self._escape_latex(caption)}}}")
            if label:
                lines.append(f"\\label{{{label}}}")
            lines.append("\\end{table}")

        return "\n".join(lines)
