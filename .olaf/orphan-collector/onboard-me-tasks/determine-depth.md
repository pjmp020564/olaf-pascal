---
task_id: "determine-depth"
task_name: "Determine onboarding depth"
dependencies: ["repo_path", "repo_name", "user_action"]
---

# Task: Determine Onboarding Depth

## Input Context
**Required Context Variables**: 
- `repo_path`: Repository path
- `repo_name`: Repository name
- `user_action`: "regenerate" | "enrich" | "cancel" | "new"

**Required Files**: None
**Required Tools**: None

## Task Instructions

### 1. Handle User Action Decision

If `user_action == "cancel"`:
- Display: "Onboarding cancelled by user"
- STOP chain execution (success exit)
- Do NOT proceed to further tasks

### 2. Detect Depth Flag

Check user command for depth flags:
- `--quick` → `depth_mode = "quick"`
- `--standard` → `depth_mode = "standard"`
- `--deep` → `depth_mode = "deep"`
- No flag → `depth_mode = "quick"` (default)

### 3. Handle Enrich Mode

If `user_action == "enrich"`:
- Read existing `repo-guide.md` to determine current depth
- Check which sections are already present
- Set `depth_mode` to next level up:
  - Current quick → upgrade to standard
  - Current standard → upgrade to deep
  - Current deep → display "Already at maximum depth" and exit

### 4. Display Mode Selection

Show user the selected mode:
```
🎯 Onboarding Mode: [QUICK|STANDARD|DEEP]
   Repository: {repo_name}
   Estimated Time: [5-8|10-15|20-30] minutes
   Output: {output_dir}repo-guide.md
```

## Output Requirements

**Context Variables Created**:
- `depth_mode`: "quick" | "standard" | "deep"
- `depth_flag`: The flag used (for logging)
- `estimated_time`: Time estimate string
- `is_enrichment`: Boolean - whether this is enriching existing guide
