from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Set

try:
    from .git_client import BranchPair, GitClient, RawFileChange
except ImportError:
    from git_client import BranchPair, GitClient, RawFileChange


@dataclass
class GitDifferConfig:
    branches: BranchPair
    output_format: str = "text"
    base: Optional[str] = None


@dataclass
class FileChangeView:
    status: str
    path: str
    old_path: Optional[str] = None


@dataclass
class BranchDiffSummary:
    config: GitDifferConfig
    merge_base: str
    safe_changes: List[FileChangeView]
    risky_changes: List[FileChangeView]


class BranchAnalyzer:
    def __init__(self, git_client: GitClient) -> None:
        self.git_client = git_client

    def analyze(self, config: GitDifferConfig) -> BranchDiffSummary:
        if config.base:
            merge_base = config.base
        else:
            merge_base = self.git_client.merge_base(config.branches)
        base_to_target = self.git_client.diff_from_base(
            config.branches.target, merge_base
        )
        base_to_source = self.git_client.diff_from_base(
            config.branches.source, merge_base
        )

        deleted_or_moved = self._collect_deleted_or_moved(base_to_target)
        safe_changes, risky_changes = self._classify_changes(
            base_to_source, deleted_or_moved
        )

        return BranchDiffSummary(
            config=config,
            merge_base=merge_base,
            safe_changes=safe_changes,
            risky_changes=risky_changes,
        )

    def _collect_deleted_or_moved(self, changes: List[RawFileChange]) -> Set[str]:
        deleted_or_moved: Set[str] = set()
        for change in changes:
            if change.status.startswith("D") and change.path:
                deleted_or_moved.add(change.path)
            if change.status.startswith("R") and change.old_path:
                deleted_or_moved.add(change.old_path)
        return deleted_or_moved

    def _classify_changes(
        self, source_changes: List[RawFileChange], deleted_or_moved: Set[str]
    ) -> tuple[List[FileChangeView], List[FileChangeView]]:
        safe: List[FileChangeView] = []
        risky: List[FileChangeView] = []

        for change in source_changes:
            key = change.old_path if change.status.startswith("R") and change.old_path else change.path
            view = FileChangeView(status=change.status, path=change.path, old_path=change.old_path)
            if key and key in deleted_or_moved:
                risky.append(view)
            else:
                safe.append(view)

        return safe, risky
