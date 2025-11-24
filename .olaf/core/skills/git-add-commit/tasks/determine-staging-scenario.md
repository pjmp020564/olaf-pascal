---
task_id: "determine-staging-scenario"
task_name: "Determine Staging Scenario and Action"
dependencies: ["context.git_state_category", "context.filtered_staged", "context.filtered_unstaged", "context.staged_action"]
conditions: []
---

# Determine Staging Scenario and Action

## Input Context
**Required Context Variables**: 
- `context.git_state_category`: Overall git state (staged-only|unstaged-only|mixed|clean)
- `context.filtered_staged`: Filtered staged files
- `context.filtered_unstaged`: Filtered unstaged files (includes untracked)
- `context.staged_action`: Pre-defined action (commit|add-all|cancel|ask)
**Required Files**: None
**Required Tools**: None

## Task Instructions

### Identify Scenario

1. **Scenario A: Only Unstaged/Untracked Files**:
   - Condition: `filtered_staged` is empty, `filtered_unstaged` has files
   - Action: Proceed with git add and commit
   - No conflicts or decisions needed

2. **Scenario B: Only Staged Files**:
   - Condition: `filtered_unstaged` is empty, `filtered_staged` has files
   - Action: Commit staged files (already ready)
   - Generate message and commit directly

3. **Scenario C: Both Staged and Unstaged Files**:
   - Condition: Both `filtered_staged` and `filtered_unstaged` have files
   - Action: Depends on `staged_action` parameter
   - Requires decision handling

4. **Scenario D: Clean Repository**:
   - Condition: Both lists are empty
   - Action: Exit with message "No changes to commit"

### Handle Scenario C (Mixed State)

If `staged_action` is:
- **"commit"**: Commit staged files first, ignore unstaged
- **"add-all"**: Add unstaged to staging, commit everything together
- **"cancel"**: Exit to let user review
- **"ask"** (default): Present options to user:
  ```
  Mixed staging state detected:
  Staged files: [count]
  Unstaged files: [count]
  
  Choose action:
  1. Commit staged files first, then handle unstaged separately
  2. Add unstaged to staging and commit everything together
  3. Cancel to review changes manually
  
  Enter choice (1/2/3):
  ```

### Determine Final Action

Based on scenario and user choice, set:
- `action_decision`: "commit-staged-only" | "commit-all" | "stage-then-commit" | "cancel" | "no-changes"
- `files_for_commit`: Final list of files to commit
- `files_to_add`: Files that need `git add` before commit

## Output Requirements

**State Updates**:
- `context.scenario_type`: String (A|B|C|D)
- `context.scenario_description`: Human-readable scenario description
- `context.action_decision`: Final action to take
- `context.files_for_commit`: Array of files to commit
- `context.files_to_add`: Array of files needing git add
- `context.proceed_to_commit`: Boolean (false if cancel or no-changes)
- `task_status.determine-staging-scenario`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- `files_for_commit` used for commit message generation
- `proceed_to_commit` may skip remaining tasks if false
- `files_to_add` used for git add execution
