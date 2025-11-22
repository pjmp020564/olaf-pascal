#!/usr/bin/env python3
"""
Push selected user prompts to seed repository's user-prompt-contributions branch.

This script:
1. Reads seed repository configuration from olaf-config.json
2. Uses GitHub API to push files directly (no cloning)
3. Creates/switches to user-prompt-contributions branch
4. Uploads skill files to .olaf/core/skills/
5. Updates skill manifests with shared: true
6. Commits and pushes to remote via API
7. Updates local skill manifests to mark as shared
"""

import argparse
import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import List, Dict, Optional
import urllib.request
import urllib.error


class ContributionPusher:
    def __init__(self, skills: List[str], seed_repo: str, branch: str, token: str, verbose: bool = False):
        self.skills = skills
        self.seed_repo = seed_repo
        self.branch = branch
        self.token = token
        self.verbose = verbose
        self.repo_root = self._find_repo_root()
        self.skills_base = self.repo_root / ".olaf" / "core" / "skills"
        self.api_base = "https://api.github.com"
        
    def _find_repo_root(self) -> Path:
        """Find repository root by walking up to .git directory."""
        current = Path.cwd().resolve()
        while current != current.parent:
            if (current / ".git").exists():
                return current
            current = current.parent
        raise RuntimeError("Not in a git repository")
    
    def _log(self, message: str):
        """Print message if verbose mode enabled."""
        if self.verbose:
            print(f"[TRACE] {message}")
    
    def _github_api_request(self, endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict:
        """Make GitHub API request."""
        url = f"{self.api_base}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        
        self._log(f"{method} {url}")
        
        req_data = json.dumps(data).encode('utf-8') if data else None
        request = urllib.request.Request(url, data=req_data, headers=headers, method=method)
        
        try:
            with urllib.request.urlopen(request) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8')
            raise RuntimeError(f"GitHub API error: {e.code} - {error_body}")
    
    def validate_prerequisites(self) -> bool:
        """Validate all prerequisites before proceeding."""
        print("Validating prerequisites...")
        
        # Check skills directory exists
        if not self.skills_base.exists():
            print(f"❌ Skills directory not found: {self.skills_base}")
            return False
        
        # Check each skill exists
        for skill_id in self.skills:
            skill_path = self.skills_base / skill_id
            if not skill_path.exists():
                print(f"❌ Skill not found: {skill_id} at {skill_path}")
                return False
            
            manifest_path = skill_path / "skill-manifest.json"
            if not manifest_path.exists():
                print(f"❌ Skill manifest not found: {manifest_path}")
                return False
        
        print("✓ Prerequisites validated")
        return True
    
    def _read_skill_manifest(self, skill_id: str) -> Dict:
        """Read skill manifest JSON."""
        manifest_path = self.skills_base / skill_id / "skill-manifest.json"
        with open(manifest_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _write_skill_manifest(self, skill_id: str, manifest: Dict):
        """Write skill manifest JSON locally."""
        manifest_path = self.skills_base / skill_id / "skill-manifest.json"
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
            f.write('\n')
    
    def _get_all_skill_files(self, skill_id: str) -> List[tuple]:
        """Get all files in a skill directory. Returns list of (relative_path, content)."""
        skill_path = self.skills_base / skill_id
        files = []
        
        for file_path in skill_path.rglob('*'):
            if file_path.is_file():
                rel_path = file_path.relative_to(skill_path)
                with open(file_path, 'rb') as f:
                    content = f.read()
                files.append((str(rel_path), content))
        
        return files
    
    def push_to_seed_repo(self) -> bool:
        """Push skills to seed repository using GitHub API."""
        print(f"\nPushing {len(self.skills)} skill(s) to {self.seed_repo} via GitHub API...")
        
        owner, repo = self.seed_repo.split('/')
        
        # Get default branch ref
        print("Getting repository information...")
        repo_info = self._github_api_request(f"/repos/{owner}/{repo}")
        default_branch = repo_info['default_branch']
        
        # Get default branch SHA
        default_ref = self._github_api_request(f"/repos/{owner}/{repo}/git/refs/heads/{default_branch}")
        base_sha = default_ref['object']['sha']
        
        # Check if target branch exists
        try:
            branch_ref = self._github_api_request(f"/repos/{owner}/{repo}/git/refs/heads/{self.branch}")
            branch_sha = branch_ref['object']['sha']
            print(f"✓ Branch '{self.branch}' exists")
        except:
            # Create new branch from default
            print(f"Creating new branch '{self.branch}' from '{default_branch}'...")
            self._github_api_request(
                f"/repos/{owner}/{repo}/git/refs",
                method="POST",
                data={"ref": f"refs/heads/{self.branch}", "sha": base_sha}
            )
            branch_sha = base_sha
        
        # Get base tree
        base_commit = self._github_api_request(f"/repos/{owner}/{repo}/git/commits/{branch_sha}")
        base_tree_sha = base_commit['tree']['sha']
        
        # Create blobs and tree entries for all skill files
        tree_entries = []
        skill_names = []
        
        for skill_id in self.skills:
            print(f"  Processing skill: {skill_id}")
            
            # Read and update manifest
            manifest = self._read_skill_manifest(skill_id)
            if "metadata" not in manifest:
                manifest["metadata"] = {}
            manifest["metadata"]["shared"] = True
            manifest["metadata"]["contributed_date"] = "2025-11-18"
            
            skill_names.append(manifest["metadata"].get("name", skill_id))
            
            # Get all files for this skill
            files = self._get_all_skill_files(skill_id)
            
            for rel_path, content in files:
                # Update manifest content if it's the manifest file
                if rel_path == "skill-manifest.json":
                    content = json.dumps(manifest, indent=2, ensure_ascii=False).encode('utf-8') + b'\n'
                
                # Create blob
                blob_data = {
                    "content": base64.b64encode(content).decode('utf-8'),
                    "encoding": "base64"
                }
                blob = self._github_api_request(
                    f"/repos/{owner}/{repo}/git/blobs",
                    method="POST",
                    data=blob_data
                )
                
                # Add to tree
                tree_entries.append({
                    "path": f".olaf/core/skills/{skill_id}/{rel_path}",
                    "mode": "100644",
                    "type": "blob",
                    "sha": blob['sha']
                })
        
        # Create new tree
        print("Creating commit tree...")
        tree = self._github_api_request(
            f"/repos/{owner}/{repo}/git/trees",
            method="POST",
            data={"base_tree": base_tree_sha, "tree": tree_entries}
        )
        
        # Create commit
        commit_msg = f"Community contribution: {', '.join(skill_names)}"
        print(f"Creating commit: {commit_msg}")
        commit = self._github_api_request(
            f"/repos/{owner}/{repo}/git/commits",
            method="POST",
            data={
                "message": commit_msg,
                "tree": tree['sha'],
                "parents": [branch_sha]
            }
        )
        
        # Update branch reference
        print(f"Updating branch '{self.branch}'...")
        self._github_api_request(
            f"/repos/{owner}/{repo}/git/refs/heads/{self.branch}",
            method="PATCH",
            data={"sha": commit['sha']}
        )
        
        print(f"✓ Successfully pushed to {self.seed_repo}:{self.branch}")
        return True
    
    def mark_local_as_shared(self) -> bool:
        """Update local skill manifests to mark as shared."""
        print("\nUpdating local manifests...")
        
        for skill_id in self.skills:
            manifest = self._read_skill_manifest(skill_id)
            if "metadata" not in manifest:
                manifest["metadata"] = {}
            manifest["metadata"]["shared"] = True
            manifest["metadata"]["contributed_date"] = "2025-11-18"
            
            # Write back to local using the helper method
            self._write_skill_manifest(skill_id, manifest)
            
            print(f"  ✓ Marked {skill_id} as shared")
        
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Push user prompts to seed repository contribution branch"
    )
    parser.add_argument(
        "--skills",
        required=True,
        help="Comma-separated list of skill IDs to share"
    )
    parser.add_argument(
        "--seed-repo",
        required=True,
        help="Seed repository in format 'owner/repo'"
    )
    parser.add_argument(
        "--branch",
        default="user-prompt-contributions",
        help="Target branch name (default: user-prompt-contributions)"
    )
    parser.add_argument(
        "--token",
        required=False,
        help="GitHub personal access token (optional, will use 'gh auth token' if not provided)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    # Parse skills list
    skills = [s.strip() for s in args.skills.split(",") if s.strip()]
    if not skills:
        print("Error: No skills specified")
        sys.exit(1)
    
    # Get GitHub token
    token = args.token
    if not token:
        # Try to get token from gh CLI
        try:
            result = subprocess.run(
                ["gh", "auth", "token"],
                capture_output=True,
                text=True,
                check=True
            )
            token = result.stdout.strip()
            if not token:
                print("❌ GitHub token not found. Please run 'gh auth login' or provide --token")
                sys.exit(1)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ Failed to get GitHub token from 'gh auth token'")
            print("   Install GitHub CLI (gh) or provide --token argument")
            sys.exit(1)
    
    # Create pusher and execute
    pusher = ContributionPusher(
        skills=skills,
        seed_repo=args.seed_repo,
        branch=args.branch,
        token=token,
        verbose=args.verbose
    )
    
    # Validate prerequisites
    if not pusher.validate_prerequisites():
        sys.exit(1)
    
    # Push to seed repository
    try:
        if not pusher.push_to_seed_repo():
            print("❌ Failed to push to seed repository")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error pushing to seed repository: {e}")
        sys.exit(1)
    
    # Mark local as shared
    try:
        if not pusher.mark_local_as_shared():
            print("❌ Failed to update local manifests")
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error updating local manifests: {e}")
        sys.exit(1)
    
    print(f"\n✅ Successfully shared {len(skills)} prompt(s)!")
    print(f"   Branch: {args.branch}")
    print("   Next: Expert will review before merging to distribution")


if __name__ == "__main__":
    main()
