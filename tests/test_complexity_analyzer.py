"""Unit tests for ComplexityAnalyzer."""

from pathlib import Path
from src.core.complexity_analyzer import ComplexityAnalyzer


def test_complexity_analysis(tmp_path: Path):
    code = '''"""Sample module."""

def simple_fn(x: int) -> int:
    """Return x + 1."""
    return x + 1

def complex_fn(items):
    total = 0
    for i in items:
        if i > 0 and i < 10:
            if i % 2 == 0:
                total += i
            else:
                total -= i
        elif i == 0:
            continue
    return total
'''
    (tmp_path / "sample.py").write_text(code, encoding="utf-8")
    (tmp_path / "broken.py").write_text("def bad(:\n", encoding="utf-8")

    analyzer = ComplexityAnalyzer()
    res = analyzer.analyze(tmp_path)

    assert res["files_analyzed"] >= 1
    assert res["total_functions"] == 2
    assert res["average_cyclomatic_complexity"] >= 1.0
    assert res["quality_grade"] in {"A", "B", "C", "D", "F"}
    assert len(res["file_metrics"]) >= 1
