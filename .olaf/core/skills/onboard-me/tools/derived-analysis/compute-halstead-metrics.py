#!/usr/bin/env python3
"""Compute Halstead + maintainability metrics for source files.

Wrapper around analyze_halstead_metrics.py, exposed as a generic
metric script. Supports standalone repo scan and pipeline mode
restricted by an input JSON list of files.

Usage examples:
  # Standalone
  python compute-halstead-metrics.py --repo-path <path> --output-json <file>

  # Pipeline (use files from previous JSON)
  python compute-halstead-metrics.py --repo-path <path> --input-json stage1.json --output-json stage2.json
"""

import argparse
import subprocess
import sys
from pathlib import Path


SUPPORTED_EXTS = [
    "cs", "java", "js", "ts", "py", "rb", "php", "go", "cpp", "c", "h", "hpp",
]


def find_genai_root() -> Path:
    p = Path(__file__).resolve()
    while p != p.parent:
        if (p / ".git").exists():
            return p
        p = p.parent
    return Path(__file__).resolve().parent


def run_halstead(repo_path: Path, output_json: Path, genai_root: Path, input_json: Path | None, mi_threshold: float) -> None:
    script = genai_root / "olaf-core" / "competencies" / "onboard" / "tools" / "analyze_halstead_metrics.py"
    args = [
        sys.executable,
        str(script),
        "--repo-path",
        str(repo_path),
        "--output-format",
        "json",
        "--maintainability-threshold",
        str(mi_threshold),
        "--output-file",
        str(output_json),
        "--file-extensions",
        *SUPPORTED_EXTS,
    ]
    if input_json is not None:
        args.extend(["--input-json", str(input_json)])

    result = subprocess.run(args, cwd=str(genai_root))
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute Halstead + maintainability metrics (JSON)")
    parser.add_argument("--repo-path", required=True, help="Target repository path")
    parser.add_argument("--output-json", required=True, help="Output JSON file path")
    parser.add_argument("--input-json", help="Optional input JSON listing files (previous stage)")
    parser.add_argument("--mi-threshold", type=float, default=65.0, help="Maintainability Index threshold for filtering")
    args = parser.parse_args()

    repo_path = Path(args.repo_path).resolve()
    genai_root = find_genai_root()
    out = Path(args.output_json).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    input_json = Path(args.input_json).resolve() if args.input_json else None

    run_halstead(repo_path, out, genai_root, input_json, args.mi_threshold)


if __name__ == "__main__":
    main()
