#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

try:
    from .branch_analyzer import BranchAnalyzer, GitDifferConfig
    from .git_client import BranchPair, SubprocessGitClient, NoMergeBaseError
except ImportError:
    from branch_analyzer import BranchAnalyzer, GitDifferConfig
    from git_client import BranchPair, SubprocessGitClient, NoMergeBaseError


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--base")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    return parser.parse_args()


def build_config(args: argparse.Namespace) -> GitDifferConfig:
    branches = BranchPair(target=args.target, source=args.source)
    return GitDifferConfig(branches=branches, output_format=args.format, base=args.base)


def print_text(summary) -> None:
    print(f"Target branch: {summary.config.branches.target}")
    print(f"Source branch: {summary.config.branches.source}")
    print(f"Merge base: {summary.merge_base}")
    print()
    print("Safe changes:")
    if not summary.safe_changes:
        print("  (none)")
    for change in summary.safe_changes:
        if change.old_path:
            print(f"  {change.status}\t{change.old_path} -> {change.path}")
        else:
            print(f"  {change.status}\t{change.path}")
    print()
    print("Risky changes (conflict with deletions or moves in target):")
    if not summary.risky_changes:
        print("  (none)")
    for change in summary.risky_changes:
        if change.old_path:
            print(f"  {change.status}\t{change.old_path} -> {change.path}")
        else:
            print(f"  {change.status}\t{change.path}")


def print_json(summary) -> None:
    data = {
        "target": summary.config.branches.target,
        "source": summary.config.branches.source,
        "merge_base": summary.merge_base,
        "safe_changes": [
            {"status": c.status, "path": c.path, "old_path": c.old_path}
            for c in summary.safe_changes
        ],
        "risky_changes": [
            {"status": c.status, "path": c.path, "old_path": c.old_path}
            for c in summary.risky_changes
        ],
    }
    print(json.dumps(data, indent=2))


def main() -> None:
    args = parse_args()
    repo_root = Path(args.repo)
    git_client = SubprocessGitClient(repo_root=repo_root)
    config = build_config(args)
    analyzer = BranchAnalyzer(git_client=git_client)
    try:
        summary = analyzer.analyze(config)
    except NoMergeBaseError as exc:
        print(f"No merge base found: {exc}")
        return

    if config.output_format == "json":
        print_json(summary)
    else:
        print_text(summary)


if __name__ == "__main__":
    main()
