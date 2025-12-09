#!/usr/bin/env python3
"""
Skill / Markdown Template Compliance Analyzer

Current version:
- Hard-coded to the OLAF skill-template.md structure
- Operates on .olaf/core/skills/**/*.md using simple heading/frontmatter parsing

Planned evolution:
- Use a Tree-sitter Markdown grammar to parse structure robustly
- Load template definitions (required sections/frontmatter) from an external
  config (YAML/JSON) so any markdown template can be checked
- Allow checking many markdown files against an arbitrary template spec
"""

import os
from pathlib import Path
from collections import defaultdict
import json

# Template structure from skill-template.md
REQUIRED_SECTIONS = [
    "Input Parameters",
    "User Interaction Protocol", 
    "Process",
    "Output Format",
    "User Communication"
]

OPTIONAL_SECTIONS = [
    "Prerequisites",
    "Time Retrieval"
]

REQUIRED_SUBSECTIONS = {
    "Process": ["Validation Phase", "Execution Phase"]
}

REQUIRED_FRONTMATTER = [
    "name",
    "description", 
    "tags"
]


def extract_markdown_headings(file_path):
    """
    Extract all headings from markdown file
    Returns dict with heading levels and titles
    """
    headings = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        in_frontmatter = False
        frontmatter = {}
        
        for i, line in enumerate(lines, 1):
            # Handle frontmatter
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue
                
            if in_frontmatter:
                if ':' in line:
                    key, value = line.split(':', 1)
                    frontmatter[key.strip()] = value.strip()
                continue
            
            # Extract headings
            if line.startswith('#'):
                level = len(line) - len(line.lstrip('#'))
                title = line.lstrip('#').strip()
                headings.append({
                    'level': level,
                    'title': title,
                    'line': i
                })
    
    except Exception as e:
        return None, None, str(e)
    
    return headings, frontmatter, None


def check_template_compliance(file_path, template_sections):
    """
    Check if markdown file follows the skill template structure
    """
    headings, frontmatter, error = extract_markdown_headings(file_path)
    
    if error:
        return {
            'compliant': False,
            'error': error,
            'missing_sections': [],
            'found_sections': [],
            'missing_frontmatter': [],
            'score': 0
        }
    
    # Extract section titles
    section_titles = [h['title'] for h in headings if h['level'] == 2]
    subsection_map = defaultdict(list)
    
    # Map subsections to parent sections
    current_section = None
    for h in headings:
        if h['level'] == 2:
            current_section = h['title']
        elif h['level'] == 3 and current_section:
            subsection_map[current_section].append(h['title'])
    
    # Check frontmatter
    missing_frontmatter = []
    if frontmatter:
        for key in REQUIRED_FRONTMATTER:
            if key not in frontmatter:
                missing_frontmatter.append(key)
    else:
        missing_frontmatter = REQUIRED_FRONTMATTER
    
    # Check required sections
    missing_sections = []
    for section in REQUIRED_SECTIONS:
        if section not in section_titles:
            missing_sections.append(section)
    
    # Check required subsections
    missing_subsections = []
    for parent, required_subs in REQUIRED_SUBSECTIONS.items():
        if parent in section_titles:
            found_subs = subsection_map.get(parent, [])
            for req_sub in required_subs:
                if req_sub not in found_subs:
                    missing_subsections.append(f"{parent} > {req_sub}")
    
    # Calculate compliance score
    total_checks = len(REQUIRED_SECTIONS) + len(REQUIRED_FRONTMATTER) + sum(len(subs) for subs in REQUIRED_SUBSECTIONS.values())
    missing_checks = len(missing_sections) + len(missing_frontmatter) + len(missing_subsections)
    score = ((total_checks - missing_checks) / total_checks * 100) if total_checks > 0 else 0
    
    return {
        'compliant': len(missing_sections) == 0 and len(missing_frontmatter) == 0 and len(missing_subsections) == 0,
        'score': round(score, 1),
        'missing_sections': missing_sections,
        'missing_subsections': missing_subsections,
        'missing_frontmatter': missing_frontmatter,
        'found_sections': section_titles,
        'frontmatter': frontmatter,
        'headings': headings
    }


def analyze_skills_directory(skills_dir):
    """
    Analyze all skill prompt files in .olaf/core/skills
    """
    skills_dir = Path(skills_dir)
    results = {
        'fully_compliant': [],
        'partially_compliant': [],
        'non_compliant': [],
        'errors': []
    }
    
    # Find all .md files in skills/*/prompts/ directories
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
            
        prompts_dir = skill_dir / 'prompts'
        if not prompts_dir.exists():
            continue
        
        for md_file in prompts_dir.glob('*.md'):
            rel_path = md_file.relative_to(skills_dir.parent.parent)
            
            compliance = check_template_compliance(md_file, REQUIRED_SECTIONS)
            
            result = {
                'file': str(rel_path),
                'skill': skill_dir.name,
                **compliance
            }
            
            if compliance.get('error'):
                results['errors'].append(result)
            elif compliance['compliant']:
                results['fully_compliant'].append(result)
            elif compliance['score'] >= 50:
                results['partially_compliant'].append(result)
            else:
                results['non_compliant'].append(result)
    
    return results


def print_analysis_report(results):
    """
    Print human-readable analysis report
    """
    total = len(results['fully_compliant']) + len(results['partially_compliant']) + len(results['non_compliant']) + len(results['errors'])
    
    print("="*80)
    print("SKILL TEMPLATE COMPLIANCE ANALYSIS")
    print("="*80)
    print()
    print(f"Total skill prompts analyzed: {total}")
    print(f"  Fully compliant:     {len(results['fully_compliant'])} ({len(results['fully_compliant'])/total*100:.1f}%)")
    print(f"  Partially compliant: {len(results['partially_compliant'])} ({len(results['partially_compliant'])/total*100:.1f}%)")
    print(f"  Non-compliant:       {len(results['non_compliant'])} ({len(results['non_compliant'])/total*100:.1f}%)")
    print(f"  Errors:              {len(results['errors'])}")
    print()
    
    # Fully compliant
    if results['fully_compliant']:
        print("="*80)
        print("FULLY COMPLIANT (100% match)")
        print("="*80)
        for r in sorted(results['fully_compliant'], key=lambda x: x['skill']):
            print(f"  [100%] {r['skill']}")
            print(f"         {r['file']}")
        print()
    
    # Partially compliant
    if results['partially_compliant']:
        print("="*80)
        print("PARTIALLY COMPLIANT (50-99% match)")
        print("="*80)
        for r in sorted(results['partially_compliant'], key=lambda x: -x['score']):
            print(f"  [{r['score']:.0f}%] {r['skill']}")
            print(f"         {r['file']}")
            
            if r['missing_frontmatter']:
                print(f"         Missing frontmatter: {', '.join(r['missing_frontmatter'])}")
            if r['missing_sections']:
                print(f"         Missing sections: {', '.join(r['missing_sections'])}")
            if r['missing_subsections']:
                print(f"         Missing subsections: {', '.join(r['missing_subsections'])}")
            print()
    
    # Non-compliant
    if results['non_compliant']:
        print("="*80)
        print("NON-COMPLIANT (<50% match)")
        print("="*80)
        for r in sorted(results['non_compliant'], key=lambda x: -x['score']):
            print(f"  [{r['score']:.0f}%] {r['skill']}")
            print(f"         {r['file']}")
            
            if r['missing_frontmatter']:
                print(f"         Missing frontmatter: {', '.join(r['missing_frontmatter'])}")
            if r['missing_sections']:
                print(f"         Missing sections: {', '.join(r['missing_sections'])}")
            print()
    
    # Errors
    if results['errors']:
        print("="*80)
        print("ERRORS")
        print("="*80)
        for r in results['errors']:
            print(f"  ERROR: {r['skill']}")
            print(f"         {r['file']}")
            print(f"         {r['error']}")
            print()


def generate_migration_plan(results):
    """
    Generate migration plan for non-compliant skills
    """
    print("="*80)
    print("MIGRATION RECOMMENDATIONS")
    print("="*80)
    print()
    
    non_compliant = results['partially_compliant'] + results['non_compliant']
    
    if not non_compliant:
        print("All skills are fully compliant! No migration needed.")
        return
    
    print(f"Found {len(non_compliant)} skills that need updates:\n")
    
    # Group by missing elements
    by_missing = defaultdict(list)
    
    for skill in non_compliant:
        missing = []
        if skill['missing_frontmatter']:
            missing.extend([f"frontmatter:{fm}" for fm in skill['missing_frontmatter']])
        if skill['missing_sections']:
            missing.extend([f"section:{sec}" for sec in skill['missing_sections']])
        if skill['missing_subsections']:
            missing.extend([f"subsection:{sub}" for sub in skill['missing_subsections']])
        
        for m in missing:
            by_missing[m].append(skill['skill'])
    
    print("Common issues (skills affected):")
    for issue, skills in sorted(by_missing.items(), key=lambda x: -len(x[1])):
        print(f"\n  {issue}: {len(skills)} skills")
        for s in sorted(skills)[:5]:
            print(f"    - {s}")
        if len(skills) > 5:
            print(f"    ... and {len(skills)-5} more")
    
    print("\n" + "="*80)
    print("RECOMMENDED ACTIONS")
    print("="*80)
    print()
    print("1. HIGH PRIORITY: Add missing frontmatter")
    frontmatter_missing = [s for s in non_compliant if s['missing_frontmatter']]
    if frontmatter_missing:
        print(f"   {len(frontmatter_missing)} skills missing frontmatter metadata")
        print("   Action: Add --- header with name, description, tags")
    
    print("\n2. MEDIUM PRIORITY: Add missing required sections")
    sections_missing = [s for s in non_compliant if s['missing_sections']]
    if sections_missing:
        print(f"   {len(sections_missing)} skills missing required sections")
        print("   Action: Add sections from template: Input Parameters, Process, etc.")
    
    print("\n3. LOW PRIORITY: Improve structure")
    subsections_missing = [s for s in non_compliant if s['missing_subsections']]
    if subsections_missing:
        print(f"   {len(subsections_missing)} skills missing subsections")
        print("   Action: Add Validation Phase and Execution Phase under Process")
    print()


if __name__ == '__main__':
    # Analyze skills
    workspace = Path('C:/Users/ppaccaud/coderepos/genai.olaf-code-mapper')
    skills_dir = workspace / '.olaf/core/skills'
    
    if not skills_dir.exists():
        print(f"ERROR: Skills directory not found: {skills_dir}")
        exit(1)
    
    print("Analyzing skill templates...")
    print(f"Skills directory: {skills_dir}")
    print()
    
    results = analyze_skills_directory(skills_dir)
    
    # Print report
    print_analysis_report(results)
    
    # Generate migration plan
    generate_migration_plan(results)
    
    # Save JSON report
    output_file = workspace / '.olaf/core/scripts/code-mapper/skill_compliance_report.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    print("\n" + "="*80)
    print(f"Detailed JSON report saved to:")
    print(f"  {output_file.relative_to(workspace)}")
    print("="*80)
