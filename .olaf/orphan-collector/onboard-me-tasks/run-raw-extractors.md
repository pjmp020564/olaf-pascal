---
task_id: "run-raw-extractors"
task_name: "Run repository analysis extractors"
dependencies: ["repo_path", "depth_mode"]
---

# Task: Run Repository Analysis Extractors

## ⚠️ DEPRECATION WARNING

**CRITICAL**: This task is OPTIONAL and often FAILS. Extractors output markdown reports instead of JSON.

**Recommended Approach**: Skip this task. Use agent functions (`file_search`, `grep_search`, `read_file`) directly in downstream tasks (see `index-structure.md` for examples).

If you still want to run extractors for supplemental data, proceed below. Expect 60% failure rate.

## Input Context
**Required Context Variables**: 
- `repo_path`: Repository path
- `depth_mode`: Onboarding depth level
- `timestamp`: Session timestamp

**Required Files**: Repository files
**Required Tools**: Python scripts in `raw-extractors/` directory

## Task Instructions

### 1. Create Staging Directory for Analysis Data

Create output directory for JSON data:
```
.olaf/work/staging/onboard-data/{timestamp}/
```

Store path in `analysis_data_dir`.

### 2. Run Core Extractors (All Modes) - EXPECT FAILURES

Execute these scripts for ALL depth modes (quick, standard, deep):

#### A. Code Statistics Extractor (⚠️ OFTEN FAILS)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-code-statistics.py {repo_path}
```
- **Expected**: Language distribution, LOC counts, project type detection
- **Reality**: Often outputs markdown to separate file, leaves empty JSON
- Save JSON output to: `{analysis_data_dir}/code-statistics.json`
- **Fallback**: Use `file_search` and `grep_search` in `index-structure.md` task instead

#### B. CI/CD Configuration Detector (✅ Usually Works)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-cicd-configs.py {repo_path}
```
- Outputs: CI/CD platforms, Docker configs, build systems
- Save JSON output to: `{analysis_data_dir}/cicd-configs.json`

#### C. Project Structure Analyzer (⚠️ OFTEN FAILS)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-project-structure.py {repo_path}
```
- **Expected**: Directory tree, file counts, structural patterns
- **Reality**: Often outputs markdown to separate file, leaves empty JSON
- Save JSON output to: `{analysis_data_dir}/project-structure.json`
- **Fallback**: Use `list_dir` and categorization in `index-structure.md` task instead

#### D. Repository Metrics Calculator (⚠️ OFTEN FAILS)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-repo-metrics.py {repo_path}
```
- **Expected**: Total LOC, file sizes, repository statistics
- **Reality**: Often outputs markdown to separate file, leaves empty JSON
- Save JSON output to: `{analysis_data_dir}/repo-metrics.json`
- **Fallback**: Calculate metrics in subsequent tasks using agent functions

#### E. Test Inventory Analyzer (✅ Usually Works)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-test-inventory.py {repo_path}
```
- Outputs: Test frameworks, test files, coverage setup
- Save JSON output to: `{analysis_data_dir}/test-inventory.json`

### 3. Run Extended Extractors (Standard & Deep Modes Only) - EXPECT FAILURES

Execute ONLY if `depth_mode` is "standard" or "deep":

#### F. Documentation Inventory (⚠️ OFTEN FAILS)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-documentation-inventory.py {repo_path}
```
- **Expected**: Documentation files, README analysis
- **Reality**: Often outputs markdown to separate file
- **Fallback**: Use `file_search` for **/*.md files
- Save JSON output to: `{analysis_data_dir}/documentation-inventory.json`

#### G. Dependency Graph (⚠️ OFTEN FAILS)
```bash
python .olaf/core/skills/onboard-me/tools/raw-extractors/extract-dependency-graph.py {repo_path}
```
- **Expected**: Module dependencies, import relationships
- **Reality**: Often outputs markdown to separate file
- **Fallback**: Use `grep_search` for import statements
- Save JSON output to: `{analysis_data_dir}/dependency-graph.json`

### 4. Validate Outputs (EXPECT 60% FAILURE RATE)

For each script executed:
- Check if JSON file was created AND is not empty
- Verify JSON is valid (can be parsed) AND contains data (not just {})
- **IMPORTANT**: Empty JSON files mean the script wrote markdown elsewhere - this is NORMAL
- Log any extraction errors (expected for most extractors)
- Store list of successful extractions in `completed_extractors`
- **DO NOT FAIL THE TASK** if extractors fail - downstream tasks have fallbacks

### 5. Create Extraction Summary

Store metadata about the extraction:
```json
{
  "timestamp": "{timestamp}",
  "repo_path": "{repo_path}",
  "depth_mode": "{depth_mode}",
  "extractors_run": ["code-statistics", "cicd-configs", ...],
  "extractors_succeeded": ["code-statistics", "cicd-configs", ...],
  "extractors_failed": [],
  "data_directory": "{analysis_data_dir}"
}
```

Save to: `{analysis_data_dir}/extraction-summary.json`

## Output Requirements

**Context Variables Created**:
- `analysis_data_dir`: Path to directory containing JSON outputs (created even if empty)
- `completed_extractors`: List of successful extractor names (typically 2-3 out of 7)
- `failed_extractors`: List of failed extractor names (typically 4-5 out of 7 - EXPECTED)
- `extraction_summary_path`: Path to extraction-summary.json
- `task_status.run-raw-extractors`: "completed" (even with failures)

**Files Created**: 
- JSON files in `.olaf/work/staging/onboard-data/{timestamp}/` (many may be empty)
- **Likely to succeed**: cicd-configs.json, test-inventory.json
- **Likely to fail**: code-statistics.json, project-structure.json, repo-metrics.json, documentation-inventory.json, dependency-graph.json

**Context Passed**: 
- JSON data files for consumption by subsequent tasks
- **CRITICAL**: Downstream tasks MUST have fallback logic using agent functions

## Success Criteria (RELAXED)
- Staging directory created ✅ REQUIRED
- Core extractors (A-E) executed (not necessarily successfully) ✅ REQUIRED
- At least 1-2 JSON outputs contain data ✅ REQUIRED
- Extraction summary created ✅ REQUIRED
- Context variables populated ✅ REQUIRED
- **NOT REQUIRED**: All extractors succeed (60% failure is normal)

## Error Handling
- **CRITICAL**: If a script fails or produces empty JSON, log it but DO NOT fail the task
- Continue with all remaining scripts
- Downstream tasks have agent function fallbacks for missing data
- Mark script as failed in `failed_extractors` list
- Subsequent tasks should gracefully handle missing JSON data
- Do NOT abort entire onboarding if one extractor fails
