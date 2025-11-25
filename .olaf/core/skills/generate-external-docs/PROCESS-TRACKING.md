# Documentation Generation Process Tracking

## Overview

The generate-external-docs skill includes an automatic process tracking system that registers and monitors spawned documentation generation processes.

## Process Registry

**Location**: `.olaf/core/work/straf-locks/doc-generation-processes.json`

**Format**:
```json
{
  "processes": [
    {
      "id": "ee1f178e-db12-4fec-b344-a6c7fc6d283c",
      "name": "doc-gen-olaf",
      "root": "C:\\path\\to\\analysis\\root",
      "output": "C:\\path\\to\\output",
      "status": "running",
      "started_at": "2025-11-25T09:34:04.499340",
      "pid": null,
      "log_file": "C:\\path\\to\\output\\generation.log"
    }
  ]
}
```

## Process Naming

Processes are automatically named based on the analysis root folder:

- Root: `.olaf/core/scripts/olaf` → Name: `doc-gen-olaf`
- Root: `src/services` → Name: `doc-gen-services`
- Root: `/full/path/to/myproject` → Name: `doc-gen-myproject`

## Process Status

| Status | Description | Detection |
|--------|-------------|-----------|
| `running` | Process is active | Initial state when spawned |
| `completed` | Process finished successfully | Log contains `[OK] External documentation generated successfully!` |
| `failed` | Process encountered errors | Log contains `ERROR` or `FAILED` |

## Checking Process Status

### Command Line
```bash
# Check all processes
python .olaf/core/skills/generate-external-docs/tools/check-doc-processes.py

# JSON output
python .olaf/core/skills/generate-external-docs/tools/check-doc-processes.py --json

# Specific workspace
python .olaf/core/skills/generate-external-docs/tools/check-doc-processes.py --workspace /path/to/workspace
```

### Example Output
```
====================================================================================================
DOCUMENTATION GENERATION PROCESSES
====================================================================================================

1. 🔄 doc-gen-olaf
   ID: ee1f178e-db12-4fec-b344-a6c7fc6d283c
   Status: RUNNING
   Root: C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\core\scripts\olaf
   Output: C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\data\product\kb\test-tracking
   Started: 2025-11-25T09:34:04.499340
   Log: C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\data\product\kb\test-tracking\generation.log [✓]

2. ✅ doc-gen-vscode-extension
   ID: a1b2c3d4-e5f6-7890-abcd-ef1234567890
   Status: COMPLETED
   Root: C:\Users\ppaccaud\coderepos\genai.olaf\vscode-extension
   Output: C:\Users\ppaccaud\coderepos\genai.olaf\.olaf\data\product\kb\genai.olaf\vscode-extension
   Started: 2025-11-25T09:00:00.123456
   Completed: 2025-11-25T09:05:32.789012
   Log: C:\...\generation.log [✓]

----------------------------------------------------------------------------------------------------
Summary: 2 total | 1 running | 1 completed | 0 failed
----------------------------------------------------------------------------------------------------
```

## Monitoring Progress

### Real-time Log Tail
```powershell
# Windows PowerShell
Get-Content <output_folder>\generation.log -Tail 20 -Wait

# Unix/Linux/macOS
tail -f <output_folder>/generation.log
```

### Check Completion
```powershell
# Check for completion marker
Get-Content <output_folder>\generation.log | Select-String "\[OK\]"

# Check for validation report (only exists when complete)
Test-Path <output_folder>\VALIDATION_REPORT.md
```

## Process Lifecycle

1. **Spawn**: User invokes skill → `spawn-doc-generator.py` executes
2. **Register**: Process entry created in registry with UUID and name
3. **Execute**: Background process runs straf-cli doc-external
4. **Monitor**: User can check status via `check-doc-processes.py`
5. **Complete**: Log shows `[OK]` marker
6. **Update**: Status checker updates registry to `completed`

## Completion Detection

The status checker (`check-doc-processes.py`) automatically detects completion by:

1. Reading last 50 lines of log file
2. Searching for completion markers:
   - Success: `[OK] External documentation generated successfully!`
   - Failure: `ERROR` or `FAILED` keywords
3. Updating process status in registry
4. Adding `completed_at` timestamp

## Files Created

| File | Purpose |
|------|---------|
| `.olaf/core/work/straf-locks/doc-generation-processes.json` | Process registry |
| `<output>/generation.log` | Process execution log |
| `<output>/run_generation.bat` | Windows batch file for spawning |
| `<output>/VALIDATION_REPORT.md` | Quality validation (created on completion) |
| `<output>/content/*.md` | Generated documentation files |
| `<output>/mkdocs.yml` | MkDocs configuration |

## Best Practices

1. **Check status before spawning**: Avoid duplicate processes for same root
2. **Monitor logs regularly**: Use tail command for active processes
3. **Clean old entries**: Periodically review and archive completed processes
4. **Use process names**: Descriptive names help identify processes quickly
5. **Check registry location**: Ensure `.olaf/core/work/straf-locks/` exists and is writable

## Troubleshooting

### Registry file missing
The directory is created automatically on first spawn. If missing, check:
- Workspace path is correct
- Write permissions on `.olaf/core/work/` directory

### Process stuck in "running"
1. Check if log file exists: `Test-Path <output>/generation.log`
2. Check last log entry: `Get-Content <output>/generation.log -Tail 5`
3. Manually update status if process actually completed
4. Check for Python process: `Get-Process python`

### Status not updating
Run `check-doc-processes.py` to trigger status update. It automatically:
- Reads log files
- Detects completion markers
- Updates registry

## Integration with OLAF Skills

The process tracking system is automatically used when invoking:

```
olaf generate external docs [from <root>] [to <output>]
```

The skill prompt automatically:
1. Calls spawn wrapper with tracking enabled
2. Displays process ID and name
3. Shows registry location
4. Provides status check command
