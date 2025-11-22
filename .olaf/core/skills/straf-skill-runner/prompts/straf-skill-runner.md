---
name: straf-skill-runner
description: Intelligent STRAF skill executor that analyzes skill requirements, gathers inputs from workspace/context, and executes skills autonomously in spawned mode
tags: [straf, skill, execution, autonomous, parameter-analysis, context-gathering]
protocol: Act
aliases: [run skill with straf, execute skill autonomously, auto-run skill]
---

# STRAF Skill Runner - Autonomous Skill Execution

## Purpose
Automatically analyze any OLAF skill's input requirements, intelligently gather the required parameters from workspace context or user input, and execute the skill via STRAF agent in **fully autonomous spawned mode** (no y/n prompts).

## Input Parameters

**Required**:
- **skill_path**: string - Path to the skill prompt file to execute (e.g., `.olaf/core/skills/analyze-function-complexity/prompts/analyze-function-complexity.md`)

**Optional**:
- **context_overrides**: object - Manual overrides for any context parameters (key-value pairs)
- **tool_mode**: string - STRAF tool mode: `minimal`, `standard`, `full` (default: auto-detect from skill)
- **timeout**: number - Execution timeout in seconds (default: 2400)
- **aws_profile**: string - AWS profile to use (default: `bedrock`)

## Process Flow

### Step 1: Analyze Skill Requirements

**Actions**:
1. Read the skill prompt file from `skill_path`
2. Parse the skill's frontmatter and content
3. Extract required input parameters from:
   - `## Input Parameters` section
   - `## Context Requirements` section
   - Inline `{parameter_name}` or `[parameter_name]` placeholders
   - YAML frontmatter `inputs:` or `context:` fields

**Parameter Detection Patterns**:
```markdown
# Pattern 1: Explicit section
## Input Parameters
- **parameter_name**: type - description (REQUIRED|OPTIONAL)

# Pattern 2: Inline placeholders
Read file: {file_path}
Analyze function: {function_name}

# Pattern 3: Context variables
Context needed: research_topic, scope_boundaries

# Pattern 4: YAML frontmatter
inputs:
  - name: file_path
    type: string
    required: true
```

**Output of Step 1**:
```json
{
  "skill_name": "analyze-function-complexity",
  "required_params": ["function_name", "file_path"],
  "optional_params": ["output_format"],
  "tool_mode_hint": "minimal",
  "timeout_hint": 300
}
```

### Step 2: Gather Context Parameters

**For each required parameter, try in order**:

1. **Check context_overrides** - Use if provided by user
2. **Check workspace context** - Analyze workspace to infer value:
   - `file_path` → Search for relevant files, use active editor file, or ask user
   - `function_name` → Parse active file for function definitions
   - `research_topic` → Check recent files, project README, or user's last request
   - `timestamp` → Generate current timestamp
3. **Prompt user intelligently** - Only if cannot infer, ask in natural language:
   - "I need the function name to analyze. Which function should I review?"
   - "What research topic would you like to investigate?"

**Smart Inference Examples**:
```javascript
// For file_path:
- Active editor file → Use directly
- Single Python file in workspace → Use it
- Multiple files → Ask user to select

// For function_name:
- Parse active file → List functions → If 1, use it; if multiple, ask
- Use most recently edited function

// For research_topic:
- Check user's last message for topic keywords
- Extract from conversation context
```

**Output of Step 2**:
```json
{
  "function_name": "add",
  "file_path": "test-code/calculator.py",
  "output_format": "markdown"
}
```

### Step 3: Build STRAF Command

**Actions**:
1. Construct context string from gathered parameters
2. Determine tool mode (use hint from skill or user override)
3. Build Python spawned execution command
4. Create autonomous execution wrapper

**Command Structure**:
```python
import subprocess
from pathlib import Path

# Build context string
context_parts = [f"{k}={v}" for k, v in params.items()]
context_str = ", ".join(context_parts)

# Build command
command = [
    "python",
    ".olaf/core/agentic/straf/olaf_strands_agent.py",
    "--prompt", skill_path,
    "--context", context_str,
    "--tool-mode", tool_mode,
    "--aws-profile", aws_profile,
    "--timeout", str(timeout)
]

# Execute in spawned mode (non-blocking, no user prompts)
subprocess.Popen(command, cwd=Path.cwd())
```

### Step 4: Execute via STRAF (Spawned Mode)

**Actions**:
1. Create Python spawner script in `.olaf/work/staging/straf/spawners/`
2. Script includes:
   - Full command construction
   - Subprocess.Popen for non-blocking execution
   - Output capture to log file
   - Progress tracking file
3. Execute spawner script
4. Return immediately with execution tracking info

**Spawner Script Template**:
```python
#!/usr/bin/env python3
"""
Auto-generated STRAF skill spawner
Skill: {skill_name}
Generated: {timestamp}
"""

import subprocess
import json
from pathlib import Path
from datetime import datetime

# Configuration
skill_path = "{skill_path}"
context = "{context_str}"
tool_mode = "{tool_mode}"
aws_profile = "{aws_profile}"
timeout = {timeout}

# Build command
command = [
    "python",
    str(Path.cwd() / ".olaf/core/agentic/straf/olaf_strands_agent.py"),
    "--prompt", skill_path,
    "--context", context,
    "--tool-mode", tool_mode,
    "--aws-profile", aws_profile,
    "--timeout", str(timeout)
]

# Create tracking file
tracking = {
    "skill": "{skill_name}",
    "started_at": datetime.now().isoformat(),
    "status": "running",
    "command": " ".join(command)
}

tracking_file = Path.cwd() / ".olaf/work/staging/straf/tracking/execution-{timestamp}.json"
tracking_file.parent.mkdir(parents=True, exist_ok=True)
tracking_file.write_text(json.dumps(tracking, indent=2))

# Spawn process (non-blocking, no interaction)
print(f"🚀 Spawning STRAF execution: {skill_name}")
print(f"📋 Tracking: {tracking_file}")

process = subprocess.Popen(
    command,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd=Path.cwd()
)

print(f"✅ Process spawned: PID {process.pid}")
print(f"⏳ Running in background (autonomous mode)")
print(f"📊 Check logs: .olaf/work/staging/straf/logs/")
```

### Step 5: Report Execution Status

**Output to user**:
```
🚀 STRAF SKILL RUNNER - AUTONOMOUS EXECUTION
=============================================

Skill: analyze-function-complexity
Parameters Gathered:
  ✅ function_name: add (from workspace analysis)
  ✅ file_path: test-code/calculator.py (from active editor)

Execution Configuration:
  🛠️ Tool Mode: minimal
  ⏱️ Timeout: 300s
  ☁️ AWS Profile: bedrock
  
🔄 Spawned Process:
  PID: 12345
  Mode: Autonomous (no user interaction required)
  
📊 Tracking:
  Status: .olaf/work/staging/straf/tracking/execution-20251121-183045.json
  Logs: .olaf/work/staging/straf/logs/

✅ Execution started! Process running in background.
You can continue working while STRAF completes the task.
```

## Tools & Resources Required

**File Operations**:
- Read: Skill prompt file at `skill_path`
- Read: Workspace files for context gathering
- Write: Spawner script to `.olaf/work/staging/straf/spawners/skill-{timestamp}.py`
- Write: Tracking file to `.olaf/work/staging/straf/tracking/execution-{timestamp}.json`

**Code Execution**:
- Python subprocess for spawning STRAF execution
- File system scanning for parameter inference

**Workspace Analysis**:
- Active editor file detection
- File content parsing (for function names, classes, etc.)
- Project structure analysis (for topics, configs)

## Parameter Inference Intelligence

### File Path Inference
```python
def infer_file_path():
    # Priority 1: Active editor file
    if active_file := get_active_editor_file():
        return active_file
    
    # Priority 2: Recently modified file
    if recent := get_recently_modified_files(limit=1):
        return recent[0]
    
    # Priority 3: Single file matching pattern
    if skill_has_language_hint and (files := find_files_by_language()):
        if len(files) == 1:
            return files[0]
    
    # Fallback: Ask user
    return prompt_user("Which file should I analyze?")
```

### Function Name Inference
```python
def infer_function_name(file_path):
    # Parse file for function definitions
    functions = parse_functions_from_file(file_path)
    
    if len(functions) == 0:
        return prompt_user("No functions found. Enter function name:")
    
    if len(functions) == 1:
        return functions[0]
    
    # Multiple functions: Use most recently edited or ask
    return prompt_user(f"Select function: {', '.join(functions)}")
```

### Research Topic Inference
```python
def infer_research_topic():
    # Check user's recent messages
    if topic := extract_topic_from_conversation():
        return topic
    
    # Check project README
    if readme_topic := extract_from_readme():
        return readme_topic
    
    # Fallback: Ask user
    return prompt_user("What topic should I research?")
```

## Error Handling

**Skill File Not Found**:
- Report error with path
- Suggest using `list-skills` to find valid skills
- Exit gracefully

**Missing Required Parameters**:
- Attempt intelligent inference
- Prompt user only if inference fails
- Show what was auto-detected vs. what needs input

**STRAF Execution Failure**:
- Capture error from spawned process
- Update tracking file with error status
- Show error log location

**Invalid Parameter Values**:
- Validate before execution
- Show validation errors clearly
- Allow user to correct and retry

## Success Criteria

- [x] Skill requirements correctly analyzed and extracted
- [x] All required parameters gathered (auto-detected or prompted)
- [x] STRAF command correctly constructed
- [x] Spawned process starts successfully (no blocking)
- [x] No user interaction required during execution (autonomous)
- [x] Tracking file created with execution metadata
- [x] User informed of execution status and log locations

## Example Usage

**Example 1: Function Complexity Analysis**
```
User: "Run analyze-function-complexity skill"

Runner:
1. Analyzes skill → needs: function_name, file_path
2. Detects active file: test-code/calculator.py
3. Parses file → finds functions: add, subtract, multiply
4. User has 3 functions → asks: "Which function?"
5. User: "add"
6. Builds context: "function_name=add, file_path=test-code/calculator.py"
7. Spawns STRAF execution
8. Returns immediately with tracking info
```

**Example 2: Research Report (with context override)**
```
User: "Run research-and-report with topic='AI code review tools'"

Runner:
1. Analyzes skill → needs: research_topic, scope_boundaries, expected_outcomes
2. Uses override: research_topic='AI code review tools'
3. Infers scope from project context
4. Asks: "What are expected outcomes?"
5. User: "Technical comparison report"
6. Builds full context
7. Spawns STRAF with standard tool mode
8. Background execution starts
```

## Output Deliverables

1. **Spawner Script**: `.olaf/work/staging/straf/spawners/skill-{timestamp}.py`
2. **Tracking File**: `.olaf/work/staging/straf/tracking/execution-{timestamp}.json`
3. **Execution Logs**: Handled by STRAF agent (in usual log location)
4. **Terminal Output**: Immediate status report showing spawned execution

## Validation Checklist

Before execution:
- [ ] Skill file exists and is readable
- [ ] All required parameters identified
- [ ] Parameter values gathered or prompted
- [ ] Tool mode selected appropriately
- [ ] Spawner directories created
- [ ] Command syntax validated

After spawning:
- [ ] Process PID captured
- [ ] Tracking file written
- [ ] User informed of status
- [ ] Background execution confirmed
