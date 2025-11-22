# Workflow Management for Test Augmentation Pipeline

## Overview

The test augmentation pipeline now includes comprehensive workflow management with:

- **Branch Creation**: Automatic branch creation at pipeline start
- **Logging**: Complete pipeline and agent logs
- **Semaphore File**: Review and decision-making tracking
- **Cycle Limits**: Maximum 2 fix cycles per file to prevent infinite loops
- **Work Directory**: Organized structure in `.olaf/work/staging/unit-test-and-fix/`

## Architecture

```
.olaf/work/staging/unit-test-and-fix/
└── <session-id>/
    ├── semaphore.md          # Review and decision file
    ├── logs/
    │   └── pipeline.log      # Complete pipeline execution log
    ├── agent-logs/
    │   ├── validate-<timestamp>.json
    │   ├── augment-<timestamp>.json
    │   └── fix-<timestamp>.json
    └── results/
        ├── calculator-result.json
        └── utils-result.json
```

## Semaphore File

The `semaphore.md` file tracks:

- Session metadata (ID, timestamp, branch name)
- Pipeline configuration
- File processing details (started, completed, cycles)
- Issues and blockers
- Decision checklist for review

### Status Indicators

- 🟡 **IN PROGRESS**: Pipeline running
- 🟢 **COMPLETED SUCCESSFULLY**: All files processed without errors
- 🟡 **PARTIALLY COMPLETED**: Some files succeeded, some failed
- 🔴 **FAILED**: No files completed successfully

## Cycle Limits

**Maximum: 2 cycles per file**

If a file cannot be fixed within 2 cycles:
1. Issue is logged to semaphore.md
2. File is marked as failed
3. Pipeline moves to next file

This prevents:
- Infinite loops on problematic files
- Wasted compute resources
- Pipeline stalling

## Agent Output Enforcement

All agent prompts now include:

```markdown
**⚠️ CRITICAL OUTPUT INSTRUCTION ⚠️**

**YOU MUST ONLY RETURN THE FINAL RESULT. NO EXPLANATIONS. NO COMMENTARY. NO SUMMARIES.**

Return ONLY the complete code/JSON. Nothing else.
```

This ensures:
- Clean, parseable output
- No manual cleanup needed
- Consistent agent behavior

## Usage

### Basic Usage

```bash
# Auto-detect language and run pipeline
python risk_based_test_pipeline.py

# Specify language
python risk_based_test_pipeline.py --language typescript

# Custom session ID
python risk_based_test_pipeline.py --session-id my-feature-123

# Non-interactive mode
python risk_based_test_pipeline.py --no-interactive
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `repo_path` | Repository path | Current directory |
| `--language` | Language (auto, python, typescript, javascript) | auto |
| `--coverage-threshold` | Coverage threshold % | 80.0 |
| `--max-files` | Max files to process | 5 |
| `--no-interactive` | Disable user prompts | False |
| `--skip-branch` | Skip branch creation | False |
| `--session-id` | Custom session ID | Timestamp |

## Workflow Steps

1. **Initialize Workflow**
   - Create session directory
   - Initialize semaphore file
   - Setup logging

2. **Create Branch**
   - Branch name: `test-augmentation-<session-id>`
   - Skip if `--skip-branch` flag set

3. **Risk Analysis**
   - Hotspot analysis (complexity + modifications)
   - Bug-prone file detection
   - Coverage filtering

4. **Process Each File** (max 2 cycles)
   - Validate tests
   - Cleanup conflicts
   - Augment coverage
   - Fix bugs (optional)
   - Log results

5. **Finalize**
   - Update semaphore with final stats
   - Display review instructions
   - Log completion

## Review Process

After pipeline completes:

1. **Check semaphore file**
   ```bash
   cat .olaf/work/staging/unit-test-and-fix/<session-id>/semaphore.md
   ```

2. **Review status indicators**
   - ✅ Success: File completed
   - ❌ Failed: File encountered errors
   - 🔄 In Progress: Should not appear in final

3. **Check logs**
   ```bash
   # Pipeline log
   cat .olaf/work/staging/unit-test-and-fix/<session-id>/logs/pipeline.log
   
   # Agent logs
   ls .olaf/work/staging/unit-test-and-fix/<session-id>/agent-logs/
   ```

4. **Review results**
   ```bash
   # Individual file results
   ls .olaf/work/staging/unit-test-and-fix/<session-id>/results/
   ```

5. **Make decision**
   - **Merge**: If successful or acceptable partial success
   - **Cherry-pick**: If only some changes are good
   - **Discard**: If failed or issues too severe

## Issue Types

The semaphore file tracks these issue types:

- `CYCLE_LIMIT`: Exceeded 2 cycles
- `TEST_CONFLICT`: Conflicting tests detected
- `BUILD_ERROR`: Code doesn't compile
- `RUNTIME_ERROR`: Tests fail to run
- `AGENT_ERROR`: Agent invocation failed

## Logging

### Pipeline Log (`logs/pipeline.log`)

Captures:
- Workflow initialization
- Risk analysis steps
- File processing start/end
- Cycle tracking
- Error messages
- Completion stats

### Agent Logs (`agent-logs/*.json`)

Each agent invocation logged with:
- Agent name
- Timestamp
- Prompt file used
- Context provided
- Result (truncated to 5000 chars)
- Current file being processed

## Best Practices

1. **Always review semaphore** before merging
2. **Check failed files** for patterns
3. **Limit max-files** for large repos (start with 3-5)
4. **Use custom session-id** for feature branches
5. **Keep logs** for debugging and improvement

## Troubleshooting

### Pipeline doesn't create branch

- Check if in git repository: `git status`
- Verify branch doesn't already exist
- Check semaphore for error message

### Cycle limit reached for all files

- Files may have complex bugs
- Review agent logs to see what's failing
- Consider manual intervention

### Agent returns commentary instead of code

- Check agent prompts have CRITICAL OUTPUT INSTRUCTION
- Verify agent is using correct prompt file
- Review agent logs for actual output

## Examples

### Successful Run

```
╔==========================================================╗
║          Risk-Based Test Augmentation Pipeline          ║
╚==========================================================╝
✓ Detected language: TypeScript
✓ Created and checked out branch: test-augmentation-20251121-140530

Processing file 1/3: src/calculator.ts
Cycle 1/2
✓ Tests generated
✓ All tests pass

Processing file 2/3: src/utils.ts
Cycle 1/2
⚠ Bugs found
Cycle 2/2
✓ Bugs fixed
✓ All tests pass

Processing file 3/3: src/api.ts
Cycle 1/2
✓ Tests generated
✓ All tests pass

WORKFLOW COMPLETE
📋 Review semaphore file: .olaf/work/staging/unit-test-and-fix/20251121-140530/semaphore.md
📁 Work directory: .olaf/work/staging/unit-test-and-fix/20251121-140530
🌿 Branch: test-augmentation-20251121-140530
```

### Partial Success

```
Processing file 1/2: src/calculator.ts
✓ Success

Processing file 2/2: src/complex-logic.ts
Cycle 1/2
⚠ Bugs found
Cycle 2/2
⚠ Still failing
❌ Exceeded max cycles (2)

WORKFLOW COMPLETE
Status: 🟡 PARTIALLY COMPLETED
Review semaphore for details
```

## Migration Notes

### From Old Pipeline

The old pipeline:
- ❌ No branch management
- ❌ No logging
- ❌ No cycle limits
- ❌ Manual review required

The new pipeline:
- ✅ Automatic branch creation
- ✅ Complete logging
- ✅ Cycle limits (2 max)
- ✅ Semaphore file for review

### Breaking Changes

None - old CLI arguments still work.

New additions:
- `--session-id`: Custom session ID
- `--skip-branch`: Skip branch creation

## Future Enhancements

- [ ] Parallel file processing
- [ ] Configurable cycle limits
- [ ] Email notifications on completion
- [ ] Integration with CI/CD
- [ ] Automatic PR creation
- [ ] Coverage diff reporting
