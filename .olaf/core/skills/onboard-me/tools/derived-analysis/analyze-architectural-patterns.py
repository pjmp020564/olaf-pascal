#!/usr/bin/env python3
"""
Architectural pattern analyzer for onboard-me skill.

Consumes lightweight structural signals (currently, dependency graph
and basic heuristics on folder layout) to infer high-level architecture
patterns.

Initial version is conservative and heuristic; its goal is to provide
useful hints for the architecture documentation artifacts, not
authoritative classification.

Input: path to repo. For now this script recomputes a minimal view from
filesystem + simple heuristics so it can run standalone.
Output: JSON to stdout with fields such as:

{
  "primary_style": "layered_monolith" | "modular_monolith" | "microservices" | "unknown",
  "monorepo": true/false,
  "indicators": { ... },
  "services": [ ... ],
  "notes": [ ... ]
}
"""

import json
import sys
from pathlib import Path
from typing import Dict, List


MONOREPO_DIR_HINTS = {"services", "apps", "packages", "modules", "libs"}


def analyze_structure(repo: Path) -> Dict:
    """Return simple structural signals about the repo."""
    top_dirs = [d for d in repo.iterdir() if d.is_dir() and not d.name.startswith(".")]

    indicator_dirs = []
    for d in top_dirs:
        if d.name in MONOREPO_DIR_HINTS:
            subdirs = [s for s in d.iterdir() if s.is_dir() and not s.name.startswith(".")]
            if len(subdirs) >= 2:
                indicator_dirs.append({
                    "name": d.name,
                    "subdirectory_count": len(subdirs),
                })

    monorepo = bool(indicator_dirs)

    # Detect common layered structure: src/main/java/com/company/app/{api,domain,infra}
    layered_hints: List[str] = []
    for pattern_root in [repo / "src", repo / "src" / "main", repo / "src" / "main" / "java"]:
        if pattern_root.exists() and pattern_root.is_dir():
            for sub in pattern_root.rglob("*"):
                if sub.is_dir() and sub.name in {"api", "application", "domain", "infrastructure", "infra"}:
                    layered_hints.append(str(sub.relative_to(repo)))

    return {
        "monorepo_dirs": indicator_dirs,
        "is_monorepo": monorepo,
        "layered_hints": layered_hints,
        "top_level_dirs": [d.name for d in top_dirs],
    }


def classify_architecture(structure: Dict) -> Dict:
    """Classify a coarse architecture style from structure hints."""
    is_monorepo = structure.get("is_monorepo", False)
    layered_hints = structure.get("layered_hints", [])
    top_level_dirs = structure.get("top_level_dirs", [])

    primary_style = "unknown"
    secondary_styles: List[str] = []
    reasons: List[str] = []

    if is_monorepo:
        primary_style = "modular_monolith"
        reasons.append("Multiple service/module directories detected (monorepo indicators).")

    if layered_hints:
        if primary_style == "unknown":
            primary_style = "layered_monolith"
        else:
            secondary_styles.append("layered_monolith")
        reasons.append("Found classic layer directories such as api/domain/infra under src.")

    # Very rough microservices hint: both `services/` and `deploy/`/`k8s`/`docker` dirs
    if "services" in top_level_dirs and any(d in top_level_dirs for d in ["deploy", "k8s", "helm", "charts"]):
        if primary_style in {"unknown", "layered_monolith"}:
            primary_style = "microservices_like"
        else:
            secondary_styles.append("microservices_like")
        reasons.append("Services directory plus deployment-related directory suggests microservices.")

    if primary_style == "unknown":
        reasons.append("No strong structural indicators of a specific architecture style were found.")

    return {
        "primary_style": primary_style,
        "secondary_styles": secondary_styles,
        "reasons": reasons,
        "monorepo": is_monorepo,
    }


def analyze_architecture(repo: Path) -> Dict:
    structure = analyze_structure(repo)
    classification = classify_architecture(structure)
    return {
        "classification": classification,
        "structure_signals": structure,
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: analyze-architectural-patterns.py <repo_path>", file=sys.stderr)
        sys.exit(1)

    repo_path = Path(sys.argv[1]).resolve()
    if not repo_path.exists() or not repo_path.is_dir():
        print(f"Error: repository path not found: {repo_path}", file=sys.stderr)
        sys.exit(1)

    result = analyze_architecture(repo_path)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
