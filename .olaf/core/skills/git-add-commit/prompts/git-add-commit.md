---
name: git-add-commit
description: Master coordinator for intelligent git add and commit operations with staging analysis and commit message generation
tags: [developer-workflow, git-operations, version-control, commit-automation, staging-analysis, master-chain]
protocol: Act
---

# Git Add and Commit - Master Chain Coordinator

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

## Master Chain Protocol

**CRITICAL EXECUTION RULES**:
- ALWAYS display the complete task list at the start of execution
- Execute tasks in STRICT SEQUENTIAL ORDER
- Load only ONE task prompt at a time
- Pass context between tasks via simple variables
- NO anticipation or optimization across tasks
- Each task must complete fully before next

**STARTUP REQUIREMENT**:
Before executing any tasks, MUST display:
```
📋 Git Add and Commit - Task Chain
====================================
Task 0: Retrieve timestamp and environment
Task 1: Collect parameters
Task 2: Analyze git status
Task 3: Filter files by criteria
Task 4: Determine staging scenario
Task 5: Generate commit message
Task 6: Perform safety checks
Task 7: Execute git operations
====================================
```

## Workflow Type
**Pattern**: Conditional branching  
**Scenario-based execution**: Task 4 (determine-staging-scenario) selects execution path based on git state

## Task Chain Definition

```yaml
task_chain:
  - task_id: 0
    task_name: "Retrieve timestamp and environment"
    task_file: "../../common/tasks/retrieve-timestamp.md"
    dependencies: []
    purpose: "Get session timestamp and environment info"
  
  - task_id: 1
    task_name: "Collect parameters"
    task_file: "tasks/collect-parameters.md"
    dependencies: ["context.timestamp"]
    purpose: "Gather user-provided parameters and set defaults"
  
  - task_id: 2
    task_name: "Analyze git status"
    task_file: "tasks/analyze-git-status.md"
    dependencies: []
    purpose: "Execute git status and parse into file categories"
  
  - task_id: 3
    task_name: "Filter files by criteria"
    task_file: "tasks/filter-files.md"
    dependencies: ["context.staged_files", "context.unstaged_files", "context.untracked_files", "context.skill_name", "context.pattern"]
    purpose: "Apply skill_name or pattern filters to file lists"
  
  - task_id: 4
    task_name: "Determine staging scenario"
    task_file: "tasks/determine-staging-scenario.md"
    dependencies: ["context.git_state_category", "context.filtered_staged", "context.filtered_unstaged"]
    branch_controller: true
    purpose: "Decide action based on git state (Scenario A/B/C/D)"
    branches:
      - name: scenario_a_unstaged_only
        condition: "git_state_category == 'unstaged-only'"
        description: "Only unstaged/untracked files present"
      - name: scenario_b_staged_only
        condition: "git_state_category == 'staged-only'"
        description: "Only staged files present"
      - name: scenario_c_mixed
        condition: "git_state_category == 'mixed'"
        description: "Both staged and unstaged files present"
      - name: scenario_d_clean
        condition: "git_state_category == 'clean'"
        description: "No changes to commit"
  
  - task_id: 5
    task_name: "Generate commit message"
    task_file: "tasks/generate-commit-message.md"
    dependencies: ["context.files_for_commit", "context.message"]
    conditions: ["context.proceed_to_commit == true"]
    purpose: "Create meaningful commit message from changes"
  
  - task_id: 6
    task_name: "Perform safety checks"
    task_file: "tasks/perform-safety-checks.md"
    dependencies: ["context.files_for_commit"]
    conditions: ["context.proceed_to_commit == true"]
    purpose: "Check for large files and sensitive data patterns"
  
  - task_id: 7
    task_name: "Execute git operations"
    task_file: "tasks/execute-git-operations.md"
    dependencies: ["context.files_to_add", "context.commit_message", "context.proceed_with_commit"]
    conditions: ["context.proceed_to_commit == true", "context.proceed_with_commit == true"]
    purpose: "Stage files and execute git commit"
```

## State Management

### Input Parameters (from Task 1)
```yaml
parameters:
  commit_message_mode:
    - message: Pre-defined commit message (or null)
    - message_template: conventional|descriptive|minimal (default: descriptive)
  
  staging_control:
    - files: Specific files to stage (array or null)
    - skill_name: Filter for skill directory (string or null)
    - pattern: Glob pattern for matching (string or null)
    - include_untracked: Include untracked files (boolean, default: true)
    - staged_action: Action for staged files (commit|add-all|cancel|ask, default: ask)
  
  safety_validation:
    - skip_safety_checks: Skip warnings (boolean, default: false)
    - auto_confirm: Skip confirmations (boolean, default: false)
    - dry_run: Show actions without executing (boolean, default: false)
  
  message_generation:
    - commit_context: Additional context (string or null)
    - commit_type: Type hint (feature|fix|docs|config|refactor|test, or null)
```

### Context Variables (passed between tasks)
```yaml
context_flow:
  # Task 0 outputs:
  - timestamp: Session timestamp (YYYYMMDD-HHMMSS)
  - os_info: Operating system info
  - shell_info: Shell information
  
  # Task 1 outputs:
  - message: Pre-defined message or null
  - files: Specific files or null
  - skill_name: Skill filter or null
  - pattern: Glob pattern or null
  - include_untracked: Boolean
  - staged_action: String
  - skip_safety_checks: Boolean
  - auto_confirm: Boolean
  - dry_run: Boolean
  - commit_context: String or null
  - commit_type: String or null
  - message_template: String
  - interactive_mode: Boolean
  
  # Task 2 outputs:
  - staged_files: Array of staged file paths
  - unstaged_files: Array of unstaged file paths
  - untracked_files: Array of untracked file paths
  - staged_count: Number
  - unstaged_count: Number
  - untracked_count: Number
  - git_state_category: staged-only|unstaged-only|mixed|clean
  - git_status_raw: String
  
  # Task 3 outputs:
  - filtered_staged: Filtered staged files
  - filtered_unstaged: Filtered unstaged files
  - filtered_untracked: Filtered untracked files
  - filtered_files_count: Number
  - filter_applied: none|files|skill|pattern
  - files_to_stage: Combined list for staging
  
  # Task 4 outputs (branch controller):
  - scenario_type: A|B|C|D
  - scenario_description: String
  - action_decision: String
  - files_for_commit: Array
  - files_to_add: Array
  - proceed_to_commit: Boolean
  
  # Task 5 outputs:
  - commit_message: Final message
  - message_source: pre-defined|generated|user-provided|edited
  - message_approved: Boolean
  
  # Task 6 outputs:
  - safety_warnings: Array of warning objects
  - large_files_count: Number
  - sensitive_patterns_count: Number
  - proceed_with_commit: Boolean
  - safety_check_passed: Boolean
  
  # Task 7 outputs:
  - commit_result: success|cancelled|failed|dry-run
  - commit_hash: Short hash
  - commit_hash_full: Full hash
  - files_changed: Number
  - insertions: Number
  - deletions: Number
  - git_add_output: String
  - git_commit_output: String
```

### Branch Controls
```yaml
branch_controls:
  decision_variable: git_state_category
  evaluated_at_task: 4
  scenarios:
    - scenario_a: Only unstaged/untracked → proceed with add and commit
    - scenario_b: Only staged → commit staged files
    - scenario_c: Mixed state → user decision required
    - scenario_d: Clean repo → exit with message
```

## Master Execution Protocol

### 1. Initialize Session
Execute Task 0 to get environment info and timestamp.

### 2. Execute Task Chain
For each task in task_chain (0 through 7):

1. **Load Task Prompt**: Read task-specific prompt file
2. **Check Dependencies**: Verify required context variables exist
3. **Check Conditions**: Evaluate any conditional execution requirements
4. **Execute Task**: Run task with available context
5. **Pass Context**: Make results available to next task
6. **Continue to Next**: Move to next task in chain

### 3. Conditional Execution (Task 4)

**Branch Controller Behavior**:
- Task 4 evaluates `git_state_category`
- Sets `scenario_type` and `action_decision`
- Controls `proceed_to_commit` flag
- If `proceed_to_commit == false` (Scenario D or user cancellation):
  - Tasks 5, 6, 7 check condition and skip execution
  - Display appropriate exit message
  - End chain gracefully

**Scenario Flow**:
```
Scenario A (unstaged-only):
  → set files_to_add, proceed_to_commit=true
  → continue to Task 5 (message generation)

Scenario B (staged-only):
  → files already staged, proceed_to_commit=true
  → continue to Task 5 (message generation)

Scenario C (mixed):
  → present user options
  → based on choice: commit-staged / add-all / cancel
  → set proceed_to_commit accordingly
  → continue to Task 5 if proceeding

Scenario D (clean):
  → set proceed_to_commit=false
  → Tasks 5, 6, 7 skip execution
  → display "No changes to commit"
```

### 4. Task Execution Template
```markdown
**EXECUTING TASK N: [task_name]**

**Context Available**:
- [list of context variables available to this task]

**Task-Specific Instructions**:
[load and execute task prompt from task_file]

**Context Updates**: 
- [new variables created by this task]
```

### 5. Error Handling
- **Task Failure**: Stop chain, report error with context
- **Missing Dependencies**: Show clear dependency requirements
- **Condition Not Met**: Skip task with message explaining why
- **Safety Check Failure**: Allow user to cancel or override (unless auto_confirm)

### 6. Early Exit Conditions
- **Scenario D (Clean)**: Exit after Task 4 with "No changes" message
- **User Cancellation**: Exit after Task 4 or Task 6 with "Cancelled" message
- **Safety Check Block**: Exit after Task 6 if user chooses not to proceed

## Execution Instructions

When invoked, execute this pattern:

1. **Display Task List** (mandatory startup - see STARTUP REQUIREMENT above)
2. **Execute Task 0**: Load and run retrieve-timestamp task
3. **Execute Task 1**: Load and run collect-parameters task
4. **Execute Task 2**: Load and run analyze-git-status task
5. **Execute Task 3**: Load and run filter-files task
6. **Execute Task 4**: Load and run determine-staging-scenario task
   - **Evaluate branching logic**: Check git_state_category
   - **Set execution flags**: proceed_to_commit, action_decision
7. **Execute Task 5** (if proceed_to_commit == true): Load and run generate-commit-message task
8. **Execute Task 6** (if proceed_to_commit == true): Load and run perform-safety-checks task
9. **Execute Task 7** (if proceed_to_commit && proceed_with_commit == true): Load and run execute-git-operations task

**NO SHORTCUTS**: Load each task prompt individually and execute completely before next task.

## Success Criteria
- Proper staging conflict resolution via scenario branching
- Meaningful commit messages generated from context
- User control maintained through confirmations
- Safety warnings when needed
- Clear feedback on results
- Graceful handling of all git states
