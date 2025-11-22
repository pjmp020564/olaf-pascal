#!/usr/bin/env python3
"""
SAFE P1 Migration Executor with Validation Before Cleanup
Ensures all files exist in skills before deleting from competencies
"""

import os
import json
import shutil
from pathlib import Path
from typing import Dict, List, Any

class SafeP1MigrationExecutor:
    def __init__(self, base_path: str, plan_file: str):
        self.base_path = Path(base_path)
        self.plan_file = plan_file
        self.skills_path = self.base_path / ".olaf" / "olaf-core" / "skills"
        self.competencies_path = self.base_path / ".olaf" / "olaf-core" / "competencies"
        
        # Track created files for validation
        self.created_files = []
        self.copied_files = []
        
    def load_plan(self) -> Dict:
        """Load migration plan from JSON file"""
        with open(self.plan_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def execute_task(self, task: Dict) -> bool:
        """Execute a single migration task with tracking"""
        task_type = task.get("type")
        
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
            return self._safe_delete_file(task)  # ← ENHANCED SAFETY
        else:
            print(f"❌ Unknown task type: {task_type}")
            return False
    
    def _create_directory(self, task: Dict) -> bool:
        """Create directory"""
        path = Path(task["path"])
        path.mkdir(parents=True, exist_ok=True)
        print(f"📁 Created directory: {path}")
        return True
    
    def _copy_file(self, task: Dict) -> bool:
        """Copy file and track it"""
        source = Path(task["source"])
        target = Path(task["target"])
        
        if not source.exists():
            print(f"⚠️  Source file not found: {source}")
            return False
        
        # Ensure target directory exists
        target.parent.mkdir(parents=True, exist_ok=True)
        
        # Copy file
        shutil.copy2(source, target)
        self.copied_files.append(str(target))  # ← TRACK COPIED FILES
        print(f"📄 Copied: {source} → {target}")
        return True
    
    def _copy_prompt_with_fixes(self, task: Dict) -> bool:
        """Copy prompt file with reference fixes and track it"""
        source = Path(task["source"])
        target = Path(task["target"])
        fixes = task.get("fixes", [])
        
        if not source.exists():
            print(f"⚠️  Source prompt not found: {source}")
            return False
        
        # Read source content
        with open(source, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Apply fixes
        for fix in fixes:
            content = content.replace(fix["find"], fix["replace"])
        
        # Ensure target directory exists
        target.parent.mkdir(parents=True, exist_ok=True)
        
        # Write fixed content
        with open(target, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.copied_files.append(str(target))  # ← TRACK COPIED FILES
        print(f"📝 Copied prompt with {len(fixes)} fixes: {source} → {target}")
        return True
    
    def _create_json_file(self, task: Dict) -> bool:
        """Create JSON file and track it"""
        path = Path(task["path"])
        data = task["data"]
        
        # Ensure directory exists
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write JSON
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        self.created_files.append(str(path))  # ← TRACK CREATED FILES
        print(f"📋 Created manifest: {path}")
        return True
    
    def _update_competency_manifest(self, task: Dict) -> bool:
        """Update competency pack manifest"""
        pack = task["pack"]
        competency = task["competency"]
        entry_point = task["add_entry_point"]
        
        manifest_path = self.competencies_path / pack / "competency-manifest.json"
        
        if not manifest_path.exists():
            print(f"⚠️  Competency manifest not found: {manifest_path}")
            return False
        
        # Load manifest
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest = json.load(f)
        
        # Add entry point to skills section
        if "skills" not in manifest:
            manifest["skills"] = []
        
        manifest["skills"].append(entry_point)
        
        # Write updated manifest
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        
        print(f"📝 Updated {pack} manifest: added {competency} entry point")
        return True
    
    def _safe_delete_file(self, task: Dict) -> bool:
        """SAFE DELETE: Only delete if corresponding skill file exists"""
        source_path = Path(task["path"])
        
        # Extract competency info from path
        # Example: .olaf/olaf-core/competencies/developer/prompts/generate-tech-spec-from-code.md
        path_parts = source_path.parts
        
        if "competencies" not in path_parts:
            print(f"⚠️  Not a competency path, skipping: {source_path}")
            return False
        
        competency_idx = path_parts.index("competencies")
        if competency_idx + 2 >= len(path_parts):
            print(f"⚠️  Invalid competency path structure: {source_path}")
            return False
        
        pack = path_parts[competency_idx + 1]
        file_type = path_parts[competency_idx + 2]  # prompts, templates, docs, tools
        
        # Determine competency name from filename or path
        if file_type == "prompts":
            competency = source_path.stem
        else:
            # For docs/templates/tools, extract from path structure
            if competency_idx + 3 < len(path_parts):
                competency = path_parts[competency_idx + 3]
            else:
                print(f"⚠️  Cannot determine competency from path: {source_path}")
                return False
        
        # Build expected skill path
        skill_base = self.skills_path / competency
        
        # Check what type of file and build expected skill file path
        if file_type == "prompts":
            expected_skill_file = skill_base / "prompts" / f"{competency}.md"
        elif file_type == "templates":
            template_name = source_path.name
            expected_skill_file = skill_base / "templates" / template_name
        elif file_type == "docs":
            doc_name = source_path.name
            expected_skill_file = skill_base / "docs" / doc_name
        elif file_type == "tools":
            tool_name = source_path.name
            expected_skill_file = skill_base / "tools" / tool_name
        else:
            print(f"⚠️  Unknown file type for safety check: {file_type}")
            return False
        
        # SAFETY CHECK: Verify skill file exists before deleting competency file
        if not expected_skill_file.exists():
            print(f"🚨 SAFETY ABORT: Skill file not found, keeping competency file!")
            print(f"   Missing: {expected_skill_file}")
            print(f"   Keeping: {source_path}")
            return False
        
        # Also check skill manifest exists
        skill_manifest = skill_base / "skill-manifest.json"
        if not skill_manifest.exists():
            print(f"🚨 SAFETY ABORT: Skill manifest not found, keeping competency file!")
            print(f"   Missing: {skill_manifest}")
            print(f"   Keeping: {source_path}")
            return False
        
        # SAFE TO DELETE: Skill files confirmed to exist
        if source_path.exists():
            source_path.unlink()
            print(f"✅ SAFE DELETE: {source_path}")
            print(f"   ✓ Verified skill exists: {expected_skill_file}")
        else:
            print(f"⚠️  File already gone: {source_path}")
        
        return True
    
    def validate_migration(self, competency: str) -> bool:
        """Validate that a competency was properly migrated to skill"""
        skill_base = self.skills_path / competency
        
        # Check required skill structure
        required_files = [
            skill_base / "skill-manifest.json",
            skill_base / "prompts" / f"{competency}.md"
        ]
        
        for required_file in required_files:
            if not required_file.exists():
                print(f"❌ Migration validation failed: {required_file} missing")
                return False
        
        print(f"✅ Migration validated: {competency}")
        return True
    
    def execute_migration_pack(self, pack_name: str, competencies: List[Dict]) -> bool:
        """Execute migration for an entire pack with validation"""
        print(f"\n🚀 Migrating pack: {pack_name}")
        print(f"📊 Competencies to migrate: {len(competencies)}")
        
        successful_migrations = []
        failed_migrations = []
        
        for competency_data in competencies:
            competency = competency_data["competency"]
            tasks = competency_data["tasks"]
            
            print(f"\n🔧 Migrating: {competency}")
            
            # Execute all tasks EXCEPT delete_file tasks
            non_delete_tasks = [task for task in tasks if task.get("type") != "delete_file"]
            delete_tasks = [task for task in tasks if task.get("type") == "delete_file"]
            
            # Execute creation/copy tasks first
            all_success = True
            for task in non_delete_tasks:
                if not self.execute_task(task):
                    all_success = False
                    break
            
            if not all_success:
                failed_migrations.append(competency)
                print(f"❌ Failed to migrate: {competency}")
                continue
            
            # Validate migration before cleanup
            if not self.validate_migration(competency):
                failed_migrations.append(competency)
                print(f"❌ Migration validation failed: {competency}")
                continue
            
            # Now SAFELY execute delete tasks
            print(f"🧹 Starting SAFE cleanup for: {competency}")
            for delete_task in delete_tasks:
                self.execute_task(delete_task)  # Uses _safe_delete_file
            
            successful_migrations.append(competency)
            print(f"✅ Successfully migrated: {competency}")
        
        # Summary
        print(f"\n📊 Pack {pack_name} Migration Summary:")
        print(f"✅ Successful: {len(successful_migrations)}")
        print(f"❌ Failed: {len(failed_migrations)}")
        
        if failed_migrations:
            print(f"Failed competencies: {failed_migrations}")
        
        return len(failed_migrations) == 0
    
    def execute_all(self) -> bool:
        """Execute complete P1 migration with safety validation"""
        plan = self.load_plan()
        
        print("🚀 SAFE P1 Migration Starting...")
        print("🛡️  Safety features: File validation before cleanup")
        
        all_packs_success = True
        
        for pack_name, competencies in plan.items():
            pack_success = self.execute_migration_pack(pack_name, competencies)
            if not pack_success:
                all_packs_success = False
        
        print(f"\n🏁 SAFE P1 Migration Complete!")
        print(f"📋 Total files created: {len(self.created_files)}")
        print(f"📄 Total files copied: {len(self.copied_files)}")
        
        if all_packs_success:
            print("✅ All packs migrated successfully with safety validation!")
        else:
            print("⚠️  Some migrations failed - check logs above")
        
        return all_packs_success

if __name__ == "__main__":
    executor = SafeP1MigrationExecutor(
        "c:/Users/ppaccaud/coderepos/genai.olaf",
        "c:/Users/ppaccaud/coderepos/genai.olaf/P1-MIGRATION-PLAN-ENHANCED.json"
    )
    
    success = executor.execute_all()
    exit(0 if success else 1)