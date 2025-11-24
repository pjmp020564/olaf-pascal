#!/usr/bin/env python3
"""
Sync competency manifest changes to pascal-clean branch
"""

import subprocess
import sys
from pathlib import Path

def run_command(cmd, check=True):
    """Run a shell command and return output."""
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"Error: {result.stderr}")
        sys.exit(1)
    return result.stdout.strip(), result.returncode

def main():
    print("\n=== Syncing Competencies to pascal-clean ===\n")
    
    # Get current branch
    current_branch, _ = run_command("git branch --show-current")
    print(f"Current branch: {current_branch}")
    
    if current_branch == "pascal-clean":
        print("\nAlready on pascal-clean, nothing to sync")
        return
    
    # Stash any uncommitted changes
    print("\nStashing current changes...")
    run_command('git stash push -m "Temp stash before sync to pascal-clean"', check=False)
    
    # Switch to pascal-clean
    print("\nSwitching to pascal-clean...")
    run_command("git checkout pascal-clean")
    
    # Copy competency manifests from current branch
    print("\nCopying competency manifests...")
    run_command(f"git checkout {current_branch} -- .olaf/core/competencies/*/competency-manifest.json")
    run_command(f"git checkout {current_branch} -- .olaf/core/schemas/olaf-competency-manifest.schema.json")
    run_command(f"git checkout {current_branch} -- .olaf/core/scripts/validate_competencies.py")
    
    # Run validation
    print("\nValidating competencies on pascal-clean...")
    _, exit_code = run_command("python .olaf/core/scripts/validate_competencies.py", check=False)
    
    if exit_code == 0:
        print("\n✓ Validation passed!")
        
        # Show what changed
        print("\nChanges to commit:")
        changes, _ = run_command("git status --short")
        print(changes)
        
        # Commit
        print("\nCommitting changes...")
        run_command("git add .olaf/core/competencies/*/competency-manifest.json")
        run_command("git add .olaf/core/schemas/olaf-competency-manifest.schema.json")
        run_command("git add .olaf/core/scripts/validate_competencies.py")
        
        commit_msg = f"""Sync competency manifests from {current_branch}

Updated all competency manifests to use bom.skills (not bom.competencies)
Updated schema to allow empty entry_points
Added validation script validate_competencies.py
All 12 competencies validated successfully"""
        
        run_command(f'git commit -m "{commit_msg}"')
        
        print("\n✓ Changes committed to pascal-clean!")
        
        # Switch back to original branch
        print(f"\nSwitching back to {current_branch}...")
        run_command(f"git checkout {current_branch}")
        
        # Pop stash if any
        stash_list, _ = run_command("git stash list")
        if "Temp stash before sync to pascal-clean" in stash_list:
            print("Restoring stashed changes...")
            run_command("git stash pop")
        
        print("\n✓ Sync complete!")
        print("Competencies updated on pascal-clean branch")
        
    else:
        print("\n✗ Validation failed on pascal-clean!")
        print("Rolling back...")
        run_command("git reset --hard HEAD")
        run_command(f"git checkout {current_branch}")
        
        # Pop stash if any
        stash_list, _ = run_command("git stash list")
        if "Temp stash before sync to pascal-clean" in stash_list:
            run_command("git stash pop")
        
        print("\nChanges NOT synced to pascal-clean")
        sys.exit(1)

if __name__ == "__main__":
    main()
