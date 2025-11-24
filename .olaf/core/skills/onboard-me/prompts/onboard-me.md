---
name: onboard-me
description: Progressive repository onboarding with quick, standard, or deep analysis modes
tags: [onboarding, repository-analysis, documentation, progressive-depth]
protocol: Act
---

# Onboard Me - Repository Onboarding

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
📦 Repository Onboarding System
================================
Task 0: Retrieve timestamp and environment
Task 1: Detect repository context
Task 2: Determine onboarding depth
Task 3: Index repository structure
Task 4: Analyze tech stack and build
Task 5: Analyze testing setup
Task 6: Generate repo guide document
Task 7: Display completion summary
================================
```

## Onboarding Modes

The skill supports three depth levels:

### Quick Mode (Default)
- **Time**: 5-8 minutes
- **Output**: `repo-guide.md` (300-500 lines)
- **Sections**: Overview, Tech Stack, Structure, Setup, Build, Test, Run

### Standard Mode
- **Time**: 10-15 minutes
- **Output**: `repo-guide.md` (600-900 lines)
- **Sections**: Quick Mode + Architecture, Deployment, Dependencies, Key Patterns

### Deep Mode
- **Time**: 20-30 minutes
- **Output**: `repo-guide.md` (1000-1500 lines)
- **Sections**: Standard Mode + Security, Performance, Documentation Analysis, Risk Assessment

## Task Chain Definition

```yaml
task_chain:
  - id: "retrieve-timestamp"
    name: "Retrieve timestamp and environment"
    prompt: "../../common/tasks/retrieve-timestamp.md"
    required: true
    
  - id: "detect-repository"
    name: "Detect repository context"
    prompt: "../tasks/detect-repository.md"
    required: true
    depends_on: ["retrieve-timestamp"]
    
  - id: "determine-depth"
    name: "Determine onboarding depth"
    prompt: "../tasks/determine-depth.md"
    required: true
    depends_on: ["detect-repository"]
    
  - id: "index-structure"
    name: "Index repository structure"
    prompt: "../tasks/index-structure.md"
    required: true
    depends_on: ["determine-depth"]
    
  - id: "analyze-tech-stack"
    name: "Analyze tech stack and build"
    prompt: "../tasks/analyze-tech-stack.md"
    required: true
    depends_on: ["index-structure"]
    
  - id: "analyze-testing"
    name: "Analyze testing setup"
    prompt: "../tasks/analyze-testing.md"
    required: true
    depends_on: ["analyze-tech-stack"]
    
  - id: "generate-guide"
    name: "Generate repo guide document"
    prompt: "../tasks/generate-guide.md"
    required: true
    depends_on: ["analyze-testing"]
    
  - id: "display-summary"
    name: "Display completion summary"
    prompt: "../tasks/display-summary.md"
    required: true
    depends_on: ["generate-guide"]
```

## State Management

Context passed between tasks:

```yaml
state:
  # Session Info
  timestamp: ""              # YYYYMMDD-HHmmss
  
  # Repository Context
  repo_path: ""              # Absolute repository path
  repo_name: ""              # Extracted repository name
  output_dir: ""             # Output directory for repo-guide.md
  
  # Onboarding Configuration
  depth_mode: ""             # "quick" | "standard" | "deep"
  depth_flag: ""             # User-provided flag (--quick, --standard, --deep)
  
  # Repository Structure
  primary_language: ""       # Main programming language
  framework: ""              # Primary framework (if detected)
  build_tool: ""             # Build tool (maven, gradle, npm, etc.)
  entry_points: []           # Main files/entry points
  directory_structure: {}    # Key directories and their purposes
  
  # Tech Stack Analysis
  dependencies: []           # Key dependencies
  test_framework: ""         # Testing framework
  ci_cd_detected: false      # Whether CI/CD is configured
  dockerfile_exists: false   # Whether Dockerfile exists
  
  # Analysis Results
  setup_commands: []         # Commands to set up project
  build_commands: []         # Commands to build project
  test_commands: []          # Commands to run tests
  run_commands: []           # Commands to run application
  
  # Output
  guide_file: ""             # Path to generated repo-guide.md
  sections_generated: []     # List of sections included
  guide_size_lines: 0        # Number of lines in guide
```

## Master Execution Protocol

### 1. Execute Task Chain
For each task in task_chain:

1. **Load Task Prompt**: Read task-specific prompt file
2. **Check Dependencies**: Verify required context variables exist
3. **Execute Task**: Run task with available context
4. **Pass Context**: Make results available to next task
5. **Continue to Next**: Move to next task in chain

### 2. Task Execution Template
```markdown
**EXECUTING TASK: [task_name]**

**Context Available**:
- [list available state variables]

**Task-Specific Instructions**:
[load_and_execute_task_prompt]

**Context Updates**: 
- [store results in state variables]
```

## Usage Examples

```bash
# Quick mode (default)
olaf onboard me

# Explicit quick mode
olaf onboard me --quick

# Standard mode
olaf onboard me --standard

# Deep mode  
olaf onboard me --deep

# With specific repository path
olaf onboard me --repo /path/to/repo --standard

# If guide already exists, you'll be prompted to:
#   1. Regenerate (overwrite)
#   2. Enrich (upgrade to next depth level)
#   3. Cancel
```

## Output Location

Generated files stored in:
```
[id:product_dir]context/{repo_name}/
  repo-guide.md          # Main output document
  .onboarding-meta.json  # Metadata (depth, timestamp, sections)
```

## Execution Instructions

When invoked, execute this pattern:

1. **Display Task List** (mandatory startup)
2. **Execute Task 0**: retrieve-timestamp
3. **Execute Task 1**: detect-repository
4. **Execute Task 2**: determine-depth
5. **Execute Task 3**: index-structure
6. **Execute Task 4**: analyze-tech-stack
7. **Execute Task 5**: analyze-testing
8. **Execute Task 6**: generate-guide
9. **Execute Task 7**: display-summary

**NO SHORTCUTS**: Load each task prompt individually and execute completely before next task.
