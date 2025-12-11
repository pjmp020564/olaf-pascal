#!/usr/bin/env python3
"""OLAF Hotspotizer - Maintainability Index (MI) Enrichment

Compute Maintainability Index for files using the formula:
  MI = MAX(0, (171 - 5.2 * ln(Halstead Volume) - 0.23 * Cyclomatic Complexity - 16.2 * ln(LOC)) * 100 / 171)

This script:
- Reads a JSON list of hotspots (default: `.olaf/work/analysis/hotspots.json`)
- Runs olaf-hotspotizer-cyclo.py to get cyclomatic complexity
- Runs olaf-hotspotizer-halstead.py to get Halstead metrics
- Computes MI for each file
- Writes enriched JSON with MI scores

Usage (from repo root):

    python .olaf/core/scripts/olaf-hotspotizer-mi.py \
        --repo-path . \
        --input-json .olaf/work/analysis/hotspots.json \
        --output-json .olaf/work/analysis/hotspots-mi.json

This is intended as a post-processing step after `olaf-hotspotizer.py`.

MI Score Interpretation:
- 85-100: Highly maintainable (excellent)
- 65-84: Moderately maintainable (good)
- 50-64: Difficult to maintain (needs attention)
- 0-49: Very difficult to maintain (critical)
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List


def run_cyclo_enrichment(repo_path: Path, input_json: Path, cyclo_script: Path) -> Dict[str, Any]:
    """Run olaf-hotspotizer-cyclo.py and return cyclomatic complexity data."""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
        cyclo_output = tmp.name
    
    try:
        result = subprocess.run(
            [
                sys.executable, str(cyclo_script),
                '--repo-path', str(repo_path),
                '--input-json', str(input_json),
                '--output-json', cyclo_output
            ],
            capture_output=True,
            text=True,
            check=True
        )
        
        with open(cyclo_output, 'r', encoding='utf-8') as f:
            cyclo_data = json.load(f)
        
        # Convert list to dict keyed by file path
        return {item['file']: item for item in cyclo_data}
    
    except subprocess.CalledProcessError as e:
        print(f"Error running cyclomatic enrichment: {e.stderr}", file=sys.stderr)
        return {}
    except Exception as e:
        print(f"Error processing cyclomatic data: {e}", file=sys.stderr)
        return {}
    finally:
        Path(cyclo_output).unlink(missing_ok=True)


def run_halstead_enrichment(repo_path: Path, input_json: Path, halstead_script: Path) -> Dict[str, Any]:
    """Run olaf-hotspotizer-halstead.py and return Halstead metrics data."""
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
        halstead_output = tmp.name
    
    try:
        result = subprocess.run(
            [
                sys.executable, str(halstead_script),
                '--repo-path', str(repo_path),
                '--input-json', str(input_json),
                '--output-json', halstead_output
            ],
            capture_output=True,
            text=True,
            check=True
        )
        
        with open(halstead_output, 'r', encoding='utf-8') as f:
            halstead_data = json.load(f)
        
        # Convert list to dict keyed by file path
        return {item['file']: item for item in halstead_data}
    
    except subprocess.CalledProcessError as e:
        print(f"Error running Halstead enrichment: {e.stderr}", file=sys.stderr)
        return {}
    except Exception as e:
        print(f"Error processing Halstead data: {e}", file=sys.stderr)
        return {}
    finally:
        Path(halstead_output).unlink(missing_ok=True)


def calculate_maintainability_index(
    halstead_volume: float,
    cyclomatic_complexity: float,
    loc: int
) -> float:
    """Calculate Maintainability Index using the standard formula.
    
    MI = MAX(0, (171 - 5.2 * ln(Halstead Volume) - 0.23 * Cyclomatic Complexity - 16.2 * ln(LOC)) * 100 / 171)
    
    Args:
        halstead_volume: Halstead volume metric
        cyclomatic_complexity: Cyclomatic complexity
        loc: Lines of code (non-blank)
    
    Returns:
        MI score between 0-100
    """
    
    # Handle edge cases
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
        
        # Ensure MI is between 0 and 100
        return max(0.0, min(100.0, mi_raw))
    
    except (ValueError, ZeroDivisionError) as e:
        print(f"Error calculating MI: {e}", file=sys.stderr)
        return 0.0


def get_mi_category(mi_score: float) -> str:
    """Return maintainability category based on MI score."""
    
    if mi_score >= 85:
        return "excellent"
    elif mi_score >= 65:
        return "good"
    elif mi_score >= 50:
        return "needs_attention"
    else:
        return "critical"


def main():
    p = argparse.ArgumentParser(
        description="Compute Maintainability Index (MI) for hotspot files"
    )
    p.add_argument(
        "--repo-path",
        type=Path,
        required=True,
        help="Path to the repository root"
    )
    p.add_argument(
        "--input-json",
        type=Path,
        default=Path(".olaf/work/analysis/hotspots.json"),
        help="Input JSON from olaf-hotspotizer.py"
    )
    p.add_argument(
        "--output-json",
        type=Path,
        default=Path(".olaf/work/analysis/hotspots-mi.json"),
        help="Output JSON with MI enrichment"
    )
    
    args = p.parse_args()
    
    # Locate companion scripts
    script_dir = Path(__file__).parent
    cyclo_script = script_dir / 'olaf-hotspotizer-cyclo.py'
    halstead_script = script_dir / 'olaf-hotspotizer-halstead.py'
    
    if not cyclo_script.exists():
        print(f"Error: {cyclo_script} not found", file=sys.stderr)
        sys.exit(1)
    
    if not halstead_script.exists():
        print(f"Error: {halstead_script} not found", file=sys.stderr)
        sys.exit(1)
    
    if not args.input_json.exists():
        print(f"Error: Input file {args.input_json} not found", file=sys.stderr)
        sys.exit(1)
    
    # Load original hotspots
    with open(args.input_json, 'r', encoding='utf-8') as f:
        hotspots = json.load(f)
    
    print(f"Loaded {len(hotspots)} hotspot(s) from {args.input_json}")
    
    # Run cyclomatic enrichment
    print("Computing cyclomatic complexity...")
    cyclo_data = run_cyclo_enrichment(args.repo_path, args.input_json, cyclo_script)
    print(f"  Got cyclomatic data for {len(cyclo_data)} file(s)")
    
    # Run Halstead enrichment
    print("Computing Halstead metrics...")
    halstead_data = run_halstead_enrichment(args.repo_path, args.input_json, halstead_script)
    print(f"  Got Halstead data for {len(halstead_data)} file(s)")
    
    # Enrich each hotspot with MI
    enriched_hotspots = []
    mi_scores = []
    
    for hotspot in hotspots:
        file_path = hotspot['file']
        
        # Get metrics from enrichment data
        cyclo_metrics = cyclo_data.get(file_path, {})
        halstead_metrics = halstead_data.get(file_path, {})
        
        cc = cyclo_metrics.get('cyclomatic_complexity', 0)
        halstead_volume = halstead_metrics.get('halstead_volume', 0)
        loc = hotspot.get('loc', 0)
        
        # Calculate MI
        mi_score = calculate_maintainability_index(halstead_volume, cc, loc)
        mi_category = get_mi_category(mi_score)
        
        # Enrich hotspot data
        enriched = {
            **hotspot,
            'cyclomatic_complexity': cc,
            'halstead_volume': halstead_volume,
            'maintainability_index': round(mi_score, 2),
            'mi_category': mi_category
        }
        
        enriched_hotspots.append(enriched)
        mi_scores.append(mi_score)
    
    # Sort by MI (lowest first = most critical)
    enriched_hotspots.sort(key=lambda x: x['maintainability_index'])
    
    # Write output
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_json, 'w', encoding='utf-8') as f:
        json.dump(enriched_hotspots, f, indent=2)
    
    print(f"\nWrote {len(enriched_hotspots)} enriched hotspot(s) to {args.output_json}")
    
    # Print summary table
    if enriched_hotspots:
        avg_mi = sum(mi_scores) / len(mi_scores)
        print(f"\nMaintainability Index Summary:")
        print(f"  Average MI: {avg_mi:.2f}")
        print(f"  Range: {min(mi_scores):.2f} - {max(mi_scores):.2f}")
        print()
        print(f"{'File':<50} {'MI':>6} {'Category':<20} {'CC':>6} {'HV':>10} {'LOC':>8}")
        print("-" * 110)
        
        for h in enriched_hotspots:
            print(
                f"{h['file'][:50]:<50} "
                f"{h['maintainability_index']:>6.2f} "
                f"{h['mi_category']:<20} "
                f"{h['cyclomatic_complexity']:>6} "
                f"{h['halstead_volume']:>10.1f} "
                f"{h['loc']:>8}"
            )


if __name__ == "__main__":
    main()
