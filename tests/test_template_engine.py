"""Unit tests for TemplateEngine."""

from pathlib import Path
from src.core.template_engine import TemplateEngine, render_template


def test_variables_filters_and_escaping():
    tpl = r"Title: {{ title | upper }}, Raw: {{ raw_tex | raw }}, Default: {{ missing | default('N/A') }}"
    out = render_template(tpl, {"title": "a & b", "raw_tex": r"\textbf{ok}"})
    assert r"A \& B" in out
    assert r"\textbf{ok}" in out
    assert "N/A" in out


def test_conditionals_and_loops():
    tpl = """{% if show %}Yes{% else %}No{% endif %}
{% for item in items %}{{ item.name }}={{ item.val }};{% endfor %}"""
    out = render_template(tpl, {"show": True, "items": [{"name": "a", "val": 1}, {"name": "b", "val": 2}]})
    assert "Yes" in out
    assert "a=1;b=2;" in out


def test_template_inheritance_and_include(tmp_path: Path):
    (tmp_path / "header.tex").write_text("% HEADER", encoding="utf-8")
    (tmp_path / "base.tex").write_text(
        "{% include 'header.tex' %}\n{% block body %}BaseBody{% endblock %}",
        encoding="utf-8",
    )
    (tmp_path / "child.tex").write_text(
        "{% extends 'base.tex' %}\n{% block body %}{{ super() }} + ChildBody{% endblock %}",
        encoding="utf-8",
    )
    engine = TemplateEngine(template_dirs=[tmp_path])
    out = engine.render("child.tex", {})
    assert "% HEADER" in out
    assert "BaseBody + ChildBody" in out
