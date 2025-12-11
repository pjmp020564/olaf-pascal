#!/usr/bin/env python3
"""
Generate a markdown report of skills grouped by P1 / P2 priority, based on
migration-era markers and metadata tags in skill manifests.

Heuristics (case-insensitive):
- metadata.tags contains: "p1-priority" => P1, "p2-priority" => P2
- migration_info.migration_version contains: "P1" => P1, "P2" => P2
- metadata.shortDescription or metadata.description contains: "P1" => P1, "P2" => P2

Outputs: .olaf/core/reference/skills-priorities.md
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from datetime import datetime

CORE_DIR = Path(__file__).parent.parent
SKILLS_DIR = CORE_DIR / "skills"
OUT_FILE = CORE_DIR / "reference" / "skills-priorities.md"

P1_PAT = re.compile(r"\bP1\b", re.IGNORECASE)
P2_PAT = re.compile(r"\bP2\b", re.IGNORECASE)


def classify_skill(manifest: dict) -> str:
    md = manifest.get("metadata", {})
    tags = [t.lower() for t in md.get("tags", []) if isinstance(t, str)]
    if any(t in ("p1-priority", "p1") for t in tags):
        return "P1"
    if any(t in ("p2-priority", "p2") for t in tags):
        return "P2"

    mig = manifest.get("migration_info", {})
    mig_ver = mig.get("migration_version", "") if isinstance(mig, dict) else ""
    if isinstance(mig_ver, str):
        if P1_PAT.search(mig_ver):
            return "P1"
        if P2_PAT.search(mig_ver):
            return "P2"

    # Also scan shortDescription/description
    for k in ("shortDescription", "description"):
        val = md.get(k)
        if isinstance(val, str):
            if P1_PAT.search(val):
                return "P1"
            if P2_PAT.search(val):
                return "P2"

    return "Unclassified"


def load_skill(file: Path) -> dict:
    try:
        return json.loads(file.read_text(encoding="utf-8"))
    except Exception:
        return {}


def main() -> int:
    skills = []
    for mf in SKILLS_DIR.rglob("skill-manifest.json"):
        data = load_skill(mf)
        md = data.get("metadata", {})
        sid = md.get("id") or mf.parent.name
        name = md.get("name", sid)
        prio = classify_skill(data)
        skills.append({
            "id": sid,
            "name": name,
            "priority": prio,
            "path": mf.relative_to(CORE_DIR).as_posix(),
        })

    # Group by priority
    p1 = sorted([s for s in skills if s["priority"] == "P1"], key=lambda x: x["id"])
    p2 = sorted([s for s in skills if s["priority"] == "P2"], key=lambda x: x["id"])
    un = sorted([s for s in skills if s["priority"] == "Unclassified"], key=lambda x: x["id"])

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")

    def section(title: str, items: list[dict]) -> str:
        lines = [f"## {title}", ""]
        if not items:
            lines.append("- None")
        else:
            for s in items:
                lines.append(f"- **{s['id']}** — {s['name']} (path: `{s['path']}`)")
        lines.append("")
        return "\n".join(lines)

    content = [
        "# Skills Priorities",
        "",
        f"Generated: {ts}",
        "",
        "Criteria:",
        "- Tags: p1-priority / p2-priority",
        "- Migration version contains P1/P2",
        "- Short description or description contains P1/P2",
        "",
        section("P1", p1),
        section("P2", p2),
        section("Unclassified", un),
    ]

    OUT_FILE.write_text("\n".join(content) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_FILE}")
    print(f"Summary: P1={len(p1)} P2={len(p2)} Unclassified={len(un)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
