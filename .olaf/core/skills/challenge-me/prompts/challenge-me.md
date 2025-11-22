---
name: challenge-me
description: Interactive ideation engine that challenges ideas, provides insights, and tracks collaborative refinement trajectory
tags: [ideation, challenge, research, collaboration]
protocol: Act
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

# Challenge Me - Master Chain Coordinator

## Master Chain Protocol

**CRITICAL EXECUTION RULES**:
- ALWAYS display the complete task list at the start of execution
- Execute tasks in STRICT SEQUENTIAL ORDER
- Load only ONE task prompt at a time
- Pass context between tasks via simple variables
- NO anticipation or optimization across tasks
- Each task must complete fully before next
- **LOOP CONTROL**: Execute ideation cycle task repeatedly until user says "stop" or "save"

**STARTUP REQUIREMENT**:
Before executing any tasks, MUST display:
```
📋 Challenge Me - Interactive Ideation Session
================================================
Task 0: Retrieve time and environment information
Task 1: Collect session parameters
Task 2: Initialize ideation session
Task 3: Setup multi-source research
Task 4: [LOOP START] Execute ideation cycle
Task 5: Update trajectory documentation
Task 6: [LOOP END - check user termination]
Task 7: Generate final deliverables
================================================
```

## Task Chain Definition

```yaml
workflow_type: cyclic

task_chain:
  - id: "retrieve-timestamp"
    name: "Retrieve time and environment information"
    prompt: "../../common/tasks/retrieve-timestamp.md"
    required: true
    
  - id: "collect-parameters"
    name: "Collect session parameters"
    prompt: "tasks/collect-parameters.md"
    required: true
    depends_on: ["retrieve-timestamp"]
    
  - id: "initialize-session"
    name: "Initialize ideation session"
    prompt: "tasks/initialize-session.md"
    required: true
    depends_on: ["collect-parameters"]
    
  - id: "setup-research-sources"
    name: "Setup multi-source research"
    prompt: "tasks/setup-research-sources.md"
    required: true
    depends_on: ["initialize-session"]
    
  # LOOP START
  - id: "execute-ideation-cycle"
    name: "Execute ideation cycle"
    prompt: "tasks/execute-ideation-cycle.md"
    required: true
    depends_on: ["setup-research-sources"]
    loop_marker: "loop_body"
    
  - id: "update-trajectory"
    name: "Update trajectory documentation"
    prompt: "tasks/update-trajectory.md"
    required: true
    depends_on: ["execute-ideation-cycle"]
    loop_marker: "loop_body"
  # LOOP END - Return to execute-ideation-cycle unless user says "stop" or "save"
    
  - id: "generate-deliverables"
    name: "Generate final deliverables"
    prompt: "tasks/generate-deliverables.md"
    required: true
    depends_on: ["update-trajectory"]

loop_definition:
  loop_id: "ideation-cycle-loop"
  loop_start_task: "execute-ideation-cycle"
  loop_end_task: "update-trajectory"
  max_iterations: 999
  exit_condition_var: "user_termination"
  exit_condition_values: ["stop", "save"]
```

## State Management

### Simple Context Passing
Context is passed between tasks using simple variables:

**Session Setup:**
- `timestamp`: Session timestamp (YYYYMMDD-HHMM)
- `subject`: Ideation topic
- `initial_thoughts`: User's starting ideas
- `codebase_path`: Path to codebase (optional)
- `documentation_path`: Path to documentation (optional)
- `web_search_urls`: URLs for research (optional)
- `research_depth`: shallow|moderate|deep
- `challenge_intensity`: gentle|moderate|rigorous

**Session State:**
- `session_identifier`: Unique session ID
- `subject_3_words`: 3-word kebab-case subject ID
- `cycle_counter`: Current cycle number
- `trajectory`: Trajectory documentation structure
- `challenges_list`: All challenges presented
- `insights_list`: All insights generated
- `citations_list`: All sources consulted
- `recommendations_list`: All recommendations developed
- `current_ideas`: Current state of ideas

**Research Indexes:**
- `codebase_index`: Codebase structure analysis
- `documentation_index`: Documentation index
- `web_urls_list`: Parsed web URLs
- `web_search_strategy`: "specific" or "general"
- `research_sources_ready`: Boolean flag

**Output:**
- `output_directory`: Path to saved files
- `files_saved`: List of saved file paths

### Loop Controls
- **Loop Entry**: After setup-research-sources task completes
- **Loop Body**: execute-ideation-cycle → update-trajectory
- **Loop Exit Check**: After update-trajectory, check if user said "stop" or "save"
- **Loop Continuation**: If not terminated, return to execute-ideation-cycle
- **Post-Loop**: Execute generate-deliverables task

## Master Execution Protocol

### 1. Initialize Session
Get environment info and timestamp:
```bash
python .olaf/core/skills/common/tools/get-env.py
```

### 2. Execute Task Chain with Loop
For each task in task_chain:

1. **Load Task Prompt**: Read task-specific prompt file
2. **Check Dependencies**: Verify required context variables exist
3. **Execute Task**: Run task with available context
4. **Pass Context**: Make results available to next task
5. **Loop Control**:
   - If task has `loop_marker: "loop_body"`:
     - Execute task
     - After loop_end_task, check `user_termination` variable
     - If not terminated, return to loop_start_task
     - If terminated, proceed to next task
6. **Continue to Next**: Move to next task in chain

6. **Continue to Next**: Move to next task in chain

### 3. Task Execution Template
```markdown
**EXECUTING TASK: [task_name]**

**Context Available**:
- Session Timestamp: [timestamp]
- Previous Results: [available variables]

**Task-Specific Instructions**:
[load_and_execute_task_prompt]

**Context Updates**: 
- Store results in simple variables for next tasks
```

### 4. Loop Execution Template
```markdown
**ENTERING LOOP: ideation-cycle-loop**

**Loop Configuration**:
- Start Task: execute-ideation-cycle
- End Task: update-trajectory
- Exit Condition: user says "stop" or "save"
- Max Iterations: 999

**Loop Iteration [cycle_counter]**:
[execute loop body tasks]

**Loop Exit Check**:
- User termination: [check for "stop" or "save"]
- Continue: [yes/no]
```

### 5. Error Handling
- **Task Failure**: Stop chain, report error
- **Missing Dependencies**: Show clear dependency requirements
- **Script Failures**: Display script output and exit
- **Loop Stagnation**: Warn after 2 cycles without evolution

## Task Prompt Requirements

Each task prompt MUST include:

### Header Structure
```markdown
---
task_id: "task-name"
task_name: "[descriptive name]"
dependencies: ["context-variable-Y"]
---

# Task: [Name]

## Input Context
**Required Context Variables**: [list]
**Required Files**: [list] 
**Required Tools**: [list]

## Task Instructions
[focused task-specific instructions]

## Output Requirements
**Context Variables Created**: [what to store]
**Files Created**: [list]
```

### Focus Principles
- **Single Responsibility**: Each task does ONE thing only
- **Clear Boundaries**: Explicit input/output definitions
- **No Forward References**: No mention of future tasks
- **Context Driven**: Use only provided context variables
- **Atomic Completion**: Complete task or fail, no partial states

## Domain-Specific Rules

You MUST follow these constraints:
- Rule 1: NEVER end cycles without explicit user termination ("stop" or "save")
- Rule 2: Challenges MUST be constructive and evidence-based, not dismissive
- Rule 3: Challenges MUST be collaborative with interactive elements (numbered/lettered lists)
- Rule 4: Trajectory tracking MUST capture both content evolution and process insights
- Rule 5: Subject identifier MUST be exactly 3 words in kebab-case format
- Rule 6: Multi-source research MUST enhance rather than overwhelm
- Rule 7: ALL sources consulted MUST be properly cited and tracked
- Rule 8: NEVER ask the same question twice - always build on previous responses
- Rule 9: Use numbered lists (1,2,3,4) for choice-based questions and polls
- Rule 10: Use lettered lists (A,B,C,D) for clarification and vision questions
- Rule 11: Continuously develop recommendations throughout cycles
- Rule 12: Provide honest recommendations even if negative

## Success Criteria

You WILL consider the task complete when:
- [ ] Session initialized with proper identifier and timestamp
- [ ] Research sources set up (if provided)
- [ ] Iterative cycles executed until user termination
- [ ] Ideas meaningfully challenged using multi-source research
- [ ] Trajectory documented throughout process
- [ ] All sources properly cited during session
- [ ] Final deliverables saved: think.md, path.md, sources.md, reco.md

## Error Handling

You WILL handle these scenarios:
- **Unclear Subject**: Request specific clarification
- **Invalid Paths**: Request valid path or proceed without
- **User Disengagement**: Adjust challenge intensity
- **Trajectory Complexity**: Summarize key evolution points
- **Cycle Stagnation**: Introduce new perspectives from unexplored sources
- **Source Overload**: Prioritize most relevant sources

⚠️ **Critical Requirements**
- MANDATORY: Continue cycles until explicit user termination
- MANDATORY: Challenge ideas constructively, collaboratively
- MANDATORY: Maintain comprehensive citation tracking
- NEVER save files without explicit user "save" command
- ALWAYS display complete task list at startup
- ALWAYS execute tasks in sequential order
- ALWAYS use loop control for ideation cycles