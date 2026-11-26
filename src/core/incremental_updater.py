"""
Incremental Report Updater: Tracks project lifecycle phases (research, survey,
architecture, implementation, testing, deployment) and updates existing LaTeX
reports and BibTeX files incrementally as each stage completes.
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, List, Optional


class IncrementalReportUpdater:
    """Updates a LaTeX report and its state as project phases complete."""

    PHASE_SECTION_MAP = {
        "research": "Introduction",
        "survey": "Literature Survey",
        "literature": "Related Work",
        "architecture": "System Architecture",
        "implementation": "Implementation",
        "testing": "Testing and Results",
        "evaluation": "Results",
        "deployment": "Discussion",
        "conclusion": "Conclusion",
    }

    def __init__(self, report_dir: str | Path):
        self.report_dir = Path(report_dir).resolve()
        self.report_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.report_dir / ".report_state.json"

    def load_state(self) -> Dict[str, Any]:
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"phases_completed": [], "papers": [], "history": []}

    def save_state(self, state: Dict[str, Any]) -> None:
        self.state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")

    def update_phase(
        self,
        tex_path: str | Path,
        phase: str,
        summary_text: str,
        papers: Optional[List[str]] = None,
        section_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Updates the target LaTeX file for the given phase, optionally appending
        cited papers to references.bib and recording the phase in .report_state.json.
        """
        tex_file = Path(tex_path).resolve()
        if not tex_file.exists():
            raise FileNotFoundError(f"LaTeX file not found: {tex_file}")

        phase_key = phase.lower().strip()
        target_section = section_override or self.PHASE_SECTION_MAP.get(phase_key, phase.title())

        # Append any provided paper citations to references.bib
        bib_keys: List[str] = []
        if papers:
            bib_keys = self._append_papers_to_bib(papers)

        cite_str = ""
        if bib_keys:
            cite_str = " Sources reviewed: " + ", ".join(f"\\cite{{{k}}}" for k in bib_keys) + "."

        safe_summary = summary_text.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_")
        update_block = (
            f"\n\\subsection*{{Phase Update: {phase.title()}}}\n"
            f"{safe_summary}{cite_str}\n"
        )

        content = tex_file.read_text(encoding="utf-8")
        updated = self._inject_into_section(content, target_section, update_block)
        tex_file.write_text(updated, encoding="utf-8")

        # Persist state
        state = self.load_state()
        if phase_key not in state["phases_completed"]:
            state["phases_completed"].append(phase_key)
        if papers:
            for p in papers:
                if p not in state["papers"]:
                    state["papers"].append(p)
        state["history"].append({
            "phase": phase_key,
            "section": target_section,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "papers_added": bib_keys,
        })
        self.save_state(state)

        return {
            "tex_path": str(tex_file),
            "phase": phase_key,
            "section": target_section,
            "papers_added": bib_keys,
            "phases_completed": state["phases_completed"],
        }

    def _inject_into_section(self, doc: str, section_name: str, block: str) -> str:
        pattern = rf"(\\(?:section|chapter)\*?\{{[^}}]*{re.escape(section_name)}[^}}]*\}})(.*?)(?=(\\(?:section|chapter|begin\{{thebibliography\}}|end\{{document\}})|$))"
        match = re.search(pattern, doc, re.DOTALL | re.IGNORECASE)
        if match:
            return doc[:match.end(2)] + "\n" + block + doc[match.end(2):]

        # Fallback: insert before bibliography or \end{document}
        for marker in [r"\begin{thebibliography}", r"\end{document}"]:
            if marker in doc:
                idx = doc.rfind(marker)
                new_sec = f"\n\\section{{{section_name}}}\n{block}\n"
                return doc[:idx] + new_sec + doc[idx:]
        return doc + f"\n\\section{{{section_name}}}\n{block}\n"

    def _append_papers_to_bib(self, papers: List[str]) -> List[str]:
        bib_path = self.report_dir / "references.bib"
        existing = bib_path.read_text(encoding="utf-8") if bib_path.exists() else ""
        added_keys: List[str] = []

        new_entries: List[str] = []
        for idx, paper in enumerate(papers, start=1):
            slug = re.sub(r"[^a-zA-Z0-9]", "", paper.lower())[:16] or f"paper{idx}"
            key = f"ref_{slug}_{idx}"
            if key in existing:
                added_keys.append(key)
                continue
            clean_title = paper.replace("{", "").replace("}", "")
            entry = (
                f"@article{{{key},\n"
                f"  author  = {{Literature Survey Source}},\n"
                f"  title   = {{{clean_title}}},\n"
                f"  journal = {{Peer-Reviewed Literature & Technical Archive}},\n"
                f"  year    = {{2026}}\n"
                f"}}"
            )
            new_entries.append(entry)
            added_keys.append(key)

        if new_entries:
            bib_path.write_text(existing.rstrip() + "\n\n" + "\n\n".join(new_entries) + "\n", encoding="utf-8")
        return added_keys
