#!/usr/bin/env python3
"""
Share OLAF Framework with Team - Complete Automation

This script automates the process of sharing selected OLAF competency collections
with your team via a dedicated git branch.

Features:
- Creates isolated git branch for team sharing
- Filters .olaf/core/ to only include selected collections
- Updates .gitignore to allow OLAF tracking
- Commits filtered OLAF + IDE integrations
- Pushes to remote or creates PR
- Restores full OLAF framework locally
- Cleans up temporary branch

Author: OLAF Team
Version: 1.0.0
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

class OLAFTeamSharer:
    """Handles sharing OLAF collections with team via git branch."""
    
    def __init__(self, workspace_root: str):
        self.workspace_root = Path(workspace_root)
        self.olaf_root = self.workspace_root / ".olaf"
        self.core_dir = self.olaf_root / "core"
        self.work_dir = self.olaf_root / "work"
        self.backup_dir = None
        self.original_branch = None
        self.exclude_backup_file = None
        
    def run(self, collections: List[str], branch_name: str, 
            commit_message: Optional[str] = None, 
            create_pr: bool = False,
            auto_push: bool = True) -> bool:
        """Execute the complete sharing workflow."""
        
        try:
            print("🚀 Starting OLAF team sharing process...")
            print(f"📋 Collections to share: {', '.join(collections)}")
            print(f"🌿 Target branch: {branch_name}\n")
            
            # Phase 1: Preparation
            print("=" * 70)
            print("PHASE 1: PREPARATION")
            print("=" * 70)
            
            if not self._validate_prerequisites():
                return False
            
            self._save_current_state()
            self._backup_exclude_file()
            
            # Phase 2: Create Branch & Filter
            print("\n" + "=" * 70)
            print("PHASE 2: CREATE BRANCH & FILTER OLAF")
            print("=" * 70)
            
            if not self._create_share_branch(branch_name):
                return False
            
            if not self._filter_core_by_collections(collections):
                self._rollback()
                return False
            
            # Phase 3: Configure Git & Commit
            print("\n" + "=" * 70)
            print("PHASE 3: CONFIGURE GIT & COMMIT")
            print("=" * 70)
            
            self._update_gitignore()
            self._update_exclude_file()
            
            if not self._stage_and_commit(collections, commit_message):
                self._rollback()
                return False
            
            # Phase 4: Push or Create PR
            print("\n" + "=" * 70)
            print("PHASE 4: PUSH TO REMOTE")
            print("=" * 70)
            
            if auto_push:
                if create_pr:
                    pr_number = self._create_pull_request(branch_name, collections)
                    if pr_number:
                        print(f"✅ Created PR #{pr_number}")
                else:
                    if self._push_branch(branch_name):
                        print(f"✅ Pushed branch '{branch_name}' to remote")
            else:
                print("⏭️  Skipped push (auto_push=False)")
            
            # Phase 5: Restore Local State
            print("\n" + "=" * 70)
            print("PHASE 5: RESTORE LOCAL STATE")
            print("=" * 70)
            
            self._return_to_original_branch()
            self._restore_exclude_file()
            self._cleanup_local_branch(branch_name)
            
            print("\n" + "=" * 70)
            print("✅ SUCCESS: OLAF SHARING COMPLETE")
            print("=" * 70)
            return True
            
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}", file=sys.stderr)
            self._rollback()
            return False
    
    def _validate_prerequisites(self) -> bool:
        """Validate git repository and OLAF directories exist."""
        print("🔍 Validating prerequisites...")
        
        # Check git repository
        git_dir = self.workspace_root / ".git"
        if not git_dir.exists():
            print("❌ No git repository found. Please initialize git first.")
            return False
        print("  ✓ Git repository found")
        
        # Check OLAF directories
        required_dirs = ["core", "data", "docs", "tools"]
        for dir_name in required_dirs:
            dir_path = self.olaf_root / dir_name
            if not dir_path.exists():
                print(f"❌ Missing required directory: .olaf/{dir_name}/")
                return False
        print(f"  ✓ All required OLAF directories present")
        
        # Check for uncommitted changes
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=self.workspace_root,
            capture_output=True,
            text=True
        )
        if result.stdout.strip():
            print("⚠️  Warning: You have uncommitted changes")
            response = input("    Continue anyway? (yes/no): ")
            if response.lower() != "yes":
                return False
        
        return True
    
    def _save_current_state(self):
        """Save current git branch name."""
        result = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=self.workspace_root,
            capture_output=True,
            text=True,
            check=True
        )
        self.original_branch = result.stdout.strip()
        print(f"💾 Saved current branch: {self.original_branch}")
    
    def _backup_exclude_file(self):
        """Backup .git/info/exclude file."""
        exclude_file = self.workspace_root / ".git" / "info" / "exclude"
        if exclude_file.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.exclude_backup_file = self.work_dir / f"backup-exclude-{timestamp}"
            self.work_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(exclude_file, self.exclude_backup_file)
            print(f"💾 Backed up .git/info/exclude")
    
    def _create_share_branch(self, branch_name: str) -> bool:
        """Create and checkout new branch for sharing."""
        print(f"🌿 Creating branch: {branch_name}")
        
        # Check if branch already exists
        result = subprocess.run(
            ["git", "branch", "--list", branch_name],
            cwd=self.workspace_root,
            capture_output=True,
            text=True
        )
        
        if result.stdout.strip():
            print(f"⚠️  Branch '{branch_name}' already exists")
            response = input("    Delete and recreate? (yes/no): ")
            if response.lower() == "yes":
                subprocess.run(
                    ["git", "branch", "-D", branch_name],
                    cwd=self.workspace_root,
                    check=True
                )
            else:
                return False
        
        # Create and checkout new branch
        subprocess.run(
            ["git", "checkout", "-b", branch_name],
            cwd=self.workspace_root,
            check=True,
            capture_output=True
        )
        print(f"  ✓ Created and checked out: {branch_name}")
        return True
    
    def _filter_core_by_collections(self, collections: List[str]) -> bool:
        """Filter .olaf/core/ to only include selected collections."""
        print(f"🔧 Filtering .olaf/core/ to collections: {', '.join(collections)}")
        
        # Load collection definitions
        collections_file = self.olaf_root / "data" / "competencies" / "competency-collections.json"
        if not collections_file.exists():
            print(f"❌ Collection file not found: {collections_file}")
            return False
        
        with open(collections_file, 'r', encoding='utf-8') as f:
            all_collections = json.load(f)
        
        # Validate selected collections exist
        available_names = [c['name'] for c in all_collections.get('collections', [])]
        for coll_name in collections:
            if coll_name not in available_names:
                print(f"❌ Collection not found: {coll_name}")
                print(f"   Available: {', '.join(available_names)}")
                return False
        
        # Get selected collection data
        selected_collections = [
            c for c in all_collections.get('collections', [])
            if c['name'] in collections
        ]
        
        # Collect all competencies from selected collections
        selected_competencies = set()
        for collection in selected_collections:
            selected_competencies.update(collection.get('competencies', []))
        
        print(f"  ✓ Found {len(selected_competencies)} competencies to keep")
        
        # Delete non-selected competencies
        competencies_dir = self.core_dir / "competencies"
        if competencies_dir.exists():
            for comp_dir in competencies_dir.iterdir():
                if comp_dir.is_dir() and comp_dir.name not in selected_competencies:
                    shutil.rmtree(comp_dir)
                    print(f"    🗑️  Removed competency: {comp_dir.name}")
        
        # Collect skills from selected competencies
        selected_skills = self._get_skills_from_competencies(list(selected_competencies))
        print(f"  ✓ Found {len(selected_skills)} skills to keep")
        
        # Delete non-selected skills
        skills_dir = self.core_dir / "skills"
        if skills_dir.exists():
            deleted_count = 0
            for skill_dir in skills_dir.iterdir():
                if skill_dir.is_dir() and skill_dir.name not in selected_skills:
                    shutil.rmtree(skill_dir)
                    deleted_count += 1
            print(f"    🗑️  Removed {deleted_count} skills")
        
        # Update competency-collections.json
        filtered_collections = {
            "collections": selected_collections,
            "lastUpdated": datetime.now().isoformat()
        }
        with open(collections_file, 'w', encoding='utf-8') as f:
            json.dump(filtered_collections, f, indent=2)
        print(f"  ✓ Updated competency-collections.json")
        
        # Reindex query-competency-index.md
        self._reindex_query_competency(selected_skills)
        
        return True
    
    def _get_skills_from_competencies(self, competency_names: List[str]) -> set:
        """Get all skills referenced by the given competencies."""
        skills = set()
        competencies_dir = self.core_dir / "competencies"
        
        for comp_name in competency_names:
            comp_dir = competencies_dir / comp_name
            manifest_file = comp_dir / "competency-manifest.json"
            
            if manifest_file.exists():
                with open(manifest_file, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
                    bom_skills = manifest.get('bom', {}).get('skills', [])
                    for skill in bom_skills:
                        skill_name = skill.get('name') or skill.get('id')
                        if skill_name:
                            skills.add(skill_name)
        
        return skills
    
    def _reindex_query_competency(self, selected_skills: set):
        """Update query-competency-index.md to only reference selected skills."""
        index_file = self.core_dir / "reference" / "query-competency-index.md"
        if not index_file.exists():
            print("  ⚠️  query-competency-index.md not found, skipping reindex")
            return
        
        with open(index_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Filter lines that reference skills
        filtered_lines = []
        for line in lines:
            # Keep header lines
            if line.startswith('#') or not line.strip():
                filtered_lines.append(line)
                continue
            
            # Check if line references a selected skill
            keep_line = False
            for skill in selected_skills:
                if skill in line:
                    keep_line = True
                    break
            
            if keep_line:
                filtered_lines.append(line)
        
        with open(index_file, 'w', encoding='utf-8') as f:
            f.writelines(filtered_lines)
        
        print(f"  ✓ Reindexed query-competency-index.md")
    
    def _update_gitignore(self):
        """Update .gitignore to allow OLAF tracking."""
        print("📝 Updating .gitignore...")
        
        gitignore_file = self.workspace_root / ".gitignore"
        
        # Read existing content
        existing_content = ""
        if gitignore_file.exists():
            with open(gitignore_file, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
        # Check if OLAF patterns already exist
        if "!.olaf/core/" in existing_content:
            print("  ✓ OLAF patterns already in .gitignore")
            return
        
        # Add OLAF patterns
        olaf_patterns = """
# OLAF Framework - ignore everything by default
.olaf/

# OLAF Framework - share core directories with team
!.olaf/core/
!.olaf/data/
!.olaf/docs/
!.olaf/tools/
"""
        
        with open(gitignore_file, 'a', encoding='utf-8') as f:
            f.write(olaf_patterns)
        
        print("  ✓ Added OLAF patterns to .gitignore")
    
    def _update_exclude_file(self):
        """Update .git/info/exclude to allow OLAF tracking."""
        print("📝 Updating .git/info/exclude...")
        
        exclude_file = self.workspace_root / ".git" / "info" / "exclude"
        exclude_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Read existing content
        existing_content = ""
        if exclude_file.exists():
            with open(exclude_file, 'r', encoding='utf-8') as f:
                existing_content = f.read()
        
        # Check if OLAF patterns already exist
        if "!.olaf/core/" in existing_content:
            print("  ✓ OLAF patterns already in .git/info/exclude")
            return
        
        # Add OLAF patterns
        olaf_patterns = """
# OLAF Framework - local exclude configuration
.olaf/
!.olaf/core/
!.olaf/data/
!.olaf/docs/
!.olaf/tools/
"""
        
        with open(exclude_file, 'a', encoding='utf-8') as f:
            f.write(olaf_patterns)
        
        print("  ✓ Added OLAF patterns to .git/info/exclude")
    
    def _stage_and_commit(self, collections: List[str], commit_message: Optional[str]) -> bool:
        """Stage and commit filtered OLAF content."""
        print("📦 Staging files for commit...")
        
        # Stage OLAF directories
        olaf_paths = [".olaf/core/", ".olaf/data/", ".olaf/docs/", ".olaf/tools/", ".gitignore"]
        
        # Add IDE integrations if they exist
        github_paths = [".github/prompts/", ".github/instructions/"]
        windsurf_paths = [".windsurf/workflows/", ".windsurf/rules/"]
        
        for path in github_paths + windsurf_paths:
            if (self.workspace_root / path).exists():
                olaf_paths.append(path)
        
        for path in olaf_paths:
            subprocess.run(
                ["git", "add", path],
                cwd=self.workspace_root,
                check=True,
                capture_output=True
            )
        print(f"  ✓ Staged {len(olaf_paths)} paths")
        
        # Generate commit message if not provided
        if not commit_message:
            collection_names = ", ".join(collections)
            commit_message = f"""feat: Share OLAF {collection_names} collections with team

- Share .olaf/core/ (filtered - {collection_names} only)
- Share .olaf/data/ (knowledge base & practices)
- Share .olaf/docs/ (documentation)
- Share .olaf/tools/ (utilities)
- Share IDE integrations (.github/, .windsurf/)
- Configure .gitignore for team collaboration

Team members can now pull and use OLAF framework.
"""
        
        # Commit
        print("💾 Creating commit...")
        subprocess.run(
            ["git", "commit", "-m", commit_message],
            cwd=self.workspace_root,
            check=True,
            capture_output=True
        )
        print("  ✓ Commit created successfully")
        return True
    
    def _push_branch(self, branch_name: str) -> bool:
        """Push branch to remote."""
        print(f"⬆️  Pushing branch to remote...")
        
        try:
            subprocess.run(
                ["git", "push", "-u", "origin", branch_name],
                cwd=self.workspace_root,
                check=True,
                capture_output=True
            )
            return True
        except subprocess.CalledProcessError as e:
            print(f"⚠️  Push failed: {e.stderr.decode()}")
            return False
    
    def _create_pull_request(self, branch_name: str, collections: List[str]) -> Optional[int]:
        """Create pull request using GitHub CLI."""
        print("🔀 Creating pull request...")
        
        collection_names = ", ".join(collections)
        pr_title = f"Share OLAF {collection_names} collections with team"
        pr_body = f"""## OLAF Framework Sharing

This PR shares the following OLAF collections with the team:
{chr(10).join(f'- **{c}**' for c in collections)}

### What's included:
- ✅ .olaf/core/ (filtered to selected collections only)
- ✅ .olaf/data/ (knowledge base & practices)
- ✅ .olaf/docs/ (documentation)
- ✅ .olaf/tools/ (utilities)
- ✅ IDE integrations (.github/, .windsurf/)

### Team benefits:
- 🚀 Instant OLAF setup (no installation needed)
- 📚 Access to curated skills and knowledge base
- 🤝 Collaborative skill development

### Next steps:
1. Review and merge this PR
2. Team members pull changes
3. OLAF framework ready to use!
"""
        
        try:
            result = subprocess.run(
                ["gh", "pr", "create", 
                 "--title", pr_title,
                 "--body", pr_body,
                 "--head", branch_name],
                cwd=self.workspace_root,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Extract PR number from output
            output = result.stdout
            if "/pull/" in output:
                pr_number = output.split("/pull/")[-1].strip()
                return int(pr_number)
            return None
            
        except subprocess.CalledProcessError:
            print("⚠️  Failed to create PR. Make sure GitHub CLI is installed and authenticated.")
            return None
    
    def _return_to_original_branch(self):
        """Return to original git branch."""
        print(f"🔄 Returning to original branch: {self.original_branch}")
        subprocess.run(
            ["git", "checkout", self.original_branch],
            cwd=self.workspace_root,
            check=True,
            capture_output=True
        )
        print("  ✓ Full OLAF framework restored locally")
    
    def _restore_exclude_file(self):
        """Restore original .git/info/exclude file."""
        if self.exclude_backup_file and self.exclude_backup_file.exists():
            exclude_file = self.workspace_root / ".git" / "info" / "exclude"
            shutil.copy2(self.exclude_backup_file, exclude_file)
            self.exclude_backup_file.unlink()
            print("  ✓ Restored .git/info/exclude")
    
    def _cleanup_local_branch(self, branch_name: str):
        """Delete local share branch."""
        print(f"🧹 Cleaning up local branch: {branch_name}")
        subprocess.run(
            ["git", "branch", "-D", branch_name],
            cwd=self.workspace_root,
            check=True,
            capture_output=True
        )
        print("  ✓ Local branch deleted")
    
    def _rollback(self):
        """Rollback changes in case of error."""
        print("\n⚠️  Rolling back changes...")
        
        if self.original_branch:
            try:
                subprocess.run(
                    ["git", "checkout", self.original_branch],
                    cwd=self.workspace_root,
                    capture_output=True
                )
                print("  ✓ Returned to original branch")
            except:
                pass
        
        if self.exclude_backup_file and self.exclude_backup_file.exists():
            try:
                self._restore_exclude_file()
            except:
                pass

def main():
    parser = argparse.ArgumentParser(
        description="Share OLAF collections with team via dedicated git branch"
    )
    parser.add_argument(
        "--collections",
        required=True,
        help="Comma-separated list of collection names to share (e.g., 'BMS,OTF,DataEngineering')"
    )
    parser.add_argument(
        "--branch-name",
        default="olaf-team-share",
        help="Name for the share branch (default: olaf-team-share)"
    )
    parser.add_argument(
        "--commit-message",
        help="Custom commit message (optional)"
    )
    parser.add_argument(
        "--create-pr",
        action="store_true",
        help="Create pull request instead of direct push"
    )
    parser.add_argument(
        "--no-push",
        action="store_true",
        help="Skip pushing to remote"
    )
    parser.add_argument(
        "--workspace",
        default=".",
        help="Path to workspace root (default: current directory)"
    )
    
    args = parser.parse_args()
    
    # Parse collections
    collections = [c.strip() for c in args.collections.split(",")]
    
    # Initialize sharer
    sharer = OLAFTeamSharer(args.workspace)
    
    # Run sharing process
    success = sharer.run(
        collections=collections,
        branch_name=args.branch_name,
        commit_message=args.commit_message,
        create_pr=args.create_pr,
        auto_push=not args.no_push
    )
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
