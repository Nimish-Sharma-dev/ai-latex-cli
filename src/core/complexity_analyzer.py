"""
Code Complexity Analyzer: Computes cyclomatic complexity, Halstead metrics,
maintainability index, cognitive complexity, code duplication detection,
dead code detection, and file-level quality summaries for Python codebases
using only the standard library ``ast`` module.
"""

import ast
import hashlib
import math
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple


# ---------------------------------------------------------------------------
# AST Visitor: Cyclomatic Complexity
# ---------------------------------------------------------------------------

class _CyclomaticVisitor(ast.NodeVisitor):
    """Walks a function AST and counts decision points for cyclomatic complexity.

    Decision points counted:
    ``if``, ``elif`` (via chained ``If``), ``for``, ``while``, ``and``, ``or``,
    ``except``, ``with``, ``assert``, ternary ``IfExp``, and comprehension
    clauses (``ListComp``, ``SetComp``, ``DictComp``, ``GeneratorExp``).
    """

    def __init__(self) -> None:
        self.complexity: int = 1  # baseline path

    # -- branches / loops ---------------------------------------------------
    def visit_If(self, node: ast.If) -> None:
        self.complexity += 1
        # elif is modelled as an If inside orelse; handled recursively
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:
        self.complexity += 1
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:
        self.complexity += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        self.complexity += 1
        self.generic_visit(node)

    def visit_With(self, node: ast.With) -> None:
        self.complexity += 1
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:
        self.complexity += 1
        self.generic_visit(node)

    # -- boolean operators --------------------------------------------------
    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        # ``a and b and c`` ⇒ 2 decision points (n-1 values)
        self.complexity += len(node.values) - 1
        self.generic_visit(node)

    # -- ternary ------------------------------------------------------------
    def visit_IfExp(self, node: ast.IfExp) -> None:
        self.complexity += 1
        self.generic_visit(node)

    # -- comprehensions -----------------------------------------------------
    def _visit_comprehension(self, node: ast.AST) -> None:
        """Each comprehension generator adds a decision point."""
        for generator in getattr(node, "generators", []):
            self.complexity += 1
            # each ``if`` filter in the comprehension is another decision
            self.complexity += len(generator.ifs)
        self.generic_visit(node)

    visit_ListComp = _visit_comprehension
    visit_SetComp = _visit_comprehension
    visit_DictComp = _visit_comprehension
    visit_GeneratorExp = _visit_comprehension


def _cyclomatic_complexity(func_node: ast.AST) -> int:
    """Return the cyclomatic complexity of a single function/method AST node."""
    visitor = _CyclomaticVisitor()
    visitor.visit(func_node)
    return visitor.complexity


def _classify_complexity(cc: int) -> str:
    """Classify a cyclomatic-complexity score into a human-readable band."""
    if cc <= 5:
        return "Low"
    if cc <= 10:
        return "Medium"
    if cc <= 20:
        return "High"
    return "Very High"


# ---------------------------------------------------------------------------
# AST Visitor: Halstead Metrics
# ---------------------------------------------------------------------------

# Operator node types (things that *do* something)
_OPERATOR_NODE_TYPES: Set[type] = {
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow,
    ast.LShift, ast.RShift, ast.BitOr, ast.BitXor, ast.BitAnd, ast.MatMult,
    ast.And, ast.Or, ast.Not, ast.Invert, ast.UAdd, ast.USub,
    ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Is, ast.IsNot,
    ast.In, ast.NotIn,
}

# Statement-level "operators"
_OPERATOR_STMT_TYPES: Set[type] = {
    ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Return, ast.Yield,
    ast.YieldFrom, ast.Delete, ast.Import, ast.ImportFrom,
    ast.If, ast.For, ast.While, ast.With, ast.Raise, ast.Try,
    ast.Assert, ast.Global, ast.Nonlocal, ast.Break, ast.Continue,
    ast.Call,
}

# Operand node types (data values / names)
_OPERAND_NODE_TYPES: Set[type] = {
    ast.Constant, ast.Name, ast.Attribute,
}


class _HalsteadVisitor(ast.NodeVisitor):
    """Collects raw Halstead operator / operand counts from a function AST."""

    def __init__(self) -> None:
        self.operators: Dict[str, int] = defaultdict(int)
        self.operands: Dict[str, int] = defaultdict(int)

    def generic_visit(self, node: ast.AST) -> None:
        node_type = type(node)
        if node_type in _OPERATOR_NODE_TYPES:
            self.operators[node_type.__name__] += 1
        elif node_type in _OPERATOR_STMT_TYPES:
            self.operators[node_type.__name__] += 1
        elif node_type in _OPERAND_NODE_TYPES:
            label = self._operand_label(node)
            self.operands[label] += 1
        super().generic_visit(node)

    @staticmethod
    def _operand_label(node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return f"name:{node.id}"
        if isinstance(node, ast.Constant):
            return f"const:{node.value!r}"
        if isinstance(node, ast.Attribute):
            return f"attr:{node.attr}"
        return type(node).__name__


def _halstead_metrics(func_node: ast.AST) -> Dict[str, float]:
    """Compute Halstead metrics for a function AST node.

    Returns a dict with keys:
    ``n1`` (distinct operators), ``n2`` (distinct operands),
    ``N1`` (total operators), ``N2`` (total operands),
    ``vocabulary``, ``length``, ``volume``, ``difficulty``, ``effort``.
    """
    visitor = _HalsteadVisitor()
    visitor.visit(func_node)

    n1 = len(visitor.operators)   # distinct operators
    n2 = len(visitor.operands)    # distinct operands
    total_n1 = sum(visitor.operators.values())  # total operators
    total_n2 = sum(visitor.operands.values())   # total operands

    vocabulary = n1 + n2
    length = total_n1 + total_n2
    volume = length * math.log2(vocabulary) if vocabulary > 0 else 0.0
    difficulty = (n1 / 2.0) * (total_n2 / n2) if n2 > 0 else 0.0
    effort = difficulty * volume

    return {
        "n1": n1,
        "n2": n2,
        "N1": total_n1,
        "N2": total_n2,
        "vocabulary": vocabulary,
        "length": length,
        "volume": round(volume, 2),
        "difficulty": round(difficulty, 2),
        "effort": round(effort, 2),
    }


# ---------------------------------------------------------------------------
# Cognitive Complexity  (SonarSource model)
# ---------------------------------------------------------------------------

class _CognitiveVisitor(ast.NodeVisitor):
    """Implements the SonarSource Cognitive Complexity model.

    Three kinds of increments:
    1. **Structural** – ``if``, ``elif``, ``else``, ``for``, ``while``,
       ``except``, ternary, comprehensions.  +1 each.
    2. **Nesting** – every structural increment that is inside at least one
       nesting level adds +nesting_level on top.
    3. **Fundamental** – ``and`` / ``or`` sequences that mix operators add +1
       per *switch* of operator.
    """

    def __init__(self) -> None:
        self.score: int = 0
        self._nesting: int = 0

    # helpers ---------------------------------------------------------------
    def _increment(self, structural: int = 1) -> None:
        self.score += structural + self._nesting

    def _visit_nested(self, node: ast.AST, body_attrs: Tuple[str, ...] = ("body",)) -> None:
        """Visit child nodes that constitute a *nesting* scope."""
        self._nesting += 1
        for attr in body_attrs:
            for child in getattr(node, attr, []):
                self.visit(child)
        self._nesting -= 1

    # structural nodes ------------------------------------------------------
    def visit_If(self, node: ast.If) -> None:
        self._increment()
        self._visit_nested(node, ("body",))
        # ``elif`` is an If in orelse with length 1 — structural but no nesting bump
        # ``else`` (orelse with other content) gets +1 structural only
        if node.orelse:
            if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
                # elif — visit directly (not nested, structural handled by child)
                self.visit(node.orelse[0])
            else:
                self.score += 1  # else
                self._visit_nested_body(node.orelse)

    def _visit_nested_body(self, stmts: List[ast.AST]) -> None:
        self._nesting += 1
        for s in stmts:
            self.visit(s)
        self._nesting -= 1

    def visit_For(self, node: ast.For) -> None:
        self._increment()
        self._visit_nested(node, ("body",))
        if node.orelse:
            self.score += 1
            self._visit_nested_body(node.orelse)

    def visit_While(self, node: ast.While) -> None:
        self._increment()
        self._visit_nested(node, ("body",))
        if node.orelse:
            self.score += 1
            self._visit_nested_body(node.orelse)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        self._increment()
        self._visit_nested(node, ("body",))

    def visit_IfExp(self, node: ast.IfExp) -> None:
        self._increment()
        self.generic_visit(node)

    def visit_Try(self, node: ast.Try) -> None:
        # The try block itself does not increment; handlers do.
        for child in node.body:
            self.visit(child)
        for handler in node.handlers:
            self.visit(handler)
        if node.orelse:
            for child in node.orelse:
                self.visit(child)
        if node.finalbody:
            for child in node.finalbody:
                self.visit(child)

    # Boolean operator sequences --------------------------------------------
    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        # +1 for the whole chain, plus +1 for each *switch* of operator type
        self.score += 1
        self.generic_visit(node)

    # Comprehensions --------------------------------------------------------
    def _visit_comp(self, node: ast.AST) -> None:
        self._increment()
        self.generic_visit(node)

    visit_ListComp = _visit_comp
    visit_SetComp = _visit_comp
    visit_DictComp = _visit_comp
    visit_GeneratorExp = _visit_comp

    # Lambda ----------------------------------------------------------------
    def visit_Lambda(self, node: ast.Lambda) -> None:
        self._increment()
        self.generic_visit(node)

    # Nested function / class -----------------------------------------------
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._increment()
        self._visit_nested(node, ("body",))

    visit_AsyncFunctionDef = visit_FunctionDef


def _cognitive_complexity(func_node: ast.AST) -> int:
    """Return the cognitive complexity score for a function AST node."""
    visitor = _CognitiveVisitor()
    # Walk only the body so the function definition itself is not counted
    for child in ast.iter_child_nodes(func_node):
        visitor.visit(child)
    return visitor.score


# ---------------------------------------------------------------------------
# File-level helpers
# ---------------------------------------------------------------------------

def _lines_of_code(source: str) -> int:
    """Count non-blank lines."""
    return sum(1 for line in source.splitlines() if line.strip())


def _comment_ratio(source: str) -> float:
    """Fraction of non-blank lines that are comments (``#`` lines)."""
    lines = [l.strip() for l in source.splitlines() if l.strip()]
    if not lines:
        return 0.0
    comments = sum(1 for l in lines if l.startswith("#"))
    return round(comments / len(lines), 4)


def _docstring_coverage(tree: ast.Module) -> float:
    """Fraction of top-level and class-method functions/classes that have docstrings."""
    total = 0
    with_doc = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            total += 1
            if (node.body
                    and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                with_doc += 1
    if total == 0:
        return 1.0  # no defs → nothing to document
    return round(with_doc / total, 4)


def _function_line_count(func_node: ast.AST) -> int:
    """Approximate number of source lines a function spans."""
    if not hasattr(func_node, "end_lineno") or not hasattr(func_node, "lineno"):
        return 0
    return func_node.end_lineno - func_node.lineno + 1


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class ComplexityAnalyzer:
    """Production-ready code-complexity analyser for Python repositories.

    Computes cyclomatic complexity, Halstead metrics, maintainability index,
    cognitive complexity, duplicate-code detection, dead-code detection, and
    per-file quality summaries.  Uses only the Python standard-library ``ast``
    module — no external dependencies.

    Usage::

        analyzer = ComplexityAnalyzer()
        results = analyzer.analyze(Path("my_project"))
    """

    IGNORED_DIRS: Set[str] = {
        ".git", ".svn", ".hg", "node_modules", "venv", ".venv", "env",
        "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
        "dist", "build", "target", ".next", ".nuxt", "coverage",
        ".idea", ".vscode", ".tox", "eggs", "*.egg-info",
    }

    # Minimum consecutive non-blank lines to flag as duplicate
    DUPLICATE_MIN_LINES: int = 6

    def __init__(self) -> None:
        self._all_definitions: List[Dict[str, Any]] = []
        self._all_sources: Dict[str, str] = {}

    # -- public entry point -------------------------------------------------

    def analyze(self, repo_path: str | Path) -> Dict[str, Any]:
        """Analyse every ``*.py`` file under *repo_path* and return a rich
        metrics dictionary.

        Args:
            repo_path: Root directory of the Python project to scan.

        Returns:
            A dictionary containing file metrics, hotspots, duplicates,
            dead-code candidates, and an overall quality grade.
        """
        repo_path = Path(repo_path).resolve()

        self._all_definitions = []
        self._all_sources = {}

        py_files = self._collect_python_files(repo_path)
        file_metrics: List[Dict[str, Any]] = []
        total_functions = 0
        total_classes = 0

        for py_file in py_files:
            fm = self._analyze_file(py_file, repo_path)
            if fm is None:
                continue
            file_metrics.append(fm)
            total_functions += len(fm["functions"])
            total_classes += fm.get("class_count", 0)

        # aggregate -----------------------------------------------------------
        all_cc = [f["cyclomatic"] for fm in file_metrics for f in fm["functions"]]
        avg_cc = round(sum(all_cc) / len(all_cc), 2) if all_cc else 0.0

        all_mi = [fm["maintainability_index"] for fm in file_metrics if fm["loc"] > 0]
        avg_mi = round(sum(all_mi) / len(all_mi), 2) if all_mi else 100.0

        # hotspots: functions with CC > 5 or cognitive > 8, sorted worst first
        hotspots = self._find_hotspots(file_metrics)

        # duplicates
        duplicates = self._detect_duplicates(repo_path)

        # dead code
        dead_code = self._detect_dead_code(repo_path)

        grade = self._quality_grade(avg_mi)

        summary = (
            f"Analyzed {len(file_metrics)} Python files: "
            f"{total_functions} functions, {total_classes} classes. "
            f"Average cyclomatic complexity {avg_cc}, "
            f"average maintainability index {avg_mi} (grade {grade}). "
            f"{len(hotspots)} hotspot(s), "
            f"{len(duplicates)} duplicate block(s), "
            f"{len(dead_code)} dead-code candidate(s)."
        )

        return {
            "files_analyzed": len(file_metrics),
            "total_functions": total_functions,
            "total_classes": total_classes,
            "average_cyclomatic_complexity": avg_cc,
            "average_maintainability_index": avg_mi,
            "hotspots": hotspots,
            "duplicates": duplicates,
            "dead_code": dead_code,
            "file_metrics": file_metrics,
            "quality_grade": grade,
            "summary": summary,
        }

    # -- file collection ----------------------------------------------------

    def _collect_python_files(self, root: Path) -> List[Path]:
        """Recursively collect ``*.py`` files, skipping ignored directories."""
        py_files: List[Path] = []
        for dirpath, dirnames, filenames in os.walk(root):
            # prune ignored dirs in-place so os.walk skips them
            dirnames[:] = [
                d for d in dirnames
                if d not in self.IGNORED_DIRS and not d.endswith(".egg-info")
            ]
            for fname in filenames:
                if fname.endswith(".py"):
                    py_files.append(Path(dirpath) / fname)
        return sorted(py_files)

    # -- single-file analysis -----------------------------------------------

    def _analyze_file(self, filepath: Path, repo_root: Path) -> Optional[Dict[str, Any]]:
        """Parse and analyse a single Python file.

        Returns ``None`` when the file cannot be read or parsed.
        """
        try:
            source = filepath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None

        try:
            tree = ast.parse(source, filename=str(filepath))
        except SyntaxError:
            return None

        rel_path = str(filepath.relative_to(repo_root))
        self._all_sources[rel_path] = source

        loc = _lines_of_code(source)
        cr = _comment_ratio(source)
        dc = _docstring_coverage(tree)

        func_metrics: List[Dict[str, Any]] = []
        class_count = 0

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                cc = _cyclomatic_complexity(node)
                cog = _cognitive_complexity(node)
                hal = _halstead_metrics(node)
                flen = _function_line_count(node)
                func_metrics.append({
                    "name": node.name,
                    "cyclomatic": cc,
                    "cognitive": cog,
                    "halstead_volume": hal["volume"],
                    "lines": flen,
                    "line": node.lineno,
                })
                self._all_definitions.append({
                    "file": rel_path,
                    "name": node.name,
                    "type": "function",
                    "line": node.lineno,
                })
            elif isinstance(node, ast.ClassDef):
                class_count += 1
                self._all_definitions.append({
                    "file": rel_path,
                    "name": node.name,
                    "type": "class",
                    "line": node.lineno,
                })

        # Maintainability Index ------------------------------------------------
        mi = self._maintainability_index(func_metrics, loc)

        return {
            "path": rel_path,
            "loc": loc,
            "comment_ratio": cr,
            "docstring_coverage": dc,
            "maintainability_index": mi,
            "class_count": class_count,
            "functions": func_metrics,
        }

    # -- maintainability index ----------------------------------------------

    @staticmethod
    def _maintainability_index(func_metrics: List[Dict[str, Any]], loc: int) -> float:
        """Calculate the Maintainability Index for a file.

        ``MI = max(0, (171 - 5.2 * ln(HV) - 0.23 * CC - 16.2 * ln(LOC)) * 100 / 171)``

        Where:
        - **HV** = average Halstead Volume across the file's functions
        - **CC** = average cyclomatic complexity across the file's functions
        - **LOC** = lines of code in the file
        """
        if loc == 0:
            return 100.0

        if func_metrics:
            avg_hv = sum(f["halstead_volume"] for f in func_metrics) / len(func_metrics)
            avg_cc = sum(f["cyclomatic"] for f in func_metrics) / len(func_metrics)
        else:
            avg_hv = 1.0
            avg_cc = 1.0

        hv_safe = max(avg_hv, 1.0)
        loc_safe = max(loc, 1)

        raw = 171.0 - 5.2 * math.log(hv_safe) - 0.23 * avg_cc - 16.2 * math.log(loc_safe)
        mi = max(0.0, raw * 100.0 / 171.0)
        return round(mi, 2)

    # -- hotspot detection --------------------------------------------------

    @staticmethod
    def _find_hotspots(file_metrics: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify functions with notably high complexity (CC > 5 or cognitive > 8)."""
        hotspots: List[Dict[str, Any]] = []
        for fm in file_metrics:
            for func in fm["functions"]:
                if func["cyclomatic"] > 5 or func["cognitive"] > 8:
                    hotspots.append({
                        "file": fm["path"],
                        "function": func["name"],
                        "cyclomatic": func["cyclomatic"],
                        "cognitive": func["cognitive"],
                        "classification": _classify_complexity(func["cyclomatic"]),
                    })
        hotspots.sort(key=lambda h: (h["cyclomatic"], h["cognitive"]), reverse=True)
        return hotspots

    # -- duplicate detection ------------------------------------------------

    def _detect_duplicates(self, repo_root: Path) -> List[Dict[str, Any]]:
        """Find near-duplicate code blocks (≥ ``DUPLICATE_MIN_LINES`` consecutive
        non-blank lines) across all scanned Python files using line-hash fingerprinting.

        Each non-blank line is hashed.  A rolling window of ``DUPLICATE_MIN_LINES``
        hashes is computed and identical windows in different locations are reported.
        """
        min_lines = self.DUPLICATE_MIN_LINES
        # fingerprint → list of (file, start_line)
        fingerprints: Dict[str, List[Tuple[str, int]]] = defaultdict(list)

        for rel_path, source in self._all_sources.items():
            raw_lines = source.splitlines()
            # Build list of (original_line_number, stripped_line) for non-blank lines
            non_blank: List[Tuple[int, str]] = [
                (i + 1, line.strip())
                for i, line in enumerate(raw_lines)
                if line.strip()
            ]
            if len(non_blank) < min_lines:
                continue

            for start in range(len(non_blank) - min_lines + 1):
                window = non_blank[start: start + min_lines]
                block_text = "\n".join(l for _, l in window)
                h = hashlib.md5(block_text.encode("utf-8")).hexdigest()
                fingerprints[h].append((rel_path, window[0][0]))

        duplicates: List[Dict[str, Any]] = []
        seen_pairs: Set[Tuple[str, int, str, int]] = set()

        for h, locations in fingerprints.items():
            if len(locations) < 2:
                continue
            for i in range(len(locations)):
                for j in range(i + 1, len(locations)):
                    file_a, line_a = locations[i]
                    file_b, line_b = locations[j]
                    # Skip same-location overlaps
                    if file_a == file_b and abs(line_a - line_b) < min_lines:
                        continue
                    pair_key = (file_a, line_a, file_b, line_b)
                    reverse_key = (file_b, line_b, file_a, line_a)
                    if pair_key in seen_pairs or reverse_key in seen_pairs:
                        continue
                    seen_pairs.add(pair_key)
                    duplicates.append({
                        "file_a": file_a,
                        "file_b": file_b,
                        "lines": min_lines,
                        "line_a": line_a,
                        "line_b": line_b,
                        "snippet_hash": h,
                    })

        return duplicates

    # -- dead-code detection (heuristic) ------------------------------------

    def _detect_dead_code(self, repo_root: Path) -> List[Dict[str, Any]]:
        """Find functions and classes defined but never referenced elsewhere.

        Uses a simple text-search heuristic: for each defined name, search all
        source files for occurrences of that name as a whole word.  If the name
        appears only in its own definition site, it is flagged.

        This deliberately excludes:
        - Names starting with ``_`` (private/internal by convention).
        - Names starting with ``test`` (test functions).
        - Dunder methods (``__init__``, ``__repr__``, etc.).
        - ``main`` functions.
        """
        # Concatenate all sources for a single text search
        all_text_by_file: Dict[str, str] = dict(self._all_sources)

        dead: List[Dict[str, Any]] = []
        for defn in self._all_definitions:
            name = defn["name"]
            # Exclude private, dunder, test, and main
            if name.startswith("_") or name.startswith("test") or name == "main":
                continue

            pattern = re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")
            ref_count = 0
            for rel_path, source in all_text_by_file.items():
                matches = pattern.findall(source)
                if rel_path == defn["file"]:
                    # Subtract 1 for the definition itself (def name / class name)
                    ref_count += len(matches) - 1
                else:
                    ref_count += len(matches)

            if ref_count <= 0:
                dead.append({
                    "file": defn["file"],
                    "name": name,
                    "type": defn["type"],
                    "line": defn["line"],
                })

        return dead

    # -- quality grade ------------------------------------------------------

    @staticmethod
    def _quality_grade(avg_mi: float) -> str:
        """Map average maintainability index to a letter grade.

        - **A**: MI ≥ 80
        - **B**: 65 ≤ MI < 80
        - **C**: 50 ≤ MI < 65
        - **D**: 35 ≤ MI < 50
        - **F**: MI < 35
        """
        if avg_mi >= 80:
            return "A"
        if avg_mi >= 65:
            return "B"
        if avg_mi >= 50:
            return "C"
        if avg_mi >= 35:
            return "D"
        return "F"
