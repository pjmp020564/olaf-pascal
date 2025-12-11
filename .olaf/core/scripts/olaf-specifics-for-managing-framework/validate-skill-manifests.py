#!/usr/bin/env python3
"""
Validate OLAF skill manifests under .olaf/core/skills against the skills-first
expectations (lightweight, schema-informed without jsonschema dependency).

Checks:
- metadata: id, name, shortDescription, objectives[], tags[], status, exposure, version, protocol
- bom.prompts: non-empty array; each item object with path starting with '/prompts/'
- Optional warnings for id kebab-case and version semver

Usage:
  python validate-skill-manifests.py --all [--report report.txt] [--strict]
  python validate-skill-manifests.py --manifest path/to/skill-manifest.json
"""
from __future__ import annotations
import argparse
import json
import re
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List

CORE_DIR = Path(__file__).parent.parent
SKILLS_DIR = CORE_DIR / "skills"


class Severity(Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class ValidationIssue:
    severity: Severity
    field: str
    message: str
    suggestion: str = ""


@dataclass
class ValidationResult:
    manifest_path: Path
    is_valid: bool = True
    issues: List[ValidationIssue] = field(default_factory=list)

    def add_error(self, field: str, message: str, suggestion: str = ""):
        self.issues.append(ValidationIssue(Severity.ERROR, field, message, suggestion))
        self.is_valid = False

    def add_warning(self, field: str, message: str, suggestion: str = ""):
        self.issues.append(ValidationIssue(Severity.WARNING, field, message, suggestion))

    def add_info(self, field: str, message: str, suggestion: str = ""):
        self.issues.append(ValidationIssue(Severity.INFO, field, message, suggestion))


class SkillValidator:
    REQUIRED_MD = {
        "id": str,
        "name": str,
        "shortDescription": str,
        "description": str,
        "objectives": list,
        "tags": list,
        "status": str,
        "exposure": str,
        "version": str,
        "protocol": str,
    }

    def __init__(self, strict: bool = False):
        self.strict = strict

    def validate(self, path: Path) -> ValidationResult:
        res = ValidationResult(manifest_path=path)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            res.add_error("_file", f"Cannot read/parse JSON: {e}")
            return res

        md = data.get("metadata")
        if not isinstance(md, dict):
            res.add_error("metadata", "Missing or invalid 'metadata' object")
            return res

        for k, t in self.REQUIRED_MD.items():
            if k not in md:
                res.add_error(f"metadata.{k}", f"Missing required field '{k}'")
            elif not isinstance(md[k], t):
                res.add_error(f"metadata.{k}", f"Field '{k}' must be {t.__name__}")

        # soft checks
        if isinstance(md.get("id"), str) and not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", md["id"]):
            res.add_warning("metadata.id", "ID should be kebab-case")
        if isinstance(md.get("version"), str) and not self._is_semver(md["version"]):
            res.add_warning("metadata.version", "Version should follow MAJOR.MINOR.PATCH")

        # BOM prompts
        bom = data.get("bom")
        if not isinstance(bom, dict):
            res.add_error("bom", "Missing or invalid 'bom' object")
            return res
        prompts = bom.get("prompts")
        if not isinstance(prompts, list) or not prompts:
            res.add_error("bom.prompts", "'prompts' must be a non-empty array")
        else:
            for i, p in enumerate(prompts):
                ctx = f"bom.prompts[{i}]"
                if not isinstance(p, dict):
                    res.add_error(ctx, "Prompt entry must be an object with 'name' and 'path'")
                    continue
                pathv = p.get("path")
                if not isinstance(pathv, str):
                    res.add_error(f"{ctx}.path", "Missing 'path' (string)")
                elif not pathv.startswith("/prompts/"):
                    res.add_warning(f"{ctx}.path", "Prompt path should start with '/prompts/'")

        return res

    @staticmethod
    def _is_semver(v: str) -> bool:
        parts = v.split(".")
        return len(parts) == 3 and all(p.isdigit() for p in parts)


def list_skill_manifests() -> List[Path]:
    return list(SKILLS_DIR.rglob("skill-manifest.json"))


def format_report(results: List[ValidationResult], strict: bool) -> str:
    lines: List[str] = []
    lines.append("=" * 80)
    lines.append("OLAF Skill Manifest Validation Report")
    lines.append("=" * 80)
    lines.append("")
    total = len(results)
    valid = sum(1 for r in results if r.is_valid)
    invalid = total - valid
    lines.append(f"Total skills: {total}")
    lines.append(f"Valid: {valid}")
    lines.append(f"Invalid: {invalid}")
    lines.append("")
    all_issues = [i for r in results for i in r.issues]
    errors = sum(1 for i in all_issues if i.severity == Severity.ERROR)
    warnings = sum(1 for i in all_issues if i.severity == Severity.WARNING)
    lines.append(f"Total errors: {errors}")
    lines.append(f"Total warnings: {warnings}")
    lines.append("")
    lines.append("=" * 80)
    lines.append("")
    for r in results:
        status = "✓" if r.is_valid else "✗"
        lines.append(f"{status} {r.manifest_path}")
        if r.issues:
            lines.append("-" * 80)
            for issue in r.issues:
                icon = "✗" if issue.severity == Severity.ERROR else ("⚠" if issue.severity == Severity.WARNING else "ℹ")
                lines.append(f"  {icon} [{issue.severity.value}] {issue.field}")
                lines.append(f"     {issue.message}")
                if issue.suggestion:
                    lines.append(f"     → {issue.suggestion}")
                lines.append("")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate OLAF skill manifests")
    ap.add_argument("--all", action="store_true", help="Validate all skills in .olaf/core/skills")
    ap.add_argument("--manifest", type=Path, help="Validate a single skill manifest")
    ap.add_argument("--report", type=Path, help="Write report to file")
    ap.add_argument("--strict", action="store_true", help="Fail on warnings as well as errors")
    args = ap.parse_args()

    if not args.all and not args.manifest:
        ap.error("Must specify either --all or --manifest")

    val = SkillValidator(strict=args.strict)
    results: List[ValidationResult] = []

    if args.all:
        skills = list_skill_manifests()
        for sm in skills:
            results.append(val.validate(sm))
    else:
        if not args.manifest.exists():
            print(f"Error: Manifest not found: {args.manifest}")
            return 1
        results.append(val.validate(args.manifest))

    report = format_report(results, args.strict)
    if args.report:
        args.report.write_text(report, encoding="utf-8")
        print(f"Report written to {args.report}")
    else:
        print(report)

    has_errors = any(not r.is_valid for r in results)
    has_warnings = any(any(i.severity == Severity.WARNING for i in r.issues) for r in results)
    if has_errors or (args.strict and has_warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
