# STRAF Intelligent Execution System

## Overview

STRAF now features a **two-phase intelligent execution system** that analyzes prompts before execution to optimize settings automatically.

## Execution Modes

### 1. Manual Configuration
Explicitly control all settings via CLI flags:

```bash
python olaf_strands_agent.py \
  --prompt "my-prompt.md" \
  --tool-mode minimal \
  --temperature 0.3 \
  --timeout 1200
```

### 2. Auto-Configuration (DEFAULT)
STRAF analyzes the prompt and optimizes settings automatically:

```bash
python olaf_strands_agent.py \
  --prompt "security-review-python.md" \
  --tool-mode auto  # This is now the default
```

## How Auto Mode Works

### Phase 1: Prompt Analysis
Before execution, STRAF analyzes the prompt to detect:

1. **Task Type**
   - `code_review`: Security reviews, code analysis
   - `translation`: Language translation tasks
   - `creative`: Brainstorming, design, writing
   - `analysis`: Deep investigation, research
   - `multi_file`: Batch operations on multiple files
   - `orchestration`: Complex workflows with phases
   - `simple_task`: Quick, straightforward tasks

2. **Execution Characteristics**
   - **Creativity requirement**: Does it need creative exploration?
   - **Thinking requirement**: Does it need deep analysis?
   - **Parallelization potential**: Can work be chunked?

3. **Optimal Configuration**
   - **Temperature**: 0.0 (precise) to 1.0 (creative)
   - **Timeout**: 5min to 40min based on complexity
   - **Tool Mode**: minimal/standard/full
   - **Execution Strategy**: direct/sequential/parallel/creative

### Phase 2: Optimized Execution
STRAF applies the optimal configuration:

```
Task: Code Review
├─ Temperature: 0.3 (precise, factual)
├─ Tools: minimal (file_read, file_write, editor only)
├─ Timeout: 1200s (20 minutes)
└─ Mode: direct (well-defined, no exploration needed)

Task: Creative Writing
├─ Temperature: 0.9 (high creativity)
├─ Tools: standard (+ http_request, think)
├─ Timeout: 900s (15 minutes)
└─ Mode: creative (exploration enabled)

Task: Multi-File Batch
├─ Temperature: 0.6 (balanced)
├─ Tools: standard (+ workflow for orchestration)
├─ Timeout: 1800s (30 minutes)
└─ Mode: parallel (can chunk work)
```

## Tool Modes Explained

### `minimal` - File Operations Only
**Tools**: `file_read`, `file_write`

**Best for**:
- Code reviews (precision required)
- Simple file transformations
- Translation tasks
- Fast, focused execution

**Avoids overhead from**: `think`, `memory`, `workflow`, `retrieve`

### `standard` - Analysis + Editing
**Tools**: `file_read`, `file_write`, `editor`, `http_request`

**Best for**:
- Code refactoring
- Documentation updates
- Research with external sources
- General development tasks

**Includes**: Basic editing tools
**Excludes**: Intelligence/planning overhead

### `full` - Complete Capabilities
**Tools**: All tools including `think`, `memory`, `workflow`, `retrieve`, `use_llm`, `graph`

**Best for**:
- Complex orchestration
- Multi-phase workflows
- Research requiring deep analysis
- Tasks needing planning/coordination

**Note**: Intelligence tools add latency but enable sophisticated reasoning

### `auto` - Intelligent Selection (DEFAULT)
STRAF analyzes the prompt and selects the optimal mode automatically.

## Configuration Priority

Settings are applied in this order (highest priority first):

1. **CLI Flags**: Explicit command-line arguments
2. **Environment Variables**: `TEMPERATURE`, `AWS_TIMEOUT`
3. **Auto-Analysis**: Recommendations from prompt analysis
4. **Defaults**: Fallback values

**Example**:
```bash
# CLI flag overrides auto-analysis
python olaf_strands_agent.py \
  --prompt "security-review.md" \
  --tool-mode auto \
  --temperature 0.5  # This overrides auto-detected 0.3
```

## Execution Strategies

### `direct` - Immediate Execution
Well-defined task, execute immediately without meta-planning.

**Indicators**: "simple", "translate", "review code"

### `sequential` - Ordered Steps
Complex task requiring ordered execution.

**Indicators**: "analyze", "investigate", "phase-based"

### `parallel` - Concurrent Execution
Task can be split into independent subtasks.

**Indicators**: "multiple files", "batch", "each file", "parallel"

**Future**: May spawn multiple agents via Strands `workflow` tool

### `creative` - Exploratory Mode
Open-ended task requiring exploration and creativity.

**Indicators**: "brainstorm", "design", "creative", "explore"

## Parallelization Support

For tasks detected as parallelizable:

```yaml
execution_mode: parallel
parallelizable: true
tools: [file_read, file_write, workflow]
```

The `workflow` tool enables orchestration of subtasks.

**Current**: Strands `workflow` tool handles coordination
**Future**: May support spawning multiple STRAF agents for true parallel execution

## Examples

### Security Review (Auto Mode)
```bash
python olaf_strands_agent.py \
  --prompt "security-review-python.md" \
  --aws-profile bedrock
```

**Auto-detected config**:
- Type: `code_review`
- Temperature: `0.3` (precise)
- Tools: `minimal` (no think/memory overhead)
- Timeout: `1200s` (20min)
- Mode: `direct` (well-defined)

### Translation Task
```bash
python olaf_strands_agent.py \
  --prompt "translate-to-french.md"
```

**Auto-detected config**:
- Type: `translation`
- Temperature: `0.5` (accuracy + fluency)
- Tools: `minimal` (file ops only)
- Timeout: `600s` (10min)
- Mode: `direct`

### Multi-File Batch Processing
```bash
python olaf_strands_agent.py \
  --prompt "Process all Python files in src/ for linting fixes"
```

**Auto-detected config**:
- Type: `multi_file`
- Temperature: `0.6` (balanced)
- Tools: `standard` (+ workflow)
- Timeout: `1800s` (30min)
- Mode: `parallel`
- Parallelizable: `true`

## Performance Impact

### Intelligence Tools Overhead

**Benchmark** (from security review test):
- `full` mode with `think` tool: 8+ minutes, timeout
- `minimal` mode: ~3-5 minutes (estimated)

**Overhead sources**:
1. **think**: Meta-cognitive planning adds 20-40s per invocation
2. **memory**: Context storage/retrieval adds 5-10s
3. **workflow**: Task orchestration adds 10-15s

**Recommendation**: Use `minimal`/`standard` for focused tasks, `full` only when needed.

## CLI Reference

```bash
python olaf_strands_agent.py \
  --prompt PROMPT \
  [--context CONTEXT] \
  [--tool-mode {minimal|standard|full|auto}] \
  [--temperature FLOAT] \
  [--timeout SECONDS] \
  [--aws-profile PROFILE] \
  [--output-location PATH]
```

**Flags**:
- `--tool-mode auto`: Analyze prompt and optimize (DEFAULT)
- `--tool-mode minimal`: File operations only
- `--tool-mode standard`: + editor, http_request
- `--tool-mode full`: All tools including intelligence
- `--temperature 0.0-1.0`: Randomness (0=precise, 1=creative)
- `--timeout SECONDS`: Max execution time

## Logging

Auto mode logs the analysis process:

```
2025-11-21 10:30:15 INFO === AUTO MODE: Analyzing prompt for optimal configuration ===
2025-11-21 10:30:15 INFO Detected task type: Code review - precision required
2025-11-21 10:30:15 INFO Execution mode: direct
2025-11-21 10:30:15 INFO Parallelizable: False
2025-11-21 10:30:15 INFO Recommended temperature: 0.3
2025-11-21 10:30:15 INFO Recommended timeout: 1200s
2025-11-21 10:30:15 INFO Recommended tools: ['file_read', 'file_write', 'editor']
2025-11-21 10:30:15 INFO Auto-set temperature: 0.3
2025-11-21 10:30:15 INFO Auto-set timeout: 1200s
2025-11-21 10:30:15 INFO Auto-set tool mode: minimal
```

## Future Enhancements

1. **True Parallel Execution**: Spawn multiple STRAF agents for independent subtasks
2. **Agent Tool**: Use Strands agent spawning if/when available
3. **Learning System**: Track which configs work best for task types
4. **Cost Optimization**: Estimate and minimize token usage based on task
5. **Workflow Templates**: Pre-built orchestration patterns for common scenarios
