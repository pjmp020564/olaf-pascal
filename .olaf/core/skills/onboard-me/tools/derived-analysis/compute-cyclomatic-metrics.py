#!/usr/bin/env python3
"""Compute cyclomatic complexity metrics for source files.

Can operate directly on a repository (all supported code files) or
on a restricted list of files passed via input JSON.

Usage examples:
  # Standalone
  python compute-cyclomatic-metrics.py --repo-path <path> --output-json <file>

  # Pipeline (restricted to files listed in JSON)
  python compute-cyclomatic-metrics.py --repo-path <path> --input-json stage2.json --output-json stage3.json
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List


# Supported languages and simple decision-pattern regexes
PATTERNS_BY_LANG: Dict[str, List[str]] = {
    "py": [r"\\bif\\b", r"\\belif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bexcept\\b", r"\\band\\b", r"\\bor\\b"],
    "java": [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
    "cs": [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
    "js": [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
    "ts": [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
    "go": [r"\\bif\\b", r"\\bfor\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|"],
    "c": [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
    "cpp": [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
    "php": [r"\\bif\\b", r"\\belse if\\b", r"\\bfor\\b", r"\\bwhile\\b", r"\\bswitch\\b", r"\\bcase\\b", r"&&", r"\\|\\|", r"\\?"],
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
    patterns = PATTERNS_BY_LANG.get(language, [r"\\bif\\b", r"\\bfor\\b", r"\\bwhile\\b"])
    complexity = 1
    for pat in patterns:
        complexity += len(re.findall(pat, code))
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


def load_input_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def analyze_from_json(repo_path: Path, input_json: Path) -> Dict[str, Any]:
    data = load_input_json(input_json)
    items = data.get("filtered_files") or data.get("files") or []
    results: List[Dict[str, Any]] = []

    for item in items:
        rel_path = item.get("file_path") or item.get("file")
        if not rel_path:
            continue
        lang = (item.get("language") or "").lower()
        full_path = repo_path / rel_path
        if not lang:
            detected = detect_language(full_path)
            if not detected:
                continue
            lang = detected

        metrics = estimate_file_cyclomatic(full_path, lang)
        results.append({
            "file_path": rel_path,
            "language": lang,
            "cyclomatic_complexity": metrics["complexity"],
            "loc": metrics["loc"],
            # passthrough if present
            "maintainability_index": item.get("maintainability_index"),
            "change_count": item.get("change_count"),
            "halstead_metrics": item.get("halstead_metrics") or item.get("halstead"),
            "churn_metrics": item.get("churn_metrics"),
        })

    return {
        "metadata": {
            "analysis_type": "cyclomatic_metrics",
            "repository_path": str(repo_path),
            "source_input": str(input_json),
            "total_files": len(results),
        },
        "files": results,
    }


def analyze_repo_direct(repo_path: Path) -> Dict[str, Any]:
    results: List[Dict[str, Any]] = []
    for path in repo_path.rglob("*"):
        if not path.is_file():
            continue
        lang = detect_language(path)
        if not lang:
            continue
        metrics = estimate_file_cyclomatic(path, lang)
        rel = path.relative_to(repo_path)
        results.append({
            "file_path": str(rel),
            "language": lang,
            "cyclomatic_complexity": metrics["complexity"],
            "loc": metrics["loc"],
        })

    return {
        "metadata": {
            "analysis_type": "cyclomatic_metrics",
            "repository_path": str(repo_path),
            "total_files": len(results),
        },
        "files": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute cyclomatic complexity metrics (JSON)")
    parser.add_argument("--repo-path", required=True, help="Target repository path")
    parser.add_argument("--output-json", required=True, help="Output JSON path")
    parser.add_argument("--input-json", help="Optional input JSON (limits files to analyze)")
    args = parser.parse_args()

    repo_path = Path(args.repo_path).resolve()
    out = Path(args.output_json).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.input_json:
        result = analyze_from_json(repo_path, Path(args.input_json).resolve())
    else:
        result = analyze_repo_direct(repo_path)

    out.write_text(json.dumps(result, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
