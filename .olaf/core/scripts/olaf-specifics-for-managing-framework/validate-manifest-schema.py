#!/usr/bin/env python3
"""
Manifest Schema Validator for OLAF Framework

Validates competency manifests against the skills-first schema in .olaf/core/schemas

Usage:
    python validate-manifest-schema.py [options]

Options:
    --all                   Validate all manifests in .olaf/core/competencies
    --manifest PATH         Validate specific manifest file
    --report PATH           Output validation report to file (default: stdout)
    --strict                Fail on warnings as well as errors
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum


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
    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    
    def add_error(self, field: str, message: str, suggestion: str = ""):
        self.issues.append(ValidationIssue(Severity.ERROR, field, message, suggestion))
        self.is_valid = False
    
    def add_warning(self, field: str, message: str, suggestion: str = ""):
        self.issues.append(ValidationIssue(Severity.WARNING, field, message, suggestion))
    
    def add_info(self, field: str, message: str, suggestion: str = ""):
        self.issues.append(ValidationIssue(Severity.INFO, field, message, suggestion))


class ManifestValidator:
    """Validates OLAF competency manifests (skills-first)"""

    # Anchor to .olaf/core next to this script
    CORE_DIR = Path(__file__).parent.parent

    REQUIRED_METADATA_FIELDS = {
        "id": str,
        "name": str,
        "shortDescription": str,
        "objectives": list,
        "tags": list,
        "status": str,
        "exposure": str,
        "version": str,
    }

    def __init__(self, strict: bool = False):
        self.strict = strict

    def validate_manifest(self, manifest_path: Path) -> ValidationResult:
        """Validate a single competency manifest file"""
        result = ValidationResult(manifest_path=manifest_path, is_valid=True)

        try:
            with open(manifest_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            result.add_error("_file", f"Invalid JSON: {e}", "Fix JSON syntax errors")
            return result
        except Exception as e:
            result.add_error("_file", f"Cannot read file: {e}", "Check file permissions and encoding")
            return result

        # Top-level structure
        self._validate_top_level_keys(data, result)

        # Metadata block
        if isinstance(data.get("metadata"), dict):
            self._validate_metadata(data["metadata"], result)

        # BOM block
        if isinstance(data.get("bom"), dict):
            self._validate_bom(data["bom"], manifest_path, result)

        return result

    def _validate_top_level_keys(self, data: Dict, result: ValidationResult):
        if "metadata" not in data or not isinstance(data.get("metadata"), dict):
            result.add_error("metadata", "Missing or invalid 'metadata' object", "Add 'metadata' object per schema")
        if "bom" not in data or not isinstance(data.get("bom"), dict):
            result.add_error("bom", "Missing or invalid 'bom' object", "Add 'bom' object per schema")

    def _validate_metadata(self, md: Dict, result: ValidationResult):
        for field, t in self.REQUIRED_METADATA_FIELDS.items():
            if field not in md:
                result.add_error(f"metadata.{field}", f"Required field '{field}' missing")
            elif not isinstance(md[field], t):
                result.add_error(f"metadata.{field}", f"Field '{field}' must be {t.__name__}")

        # Basic patterns
        if isinstance(md.get("id"), str) and not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", md["id"]):
            result.add_warning("metadata.id", "ID should be kebab-case")
        if isinstance(md.get("version"), str) and not self._is_valid_version(md["version"]):
            result.add_warning("metadata.version", "Version should be semantic (MAJOR.MINOR.PATCH)")

    def _validate_bom(self, bom: Dict, manifest_path: Path, result: ValidationResult):
        # skills array (optional): array of strings
        if "skills" in bom:
            skills = bom["skills"]
            if not isinstance(skills, list) or not all(isinstance(x, str) for x in skills):
                result.add_error("bom.skills", "'skills' must be an array of strings (skill IDs)")
            else:
                # uniqueness check
                if len(set(skills)) != len(skills):
                    result.add_warning("bom.skills", "Duplicate skill IDs found; should be unique")

        # entry_points (recommended): array of objects with id and manifest
        if "entry_points" not in bom:
            result.add_warning("bom.entry_points", "Missing 'entry_points' array (required for resolution)")
            return

        eps = bom["entry_points"]
        if not isinstance(eps, list):
            result.add_error("bom.entry_points", "'entry_points' must be an array")
            return

        for idx, ep in enumerate(eps):
            ctx = f"bom.entry_points[{idx}]"
            if not isinstance(ep, dict):
                result.add_error(ctx, "Entry point must be an object with id and manifest")
                continue
            # required
            if "id" not in ep or not isinstance(ep["id"], str):
                result.add_error(f"{ctx}.id", "Missing 'id' (string)")
            if "manifest" not in ep or not isinstance(ep["manifest"], str):
                result.add_error(f"{ctx}.manifest", "Missing 'manifest' (string)")

            # no deprecated fields
            for dep in ("aliases", "file", "protocol", "use_case", "command"):
                if dep in ep:
                    result.add_warning(f"{ctx}.{dep}", f"'{dep}' is deprecated and should be removed")

            # basic pattern checks
            manifest_rel = ep.get("manifest", "")
            if isinstance(manifest_rel, str) and not re.match(r"^skills/.+/skill-manifest\.json$", manifest_rel):
                result.add_warning(f"{ctx}.manifest", "Manifest should be 'skills/<skill-id>/skill-manifest.json'")

            # referenced skill manifest minimal validation
            if isinstance(manifest_rel, str) and manifest_rel:
                skill_manifest_path = (self.CORE_DIR / manifest_rel).resolve()
                if not skill_manifest_path.exists():
                    result.add_error(f"{ctx}.manifest", f"Referenced skill manifest not found: {skill_manifest_path}")
                    continue
                try:
                    with open(skill_manifest_path, 'r', encoding='utf-8') as f:
                        skill = json.load(f)
                except Exception as e:
                    result.add_error(f"{ctx}.manifest", f"Cannot read skill manifest: {e}")
                    continue

                # minimal shape
                if "metadata" not in skill or not isinstance(skill.get("metadata"), dict):
                    result.add_error(f"{ctx}.manifest", "Skill manifest missing 'metadata' object")
                prompts = skill.get("bom", {}).get("prompts", []) if isinstance(skill.get("bom"), dict) else []
                if not isinstance(prompts, list) or not prompts:
                    result.add_error(f"{ctx}.manifest", "Skill manifest missing 'bom.prompts' entries")
                else:
                    first = prompts[0]
                    if not isinstance(first, dict) or "path" not in first:
                        result.add_error(f"{ctx}.manifest", "First prompt must be an object containing 'path'")
    
    @staticmethod
    def _is_valid_version(version: str) -> bool:
        """Check if version follows semantic versioning"""
        parts = version.split('.')
        if len(parts) != 3:
            return False
        return all(part.isdigit() for part in parts)


def find_all_manifests(base_path: Path) -> List[Path]:
    """Find all competency-manifest.json files"""
    return list(base_path.rglob("competency-manifest.json"))


def format_report(results: List[ValidationResult], strict: bool = False) -> str:
    """Format validation results as a report"""
    lines = []
    lines.append("=" * 80)
    lines.append("OLAF Manifest Validation Report")
    lines.append("=" * 80)
    lines.append("")
    
    total = len(results)
    valid = sum(1 for r in results if r.is_valid)
    invalid = total - valid
    
    # Summary
    lines.append(f"Total manifests: {total}")
    lines.append(f"Valid: {valid}")
    lines.append(f"Invalid: {invalid}")
    lines.append("")
    
    # Count issues by severity
    all_issues = [issue for result in results for issue in result.issues]
    errors = sum(1 for i in all_issues if i.severity == Severity.ERROR)
    warnings = sum(1 for i in all_issues if i.severity == Severity.WARNING)
    
    lines.append(f"Total errors: {errors}")
    lines.append(f"Total warnings: {warnings}")
    lines.append("")
    lines.append("=" * 80)
    lines.append("")
    
    # Detailed results
    for result in results:
        if result.is_valid and not result.issues:
            lines.append(f"✓ {result.manifest_path}")
            lines.append("")
            continue
        
        status = "✓" if result.is_valid else "✗"
        lines.append(f"{status} {result.manifest_path}")
        lines.append("-" * 80)
        
        if not result.issues:
            lines.append("  No issues found")
        else:
            for issue in result.issues:
                icon = "✗" if issue.severity == Severity.ERROR else "⚠" if issue.severity == Severity.WARNING else "ℹ"
                lines.append(f"  {icon} [{issue.severity.value}] {issue.field}")
                lines.append(f"     {issue.message}")
                if issue.suggestion:
                    lines.append(f"     → {issue.suggestion}")
                lines.append("")
        
        lines.append("")
    
    return "\n".join(lines)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Validate OLAF competency manifests against skills-first schema"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Validate all manifests in .olaf/core/competencies"
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        help="Validate specific manifest file"
    )
    parser.add_argument(
        "--report",
        type=Path,
        help="Output validation report to file (default: stdout)"
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail on warnings as well as errors"
    )
    
    args = parser.parse_args()
    
    if not args.all and not args.manifest:
        parser.error("Must specify either --all or --manifest")
    
    validator = ManifestValidator(strict=args.strict)
    results = []
    
    if args.all:
        # Anchor to this script's .olaf/core directory
        core_dir = Path(__file__).parent.parent
        competencies_path = core_dir / "competencies"
        if not competencies_path.exists():
            print(f"Error: Cannot find .olaf/core/competencies at {competencies_path}", file=sys.stderr)
            sys.exit(1)
        
        manifests = find_all_manifests(competencies_path)
        print(f"Found {len(manifests)} manifest files")
        
        for manifest in manifests:
            result = validator.validate_manifest(manifest)
            results.append(result)
    
    elif args.manifest:
        if not args.manifest.exists():
            print(f"Error: Manifest file not found: {args.manifest}", file=sys.stderr)
            sys.exit(1)
        
        result = validator.validate_manifest(args.manifest)
        results.append(result)
    
    # Generate report
    report = format_report(results, strict=args.strict)
    
    if args.report:
        with open(args.report, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"Report written to {args.report}")
    else:
        print(report)
    
    # Exit code
    has_errors = any(not r.is_valid for r in results)
    has_warnings = any(
        any(i.severity == Severity.WARNING for i in r.issues)
        for r in results
    )
    
    if has_errors or (args.strict and has_warnings):
        sys.exit(1)
    
    sys.exit(0)


if __name__ == "__main__":
    main()
