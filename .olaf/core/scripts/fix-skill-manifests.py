#!/usr/bin/env python3
"""
Fix OLAF skill manifests to satisfy minimal schema expectations:
- Ensure a bom.prompts array exists
- Convert prompts from list of strings to list of objects with name+path
- Ensure prompt path starts with '/'
- If legacy 'entry_point' is present and bom.prompts missing, derive bom.prompts from it

Usage:
  python fix-skill-manifests.py [--dry-run]
"""

from __future__ import annotations
import json
from pathlib import Path
import argparse
import re

CORE_DIR = Path(__file__).parent.parent
SKILLS_DIR = CORE_DIR / "skills"


def normalize_prompt_path(p: str) -> str:
    p = p.strip()
    # Remove leading './' if present
    if p.startswith("./"):
        p = p[2:]
    # Ensure it is relative to skill root and starts with '/'
    if not p.startswith("/"):
        if not p.startswith("prompts/") and not p.startswith("/prompts/"):
            # If it doesn't obviously reside in prompts, still make it absolute
            p = "/" + p
        else:
            p = "/" + p.lstrip("/")
    return p


def convert_prompts(prompts):
    converted = []
    for item in prompts:
        if isinstance(item, str):
            path = normalize_prompt_path(item)
            name = Path(path).stem
            converted.append({"name": name, "path": path})
        elif isinstance(item, dict):
            # Ensure path has leading '/'
            obj = dict(item)
            if "path" in obj and isinstance(obj["path"], str):
                obj["path"] = normalize_prompt_path(obj["path"])
            converted.append(obj)
    return converted


def to_kebab(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return re.sub(r"-+", "-", s)


def to_title_from_id(s: str) -> str:
    return " ".join(p.capitalize() for p in s.split("-"))


def upgrade_metadata_shape(data: dict, file: Path) -> bool:
    modified = False
    md = data.get("metadata")
    if not isinstance(md, dict):
        data["metadata"] = {}
        md = data["metadata"]
        modified = True

    # Derive id
    if not isinstance(md.get("id"), str) or not md.get("id"):
        # Prefer folder name
        sid = file.parent.name
        md["id"] = sid
        modified = True

    # name
    if not isinstance(md.get("name"), str) or not md.get("name"):
        legacy_name = data.get("name")
        md["name"] = legacy_name if isinstance(legacy_name, str) and legacy_name.strip() else to_title_from_id(md["id"]) 
        modified = True

    # description
    if not isinstance(md.get("description"), str) or not md.get("description"):
        legacy_desc = data.get("description")
        md["description"] = legacy_desc if isinstance(legacy_desc, str) and legacy_desc.strip() else md.get("name")
        modified = True

    # shortDescription
    if not isinstance(md.get("shortDescription"), str) or not md.get("shortDescription"):
        base = md.get("description") or md.get("name") or md.get("id")
        md["shortDescription"] = (base or "Short description")[:180]
        modified = True

    # objectives
    if not isinstance(md.get("objectives"), list) or not md.get("objectives"):
        md["objectives"] = [f"Use the {md.get('name', md.get('id'))} skill"]
        modified = True

    # tags (at least one)
    if not isinstance(md.get("tags"), list) or not md.get("tags"):
        tag = data.get("pack") or md.get("id")
        md["tags"] = [tag]
        modified = True

    # status
    if not isinstance(md.get("status"), str) or not md.get("status"):
        md["status"] = "experimental"
        modified = True

    # exposure
    if not isinstance(md.get("exposure"), str) or not md.get("exposure"):
        md["exposure"] = "export"
        modified = True

    # version
    if not isinstance(md.get("version"), str) or not md.get("version"):
        legacy_ver = data.get("version")
        md["version"] = legacy_ver if isinstance(legacy_ver, str) and legacy_ver.strip() else "1.0.0"
        modified = True

    # protocol
    if not isinstance(md.get("protocol"), str) or not md.get("protocol"):
        legacy_proto = data.get("protocol")
        md["protocol"] = legacy_proto if isinstance(legacy_proto, str) and legacy_proto.strip() else "Propose-Act"
        modified = True

    return modified


def fix_skill_manifest(file: Path, dry_run: bool = False, clean: bool = False, upgrade_metadata: bool = False) -> bool:
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"✗ Read error: {file} -> {e}")
        return False

    modified = False
    meta_modified = False

    # Ensure bom exists
    if not isinstance(data.get("bom"), dict):
        data["bom"] = {}
        modified = True

    bom = data["bom"]

    # If no prompts but legacy entry exists, create prompts from it
    if "prompts" not in bom or not isinstance(bom.get("prompts"), list) or not bom.get("prompts"):
        created = False
        # legacy entry_point (string) or metadata.entry_point
        legacy = data.get("entry_point") or data.get("metadata", {}).get("entry_point")
        if isinstance(legacy, str) and legacy.strip():
            path = normalize_prompt_path(legacy)
            name = Path(path).stem
            bom["prompts"] = [{"name": name, "path": path}]
            modified = True
            created = True
        # top-level 'prompt': { path: ... }
        if not created and isinstance(data.get("prompt"), dict):
            p = data["prompt"].get("path")
            if isinstance(p, str) and p.strip():
                path = normalize_prompt_path(p)
                name = Path(path).stem
                bom["prompts"] = [{"name": name, "path": path}]
                modified = True

    # If prompts exist but are strings, convert
    if isinstance(bom.get("prompts"), list) and bom["prompts"]:
        before = bom["prompts"]
        converted = convert_prompts(before)
        if converted != before:
            bom["prompts"] = converted
            modified = True

    # Clean migration-era fields if requested
    if clean:
        removed = False
        for k in ("entry_point", "prompt", "migration_info"):
            if k in data:
                data.pop(k, None)
                removed = True
        if isinstance(data.get("metadata"), dict) and "migration_metadata" in data["metadata"]:
            data["metadata"].pop("migration_metadata", None)
            removed = True
        if removed:
            modified = True

    # Upgrade metadata to required shape if requested
    if upgrade_metadata:
        if upgrade_metadata_shape(data, file):
            meta_modified = True
            modified = True

    if modified and not dry_run:
        try:
            file.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            changed = "metadata+prompts" if meta_modified else "prompts/cleanup"
            print(f"✓ Fixed ({changed}): {file}")
            return True
        except Exception as e:
            print(f"✗ Write error: {file} -> {e}")
            return False

    if modified and dry_run:
        changed = "metadata+prompts" if meta_modified else "prompts/cleanup"
        print(f"[DRY RUN] Would fix ({changed}): {file}")
        return True

    # No changes needed
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--clean", action="store_true", help="Remove migration-era fields (entry_point, prompt, migration_info, metadata.migration_metadata)")
    ap.add_argument("--upgrade-metadata", action="store_true", help="Populate required metadata fields from legacy fields or defaults")
    args = ap.parse_args()

    if not SKILLS_DIR.exists():
        print(f"Error: skills dir not found at {SKILLS_DIR}")
        return 1

    files = list(SKILLS_DIR.rglob("skill-manifest.json"))
    print(f"Scanning {len(files)} skill manifests under {SKILLS_DIR}...")

    ok = 0
    for f in files:
        if fix_skill_manifest(f, dry_run=args.dry_run, clean=args.clean, upgrade_metadata=args.upgrade_metadata):
            ok += 1

    print(f"Done. Processed {ok}/{len(files)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
