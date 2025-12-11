#!/usr/bin/env python3
"""
Validate OLAF Competency Packages

Checks:
1. Each competency has exactly ONE competency-manifest.json
2. Manifest is compliant with olaf-competency-manifest.schema.json
3. All skills in bom.skills exist in the skills registry
4. All skills in bom.entry_points exist in the skills folder
"""

import json
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple
import jsonschema

# Colors for output
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_error(msg: str):
    print(f"{Colors.RED}✗{Colors.RESET} {msg}")

def print_success(msg: str):
    print(f"{Colors.GREEN}✓{Colors.RESET} {msg}")

def print_warning(msg: str):
    print(f"{Colors.YELLOW}⚠{Colors.RESET} {msg}")

def print_info(msg: str):
    print(f"{Colors.BLUE}ℹ{Colors.RESET} {msg}")

def find_repo_root() -> Path:
    """Find the repository root by looking for .olaf directory."""
    current = Path.cwd()
    while current != current.parent:
        if (current / ".olaf").exists():
            return current
        current = current.parent
    raise RuntimeError("Could not find repository root (.olaf directory)")

def load_json_file(path: Path) -> Tuple[dict | None, str | None]:
    """Load and parse a JSON file."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f), None
    except json.JSONDecodeError as e:
        return None, f"JSON parse error: {e}"
    except Exception as e:
        return None, f"Error reading file: {e}"

def validate_against_schema(manifest: dict, schema: dict, manifest_path: Path) -> List[str]:
    """Validate manifest against schema."""
    errors = []
    try:
        jsonschema.validate(instance=manifest, schema=schema)
    except jsonschema.ValidationError as e:
        errors.append(f"Schema validation failed: {e.message}")
        if e.path:
            errors.append(f"  Path: {' -> '.join(str(p) for p in e.path)}")
    except jsonschema.SchemaError as e:
        errors.append(f"Schema error: {e.message}")
    return errors

def get_all_skill_ids_from_registry(skills_dir: Path) -> Set[str]:
    """Get all skill IDs from the skills registry (folder names)."""
    skill_ids = set()
    if not skills_dir.exists():
        return skill_ids
    
    for item in skills_dir.iterdir():
        if item.is_dir() and not item.name.startswith('.') and item.name != 'common':
            skill_ids.add(item.name)
    
    return skill_ids

def validate_competency(
    competency_dir: Path,
    schema: dict,
    all_skill_ids: Set[str]
) -> Tuple[bool, List[str]]:
    """Validate a single competency package."""
    errors = []
    competency_name = competency_dir.name
    
    # Check 1: Exactly one competency-manifest.json
    manifest_files = list(competency_dir.glob("competency-manifest.json"))
    
    if len(manifest_files) == 0:
        errors.append(f"No competency-manifest.json found")
        return False, errors
    elif len(manifest_files) > 1:
        errors.append(f"Multiple manifest files found: {[str(f.name) for f in manifest_files]}")
        return False, errors
    
    manifest_path = manifest_files[0]
    
    # Check 2: Load and validate manifest against schema
    manifest, load_error = load_json_file(manifest_path)
    if load_error:
        errors.append(f"Failed to load manifest: {load_error}")
        return False, errors
    
    schema_errors = validate_against_schema(manifest, schema, manifest_path)
    if schema_errors:
        errors.extend(schema_errors)
        return False, errors
    
    # Check 3: Validate bom.skills against skills registry
    bom = manifest.get('bom', {})
    skills_list = bom.get('skills', [])
    
    if not isinstance(skills_list, list):
        errors.append(f"bom.skills must be an array")
        return False, errors
    
    missing_skills = []
    for skill_id in skills_list:
        if skill_id not in all_skill_ids:
            missing_skills.append(skill_id)
    
    if missing_skills:
        errors.append(f"Skills not found in registry: {', '.join(missing_skills)}")
    
    # Check 4: Validate bom.entry_points
    entry_points = bom.get('entry_points', [])
    
    if not isinstance(entry_points, list):
        errors.append(f"bom.entry_points must be an array")
        return False, errors
    
    missing_entry_points = []
    for entry in entry_points:
        if not isinstance(entry, dict):
            errors.append(f"Entry point must be an object: {entry}")
            continue
        
        skill_id = entry.get('id')
        manifest_ref = entry.get('manifest')
        
        if not skill_id:
            errors.append(f"Entry point missing 'id': {entry}")
            continue
        
        if not manifest_ref:
            errors.append(f"Entry point missing 'manifest' for skill '{skill_id}'")
            continue
        
        # Check if skill exists in registry
        if skill_id not in all_skill_ids:
            missing_entry_points.append(skill_id)
    
    if missing_entry_points:
        errors.append(f"Entry points not found in registry: {', '.join(missing_entry_points)}")
    
    # Check 5: Skills in bom.skills should match entry_points
    entry_point_ids = {ep.get('id') for ep in entry_points if isinstance(ep, dict) and ep.get('id')}
    skills_set = set(skills_list)
    
    if skills_set != entry_point_ids:
        only_in_skills = skills_set - entry_point_ids
        only_in_entry_points = entry_point_ids - skills_set
        
        if only_in_skills:
            errors.append(f"Skills in bom.skills but not in entry_points: {', '.join(only_in_skills)}")
        if only_in_entry_points:
            errors.append(f"Skills in entry_points but not in bom.skills: {', '.join(only_in_entry_points)}")
    
    return len(errors) == 0, errors

def main():
    """Main validation function."""
    print(f"\n{Colors.BOLD}OLAF Competency Validation{Colors.RESET}\n")
    
    try:
        repo_root = find_repo_root()
    except RuntimeError as e:
        print_error(str(e))
        sys.exit(1)
    
    olaf_dir = repo_root / ".olaf"
    competencies_dir = olaf_dir / "core" / "competencies"
    skills_dir = olaf_dir / "core" / "skills"
    schema_path = olaf_dir / "core" / "schemas" / "olaf-competency-manifest.schema.json"
    
    # Load schema
    if not schema_path.exists():
        print_error(f"Schema file not found: {schema_path}")
        sys.exit(1)
    
    schema, schema_error = load_json_file(schema_path)
    if schema_error:
        print_error(f"Failed to load schema: {schema_error}")
        sys.exit(1)
    
    print_info(f"Repository root: {repo_root}")
    print_info(f"Competencies directory: {competencies_dir}")
    print_info(f"Skills directory: {skills_dir}")
    print_info(f"Schema: {schema_path.name}\n")
    
    # Get all skill IDs from registry
    all_skill_ids = get_all_skill_ids_from_registry(skills_dir)
    print_info(f"Found {len(all_skill_ids)} skills in registry\n")
    
    # Find all competency directories
    if not competencies_dir.exists():
        print_error(f"Competencies directory not found: {competencies_dir}")
        sys.exit(1)
    
    competency_dirs = [d for d in competencies_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
    
    if not competency_dirs:
        print_warning("No competency directories found")
        sys.exit(0)
    
    print(f"{Colors.BOLD}Validating {len(competency_dirs)} competencies...{Colors.RESET}\n")
    
    # Validate each competency
    results = {}
    for comp_dir in sorted(competency_dirs):
        is_valid, errors = validate_competency(comp_dir, schema, all_skill_ids)
        results[comp_dir.name] = (is_valid, errors)
    
    # Print results
    print(f"\n{Colors.BOLD}Results:{Colors.RESET}\n")
    
    valid_count = 0
    invalid_count = 0
    
    for comp_name in sorted(results.keys()):
        is_valid, errors = results[comp_name]
        
        if is_valid:
            print_success(f"{comp_name}")
            valid_count += 1
        else:
            print_error(f"{comp_name}")
            for error in errors:
                print(f"  {Colors.RED}→{Colors.RESET} {error}")
            invalid_count += 1
    
    # Summary
    print(f"\n{Colors.BOLD}Summary:{Colors.RESET}")
    print(f"  {Colors.GREEN}Valid:{Colors.RESET}   {valid_count}")
    print(f"  {Colors.RED}Invalid:{Colors.RESET} {invalid_count}")
    print(f"  Total:   {valid_count + invalid_count}\n")
    
    if invalid_count > 0:
        sys.exit(1)
    else:
        print_success("All competencies are valid!\n")
        sys.exit(0)

if __name__ == "__main__":
    main()
