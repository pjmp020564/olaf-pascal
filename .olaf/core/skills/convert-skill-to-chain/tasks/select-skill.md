---
task_id: "select-skill"
task_name: "Skill Selection"
dependencies: ["context.timestamp"]
conditions: []
---

# Select Skill to Convert

## Input Context
**Required Context Variables**: 
- `context.timestamp`: Session timestamp
**Required Files**: None
**Required Tools**: File system access

## Task Instructions

### Get Skill Name from User

1. **List Available Skills**:
   - Read `.olaf/core/skills/` directory
   - Filter out `common` folder
   - Display skill names to user

2. **Present Options**:
```
**Skill Conversion - Select Source Skill**

Available skills in .olaf/core/skills/:
[list of skill names]

Which skill would you like to convert to master-chain pattern?
(Provide the skill folder name)
```

3. **Get User Selection**:
   - Wait for user to specify skill name
   - Validate skill exists in `.olaf/core/skills/[skill-name]`
   - Confirm skill has a `prompts/` directory

4. **Validate Skill Structure**:
   - Check if `.olaf/core/skills/[skill-name]/prompts/[skill-name].md` exists
   - If not found, look for any `.md` file in `prompts/` directory
   - Confirm with user if multiple prompts found

## Output Requirements

**State Updates**:
- `context.skill_name`: Selected skill name (string)
- `context.skill_path`: Full path to skill directory
- `context.skill_prompt_file`: Path to main skill prompt file
- `context.file_to_backup`: Set to same as skill_prompt_file (for backup task)
- `task_status.select-skill`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- Next task will use `context.skill_name` and `context.skill_prompt_file`
