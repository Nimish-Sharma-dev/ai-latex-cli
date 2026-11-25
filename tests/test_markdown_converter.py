"""Unit tests for MarkdownConverter."""

from src.core.markdown_converter import MarkdownConverter, markdown_to_latex


def test_headings_and_formatting():
    md = "# Title\n\n## Subtitle\n\nThis has **bold**, *italic*, ~~strike~~, and `code`."
    tex = markdown_to_latex(md, full_document=False)
    assert r"\section{Title}" in tex
    assert r"\subsection{Subtitle}" in tex
    assert r"\textbf{bold}" in tex
    assert r"\textit{italic}" in tex
    assert r"\sout{strike}" in tex
    assert r"\texttt{code}" in tex


def test_lists_and_quotes():
    md = "- Item 1\n  - Nested\n- Item 2\n\n> A blockquote"
    tex = markdown_to_latex(md, full_document=False)
    assert r"\begin{itemize}" in tex
    assert r"\item Item 1" in tex
    assert r"\begin{quote}" in tex


def test_code_block_and_math_passthrough():
    md = "Inline $x^2 + y^2$ math.\n\n```python\ndef f(x):\n    return x & 1\n```"
    tex = markdown_to_latex(md, full_document=False)
    assert "$x^2 + y^2$" in tex
    assert r"\begin{lstlisting}" in tex
    assert "def f(x):" in tex


def test_gfm_table_and_links():
    md = "| Col A | Col B |\n| :--- | ---: |\n| 1 | 2 |\n\n[Link](https://example.com)"
    tex = markdown_to_latex(md, full_document=False)
    assert r"\begin{tabular}" in tex
    assert r"\toprule" in tex
    assert r"\href{https://example.com}{Link}" in tex


def test_full_document_and_empty():
    conv = MarkdownConverter()
    assert conv.convert("").strip() != ""
    full = conv.convert("# Hello & 100%")
    assert r"\documentclass" in full
    assert r"\begin{document}" in full
    assert r"\end{document}" in full
    assert r"\&" in full
    assert r"\%" in full
