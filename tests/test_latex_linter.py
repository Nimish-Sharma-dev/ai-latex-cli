"""Unit tests for LaTeXLinter."""

from pathlib import Path
from src.core.latex_linter import LaTeXLinter, lint_tex_file


def test_valid_latex_document(tmp_path: Path):
    tex = r"""\documentclass{article}
\begin{document}
\section{Intro}
See Table~\ref{tab:one} and~\cite{knuth1984}.
\begin{table}
\caption{Results}
\label{tab:one}
\end{table}
\begin{thebibliography}{1}
\bibitem{knuth1984} D. Knuth.
\end{thebibliography}
\end{document}
"""
    p = tmp_path / "valid.tex"
    p.write_text(tex, encoding="utf-8")
    report = lint_tex_file(p)
    assert report.is_valid is True
    assert len(report.errors) == 0
    assert report.score >= 85


def test_lint_catches_errors_and_warnings(tmp_path: Path):
    tex = r"""\documentclass{article}
\begin{document}
\section{Empty}
\section{Next}
[TODO] fix this {\bf bold} \cite{missing_ref}
\includegraphics{nonexistent.png}
\begin{itemize}
\item unclosed
\end{document}
"""
    p = tmp_path / "broken.tex"
    p.write_text(tex, encoding="utf-8")
    report = LaTeXLinter(p).lint()
    assert report.is_valid is False
    assert len(report.errors) >= 2
    assert len(report.warnings) >= 2
    assert report.score < 80
