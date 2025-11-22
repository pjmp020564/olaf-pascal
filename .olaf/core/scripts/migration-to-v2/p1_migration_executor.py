#!/usr/bin/env python3
"""
P1 Skills Migration Batch Executor
Executes the pre-generated migration tasks in batch
"""

import os
import json
import shutil
import re
from pathlib import Path
from typing import Dict, List, Any

class P1MigrationExecutor:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.executed_tasks = 0
        self.failed_tasks = 0
        
    def execute_task(self, task: Dict[str, Any]) -> bool:
        """Execute a single migration task"""
        task_type = task["type"]
        
        try:
            if task_type == "create_directory":
                return self._create_directory(task)
            elif task_type == "copy_file":
                return self._copy_file(task)
            elif task_type == "copy_prompt_with_fixes":
                return self._copy_prompt_with_fixes(task)
            elif task_type == "create_json_file":
                return self._create_json_file(task)
            elif task_type == "update_competency_manifest":
                return self._update_competency_manifest(task)
            elif task_type == "delete_file":
                return self._delete_file(task)
            else:
                print(f"❌ Unknown task type: {task_type}")
                return False
                
        except Exception as e:
            print(f"❌ Task failed: {task_type} - {str(e)}")
            return False
    
    def _create_directory(self, task: Dict) -> bool:
        """Create directory"""
        path = Path(task["path"])
        path.mkdir(parents=True, exist_ok=True)
        print(f"📁 Created directory: {path}")
        return True
    
    def _copy_file(self, task: Dict) -> bool:
        """Copy file"""
        source = Path(task["source"])
        target = Path(task["target"])
        
        if not source.exists():
            print(f"⚠️  Source not found: {source}")
            return True  # Not critical failure
        
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        print(f"📄 Copied: {source.name} → {target}")
        return True
    
    def _copy_prompt_with_fixes(self, task: Dict) -> bool:
        """Copy prompt file and apply reference fixes"""
        source = Path(task["source"])
        target = Path(task["target"])
        
        if not source.exists():
            print(f"⚠️  Source prompt not found: {source}")
            return True
        
        # Read content
        with open(source, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Apply fixes
        for fix in task.get("fixes", []):
            content = content.replace(fix["find"], fix["replace"])
        
        # Write to target
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"🔧 Fixed & copied prompt: {source.name} → {target}")
        return True
    
    def _create_json_file(self, task: Dict) -> bool:
        """Create JSON file"""
        path = Path(task["path"])
        data = task["data"]
        
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"📋 Created manifest: {path}")
        return True
    
    def _update_competency_manifest(self, task: Dict) -> bool:
        """Update competency manifest"""
        pack = task["pack"]
        competency = task["competency"]
        entry_point = task["add_entry_point"]
        
        manifest_path = self.base_path / ".olaf" / "olaf-core" / "competencies" / pack / "competency-manifest-new.json"
        
        if not manifest_path.exists():
            print(f"⚠️  Competency manifest not found: {manifest_path}")
            return True
        
        # Read current manifest
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest = json.load(f)
        
        # Remove from competencies list if present
        if "bom" in manifest and "competencies" in manifest["bom"]:
            competencies = manifest["bom"]["competencies"]
            if competency in competencies:
                competencies.remove(competency)
        
        # Add to entry_points
        if "bom" not in manifest:
            manifest["bom"] = {}
        if "entry_points" not in manifest["bom"]:
            manifest["bom"]["entry_points"] = []
        
        # Check if already exists
        existing = next((ep for ep in manifest["bom"]["entry_points"] if ep["id"] == competency), None)
        if not existing:
            manifest["bom"]["entry_points"].append(entry_point)
        
        # Write back
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        print(f"📝 Updated {pack} manifest: added {competency} entry point")
        return True
    
    def _delete_file(self, task: Dict) -> bool:
        """Delete file"""
        path = Path(task["path"])
        
        if path.exists():
            path.unlink()
            print(f"🗑️  Deleted: {path}")
        else:
            print(f"⚠️  File not found for deletion: {path}")
        
        return True
    
    def execute_competency_migration(self, analysis: Dict) -> bool:
        """Execute all tasks for a single competency migration"""
        competency = analysis["competency"]
        pack = analysis["pack"]
        
        print(f"\n🚀 Migrating {pack}/{competency}...")
        
        success = True
        for i, task in enumerate(analysis["tasks"]):
            print(f"  [{i+1}/{len(analysis['tasks'])}] ", end="")
            
            if self.execute_task(task):
                self.executed_tasks += 1
            else:
                self.failed_tasks += 1
                success = False
        
        if success:
            print(f"✅ {competency} migration completed successfully")
        else:
            print(f"❌ {competency} migration had failures")
        
        return success
    
    def execute_pack_migration(self, pack_name: str, pack_analyses: List[Dict]) -> int:
        """Execute all migrations for a competency pack"""
        print(f"\n📦 Starting {pack_name.upper()} pack migration ({len(pack_analyses)} competencies)...")
        
        successful = 0
        for analysis in pack_analyses:
            if self.execute_competency_migration(analysis):
                successful += 1
        
        print(f"\n📊 {pack_name} pack summary: {successful}/{len(pack_analyses)} successful")
        return successful
    
    def execute_all_migrations(self, plan_file: str) -> Dict[str, int]:
        """Execute all P1 migrations from plan file"""
        print(f"🎯 Loading migration plan: {plan_file}")
        
        with open(plan_file, 'r', encoding='utf-8') as f:
            migration_plan = json.load(f)
        
        results = {}
        total_competencies = sum(len(analyses) for analyses in migration_plan.values())
        
        print(f"📋 Total P1 competencies to migrate: {total_competencies}")
        
        # Execute by priority order
        pack_order = ["developer", "project-manager", "business-analyst", "prompt-engineer", "git-assistant"]
        
        for pack in pack_order:
            if pack in migration_plan:
                successful = self.execute_pack_migration(pack, migration_plan[pack])
                results[pack] = successful
        
        print(f"\n🎉 P1 Migration Complete!")
        print(f"📈 Total tasks executed: {self.executed_tasks}")
        print(f"❌ Total tasks failed: {self.failed_tasks}")
        print(f"📊 Pack results: {results}")
        
        return results

def generate_git_commands(results: Dict[str, int]) -> List[str]:
    """Generate git commands to commit the migrations"""
    commands = []
    
    for pack, count in results.items():
        if count > 0:
            commands.append(f'git add .olaf/olaf-core/skills/* .olaf/olaf-core/competencies/{pack}/')
            commands.append(f'git commit -m "feat: migrate {count} P1 skills from {pack} competency pack to skills architecture"')
    
    return commands

if __name__ == "__main__":
    # Execute migrations
    executor = P1MigrationExecutor("c:/Users/ppaccaud/coderepos/genai.olaf")
    plan_file = "c:/Users/ppaccaud/coderepos/genai.olaf/P1-MIGRATION-PLAN-GENERATED.json"
    
    if not os.path.exists(plan_file):
        print(f"❌ Migration plan not found: {plan_file}")
        print("   Run p1_migration_analyzer.py first to generate the plan")
        exit(1)
    
    results = executor.execute_all_migrations(plan_file)
    
    print(f"\n📋 Recommended git commands:")
    git_commands = generate_git_commands(results)
    for cmd in git_commands:
        print(f"   {cmd}")