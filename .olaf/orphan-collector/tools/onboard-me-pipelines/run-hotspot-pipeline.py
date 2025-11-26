#!/usr/bin/env python3
"""
Hotspot pipeline orchestrator for onboard-me.

Runs the 3-stage hotspot analysis pipeline:
  Stage 1: change_frequency_analyzer.py (competency) – change frequency + churn
  Stage 2: analyze_halstead_metrics.py (competency) – Halstead + MI filter
  Stage 3: analyze-cyclomatic-hotspots-stage3.py (skill) – cyclomatic for filtered files

All outputs are JSON written under:
  .olaf/data/product/<repo-name>/statistics/
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, Any


def run_cmd(args, cwd: Path) -> None:
    result = subprocess.run(args, cwd=str(cwd), text=True)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def ensure_output_dir(repo_path: Path, out_dir: str | None) -> Path:
    """Resolve output directory for JSON artifacts.

    Default (no out_dir):
      <repo>/.olaf/data/product/statistics
    """
    if out_dir:
        # Normalize any legacy '/product/kb/' path to '/product/statistics/'
        normalized = str(out_dir).replace("/product/kb/", "/product/statistics/")
        normalized = normalized.replace(str(Path("product") / "kb"), str(Path("product") / "statistics"))
        p = Path(normalized)
    else:
        p = repo_path / ".olaf" / "data" / "product" / "statistics"
    p.mkdir(parents=True, exist_ok=True)
    return p


def summarize_hotspots(stage1: Path, stage2: Path, stage3: Path, summary_path: Path) -> None:
    with stage1.open("r", encoding="utf-8") as f:
        s1 = json.load(f)
    with stage2.open("r", encoding="utf-8") as f:
        s2 = json.load(f)
    with stage3.open("r", encoding="utf-8") as f:
        s3 = json.load(f)

    # Index Stage 1 and 2 by normalized file path (POSIX-style)
    s1_index: Dict[str, Dict[str, Any]] = {}
    for cand in s1.get("candidates", []):
        fp = cand.get("file_path")
        if not fp:
            continue
        key = Path(fp).as_posix()
        s1_index[key] = cand

    s2_index: Dict[str, Dict[str, Any]] = {}
    for item in s2.get("filtered_files", []):
        fp = item.get("file_path")
        if not fp:
            continue
        key = Path(fp).as_posix()
        s2_index[key] = item

    # Summary only over true Stage 3 hotspots (files present in Stage 3)
    merged = []
    for item in s3.get("files", []):
        fp = item.get("file_path")
        if not fp:
            continue
        key = Path(fp).as_posix()
        s1_part = s1_index.get(key, {})
        s2_part = s2_index.get(key, {})

        merged.append({
            "file_path": fp,
            "change_count": s1_part.get("change_count"),
            "churn_metrics": s1_part.get("churn_metrics"),
            "maintainability_index": s2_part.get("maintainability_index"),
            "halstead_metrics": s2_part.get("halstead_metrics"),
            "cyclomatic_complexity": item.get("cyclomatic_complexity"),
            "loc": item.get("loc"),
        })

    summary = {
        "metadata": {
            "analysis_type": "hotspot_pipeline_summary",
            "stage1_source": str(stage1),
            "stage2_source": str(stage2),
            "stage3_source": str(stage3),
            "total_files": len(merged),
        },
        "files": merged,
    }

    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 3-stage hotspot pipeline and store JSON outputs")
    parser.add_argument("repo_path", help="Path to Git repository to analyze")
    parser.add_argument("--months", type=int, default=12, help="Months of history to analyze (Stage 1)")
    parser.add_argument("--mi-threshold", type=float, default=65.0, help="Maintainability Index threshold (Stage 2)")
    parser.add_argument("--out-dir", help="Custom output directory (default: .olaf/data/product/<repo>/statistics)")

    args = parser.parse_args()
    repo_path = Path(args.repo_path).resolve()
    if not repo_path.exists() or not (repo_path / ".git").exists():
        print(f"Error: {repo_path} is not a Git repository", file=sys.stderr)
        sys.exit(1)

    out_base = ensure_output_dir(repo_path, args.out_dir)

    stage1_json = out_base / "stage1-change-frequency.json"
    stage2_json = out_base / "stage2-halstead.json"
    stage3_json = out_base / "stage3-cyclomatic.json"
    summary_json = out_base / "hotspots-summary.json"

    # Stage 1: change frequency + churn
    stage1_script = Path(__file__).resolve().parent.parent / "data-collection" / "derived-analysis" / "compute-change-metrics.py"
    run_cmd([
        sys.executable,
        str(stage1_script),
        "--repo-path",
        str(repo_path),
        "--months",
        str(args.months),
        "--output-json",
        str(stage1_json),
    ], cwd=repo_path)

    # Stage 2: Halstead + MI filter
    stage2_script = Path(__file__).resolve().parent.parent / "data-collection" / "derived-analysis" / "compute-halstead-metrics.py"
    run_cmd([
        sys.executable,
        str(stage2_script),
        "--repo-path",
        str(repo_path),
        "--input-json",
        str(stage1_json),
        "--mi-threshold",
        str(args.mi_threshold),
        "--output-json",
        str(stage2_json),
    ], cwd=repo_path)

    # Stage 3: cyclomatic complexity for filtered files
    stage3_script = Path(__file__).resolve().parent.parent / "data-collection" / "derived-analysis" / "compute-cyclomatic-metrics.py"
    run_cmd([
        sys.executable,
        str(stage3_script),
        "--repo-path",
        str(repo_path),
        "--input-json",
        str(stage2_json),
        "--output-json",
        str(stage3_json),
    ], cwd=repo_path)

    # Merge into summary
    summarize_hotspots(stage1_json, stage2_json, stage3_json, summary_json)


if __name__ == "__main__":
    main()
