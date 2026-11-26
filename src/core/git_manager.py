"""
Git Manager: Initializes git repositories and supports staged multi-commit
workflows for generated projects so users can review or push clean commit history.
"""

import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional


class GitManager:
    """Manages git initialization, staging, and multi-commit creation."""

    def __init__(self, repo_dir: str | Path):
        self.repo_dir = Path(repo_dir).resolve()

    def _run(self, args: List[str]) -> subprocess.CompletedProcess:
        return subprocess.run(
            ["git"] + args,
            cwd=str(self.repo_dir),
            capture_output=True,
            text=True,
            timeout=15,
        )

    def init_repo(self) -> bool:
        """Initializes a git repository if not already initialized."""
        if (self.repo_dir / ".git").exists():
            return True
        res = self._run(["init"])
        if res.returncode == 0:
            # Ensure local git user config exists in isolated/CI environments
            self._run(["config", "user.name", "Antigravity Builder"])
            self._run(["config", "user.email", "builder@antigravity.local"])
            return True
        return False

    def stage_and_commit(self, files: List[str], message: str) -> Dict[str, Any]:
        """Stages specific files (if they exist) and creates a commit."""
        existing = [f for f in files if (self.repo_dir / f).exists()]
        if not existing:
            return {"committed": False, "message": message, "reason": "No matching files"}

        add_res = self._run(["add"] + existing)
        if add_res.returncode != 0:
            return {"committed": False, "message": message, "reason": add_res.stderr.strip()}

        commit_res = self._run(["commit", "-m", message])
        if commit_res.returncode == 0:
            return {"committed": True, "message": message, "files": existing}
        return {"committed": False, "message": message, "reason": commit_res.stdout.strip() or commit_res.stderr.strip()}

    def create_staged_commits(self, commit_plan: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Executes a list of {"message": str, "files": List[str]} commits in order,
        plus a final catch-all commit for any remaining untracked files.
        """
        self.init_repo()
        results: List[Dict[str, Any]] = []
        for step in commit_plan:
            res = self.stage_and_commit(step["files"], step["message"])
            if res["committed"]:
                results.append(res)

        # Catch any remaining files
        status = self._run(["status", "--porcelain"])
        if status.returncode == 0 and status.stdout.strip():
            self._run(["add", "."])
            final_res = self._run(["commit", "-m", "chore: add remaining generated project artifacts"])
            if final_res.returncode == 0:
                results.append({"committed": True, "message": "chore: add remaining generated project artifacts", "files": ["."]})

        return results
