---
task_id: "call-straf-agent"
task_name: "Execute STRAF Agent"
dependencies: []
conditions: []
---

# Call STRAF Agent

## Input Context
**Required State Variables**: 
- `context.straf_prompt`: Path to prompt file (relative to `.olaf/core/agentic/straf/prompts/` or absolute)
- `context.straf_context_files`: Array of file paths to pass as context (optional)
- `context.straf_mode`: Execution mode - "interactive" (wait for result) or "spawned" (background)
- `context.timestamp`: Session timestamp for output file naming (optional)

**Required Files**: Prompt file specified in `context.straf_prompt`
**Required Tools**: STRAF wrapper (`olaf_strands_wrapper.py`)

## Task Instructions

### Step 1: Prepare Context Data

1. **Build context string** from file paths:
   - If `context.straf_context_files` is provided and not empty:
     - Read each file in the array
     - Concatenate file contents with headers
     - Format: `=== File: [path] ===\n[content]\n\n`
   - Store complete context in variable `straf_context_data`

2. **Prepare output location**:
   - If `context.timestamp` exists:
     - Set output path: `.olaf/work/staging/straf-output-[timestamp].txt`
   - Else:
     - Generate timestamp: current datetime as `YYYYMMDD-HHMMSS`
     - Set output path: `.olaf/work/staging/straf-output-[timestamp].txt`

### Step 2: Execute STRAF Agent

**Interactive Mode** (wait for completion):

1. **Execute STRAF synchronously**:
   ```bash
   python .olaf/core/agentic/straf/olaf_strands_wrapper.py \
     --prompt "[context.straf_prompt]" \
     --context "[straf_context_data]" \
     --output-location "[output_path]" \
     --aws-profile bedrock
   ```

2. **Wait for completion**:
   - Set `isBackground: false` (MANDATORY)
   - Script will execute agent and wait for result
   - May take 30-120 seconds depending on task complexity

3. **Read result**:
   - Locate output file at `[output_path]`
   - Read complete file content
   - Store in `context.straf_result`

**Spawned Mode** (background execution):

1. **Spawn STRAF in background**:
   ```bash
   python .olaf/core/agentic/straf/olaf_strands_wrapper.py \
     --prompt "[context.straf_prompt]" \
     --context "[straf_context_data]" \
     --output-location "[output_path]" \
     --spawn \
     --aws-profile bedrock
   ```

2. **Capture task ID**:
   - Script returns task ID in output
   - Extract task ID from output (format: `TASK_ID: [id]`)
   - Store in `context.straf_task_id`

3. **Store metadata**:
   - Save task ID for later status checking
   - Result will be available in `[output_path]` when complete

### Step 3: Handle Results

**For Interactive Mode**:
- Result is immediately available in `context.straf_result`
- Parse result based on prompt's expected output format
- Continue with next task

**For Spawned Mode**:
- Task ID stored in `context.straf_task_id`
- To check status later: 
  ```bash
  python .olaf/core/agentic/straf/olaf_strands_wrapper.py \
    --status --task-id [context.straf_task_id]
  ```
- To get output when ready:
  ```bash
  python .olaf/core/agentic/straf/olaf_strands_wrapper.py \
    --get-output --task-id [context.straf_task_id]
  ```

## Output Requirements

**State Updates** (Interactive Mode):
- `context.straf_result`: Agent execution result (full text)
- `context.straf_output_file`: Path to output file
- `context.straf_execution_mode`: "interactive"
- `task_status.call-straf-agent`: "completed"

**State Updates** (Spawned Mode):
- `context.straf_task_id`: Background task identifier
- `context.straf_output_file`: Path where output will be written
- `context.straf_execution_mode`: "spawned"
- `task_status.call-straf-agent`: "spawned"

**Files Created**: 
- STRAF output file at `.olaf/work/staging/straf-output-[timestamp].txt`

**Context Passed**: 
- Agent result for subsequent analysis/processing
- Task ID for background execution tracking

## Success Criteria
- STRAF wrapper executes successfully
- For interactive mode: Result captured and stored
- For spawned mode: Task ID captured
- Output file path recorded
- No execution errors in STRAF agent

## Error Handling
- If prompt file not found: Report error with file path
- If STRAF wrapper fails: Capture error message and set `task_status.call-straf-agent`: "failed"
- If timeout (>180s in interactive mode): Consider switching to spawned mode
