# STRAF Agent Work Session Notes
**Date**: November 21, 2025  
**Session**: Intelligent Execution & Code Analysis Tools

## Summary

Implemented two major enhancements to STRAF:
1. **Intelligent two-phase execution** with auto mode
2. **Code analysis tools** for handling large files

## What Was Completed

### 1. Intelligent Execution System ✅

**Lazy Agent Initialization**
- Changed `__init__` to NOT create agent immediately
- Agent created in `execute_prompt()` AFTER prompt analysis
- Allows auto mode to analyze prompt first, then configure optimally

**Auto Mode Implementation**
- Default mode is now `--tool-mode auto`
- Analyzes prompt to detect task type:
  - `code_review` → minimal tools, temp=0.3, timeout=1200s
  - `translation` → minimal tools, temp=0.5, timeout=600s
  - `creative` → standard tools + think, temp=0.9, timeout=900s
  - `multi_file` → standard tools + workflow, temp=0.6, timeout=1800s
  - `orchestration` → workflow tools, temp=0.7, timeout=2400s
- Automatically sets temperature, timeout, tool_mode
- CLI flags override auto-detection

**Files Modified**:
- `.olaf/core/agentic/straf/olaf_strands_agent.py`
  - Added `analyze_prompt_requirements()` method to OLAFStrandsAgent class
  - Changed `__init__`: `self.agent = None` (lazy init)
  - Updated `execute_prompt()`: analyze prompt if auto mode, then create agent
  - Updated `_create_agent()`: safeguard against auto mode leaking through
  - Changed CLI default: `--tool-mode auto`

**Files Created**:
- `.olaf/core/agentic/straf/INTELLIGENT-EXECUTION.md` - Full documentation

### 2. Code Analysis Tools ✅ (Partial)

**Purpose**: Handle large code files (>500 lines) without encoding errors or timeouts

**Approach**:
1. `analyze_code_structure(file_path)` → Get map of classes/functions
2. `read_code_symbol(file_path, symbol_name, symbol_type)` → Read specific class/method
3. `read_code_lines(file_path, line_start, line_end, context)` → Read line range

**Implementation**: 
- Uses Python AST for parsing (Python files)
- Regex fallback for other languages (Java, C#, JS, TS, Go)
- Handles encoding issues (UTF-8 with cp1252 fallback)

**Files Created**:
- `.olaf/core/agentic/straf/code_analysis_tools.py`
  - `CodeStructureAnalyzer` class
  - Three module-level functions (Strands tool format)

**Integration Attempted**:
- Added to `olaf_strands_agent.py` `_create_agent()` method
- Tools show as "unrecognized tool specification" in Strands
- Agent doesn't use them, falls back to Python execution

### 3. UTF-8 Encoding Fixes ✅

**Windows Subprocess Encoding**
- Fixed `windows_execution_tools.py`:
  - Added `encoding='utf-8'` to all `subprocess.run()` calls
  - Prevents cp1252 codec errors when reading subprocess output

**Outcome File BOM Processing**
- Added cp1252 fallback when reading files before adding UTF-8 BOM
- Handles files that might be in mixed encodings

**Files Modified**:
- `.olaf/core/agentic/straf/windows_execution_tools.py`
- `.olaf/core/agentic/straf/olaf_strands_agent.py` (BOM processing)

### 4. Security Review Prompt Updates ✅

**Improvements**:
- Added instructions to use code analysis tools for large files
- Explicitly forbid creating multiple files/summaries
- Single output file: `{output_dir}/security-review.md`
- No executive summaries, conclusions, or next steps
- Just findings organized by severity

**Files Modified**:
- `.olaf/core/agentic/straf/prompts/security-review-python.md`

## Current Issues

### Issue #1: Code Analysis Tools Not Recognized by Strands ❌

**Problem**: 
```
tool=<<function analyze_code_structure at 0x...>> | unrecognized tool specification
```

**Root Cause**: Tools not matching Strands' expected format

**What We Tried**:
1. ✗ Creating tools as plain functions
2. ✗ Wrapping in `create_code_analysis_tool()` factory
3. ✗ Module-level functions without console parameter
4. ✗ Module-level functions WITH console parameter (current state)

**What We Learned**:
- Built-in Strands tools are modules (e.g., `strands_tools.file_read`)
- They have functions like `read_file_lines(console, path, ...)`
- First parameter is always `console`
- Tools are imported as: `from strands_tools import file_read`

**Next Steps to Try**:
1. Check if there's a `@tool` decorator in strands_tools
2. Look at strands_tools source to understand exact pattern
3. Consider using strands_tools.file_read directly with custom wrapper
4. Or abandon custom tools and guide LLM to use Python execution better

### Issue #2: Agent Still Hits Encoding Errors ❌

**Problem**:
```
UnicodeDecodeError: 'charmap' codec can't decode byte 0x9d in position 2162
```

**Where**: When agent uses Python code executor to read file chunks

**Status**: 
- ✅ Fixed subprocess.run() encoding in windows_execution_tools.py
- ❌ Still happens because error is in subprocess.py's internal _readerthread
- The thread reads stdout/stderr pipes with default encoding (cp1252 on Windows)

**Root Cause**: 
`subprocess.run()` with `encoding='utf-8'` only affects explicit text decoding, NOT the internal pipe reading threads.

**Possible Solutions**:
1. Set `PYTHONIOENCODING=utf-8` environment variable before spawning subprocesses
2. Patch code_interpreter tool to force UTF-8
3. Wrapper around Python execution that handles encoding
4. Just avoid reading the entire file - use proper code analysis tools

### Issue #3: Agent Creates Unwanted Files ⚠️

**Status**: Improved but may still occur

**What Was Done**:
- Updated prompt to explicitly forbid multiple files
- Clear instructions: ONE file only (`security-review.md`)
- Removed examples of creating summaries/executive reports

**To Monitor**: 
- Does it still create extra files?
- Does it follow the single-file instruction?

## Test Results

### Auto Mode Detection ✅
```bash
python olaf_strands_agent.py --prompt "security-review-python.md" --tool-mode auto
```

**Output**:
```
=== AUTO MODE: Analyzing prompt for optimal configuration ===
Detected task type: Code review - precision required
Execution mode: direct
Parallelizable: False
Recommended temperature: 0.3
Recommended timeout: 1200s
Recommended tools: ['file_read', 'file_write', 'editor']
Auto-set temperature: 0.3
Auto-set tool mode: minimal
```
✅ **WORKS PERFECTLY**

### Lazy Agent Initialization ✅
```
Creating agent with tool mode: minimal
Tool mode: MINIMAL - file read/write only
Loaded 2 tools for minimal mode
```
✅ **Agent created AFTER analysis, not at init**

### Code Analysis Tools ❌
```
Added code analysis tools (structure, symbol, lines)
tool=<<function analyze_code_structure...>> | unrecognized tool specification
```
❌ **Tools added but not recognized by Strands**

### Security Review Execution ⏸️
**Status**: Started but hit encoding errors

**What Happened**:
1. Agent tried to read large file (1459 lines)
2. Hit encoding issues with file_read
3. Fell back to Python execution
4. Created temp file and tried to read in chunks
5. Hit subprocess encoding error (cp1252 can't decode byte 0x9d)
6. Looped trying different approaches

**Needs**: Working code analysis tools OR better encoding handling

## Architecture Diagrams

### Intelligent Execution Flow
```
User Command
    ↓
main() - Parse CLI args
    ↓
Create OLAFStrandsAgent(tool_mode='auto')
    ↓
execute_prompt()
    ↓
Load prompt file
    ↓
[AUTO MODE ANALYSIS]
    ↓
analyze_prompt_requirements(prompt_text)
    ├── Detect task type (code_review, translation, etc.)
    ├── Detect characteristics (creative, parallel, thinking)
    ├── Return optimal config (temp, tools, timeout)
    ↓
Apply recommended settings
    ├── self.temperature = 0.3
    ├── self.tool_mode = 'minimal'
    └── self.config.aws_config['timeout_seconds'] = 1200
    ↓
Create agent with optimized settings
    ↓
self.agent = self._create_agent()
    ├── [minimal mode]
    ├── tools = [file_read, file_write]
    └── NO think, memory, workflow, etc.
    ↓
Execute with Strands agent
    ↓
Post-process outcome files (add UTF-8 BOM)
```

### Code Analysis Tools (Intended Flow)
```
Security Review Prompt
    ↓
Agent reads prompt: "Use analyze_code_structure for large files"
    ↓
Agent calls: analyze_code_structure("olaf_strands_agent.py")
    ↓
Returns:
    Classes (3):
        - StrandsConfig (lines 46-122)
        - OLAFStrandsAgent (lines 192-850)
        - [others]
    Functions (15):
        - setup_logging
        - resolve_olaf_paths
        - [others]
    ↓
Agent identifies security-relevant symbols:
    - execute_prompt (AWS credentials)
    - _create_agent (tool security)
    - main (input validation)
    ↓
Agent calls: read_code_symbol("file.py", "execute_prompt", "function")
    ↓
Returns:
    Lines 850-1050 with context
    Just the execute_prompt function
    ↓
Agent analyzes that specific code
    ↓
Repeats for other symbols
    ↓
Writes findings to security-review.md
```

## Code Locations

### Key Files
```
.olaf/core/agentic/straf/
├── olaf_strands_agent.py          # Main agent (1455 lines)
├── code_analysis_tools.py          # NEW: Code structure analysis
├── windows_execution_tools.py      # Fixed: UTF-8 encoding
├── INTELLIGENT-EXECUTION.md        # NEW: Documentation
├── STRAF-WORK-SESSION-NOTES.md    # THIS FILE
└── prompts/
    └── security-review-python.md   # Updated: Large file handling
```

### Key Code Sections

**olaf_strands_agent.py**:
- Lines 192-201: `__init__` with lazy agent creation
- Lines 203-332: `analyze_prompt_requirements()` method
- Lines 375-520: `_create_agent()` with tool mode handling
- Lines 850-1050: `execute_prompt()` with auto mode analysis
- Lines 1430-1445: UTF-8 BOM post-processing
- Lines 1167-1169: CLI argument for `--tool-mode auto`

**code_analysis_tools.py**:
- Lines 1-500: Complete implementation
- Lines 330-370: `analyze_code_structure()` function
- Lines 372-405: `read_code_symbol()` function
- Lines 407-435: `read_code_lines()` function

## Configuration Reference

### CLI Flags
```bash
--tool-mode {minimal|standard|full|auto}  # Default: auto
--temperature 0.0-1.0                     # Override auto-detection
--timeout SECONDS                         # Override auto-detection
--aws-profile PROFILE                     # AWS credentials profile
--prompt PATH                             # Prompt file path
--context TEXT                            # Additional context
--output-location PATH                    # Output file location
```

### Tool Modes
- **minimal**: file_read, file_write only (fastest)
- **standard**: + editor, http_request (balanced)
- **full**: + think, memory, workflow, retrieve, use_llm, graph (complete)
- **auto**: Analyze prompt and choose optimal mode (RECOMMENDED)

### Task Type Detection
```python
'code_review': ['security review', 'code review', 'analyze code', 'vulnerabilities']
'translation': ['translate', 'translation', 'french', 'spanish', 'german']
'creative': ['write', 'create', 'generate', 'design', 'brainstorm']
'multi_file': ['multiple files', 'all files', 'each file', 'batch']
'orchestration': ['workflow', 'orchestrate', 'coordinate', 'phase']
```

## Next Session Tasks

### Priority 1: Fix Code Analysis Tools ⚠️ CRITICAL
**Goal**: Make code analysis tools work with Strands

**Options**:
1. **Study Strands internals**
   - Find strands_tools source code
   - Understand exact tool registration pattern
   - Replicate for our tools

2. **Alternative: Use existing tools better**
   - Guide LLM to use file_read with line ranges
   - Provide chunking strategy in prompt
   - Accept some limitations

3. **Alternative: External preprocessing**
   - Run code analysis BEFORE agent execution
   - Pass structure map as context
   - Simpler but less dynamic

**Files to Check**:
- `strands_tools/file_read.py` - Source code
- `strands/agent/agent.py` - Tool registration
- `strands/tools/` - Tool framework

### Priority 2: Test Security Review End-to-End
**Goal**: Complete successful security review of olaf_strands_agent.py

**Prerequisites**:
- Code analysis tools working OR encoding issues fully resolved

**Test Command**:
```bash
python .olaf\core\agentic\straf\olaf_strands_agent.py \
  --prompt ".olaf\core\agentic\straf\prompts\security-review-python.md" \
  --context "Security review of STRAF agent code" \
  --aws-profile bedrock \
  --tool-mode auto
```

**Success Criteria**:
- ✅ Auto mode detects code_review
- ✅ Sets minimal tools, temp=0.3, timeout=1200s
- ✅ Reads large file without errors
- ✅ Creates ONLY security-review.md
- ✅ No extra files or summaries
- ✅ Findings organized by severity
- ✅ Completes within timeout

### Priority 3: Documentation
**Goal**: Create user-facing documentation

**Files to Create**:
1. `.olaf/core/agentic/straf/README-AUTO-MODE.md`
   - Quick start guide
   - CLI examples
   - Task type reference

2. `.olaf/core/agentic/straf/README-CODE-ANALYSIS.md`
   - How to use code analysis tools
   - Examples for different languages
   - Troubleshooting

3. Update `.olaf/core/agentic/straf/README.md`
   - Add auto mode section
   - Link to detailed docs

### Priority 4: Additional Features (Future)
- [ ] Workflow orchestration for multi-file tasks
- [ ] Parallel execution with multiple agents
- [ ] Learning system (track which configs work best)
- [ ] Cost optimization (estimate token usage)
- [ ] Support for more languages (Ruby, PHP, Kotlin)

## Troubleshooting Guide

### Issue: "unrecognized tool specification"
**Symptom**: Tools added but not used by agent
**Check**: Tool function signature and format
**Solution**: Match Strands' exact tool pattern

### Issue: UnicodeDecodeError in subprocess
**Symptom**: `'charmap' codec can't decode byte 0x9d`
**Check**: Windows locale and Python version
**Solutions**:
1. Add `encoding='utf-8'` to subprocess.run()
2. Set PYTHONIOENCODING=utf-8 env var
3. Use code analysis tools instead of subprocess

### Issue: Agent creates too many files
**Symptom**: Multiple output files, summaries, reports
**Check**: Prompt instructions
**Solution**: Emphasize "ONE FILE ONLY" in prompt

### Issue: Timeout during large file analysis
**Symptom**: Execution exceeds 15-20 minutes
**Check**: Tool mode (full mode has overhead)
**Solution**: Use minimal mode or increase timeout

### Issue: Agent doesn't use auto mode
**Symptom**: Still using standard or full tools
**Check**: CLI argument parsing
**Solution**: Verify --tool-mode auto is passed

## Performance Benchmarks

### Auto Mode Analysis
- **Time**: <0.1s (negligible)
- **Benefit**: Optimal config selection
- **Overhead**: None (runs before agent creation)

### Tool Mode Comparison (Estimated)
- **minimal**: 3-5 min for code review
- **standard**: 5-10 min (editor overhead)
- **full**: 8-15+ min (think tool overhead: 20-40s per call)

### File Reading Performance
- **Small files (<100 lines)**: file_read works fine
- **Medium files (100-500 lines)**: file_read starts to struggle
- **Large files (>500 lines)**: NEEDS code analysis tools or chunking

## Environment Info

### System
- OS: Windows
- Python: 3.13
- Shell: PowerShell 5.1
- Encoding: UTF-8 with BOM (after post-processing)

### Dependencies
- strands-agents
- strands-tools
- boto3 (AWS Bedrock)
- AWS CLI configured with 'bedrock' profile

### AWS Bedrock
- Model: `global.anthropic.claude-sonnet-4-5-20250929-v1:0`
- Max Input: 200K tokens
- Max Output: 64K tokens
- Temperature: 0.3-0.9 (auto-configured)
- Timeout: 900-2400s (auto-configured)

## Git Status

### Branch: pascal-recovery

### Modified Files
```
.olaf/core/agentic/straf/olaf_strands_agent.py
.olaf/core/agentic/straf/windows_execution_tools.py
.olaf/core/agentic/straf/prompts/security-review-python.md
```

### New Files
```
.olaf/core/agentic/straf/code_analysis_tools.py
.olaf/core/agentic/straf/INTELLIGENT-EXECUTION.md
.olaf/core/agentic/straf/STRAF-WORK-SESSION-NOTES.md
```

### Suggested Commit Message
```
feat(straf): intelligent execution with auto mode and code analysis tools

- Implemented lazy agent initialization with prompt analysis
- Added auto mode: detects task type and optimizes config automatically
- Created code analysis tools for handling large files (AST-based)
- Fixed UTF-8 encoding in Windows subprocess execution
- Updated security review prompt for single-file output
- Default tool mode is now 'auto' for intelligent configuration

Known Issues:
- Code analysis tools not recognized by Strands (needs investigation)
- Agent still hits encoding errors when reading large files via subprocess
- Workaround: Use minimal tool mode to reduce complexity

Related: #STRAF-001
```

## Session Reflections

### What Worked Well
- Lazy initialization pattern clean and effective
- Auto mode detection accurate and useful
- Temperature/timeout recommendations sensible
- UTF-8 encoding fixes in subprocess.run()

### What Didn't Work
- Code analysis tools not recognized by Strands
- Agent doesn't follow tool usage hints in prompt
- Subprocess encoding still problematic in pipe threads
- LLM creates unnecessary temp files

### Lessons Learned
- Strands tool integration requires specific pattern (not yet discovered)
- Windows encoding is complex (subprocess, pipes, terminals all different)
- LLM needs VERY explicit instructions to avoid creating extra files
- Auto mode analysis is cheap and effective (should be default)

### Open Questions
1. What exact format does Strands expect for custom tools?
2. Can we force UTF-8 in subprocess pipe threads?
3. Should we abandon custom tools and use different approach?
4. Is there a way to validate tools before agent creation?

---

## Quick Reference Commands

### Test Auto Mode
```powershell
python .olaf\core\agentic\straf\olaf_strands_agent.py `
  --prompt "prompts\security-review-python.md" `
  --tool-mode auto `
  --aws-profile bedrock
```

### Test Specific Tool Mode
```powershell
python .olaf\core\agentic\straf\olaf_strands_agent.py `
  --prompt "prompts\security-review-python.md" `
  --tool-mode minimal `
  --temperature 0.3 `
  --timeout 1200 `
  --aws-profile bedrock
```

### Check Code Analysis Tools
```powershell
cd .olaf\core\agentic\straf
python -c "from code_analysis_tools import CodeStructureAnalyzer; a = CodeStructureAnalyzer('olaf_strands_agent.py'); r = a.analyze(); print(f\"Classes: {r['structure']['summary']['class_count']}, Functions: {r['structure']['summary']['function_count']}\")"
```

### View Strands Tool Pattern
```powershell
python -c "import strands_tools.file_read; import inspect; print(inspect.getsource(strands_tools.file_read.read_file_lines)[:500])"
```

---

**END OF SESSION NOTES**

Resume with: "Continue STRAF work from session notes"
