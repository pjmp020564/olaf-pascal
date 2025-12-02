from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Protocol


@dataclass
class BranchPair:
    target: str
    source: str


@dataclass
class RawFileChange:
    status: str
    path: str
    old_path: Optional[str] = None


class GitClient(Protocol):
    def merge_base(self, branches: BranchPair) -> str: ...

    def diff_from_base(self, branch: str, merge_base: str) -> List[RawFileChange]: ...


class NoMergeBaseError(RuntimeError):
    def __init__(self, branches: BranchPair) -> None:
        message = f"no merge base between {branches.target} and {branches.source}"
        super().__init__(message)
        self.branches = branches


class SubprocessGitClient:
    def __init__(self, repo_root: Path) -> None:
        self.repo_root = Path(repo_root)

    def _run_git(self, args: List[str]) -> str:
        result = subprocess.run(
            ["git", *args],
            cwd=self.repo_root,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            stderr = result.stderr.strip()
            raise RuntimeError(f"git {' '.join(args)} failed: {stderr}")
        return result.stdout

    def merge_base(self, branches: BranchPair) -> str:
        try:
            output = self._run_git(["merge-base", branches.target, branches.source])
        except RuntimeError as exc:
            text = str(exc)
            if "merge-base" in text:
                raise NoMergeBaseError(branches) from exc
            raise
        value = output.strip()
        if not value:
            raise NoMergeBaseError(branches)
        return value

    def diff_from_base(self, branch: str, merge_base: str) -> List[RawFileChange]:
        rev_range = f"{merge_base}..{branch}"
        output = self._run_git(["diff", "--name-status", "--find-renames", rev_range])
        changes: List[RawFileChange] = []
        for line in output.splitlines():
            parts = line.split("\t")
            if not parts:
                continue
            status = parts[0]
            if status.startswith("R"):
                if len(parts) >= 3:
                    changes.append(
                        RawFileChange(status=status, old_path=parts[1], path=parts[2])
                    )
            else:
                if len(parts) >= 2:
                    changes.append(RawFileChange(status=status, path=parts[1]))
        return changes
