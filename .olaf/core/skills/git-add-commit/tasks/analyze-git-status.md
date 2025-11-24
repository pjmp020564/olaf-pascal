---
task_id: "analyze-git-status"
task_name: "Analyze Git Repository Status"
dependencies: []
conditions: []
---

# Analyze Git Repository Status

## Input Context
**Required Context Variables**: None
**Required Files**: None
**Required Tools**: git command-line tool

## Task Instructions

### Execute and Parse Git Status

1. **Execute Git Status**:
   ```bash
   git status --porcelain
   ```

2. **Parse Output Format**:
   Git status --porcelain format:
   - First column: Staging area status
   - Second column: Working tree status
   - Codes:
     - `M` = Modified
     - `A` = Added
     - `D` = Deleted
     - `R` = Renamed
     - `C` = Copied
     - `U` = Updated but unmerged
     - `?` = Untracked
     - `!` = Ignored

3. **Categorize Files**:
   - **Staged files**: First column has status, second is space or status
   - **Unstaged files**: First column is space, second has status
   - **Untracked files**: Both columns are `??`
   - **Mixed status**: Both columns have different statuses

4. **Extract File Lists**:
   ```
   staged_files = [files with first column status]
   unstaged_files = [files with second column status, excluding ?]
   untracked_files = [files with ??]
   ```

5. **Determine Overall Git State**:
   - If only staged files exist → "staged-only"
   - If only unstaged/untracked exist → "unstaged-only"
   - If both staged and unstaged exist → "mixed"
   - If nothing changed → "clean"

## Output Requirements

**State Updates**:
- `context.staged_files`: Array of staged file paths
- `context.unstaged_files`: Array of unstaged file paths
- `context.untracked_files`: Array of untracked file paths
- `context.staged_count`: Number of staged files
- `context.unstaged_count`: Number of unstaged files
- `context.untracked_count`: Number of untracked files
- `context.git_state_category`: String (staged-only|unstaged-only|mixed|clean)
- `context.git_status_raw`: Raw git status output for reference
- `task_status.analyze-git-status`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- File lists will be filtered by next task
- Git state category determines staging scenario
