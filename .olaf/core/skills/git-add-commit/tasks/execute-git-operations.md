---
task_id: "execute-git-operations"
task_name: "Execute Git Add and Commit"
dependencies: ["context.files_to_add", "context.commit_message", "context.proceed_with_commit"]
conditions: []
---

# Execute Git Add and Commit

## Input Context
**Required Context Variables**: 
- `context.files_to_add`: Array of files needing git add
- `context.files_for_commit`: Array of files to commit
- `context.commit_message`: Final commit message
- `context.proceed_with_commit`: Boolean (from safety checks)
- `context.dry_run`: Boolean (show actions without executing)
- `context.auto_confirm`: Boolean (skip final confirmation)
**Required Files**: None
**Required Tools**: git command-line tool

## Task Instructions

### Execute Git Operations

1. **Pre-Flight Checks**:
   - If `proceed_with_commit` is false:
     - Display: "❌ Commit cancelled by safety checks or user decision"
     - Exit task with status "skipped"
   - If `dry_run` is true:
     - Display planned operations without executing
     - Exit task after display

2. **Dry Run Mode** (if applicable):
   ```
   🔍 DRY RUN - Operations that would be executed:
   ═════════════════════════════════════════════
   
   git add:
   - file1.md
   - file2.py
   
   git commit -m "Update skill: add new features
   
   - Feature 1
   - Feature 2"
   
   No changes made (dry run mode).
   ```

3. **Stage Files** (if `files_to_add` not empty):
   ```bash
   git add [file1] [file2] [file3]...
   ```
   - Add files individually or use `git add .` if appropriate
   - Capture git add output
   - Check for errors

4. **Final Confirmation** (if not `auto_confirm`):
   ```
   Ready to commit:
   Files: [count]
   Message: [first line of commit message]
   
   Proceed with commit? (y/n)
   ```
   - If "n": Cancel and exit
   - If "y": Continue

5. **Execute Commit**:
   ```bash
   git commit -m "[commit_message]"
   ```
   - Use multi-line message if provided
   - Capture commit output
   - Extract commit hash from output

6. **Parse Commit Result**:
   - Extract commit hash (e.g., `[branch abc1234]`)
   - Count files changed, insertions, deletions
   - Detect any warnings or errors

7. **Display Success Message**:
   ```
   ✅ Commit successful
   
   Commit: abc1234
   Files: 3 changed (45 insertions, 12 deletions)
   Message: [first line]
   
   Branch: feature-branch
   ```

8. **Handle Errors**:
   - If git add fails: Show error, don't proceed to commit
   - If git commit fails: Show error details
   - Suggest remediation steps

## Output Requirements

**State Updates**:
- `context.commit_result`: String ("success"|"cancelled"|"failed"|"dry-run")
- `context.commit_hash`: String (short hash, e.g., "abc1234")
- `context.commit_hash_full`: String (full hash)
- `context.files_changed`: Number of files in commit
- `context.insertions`: Number of lines added
- `context.deletions`: Number of lines deleted
- `context.git_add_output`: String (git add command output)
- `context.git_commit_output`: String (git commit command output)
- `task_status.execute-git-operations`: "completed"|"skipped"|"failed"

**Files Created**: None (git repository updated)

**Context Passed to Next Tasks**:
- Final results available for summary or cleanup tasks
