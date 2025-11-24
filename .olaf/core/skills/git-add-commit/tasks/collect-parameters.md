---
task_id: "collect-parameters"
task_name: "Collect Git Add Commit Parameters"
dependencies: ["context.timestamp"]
conditions: []
---

# Collect Git Add Commit Parameters

## Input Context
**Required Context Variables**: 
- `context.timestamp`: Session timestamp
**Required Files**: None
**Required Tools**: None

## Task Instructions

### Gather User-Provided Parameters

1. **Check for Pre-Defined Message**:
   - If user provided `message` parameter, store it
   - Otherwise, mark for generation in later task

2. **Collect Staging Control Parameters**:
   - `files`: Specific files to stage (array or null)
   - `skill_name`: Filter for specific skill directory (string or null)
   - `pattern`: Glob pattern for file matching (string or null)
   - `include_untracked`: Include untracked files (boolean, default: true)
   - `staged_action`: Action for already-staged files (enum: commit|add-all|cancel, default: ask user)

3. **Collect Safety & Validation Options**:
   - `skip_safety_checks`: Skip large file warnings (boolean, default: false)
   - `auto_confirm`: Skip confirmation prompts (boolean, default: false)
   - `dry_run`: Show actions without executing (boolean, default: false)

4. **Collect Message Generation Options**:
   - `context`: Additional context for message generation (string or null)
   - `commit_type`: Type hint (enum: feature|fix|docs|config|refactor|test, or null)
   - `message_template`: Message style (enum: conventional|descriptive|minimal, default: descriptive)

5. **Set Defaults**:
   - If no parameters provided, set interactive mode flags
   - Prepare for full git status analysis

## Output Requirements

**State Updates**:
- `context.message`: Pre-defined message or null
- `context.files`: Array of specific files or null
- `context.skill_name`: Skill filter or null
- `context.pattern`: Glob pattern or null
- `context.include_untracked`: Boolean (default: true)
- `context.staged_action`: String (default: "ask")
- `context.skip_safety_checks`: Boolean (default: false)
- `context.auto_confirm`: Boolean (default: false)
- `context.dry_run`: Boolean (default: false)
- `context.commit_context`: Additional context or null
- `context.commit_type`: Type hint or null
- `context.message_template`: String (default: "descriptive")
- `context.interactive_mode`: Boolean (true if no parameters provided)
- `task_status.collect-parameters`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- All parameters available for subsequent filtering and execution tasks
