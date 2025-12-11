#!/usr/bin/env python3
"""OLAF Hotspotizer - Halstead Enrichment

Compute Halstead complexity metrics for a shortlist of files produced by
`olaf-hotspotizer.py`.

This script reuses the Halstead logic from the onboarding/orphan tools and:

- Reads a JSON list of hotspots (default: `.olaf/work/analysis/hotspots.json`)
- For each file, detects language and computes Halstead metrics
- Writes a JSON file with per-file Halstead metrics

Usage (from repo root):

    python .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer-halstead.py \
        --repo-path . \
        --input-json .olaf/work/analysis/hotspots.json \
        --output-json .olaf/work/analysis/hotspots-halstead.json
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List


def get_language_patterns() -> Dict[str, Dict[str, List[str]]]:
    """Language-specific operator/operand patterns (adapted from analyze-halstead-metrics)."""

    return {
        "cs": {
            "operators": [
                r"\\+", r"-", r"\\*", r"/", r"%",
                r"==", r"!=", r">", r"<", r">=", r"<=",
                r"&&", r"\\|\\|", r"!",
                r"\\+=", r"-=", r"\\*=", r"/=", r"%=",
                r"=", r"\\+\\+", r"--",
                r"\\?", r":",
                r"&", r"\\|", r"\\^", r"~", r"<<", r">>",
                r"is", r"as", r"new", r"typeof",
            ],
            "operands": [
                r"\\b[a-zA-Z_][a-zA-Z0-9_]*\\b",
                r"\\b\\d+\\.?\\d*[fFdDmM]?\\b",
                r'"[^"]*"', r"'[^']*'",
                r"\\btrue\\b", r"\\bfalse\\b", r"\\bnull\\b",
            ],
        },
        "java": {
            "operators": [
                r"\\+", r"-", r"\\*", r"/", r"%",
                r"==", r"!=", r">", r"<", r">=", r"<=",
                r"&&", r"\\|\\|", r"!",
                r"\\+=", r"-=", r"\\*=", r"/=", r"%=",
                r"=", r"\\+\\+", r"--",
                r"\\?", r":",
                r"&", r"\\|", r"\\^", r"~", r"<<", r">>",
                r"instanceof", r"new",
            ],
            "operands": [
                r"\\b[a-zA-Z_][a-zA-Z0-9_]*\\b",
                r"\\b\\d+\\.?\\d*[lLfFdD]?\\b",
                r'"[^"]*"', r"'[^']*'",
                r"\\btrue\\b", r"\\bfalse\\b", r"\\bnull\\b",
            ],
        },
        "js": {
            "operators": [
                r"\\+", r"-", r"\\*", r"/", r"%",
                r"===", r"!==", r"==", r"!=", r">", r"<", r">=", r"<=",
                r"&&", r"\\|\\|", r"!",
                r"\\+=", r"-=", r"\\*=", r"/=", r"%=",
                r"=", r"\\+\\+", r"--",
                r"\\?", r":",
                r"&", r"\\|", r"\\^", r"~", r"<<", r">>",
                r"typeof", r"instanceof", r"new", r"delete",
            ],
            "operands": [
                r"\\b[a-zA-Z_$][a-zA-Z0-9_$]*\\b",
                r"\\b\\d+\\.?\\d*\\b",
                r'"[^"]*"', r"'[^']*'", r"`[^`]*`",
                r"\\btrue\\b", r"\\bfalse\\b", r"\\bnull\\b", r"\\bundefined\\b",
            ],
        },
        "ts": {
            "operators": [
                r"\\+", r"-", r"\\*", r"/", r"%",
                r"===", r"!==", r"==", r"!=", r">", r"<", r">=", r"<=",
                r"&&", r"\\|\\|", r"!",
                r"\\+=", r"-=", r"\\*=", r"/=", r"%=",
                r"=", r"\\+\\+", r"--",
                r"\\?", r":",
                r"&", r"\\|", r"\\^", r"~", r"<<", r">>",
                r"typeof", r"instanceof", r"new", r"delete", r"as",
            ],
            "operands": [
                r"\\b[a-zA-Z_$][a-zA-Z0-9_$]*\\b",
                r"\\b\\d+\\.?\\d*\\b",
                r'"[^"]*"', r"'[^']*'", r"`[^`]*`",
                r"\\btrue\\b", r"\\bfalse\\b", r"\\bnull\\b", r"\\bundefined\\b",
            ],
        },
        "py": {
            "operators": [
                r"\\+", r"-", r"\\*", r"/", r"//", r"%", r"\\*\\*",
                r"==", r"!=", r">", r"<", r">=", r"<=",
                r"and", r"or", r"not",
                r"\\+=", r"-=", r"\\*=", r"/=", r"//=", r"%=", r"\\*\\*=",
                r"=",
                r"&", r"\\|", r"\\^", r"~", r"<<", r">>",
                r"is", r"in", r"lambda",
            ],
            "operands": [
                r"\\b[a-zA-Z_][a-zA-Z0-9_]*\\b",
                r"\\b\\d+\\.?\\d*\\b",
                r'"[^"]*"', r"'[^']*'", r'"""[^"]*"""', r"'''[^']*'''",
                r"\\bTrue\\b", r"\\bFalse\\b", r"\\bNone\\b",
            ],
        },
        "rb": {
            "operators": [
                r"\\+", r"-", r"\\*", r"/", r"%", r"\\*\\*",
                r"==", r"!=", r">", r"<", r">=", r"<=", r"<=>",
                r"&&", r"\\|\\|", r"!", r"and", r"or", r"not",
                r"\\+=", r"-=", r"\\*=", r"/=", r"%=", r"\\*\\*=",
                r"=", r"=>",
                r"&", r"\\|", r"\\^", r"~", r"<<", r">>",
                r"=~", r"!~",
            ],
            "operands": [
                r"\\b[a-zA-Z_][a-zA-Z0-9_]*\\b",
                r"\\b\\d+\\.?\\d*\\b",
                r'"[^"]*"', r"'[^']*'",
                r"\\btrue\\b", r"\\bfalse\\b", r"\\bnil\\b",
            ],
        },
    }


def get_halstead_metrics(file_path: Path, language: str) -> Dict[str, float]:
    """Calculate Halstead metrics for a file (adapted)."""

    try:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return {"vocabulary": 0, "length": 0, "volume": 0, "difficulty": 0, "effort": 0, "time": 0, "bugs": 0}

    if not content.strip():
        return {"vocabulary": 0, "length": 0, "volume": 0, "difficulty": 0, "effort": 0, "time": 0, "bugs": 0}

    patterns = get_language_patterns()
    lang_patterns = patterns.get(language, patterns.get("py", {}))

    unique_operators: Dict[str, int] = defaultdict(int)
    unique_operands: Dict[str, int] = defaultdict(int)
    total_operators = 0
    total_operands = 0

    for pattern in lang_patterns.get("operators", []):
        try:
            matches = re.findall(pattern, content)
            for match in matches:
                key = match if isinstance(match, str) else str(match)
                unique_operators[key] += 1
                total_operators += 1
        except Exception:
            continue

    for pattern in lang_patterns.get("operands", []):
        try:
            matches = re.findall(pattern, content)
            for match in matches:
                key = match if isinstance(match, str) else str(match)
                unique_operands[key] += 1
                total_operands += 1
        except Exception:
            continue

    n1 = len(unique_operators)
    n2 = len(unique_operands)
    N1 = total_operators
    N2 = total_operands

    if n1 == 0 or n2 == 0:
        return {"vocabulary": 0, "length": 0, "volume": 0, "difficulty": 0, "effort": 0, "time": 0, "bugs": 0}

    vocabulary = n1 + n2
    length = N1 + N2
    volume = length * math.log2(vocabulary)
    difficulty = (n1 / 2.0) * (N2 / float(n2))
    effort = volume * difficulty
    time = effort / 18.0
    bugs = volume / 3000.0

    return {
        "vocabulary": round(vocabulary, 2),
        "length": int(length),
        "volume": round(volume, 2),
        "difficulty": round(difficulty, 2),
        "effort": round(effort, 2),
        "time": round(time, 2),
        "bugs": round(bugs, 3),
    }


def get_language_from_extension(file_path: Path) -> str:
    ext = file_path.suffix.lower().lstrip(".")
    language_map = {
        "cs": "cs",
        "java": "java",
        "js": "js",
        "ts": "ts",
        "py": "py",
        "rb": "rb",
        "php": "php",
        "go": "go",
        "cpp": "cpp",
        "c": "c",
        "h": "c",
        "hpp": "cpp",
    }
    return language_map.get(ext, "unknown")


def load_hotspots(input_json: Path) -> List[Dict[str, Any]]:
    data = json.loads(input_json.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and "files" in data:
        return data["files"]
    return []


def analyze_hotspots(repo_path: Path, input_json: Path) -> Dict[str, Any]:
    items = load_hotspots(input_json)
    results: List[Dict[str, Any]] = []

    for item in items:
        rel_path = item.get("file") or item.get("file_path")
        if not rel_path:
            continue
        full_path = repo_path / rel_path
        if not full_path.is_file():
            continue

        lang = get_language_from_extension(full_path)
        if lang == "unknown":
            continue

        metrics = get_halstead_metrics(full_path, lang)
        results.append(
            {
                "file_path": rel_path,
                "file": rel_path,  # Add 'file' key for compatibility
                "language": lang,
                "halstead": metrics,
                "halstead_volume": metrics.get("volume", 0),  # Extract volume for easy access
            }
        )

    return {
        "metadata": {
            "analysis_type": "halstead_metrics",
            "repository_path": str(repo_path),
            "source_input": str(input_json),
            "total_files": len(results),
        },
        "files": results,
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="OLAF hotspot Halstead enrichment")
    p.add_argument("--repo-path", required=True, help="Target repository path")
    p.add_argument(
        "--input-json",
        default=".olaf/work/analysis/hotspots.json",
        help="Input hotspots JSON (default: .olaf/work/analysis/hotspots.json)",
    )
    p.add_argument(
        "--output-json",
        default=".olaf/work/analysis/hotspots-halstead.json",
        help="Output JSON path (default: .olaf/work/analysis/hotspots-halstead.json)",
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
