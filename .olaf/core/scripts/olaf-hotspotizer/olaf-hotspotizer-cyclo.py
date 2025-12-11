#!/usr/bin/env python3
"""OLAF Hotspotizer - Cyclomatic Enrichment

Compute rough cyclomatic complexity metrics for a shortlist of files produced
by `olaf-hotspotizer.py`.

This script is a focused wrapper around the existing cyclomatic heuristics
(previously in onboarding/orphan tools). It:

- Reads a JSON list of hotspots (default: `.olaf/work/analysis/hotspots.json`)
- For each file, estimates:
  - cyclomatic complexity (file-level)
  - non-blank LOC
- Writes a JSON file with per-file `cyclomatic_complexity` and `loc` metrics.

Usage (from repo root):

    python .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer-cyclo.py \
        --repo-path . \
        --input-json .olaf/work/analysis/hotspots.json \
        --output-json .olaf/work/analysis/hotspots-cyclo.json

This is intended as an optional second step after `olaf-hotspotizer.py`.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List


# Patterns and language mapping adapted from compute-cyclomatic-metrics.py

PATTERNS_BY_LANG: Dict[str, List[str]] = {
    "py": [r"\bif\b", r"\belif\b", r"\bfor\b", r"\bwhile\b", r"\bexcept\b", r"\band\b", r"\bor\b"],
    "java": [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
    "cs": [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
    "js": [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
    "ts": [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
    "go": [r"\bif\b", r"\bfor\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|"],
    "c": [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
    "cpp": [r"\bif\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
    "php": [r"\bif\b", r"\belse if\b", r"\bfor\b", r"\bwhile\b", r"\bswitch\b", r"\bcase\b", r"&&", r"\|\|", r"\?"],
}

EXTS_TO_LANG: Dict[str, str] = {
    ".py": "py",
    ".java": "java",
    ".cs": "cs",
    ".js": "js",
    ".ts": "ts",
    ".go": "go",
    ".c": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".hpp": "cpp",
    ".h": "c",
    ".php": "php",
}


def detect_language(path: Path) -> str | None:
    return EXTS_TO_LANG.get(path.suffix.lower())


def estimate_cyclomatic_for_code(code: str, language: str) -> int:
    """
    Estimate cyclomatic complexity by counting decision points.
    
    McCabe's cyclomatic complexity = number of decision points + 1
    Decision points include: if, elif, for, while, switch, case, &&, ||, ?, except, etc.
    
    This is a file-level estimate. For per-function metrics, use language-specific tools:
    - Python: radon
    - JS/TS: eslint complexity rules or ts-morph  
    - Java: checkstyle or PMD
    """
    patterns = PATTERNS_BY_LANG.get(language, [r"\bif\b", r"\bfor\b", r"\bwhile\b"])
    
    # Start with base complexity of 1
    complexity = 1
    
    # Count each decision point pattern
    for pat in patterns:
        matches = re.findall(pat, code, re.MULTILINE)
        complexity += len(matches)
    
    return max(1, complexity)


def estimate_file_cyclomatic(path: Path, language: str) -> Dict[str, Any]:
    try:
        code = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {"complexity": 0, "loc": 0}

    lines = code.splitlines()
    loc = sum(1 for l in lines if l.strip())
    complexity = estimate_cyclomatic_for_code(code, language)
    return {"complexity": complexity, "loc": loc}


def load_hotspots(input_json: Path) -> List[Dict[str, Any]]:
    data = json.loads(input_json.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "files" in data:
        # Allow using previous pipeline-style JSON
        return data["files"]
    return []


def analyze_hotspots(repo_path: Path, input_json: Path) -> Dict[str, Any]:
    items = load_hotspots(input_json)
    results: List[Dict[str, Any]] = []

    for item in items:
        # Support either "file" or "file_path" keys
        rel_path = item.get("file") or item.get("file_path")
        if not rel_path:
            continue
        full_path = repo_path / rel_path
        if not full_path.is_file():
            continue

        lang = detect_language(full_path)
        if not lang:
            # Skip unsupported languages
            continue

        metrics = estimate_file_cyclomatic(full_path, lang)
        results.append(
            {
                "file_path": rel_path,
                "file": rel_path,  # Add 'file' key for compatibility
                "language": lang,
                "cyclomatic_complexity": metrics["complexity"],
                "loc": metrics["loc"],
            }
        )

    return {
        "metadata": {
            "analysis_type": "cyclomatic_metrics",
            "repository_path": str(repo_path),
            "source_input": str(input_json),
            "total_files": len(results),
        },
        "files": results,
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="OLAF hotspot cyclomatic enrichment")
    p.add_argument("--repo-path", required=True, help="Target repository path")
    p.add_argument(
        "--input-json",
        default=".olaf/work/analysis/hotspots.json",
        help="Input hotspots JSON (default: .olaf/work/analysis/hotspots.json)",
    )
    p.add_argument(
        "--output-json",
        default=".olaf/work/analysis/hotspots-cyclo.json",
        help="Output JSON path (default: .olaf/work/analysis/hotspots-cyclo.json)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    repo_path = Path(args.repo_path).resolve()
    input_json = Path(args.input_json).resolve()
    output_json = Path(args.output_json).resolve()
    output_json.parent.mkdir(parents=True, exist_ok=True)

    result = analyze_hotspots(repo_path, input_json)
    output_json.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
