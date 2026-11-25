"""Unit tests for ExportManager."""

import json
import tarfile
import zipfile
from pathlib import Path
from src.core.export_manager import ExportManager


def test_multi_format_exports(tmp_path: Path):
    tex = r"""\documentclass{article}
\begin{document}
\section{Introduction}
This is \textbf{bold} and \textit{italic} with \href{https://example.com}{link}.
\begin{itemize}
\item First item
\end{itemize}
\end{document}
"""
    tex_path = tmp_path / "paper.tex"
    tex_path.write_text(tex, encoding="utf-8")
    (tmp_path / "references.bib").write_text("@article{k, title={T}}", encoding="utf-8")

    mgr = ExportManager(tmp_path)

    html_p = mgr.export_html(tex_path)
    assert html_p.exists()
    html_txt = html_p.read_text(encoding="utf-8")
    assert "<h2>Introduction</h2>" in html_txt
    assert "<strong>bold</strong>" in html_txt

    txt_p = mgr.export_text(tex_path)
    assert txt_p.exists()
    assert "=== Introduction ===" in txt_p.read_text(encoding="utf-8")

    docx_p = mgr.export_docx_scaffold(tex_path)
    assert docx_p.exists()
    with zipfile.ZipFile(docx_p, "r") as zf:
        assert "word/document.xml" in zf.namelist()
        assert "[Content_Types].xml" in zf.namelist()

    ol_p = mgr.export_overleaf()
    assert ol_p.exists()
    with zipfile.ZipFile(ol_p, "r") as zf:
        assert "main.tex" in zf.namelist()

    arch_p = mgr.export_archive()
    assert arch_p.exists()
    with tarfile.open(arch_p, "r:gz") as tf:
        assert len(tf.getmembers()) >= 2

    man_p = mgr.generate_manifest()
    assert man_p.exists()
    manifest = json.loads(man_p.read_text(encoding="utf-8"))
    assert "files" in manifest
