#!/usr/bin/env python3
"""OLAF Hotspotizer

Unified hotspot ranking tool for OLAF.

Goal
-----
Provide a single, simple command that returns a ranked list of files that are
worth reviewing or refactoring, based on:

- Recent git activity (files that changed in a recent period)
- Sufficient change frequency to justify attention
- Structural complexity proxies that suggest the code is non-trivial

This script is intentionally conservative and lightweight. It does **not** yet
compute full Halstead or precise cyclomatic complexity; instead it uses:

- Change frequency from `git log`
- Lines of code (LOC)
- Conditional density (count of control-flow/boolean constructs per LOC)

These metrics are combined into a single `risk_score` per file. The algorithm
is designed so it can be extended later to plug in richer metrics (e.g.
Halstead, cyclomatic) without changing the public CLI.

Usage
-----
Run from the repository root:

    python .olaf/core/scripts/olaf-hotspotizer/olaf-hotspotizer.py \
        --repo-path . \
        --months-back 6 \
        --top 50

It will print a markdown table to stdout and also emit a JSON file with the
raw data (by default under `.olaf/work/analysis/hotspots.json`).

Intended Consumers
------------------
- `augment-code-unit-test` to pick the next module(s) for test augmentation
- `fix-code-smells` / `improve-cyclomatic-complexity` to propose good
  refactoring candidates
- Agentic analyzers (e.g. code_analyzer, straf pipelines) as a common
  hotspot signal.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List


# ----------------------------- Data Structures -----------------------------


@dataclass
class FileHotspot:
    file: str
    modifications: int
    loc: int
    conditional_count: int
    conditional_density: float
    risk_score: float
    cyclomatic_complexity: int = 0
    halstead_volume: float = 0.0
    maintainability_index: float = 0.0
    mi_category: str = "unknown"


# ----------------------------- Git Utilities ------------------------------


def _run_git(repo_path: Path, args: List[str]) -> str:
    """Run a git command and return stdout (empty string on failure).

    This is intentionally tolerant: if git fails, we simply return no output
    so callers can degrade gracefully rather than crashing.
    """

    try:
        result = subprocess.run(
            ["git", "-C", str(repo_path), *args],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout
    except Exception:
        return ""


def get_changed_files(repo_path: Path, months_back: int) -> Dict[str, int]:
    """Return mapping file_path -> change_count for recent history.

    We look at the last `months_back` months of history and count how many
    times each file appears in `git log --name-only`.
    """

    since_date = datetime.now() - timedelta(days=30 * months_back)
    since_str = since_date.strftime("%Y-%m-%d")

    stdout = _run_git(
        repo_path,
        [
            "log",
            f"--since={since_str}",
            "--name-only",
            "--pretty=format:",
        ],
    )
    if not stdout:
        return {}

    changes: Dict[str, int] = {}
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        changes[line] = changes.get(line, 0) + 1
    return changes


# --------------------------- Complexity Proxies ---------------------------


def count_loc(file_path: Path) -> int:
    """Approximate non-blank LOC for a file.

    This is a language-agnostic heuristic: we just count non-empty lines.
    """

    try:
        with file_path.open("r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
    except OSError:
        return 0

    return sum(1 for ln in lines if ln.strip())


_CONDITIONAL_PATTERNS = (
    "if ",
    "if(",
    "else ",
    "else{",
    "switch ",
    "switch(",
    " case ",
    " for ",
    "for(",
    " while ",
    "while(",
    " do ",
    "?",
    "&&",
    "||",
)


def count_conditionals(file_path: Path) -> int:
    """Rough conditional/control-flow indicator count.

    This is not a full cyclomatic complexity implementation; it is a cheap
    approximation that still strongly correlates with complex control flow.
    """

    try:
        with file_path.open("r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except OSError:
        return 0

    count = 0
    for pat in _CONDITIONAL_PATTERNS:
        count += content.count(pat)
    return count


# ----------------------------- Risk Scoring -------------------------------


def score_file(modifications: int, loc: int, conditional_count: int) -> float:
    """Compute a risk score from change frequency and structural complexity.

    Heuristics:
    - More modifications → higher risk.
    - More conditionals per line (conditional density) → higher risk.
    - Very tiny files are down-weighted; extremely huge files are capped.
    """

    if loc <= 0 or modifications <= 0:
        return 0.0

    cond_density = conditional_count / float(loc)

    # Damp extremely small or huge files via a log-based size factor.
    size_factor = math.log10(loc + 10)

    # Core score: frequency * density * size_factor * scaling.
    base = modifications * cond_density * size_factor * 100.0

    return round(base, 2)


# ---------------------- Maintainability Index (MI) ------------------------


def calculate_maintainability_index(
    halstead_volume: float,
    cyclomatic_complexity: int,
    loc: int
) -> float:
    """Calculate Maintainability Index using the standard formula.
    
    MI = MAX(0, (171 - 5.2 * ln(HV) - 0.23 * CC - 16.2 * ln(LOC)) * 100 / 171)
    
    Args:
        halstead_volume: Halstead volume metric
        cyclomatic_complexity: Cyclomatic complexity
        loc: Lines of code (non-blank)
    
    Returns:
        MI score between 0-100 (higher is better)
    """
    if loc <= 0:
        return 0.0
    if halstead_volume <= 0:
        halstead_volume = 1.0  # Avoid ln(0)
    if cyclomatic_complexity < 0:
        cyclomatic_complexity = 0
    
    try:
        mi_raw = (
            171
            - 5.2 * math.log(halstead_volume)
            - 0.23 * cyclomatic_complexity
            - 16.2 * math.log(loc)
        ) * 100 / 171
        
        return max(0.0, min(100.0, mi_raw))
    except (ValueError, ZeroDivisionError):
        return 0.0


def get_mi_category(mi_score: float) -> str:
    """Return maintainability category based on MI score.
    
    Categories:
    - 85-100: Excellent (highly maintainable)
    - 65-84: Good (moderately maintainable)
    - 50-64: Needs Attention (difficult to maintain)
    - 0-49: Critical (very difficult to maintain)
    """
    if mi_score >= 85:
        return "Excellent"
    elif mi_score >= 65:
        return "Good"
    elif mi_score >= 50:
        return "Needs Attention"
    else:
        return "Critical"


def enrich_with_mi(hotspots: List[FileHotspot], repo_path: Path) -> List[FileHotspot]:
    """Enrich hotspots with cyclomatic complexity, Halstead, and MI metrics.
    
    This orchestrates calls to the cyclo and halstead enrichment scripts,
    then calculates MI for each file.
    """
    if not hotspots:
        return hotspots
    
    # Get paths to companion scripts
    script_dir = Path(__file__).parent
    cyclo_script = script_dir / 'olaf-hotspotizer-cyclo.py'
    halstead_script = script_dir / 'olaf-hotspotizer-halstead.py'
    
    # Check if enrichment scripts exist
    if not cyclo_script.exists() or not halstead_script.exists():
        print(f"Warning: MI enrichment scripts not found. Skipping MI calculation.", file=sys.stderr)
        return hotspots
    
    # Create temporary JSON for enrichment pipeline
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
        tmp_path = Path(tmp.name)
        json.dump([asdict(h) for h in hotspots], tmp)
    
    try:
        # Run cyclomatic enrichment
        cyclo_output = tmp_path.with_suffix('.cyclo.json')
        result = subprocess.run(
            [sys.executable, str(cyclo_script),
             '--repo-path', str(repo_path),
             '--input-json', str(tmp_path),
             '--output-json', str(cyclo_output)],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode != 0:
            print(f"Warning: Cyclomatic enrichment failed. Skipping MI.", file=sys.stderr)
            return hotspots
        
        # Read cyclo results
        with open(cyclo_output, 'r', encoding='utf-8') as f:
            cyclo_data = json.load(f)
        cyclo_dict = {item['file_path']: item for item in cyclo_data.get('files', [])}
        
        # Run Halstead enrichment
        halstead_output = tmp_path.with_suffix('.halstead.json')
        result = subprocess.run(
            [sys.executable, str(halstead_script),
             '--repo-path', str(repo_path),
             '--input-json', str(tmp_path),
             '--output-json', str(halstead_output)],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode != 0:
            print(f"Warning: Halstead enrichment failed. Skipping MI.", file=sys.stderr)
            return hotspots
        
        # Read Halstead results
        with open(halstead_output, 'r', encoding='utf-8') as f:
            halstead_data = json.load(f)
        halstead_dict = {item['file_path']: item for item in halstead_data.get('files', [])}
        
        # Enrich hotspots with MI
        enriched = []
        for hotspot in hotspots:
            cyclo_info = cyclo_dict.get(hotspot.file, {})
            halstead_info = halstead_dict.get(hotspot.file, {})
            
            cc = cyclo_info.get('cyclomatic_complexity', 0)
            hv = halstead_info.get('halstead_volume', 0)
            
            mi = calculate_maintainability_index(hv, cc, hotspot.loc)
            mi_cat = get_mi_category(mi)
            
            # Create new hotspot with MI data
            enriched.append(FileHotspot(
                file=hotspot.file,
                modifications=hotspot.modifications,
                loc=hotspot.loc,
                conditional_count=hotspot.conditional_count,
                conditional_density=hotspot.conditional_density,
                risk_score=hotspot.risk_score,
                cyclomatic_complexity=cc,
                halstead_volume=round(hv, 1),
                maintainability_index=round(mi, 1),
                mi_category=mi_cat
            ))
        
        # Cleanup
        tmp_path.unlink(missing_ok=True)
        cyclo_output.unlink(missing_ok=True)
        halstead_output.unlink(missing_ok=True)
        
        return enriched
        
    except Exception as e:
        print(f"Warning: MI enrichment failed: {e}", file=sys.stderr)
        # Cleanup
        tmp_path.unlink(missing_ok=True)
        return hotspots


# ----------------------------- Main Analysis ------------------------------


def analyze_repo(repo_path: Path, months_back: int, top_n: int, enable_mi: bool = True) -> List[FileHotspot]:
    """Analyze a repo and return top N hotspots.

    This function is intentionally self-contained so it can be
    imported and reused from skills/agentic pipelines.
    
    Args:
        repo_path: Path to the repository
        months_back: Number of months of git history to analyze
        top_n: Maximum number of hotspots to return
        enable_mi: If True, enrich with Maintainability Index (default: True)
    
    Returns:
        List of FileHotspot objects, sorted by MI if available (lowest first),
        otherwise by risk_score (highest first)
    """

    changed = get_changed_files(repo_path, months_back)
    if not changed:
        return []

    hotspots: List[FileHotspot] = []

    for rel_path, mods in changed.items():
        file_path = repo_path / rel_path
        if not file_path.is_file():
            continue

        loc = count_loc(file_path)
        conditional_count = count_conditionals(file_path)
        cond_density = (conditional_count / float(loc)) if loc > 0 else 0.0
        risk_score = score_file(mods, loc, conditional_count)

        if risk_score <= 0:
            continue

        hotspots.append(
            FileHotspot(
                file=rel_path,
                modifications=mods,
                loc=loc,
                conditional_count=conditional_count,
                conditional_density=round(cond_density, 3),
                risk_score=risk_score,
            )
        )

    # Sort by risk descending initially
    hotspots.sort(key=lambda h: h.risk_score, reverse=True)
    hotspots = hotspots[:top_n]
    
    # Enrich with MI if enabled
    if enable_mi:
        hotspots = enrich_with_mi(hotspots, repo_path)
        
        # Re-sort by MI (lowest first = worst maintainability = highest priority)
        if hotspots and hotspots[0].maintainability_index > 0:
            hotspots.sort(key=lambda h: h.maintainability_index)
    
    return hotspots


def save_json(hotspots: List[FileHotspot], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(h) for h in hotspots]
    output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def print_markdown(hotspots: List[FileHotspot]) -> None:
    if not hotspots:
        print("No hotspots found (no recent changes or trivial files only).")
        return

    # Check if MI data is available
    has_mi = hotspots and hotspots[0].maintainability_index > 0

    print("# OLAF Hotspots")
    print()
    
    if has_mi:
        print("Files ranked by **Maintainability Index** (lowest = needs most work)")
        print()
        print("| File | MI | Category | CC | HV | LOC | Mods | Risk Score |")
        print("|------|----:|----------|----:|----:|-----:|------:|------------|")
        for h in hotspots:
            print(
                f"| {h.file} | {h.maintainability_index:.1f} | {h.mi_category} | "
                f"{h.cyclomatic_complexity} | {h.halstead_volume:.0f} | {h.loc} | "
                f"{h.modifications} | {h.risk_score:.2f} |"
            )
    else:
        print("Files ranked by **Risk Score** (higher = more complex/changed)")
        print()
        print("| File | Mods | LOC | Conditionals | Cond. Density | Risk Score |")
        print("|------|------|-----|-------------|---------------|------------|")
        for h in hotspots:
            print(
                f"| {h.file} | {h.modifications} | {h.loc} | {h.conditional_count} | "
                f"{h.conditional_density} | {h.risk_score} |"
            )


# --------------------------------- CLI ------------------------------------


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="OLAF unified hotspotizer")
    p.add_argument(
        "--repo-path",
        default=".",
        help="Path to the git repository (default: current directory)",
    )
    p.add_argument(
        "--months-back",
        type=int,
        default=6,
        help="Number of months of git history to consider (default: 6)",
    )
    p.add_argument(
        "--top",
        type=int,
        default=50,
        help="Maximum number of hotspots to return (default: 50)",
    )
    p.add_argument(
        "--output-json",
        default=".olaf/work/analysis/hotspots.json",
        help="Path to JSON output file (default: .olaf/work/analysis/hotspots.json)",
    )
    p.add_argument(
        "--skip-mi",
        action="store_true",
        help="Skip Maintainability Index calculation (faster but less accurate)",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    repo_path = Path(args.repo_path).resolve()

    hotspots = analyze_repo(repo_path, args.months_back, args.top, enable_mi=not args.skip_mi)

    # Print a human-readable markdown table
    print_markdown(hotspots)

    # Save machine-readable JSON for tools/skills
    output_path = Path(args.output_json)
    save_json(hotspots, output_path)


if __name__ == "__main__":
    main()
