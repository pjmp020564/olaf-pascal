---
task_id: "filter-files"
task_name: "Filter Files by Criteria"
dependencies: ["context.staged_files", "context.unstaged_files", "context.untracked_files", "context.skill_name", "context.pattern"]
conditions: []
---

# Filter Files by Criteria

## Input Context
**Required Context Variables**: 
- `context.staged_files`: Array of staged files
- `context.unstaged_files`: Array of unstaged files
- `context.untracked_files`: Array of untracked files
- `context.files`: Specific files requested (or null)
- `context.skill_name`: Skill filter (or null)
- `context.pattern`: Glob pattern (or null)
- `context.include_untracked`: Include untracked files (boolean)
**Required Files**: None
**Required Tools**: None

## Task Instructions

### Apply File Filters

1. **Determine Filter Mode**:
   - If `context.files` is provided → use specific files
   - Else if `context.skill_name` is provided → filter by skill directory
   - Else if `context.pattern` is provided → filter by glob pattern
   - Else → use all files (no filter)

2. **Apply Specific Files Filter** (if applicable):
   - Match requested files against available files
   - Include only files that exist in git status
   - Preserve staging state of matched files

3. **Apply Skill Name Filter** (if applicable):
   - Pattern: `.olaf/core/skills/{skill_name}/`
   - Filter all file lists to include only files under that directory
   - Recursive match (includes subdirectories)

4. **Apply Glob Pattern Filter** (if applicable):
   - Match files against glob pattern (e.g., `*.md`, `src/**/*.ts`)
   - Use standard glob matching rules
   - Filter staged, unstaged, and untracked lists

5. **Handle Untracked Files**:
   - If `context.include_untracked` is false:
     - Exclude untracked files from results
   - If true:
     - Include untracked files in filtered results

6. **Combine Results**:
   - Create `filtered_files` list with all matching files
   - Preserve original file categorization (staged/unstaged/untracked)
   - Calculate counts for user display

7. **Present Filtered List** (if interactive mode):
   ```
   Filtered files for commit:
   - file1.md (modified)
   - file2.py (added)
   - file3.ts (untracked)
   
   Total: 3 files
   ```

## Output Requirements

**State Updates**:
- `context.filtered_staged`: Filtered staged files
- `context.filtered_unstaged`: Filtered unstaged files
- `context.filtered_untracked`: Filtered untracked files
- `context.filtered_files_count`: Total filtered files
- `context.filter_applied`: String describing filter used ("none"|"files"|"skill"|"pattern")
- `context.files_to_stage`: Combined list of files to be staged
- `task_status.filter-files`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- Filtered file lists will determine staging scenario
- `files_to_stage` will be used for git add operations
