---
task_id: "detect-repository"
task_name: "Detect repository context"
dependencies: ["timestamp"]
---

# Task: Detect Repository Context

## Input Context
**Required Context Variables**: 
- `timestamp`: Session timestamp

**Required Files**: None
**Required Tools**: None

## Task Instructions

### 1. Determine Repository Path

Check if user provided explicit repository path:
- If `--repo <path>` argument present, use that path
- Otherwise, use current working directory as repository path

### 2. Validate Repository Path

Verify the path:
- Path must exist
- Path should contain repository indicators (`.git`, source files, build files)
- If invalid, ask user for correct path

### 3. Extract Repository Name

From the repository path, extract the repository name:
- Take the last directory name from the path
- Example: `C:\repos\myproject` → `myproject`

### 4. Determine Output Directory

Set output directory following OLAF conventions:
```
output_dir = [id:product_dir]context/{repo_name}/
```

Create output directory if it doesn't exist.

### 5. Check for Existing Onboarding

Check if `repo-guide.md` already exists in output directory:
- If exists, inform user and ask if they want to:
  - Regenerate (overwrite)
  - Enrich (keep and add more depth)
  - Cancel
- Store user choice for later tasks

## Output Requirements

**Context Variables Created**:
- `repo_path`: Absolute path to repository
- `repo_name`: Extracted repository name
- `output_dir`: Output directory path
- `existing_guide`: Boolean - whether repo-guide.md exists
- `user_action`: "regenerate" | "enrich" | "cancel" | "new"
