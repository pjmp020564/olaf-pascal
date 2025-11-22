#!/usr/bin/env python3
"""
Enhanced P1 Migration Analyzer with Comprehensive Reference Detection
Analyzes all file references, templates, tools, and dependencies
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Any, Set

class EnhancedP1MigrationAnalyzer:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.competencies_path = self.base_path / ".olaf" / "olaf-core" / "competencies"
        self.skills_path = self.base_path / ".olaf" / "olaf-core" / "skills"
        
        # Enhanced reference patterns
        self.reference_patterns = {
            # Template references - pack-specific: [id:competencies_dir]developer/templates/template-name
            "pack_templates": r'\[id:competencies_dir\]([^/\[]+)/templates/([^.\s\]]+)',
            
            # Template references - competency-specific: [id:competencies_dir][competency]/templates/developer/specification-template
            "competency_templates": r'\[id:competencies_dir\]\[competency\]/templates/([^/]+)/([^.\s\]]+)',
            
            # Common references (time-retrieval, etc.)
            "common_refs": r'\[id:competencies_dir\]common/([^/]+)/([^.\s\]]+)',
            
            # Findings directory references
            "findings_refs": r'\[id:findings_dir\]([^/\s\]]+)',
            
            # Tools references
            "tools_refs": r'\[id:competencies_dir\]([^/\[]+)/tools/([^.\s\]]+)',
            
            # Direct file references
            "direct_files": r'`([^`]+\.(md|json|py|js|ts))`',
            
            # Markdown links to files
            "markdown_links": r'\[([^\]]+)\]\(([^)]+\.(md|json|py|js|ts))\)'
        }
        
        # P1 competencies (same as before)
        self.p1_competencies = {
            "developer": ["generate-tech-spec-from-code", "improve-cyclomatic-complexity", "review-code", "review-github-pr"],
            "project-manager": ["add-product-changelog-entry", "create-changelog-entry", "create-decision-record", "create-job", "create-person-record", "generate-professional-release-notes", "store-conversation-record"],
            "business-analyst": ["bootstrap-functional-spec-from-code", "review-prd-spec", "review-user-story", "transform-raw-spec"],
            "prompt-engineer": ["condense-olaf-framework", "generate-step-by-step-tutorial", "select-competency-collection"],
            "git-assistant": ["git-add-commit", "propose-commit-thread"]
        }
    
    def analyze_prompt_references(self, content: str, pack: str, competency: str) -> Dict[str, List[Dict]]:
        """Comprehensive analysis of all references in prompt content"""
        references = {
            "templates": [],
            "common_files": [],
            "tools": [],
            "findings_patterns": [],
            "external_files": [],
            "all_id_refs": []
        }
        
        # 1. Pack-specific templates: [id:competencies_dir]developer/templates/template-name
        for match in re.finditer(self.reference_patterns["pack_templates"], content):
            ref_pack = match.group(1)
            template_name = match.group(2)
            references["templates"].append({
                "type": "pack_template",
                "pack": ref_pack,
                "name": template_name,
                "original_ref": match.group(0),
                "should_copy": (ref_pack == pack),  # Only copy if same pack
                "replacement": f"templates/{template_name}" if ref_pack == pack else match.group(0)
            })
        
        # 2. Competency-specific templates: [id:competencies_dir][competency]/templates/developer/specification-template
        for match in re.finditer(self.reference_patterns["competency_templates"], content):
            folder = match.group(1)  # developer
            template_name = match.group(2)  # specification-template
            references["templates"].append({
                "type": "competency_template",
                "folder": folder,
                "name": template_name,
                "original_ref": match.group(0),
                "should_copy": True,  # Always copy competency-specific templates
                "replacement": f"templates/{folder}/{template_name}"  # ← FIXED: preserve folder structure
            })
        
        # 3. Common references: [id:competencies_dir]common/prompts/time-retrieval.md
        for match in re.finditer(self.reference_patterns["common_refs"], content):
            folder = match.group(1)
            file_name = match.group(2)
            references["common_files"].append({
                "type": "common_ref",
                "folder": folder,
                "name": file_name,
                "original_ref": match.group(0),
                "should_copy": False,  # Keep common references as-is
                "replacement": match.group(0)  # No change
            })
        
        # 4. Tools references: [id:competencies_dir]pack/tools/tool-name
        for match in re.finditer(self.reference_patterns["tools_refs"], content):
            ref_pack = match.group(1)
            tool_name = match.group(2)
            references["tools"].append({
                "type": "tool",
                "pack": ref_pack,
                "name": tool_name,
                "original_ref": match.group(0),
                "should_copy": (ref_pack == pack),
                "replacement": f"tools/{tool_name}" if ref_pack == pack else match.group(0)
            })
        
        # 5. Findings directory patterns: [id:findings_dir]specs/
        for match in re.finditer(self.reference_patterns["findings_refs"], content):
            pattern = match.group(1)
            references["findings_patterns"].append({
                "type": "findings_pattern",
                "pattern": pattern,
                "original_ref": match.group(0),
                "should_copy": False,
                "replacement": match.group(0)  # Keep as-is
            })
        
        # 6. Direct file references in backticks
        for match in re.finditer(self.reference_patterns["direct_files"], content):
            file_path = match.group(1)
            file_ext = match.group(2)
            references["external_files"].append({
                "type": "direct_file",
                "path": file_path,
                "extension": file_ext,
                "original_ref": match.group(0),
                "should_copy": False,
                "replacement": match.group(0)
            })
        
        # 7. Find ALL [id:...] references for manual review
        all_id_refs = re.findall(r'\[id:[^\]]+\][^\\s]*', content)
        references["all_id_refs"] = list(set(all_id_refs))  # Deduplicate
        
        return references
    
    def analyze_competency(self, pack: str, competency: str) -> Dict[str, Any]:
        """Enhanced competency analysis with comprehensive reference detection"""
        comp_path = self.competencies_path / pack
        
        # Check what files exist
        prompt_file = comp_path / "prompts" / f"{competency}.md"
        docs_dir = comp_path / "docs" / competency
        templates_dir = comp_path / "templates"
        tools_dir = comp_path / "tools"
        
        analysis = {
            "pack": pack,
            "competency": competency,
            "status": "experimental",
            "files": {
                "prompt": str(prompt_file) if prompt_file.exists() else None,
                "docs": [],
                "templates": [],
                "tools": []
            },
            "references": {},
            "tasks": [],
            "template_fixes": []
        }
        
        # Analyze prompt file for ALL references
        if prompt_file.exists():
            with open(prompt_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            analysis["references"] = self.analyze_prompt_references(content, pack, competency)
            
            # Generate template fixes based on references
            for template_ref in analysis["references"]["templates"]:
                if template_ref["should_copy"]:
                    analysis["template_fixes"].append({
                        "find": template_ref["original_ref"],
                        "replace": template_ref["replacement"]
                    })
            
            for tool_ref in analysis["references"]["tools"]:
                if tool_ref["should_copy"]:
                    analysis["template_fixes"].append({
                        "find": tool_ref["original_ref"],
                        "replace": tool_ref["replacement"]
                    })
        
        # Find actual template files to copy
        for template_ref in analysis["references"]["templates"]:
            if template_ref["should_copy"]:
                if template_ref["type"] == "pack_template":
                    # Pack template: [id:competencies_dir]developer/templates/template-name
                    template_file = templates_dir / f"{template_ref['name']}.md"
                    if template_file.exists():
                        analysis["files"]["templates"].append({
                            "name": template_ref["name"],
                            "source": str(template_file),
                            "target": f"{template_ref['name']}.md"  # ← FIXED: flat structure
                        })
                elif template_ref["type"] == "competency_template":
                    # Competency template: [id:competencies_dir][competency]/templates/developer/specification-template
                    template_file = templates_dir / f"{template_ref['name']}.md"
                    if template_file.exists():
                        analysis["files"]["templates"].append({
                            "name": template_ref["name"],
                            "source": str(template_file),
                            "target": f"{template_ref['folder']}/{template_ref['name']}.md"  # ← FIXED: preserve folder structure
                        })
                    else:
                        print(f"⚠️  Template not found: {template_file}")
                else:
                    print(f"⚠️  Unknown template type: {template_ref['type']}")
        
        # Find tools files to copy
        for tool_ref in analysis["references"]["tools"]:
            if tool_ref["should_copy"]:
                tool_file = tools_dir / f"{tool_ref['name']}.md"
                if tool_file.exists():
                    analysis["files"]["tools"].append({
                        "name": tool_ref["name"],
                        "source": str(tool_file),
                        "target": f"tools/{tool_ref['name']}.md"
                    })
        
        # Find docs (same as before)
        if docs_dir.exists():
            for doc_file in docs_dir.glob("*.md"):
                analysis["files"]["docs"].append({
                    "name": doc_file.stem,
                    "source": str(doc_file),
                    "target": f"docs/{doc_file.name}"
                })
        
        # Generate enhanced tasks
        analysis["tasks"] = self.generate_enhanced_tasks(analysis)
        
        return analysis
    
    def generate_enhanced_tasks(self, analysis: Dict) -> List[Dict]:
        """Generate comprehensive migration tasks"""
        competency = analysis["competency"]
        skill_base = self.skills_path / competency
        tasks = []
        
        # Create directory structure
        directories = ["prompts", "templates", "docs", "tools"]
        for dir_name in directories:
            tasks.append({
                "type": "create_directory",
                "path": str(skill_base / dir_name)
            })
        
        # Copy prompt with enhanced fixes
        if analysis["files"]["prompt"]:
            tasks.append({
                "type": "copy_prompt_with_fixes",
                "source": analysis["files"]["prompt"],
                "target": str(skill_base / "prompts" / f"{competency}.md"),
                "fixes": analysis["template_fixes"]
            })
        
        # Copy templates with subdirectories
        for template in analysis["files"]["templates"]:
            target_path = skill_base / "templates" / template["target"]
            tasks.append({
                "type": "copy_file",
                "source": template["source"],
                "target": str(target_path)
            })
        
        # Copy tools
        for tool in analysis["files"]["tools"]:
            tasks.append({
                "type": "copy_file",
                "source": tool["source"],
                "target": str(skill_base / tool["target"])
            })
        
        # Copy docs (same as before)
        for doc in analysis["files"]["docs"]:
            tasks.append({
                "type": "copy_file",
                "source": doc["source"],
                "target": str(skill_base / doc["target"])
            })
        
        # Generate enhanced skill manifest
        manifest_data = self.generate_enhanced_skill_manifest(analysis)
        tasks.append({
            "type": "create_json_file",
            "path": str(skill_base / "skill-manifest.json"),
            "data": manifest_data
        })
        
        # Update competency manifest
        tasks.append({
            "type": "update_competency_manifest",
            "pack": analysis["pack"],
            "competency": competency,
            "add_entry_point": {
                "id": competency,
                "manifest": f"skills/{competency}/skill-manifest.json",
                "name": self.generate_display_name(competency),
                "description": f"P1 {analysis['pack']} skill: {competency}"
            }
        })
        
        # Enhanced cleanup
        cleanup_files = []
        if analysis["files"]["prompt"]:
            cleanup_files.append(analysis["files"]["prompt"])
        
        for template in analysis["files"]["templates"]:
            cleanup_files.append(template["source"])
        
        for tool in analysis["files"]["tools"]:
            cleanup_files.append(tool["source"])
        
        for doc in analysis["files"]["docs"]:
            cleanup_files.append(doc["source"])
        
        for file_path in cleanup_files:
            tasks.append({
                "type": "delete_file",
                "path": file_path
            })
        
        return tasks
    
    def determine_skill_protocol(self, pack: str, competency: str, analysis: Dict) -> str:
        """Determine appropriate protocol based on skill characteristics - ONLY 3 VALID PROTOCOLS"""
        
        # Complex skills that modify/create files → Propose-Confirm-Act
        creation_skills = ["create-", "generate-", "bootstrap-"]
        if any(competency.startswith(prefix) for prefix in creation_skills):
            return "Propose-Confirm-Act"
        
        # Review/analysis skills → Propose-Act  
        review_skills = ["review-", "analyze-", "assess-", "transform-", "improve-"]
        if any(competency.startswith(prefix) for prefix in review_skills):
            return "Propose-Act"
            
        # Simple actions → Act (includes project-manager tasks)
        # NOTE: "Standard" is NOT valid - converting to "Act"
        return "Act"

    def generate_enhanced_skill_manifest(self, analysis: Dict) -> Dict:
        """Generate SCHEMA-COMPLIANT skill manifest with smart protocol detection"""
        competency = analysis["competency"]
        pack = analysis["pack"]
        
        # Smart protocol detection
        protocol = self.determine_skill_protocol(pack, competency, analysis)
        
        return {
            "metadata": {
                "id": competency,
                "name": self.generate_display_name(competency),
                "shortDescription": f"P1 {pack} skill: {competency}",
                "description": f"Enhanced P1 skill migrated from {pack} competency pack with comprehensive reference detection",
                "objectives": [
                    f"Provide {pack} capabilities for {competency}",
                    "Support P1 operational requirements",
                    "Maintain compatibility with existing workflows",
                    "Preserve all template and tool dependencies"
                ],
                "tags": [pack, "p1-priority", "experimental", competency.replace("-", "")],
                "status": "experimental",
                "exposure": "export",
                "protocol": protocol,  # ← SMART PROTOCOL DETECTION
                "aliases": [competency.replace("-", " "), f"{competency} skill"],
                "version": "1.0.0",
                "author": "OLAF Framework Core Team",  # ← SCHEMA COMPLIANT PATTERN
                "created": "2025-11-15",
                "updated": "2025-11-15",
                "maintenance": {
                    "team": pack,
                    "primary_maintainer": "OLAF Framework Core Team",
                    "created_by": "Enhanced P1 Migration Analyzer"
                },
                # ← ENHANCED TRACKING IN METADATA (not violating schema)
                "migration_metadata": {
                    "common_dependencies": analysis["references"]["common_files"],
                    "findings_patterns": analysis["references"]["findings_patterns"],
                    "external_files": analysis["references"]["external_files"],
                    "all_id_references": analysis["references"]["all_id_refs"],
                    "migration_source": f"competencies/{pack}/{competency}",
                    "migration_date": "2025-11-15",
                    "enhanced_analyzer_version": "2.0.0",
                    "detected_protocol": f"{protocol} (auto-detected from {competency})"
                }
            },
            "bom": {
                "prompts": [
                    {
                        "name": competency,
                        "path": f"/prompts/{competency}.md",
                        "description": f"Main {competency} prompt with enhanced reference detection"
                    }
                ] if analysis["files"]["prompt"] else [],
                "templates": [
                    {
                        "name": template["name"],
                        "path": f"/templates/{template['target']}",
                        "description": f"Template for {template['name']}"
                    } for template in analysis["files"]["templates"]
                ],
                "tools": [
                    {
                        "name": tool["name"],
                        "path": f"/tools/{tool['name']}.md",
                        "description": f"Tool for {tool['name']}"
                    } for tool in analysis["files"]["tools"]
                ],
                "docs": [
                    {
                        "name": doc["name"],
                        "path": f"/docs/{doc['name']}.md",
                        "description": f"Documentation for {doc['name']}"
                    } for doc in analysis["files"]["docs"]
                ]
            }
        }
    
    def generate_display_name(self, competency: str) -> str:
        """Convert competency ID to display name"""
        return " ".join(word.capitalize() for word in competency.split("-"))
    
    def analyze_all_p1(self) -> Dict[str, List[Dict]]:
        """Analyze all P1 competencies with enhanced detection"""
        results = {}
        
        for pack, competencies in self.p1_competencies.items():
            results[pack] = []
            for competency in competencies:
                print(f"🔍 Enhanced analysis: {pack}/{competency}...")
                analysis = self.analyze_competency(pack, competency)
                results[pack].append(analysis)
                
                # Print reference summary
                refs = analysis["references"]
                print(f"   📋 Templates: {len(refs['templates'])}, Tools: {len(refs['tools'])}, Common: {len(refs['common_files'])}")
                if refs["all_id_refs"]:
                    print(f"   🔗 All [id:...] refs: {len(refs['all_id_refs'])}")
        
        return results

if __name__ == "__main__":
    analyzer = EnhancedP1MigrationAnalyzer("c:/Users/ppaccaud/coderepos/genai.olaf")
    print("🚀 Enhanced P1 Migration Analysis Starting...")
    
    results = analyzer.analyze_all_p1()
    
    # Save enhanced plan
    plan_file = analyzer.base_path / "P1-MIGRATION-PLAN-ENHANCED.json"
    with open(plan_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\n📋 Enhanced migration plan generated: {plan_file}")
    print(f"📊 Total P1 competencies analyzed: {sum(len(comps) for comps in results.values())}")