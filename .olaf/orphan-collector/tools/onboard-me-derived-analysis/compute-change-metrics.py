#!/usr/bin/env python3
"""Compute change frequency and churn metrics for a Git repo.

Thin wrapper around the existing change_frequency_analyzer.py tool,
exposed as a generic metric script for the onboard-me skill.

Usage:
  python compute-change-metrics.py --repo-path <path> --months 12 --output-json <file>

Output: JSON with candidates and churn metrics.
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run_change_analyzer(repo_path: Path, months: int, output_json: Path, genai_root: Path) -> None:
    script = genai_root / "olaf-core" / "competencies" / "onboard" / "tools" / "commons" / "project-onboarding" / "change_frequency_analyzer.py"
    args = [
        sys.executable,
        str(script),
        str(repo_path),
        "-m",
        str(months),
        "-o",
        str(output_json),
    ]
    result = subprocess.run(args, cwd=str(genai_root))
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def find_genai_root() -> Path:
    p = Path(__file__).resolve()
    while p != p.parent:
        if (p / ".git").exists():
            return p
        p = p.parent
    return Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute change frequency and churn metrics (JSON)")
    parser.add_argument("--repo-path", required=True, help="Target Git repository path")
    parser.add_argument("--months", type=int, default=12, help="Months of history to analyze")
    parser.add_argument("--output-json", required=True, help="Output JSON file path")
    args = parser.parse_args()

    repo_path = Path(args.repo_path).resolve()
    if not (repo_path / ".git").exists():
        print(f"Error: {repo_path} is not a Git repository", file=sys.stderr)
        raise SystemExit(1)

    genai_root = find_genai_root()
    out = Path(args.output_json).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    run_change_analyzer(repo_path, args.months, out, genai_root)


if __name__ == "__main__":
    main()
