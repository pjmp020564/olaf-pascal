---
name: augment-code-unit-test
description: Iteratively improve unit test coverage by analyzing code complexity and enhancing tests for the most complex modules
tags: [iterative, unit-testing, code-analysis, complexity, coverage]
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

You MUST also load and apply the **Universal Coding Standards** in
Evolution/Refactoring Mode:
- Read `[id:practices_dir]standards/universal-coding-standards.md`.
- Treat existing public APIs and observable behavior as **frozen**: unit
  tests MUST characterize and protect current behavior, not change it.
- Focus this skill on increasing coverage and improving test quality around
  current behavior; any proposals for API or behavior changes must be clearly
  called out and separated from the augmentation work.

## Time Retrieval
Get current timestamp using appropriate command in background terminal, then read output:
- **PowerShell**: `Get-Date -Format "yyyyMMdd-HHmm"`
- **Bash**: `date +%Y%m%d-%H%M`

## Input Parameters
You MUST request these parameters if not provided by the user:
- **core_dir**: string - Directory containing the codebase to analyze (REQUIRED)
- **coverage_target**: number - Target coverage percentage (OPTIONAL, default: 55)
- **max_iterations**: number - Maximum number of iterations (OPTIONAL, default: 10)

Framework-provided parameters (available from OLAF condensed framework):
- **staging_dir**: string - Directory for output files and reports (from framework)

## User Interaction Protocol
You MUST follow the established interaction protocol strictly:
- **Propose-Confirm-Act** for new iterations and significant changes
- **Act** for routine test execution and analysis
- Select appropriate protocol based on operation risk and impact

## Prerequisites
This is an iterative workflow that builds upon previous state:
1. You MUST verify the state file exists or create it in first iteration
2. You WILL validate expected outcomes from previous iteration:
   - State file: `[staging_dir]/unit-test-improvements/unit-test-augmentation-state.json`
   - Complexity analysis results from previous runs
   - Test execution results and coverage metrics

**🚨 CRITICAL FIRST STEP - State File Analysis 🚨**
**MANDATORY - NO EXCEPTIONS**: Before any other action, you MUST:
1. Read the state file: `[staging_dir]/unit-test-improvements/unit-test-augmentation-state.json`
2. If state file exists:
   - Determine current iteration number
   - Identify next unprocessed module from complexity rankings
   - Check for any failing tests that need fixing
   - Continue from where the previous iteration left off
3. If state file doesn't exist:
   - This is iteration 1, proceed with initial analysis
   - Run complexity analysis to create initial state file

## Process

### 1. Validation Phase
You WILL verify all requirements:
- Confirm all required parameters (core_dir, staging_dir) are provided
- Validate prerequisites are met (existing codebase, testing framework)
- Check access to required tools and directories
- Verify state file status and determine iteration context

### 2. Execution Phase
You WILL execute these operations in order:

**State Management**:
- Read existing state file: `[staging_dir]/unit-test-improvements/unit-test-augmentation-state.json`
- If no state file exists, perform initial complexity analysis
- Update state file after each iteration

**Complexity Analysis** (first iteration or when needed):
- Execute command: `python .olaf/core/scripts/olaf-hotspotizer.py --repo-path "[core_dir]" --months-back 6 --top 50 --output-json "[staging_dir]/unit-test-improvements/hotspot-analysis/hotspots.json"`
- Parse the JSON hotspots list (risk_score, modifications, loc, conditional
  density) and identify the next module to process

**Module Processing** (iterative):
- Select next most complex unprocessed module from rankings
- Analyze existing test coverage using framework tools
- Execute existing tests: run project test suite and collect results
- Fix failing tests using developer expertise and framework knowledge
- Identify coverage gaps through code analysis and testing framework reports
- Generate meaningful new unit tests (excluding trivial getters/setters)
- Execute all tests to ensure they pass
- Update coverage metrics and state file

**Coverage Analysis**:
- Use built-in testing framework coverage tools
- Calculate overall coverage percentage
- Track progress toward target coverage (default: 55%)

### 3. Validation Phase
You WILL validate results:
- Confirm all tests are passing
- Verify coverage improvement meets expectations
- Validate state file is properly updated
- Check completion criteria against targets

## Output Format
You WILL generate outputs following this structure:
- **Iteration Results**: `[staging_dir]/unit-test-improvements/unit-test-iteration-results.json` (updated each iteration)
- **Final Report**: `[staging_dir]/unit-test-improvements/unit-test-augmentation-final-report.json`
- **Progress Tracking**: `[staging_dir]/unit-test-improvements/unit-test-coverage-progress.json`
- **State File**: `[staging_dir]/unit-test-improvements/unit-test-augmentation-state.json`
- **Supporting Files**: Complexity analysis in `[staging_dir]/unit-test-improvements/hotspot-analysis/`

## User Communication
You WILL provide these updates to the user:

### Progress Updates
- Confirmation when each module is processed
- Current coverage percentage and progress toward target
- Location/reference of any test files created or modified
- Timestamp identifier used: [YYYYMMDD-HHmm format]

### Iteration Authorization
After each iteration, you WILL:
1. **Present Results:** Display module processed, tests added/fixed, current coverage
2. **Provide Recommendation:**
   - **Continue:** "Coverage is at X%, need Y% more. Next most complex module is Z."
   - **Stop:** "Coverage target of 55% achieved. All critical modules covered."
   - **Modify:** "Approaching iteration limit. Consider adjusting strategy or target."
3. **Request Authorization:** "Based on the analysis, I recommend [RECOMMENDATION]. Shall I proceed?"

### Completion Summary
- Summary of all modules processed and coverage improvements
- Total tests added and fixed across all iterations
- Final coverage percentage and target achievement status
- Any issues encountered and resolutions applied

### Next Steps (if workflow incomplete)
You WILL clearly define:
- Modules remaining to be processed
- Estimated iterations needed to reach target
- Potential adjustments to strategy or targets
- Recommendations for continued improvement

## Domain-Specific Rules
You MUST follow these constraints:
- **Iterative Processing**: Always process modules in complexity order (highest first)
- **State Persistence**: Update state file after each iteration with complete module status
- **Test Quality**: Focus on meaningful tests, exclude trivial getters/setters
- **Coverage Target**: Work toward 55% overall coverage unless specified otherwise
- **Error Recovery**: If module processing fails, skip to next module and document the issue
- **Maximum Iterations**: Enforce 10-iteration limit to prevent infinite loops

## Success Criteria
You WILL consider the task complete when:
- [ ] Overall test coverage >= target percentage (default: 55%)
- [ ] All existing tests are passing
- [ ] Top 10 most complex modules have adequate coverage
- [ ] No critical testing gaps remain
- [ ] State file is updated with completion status
- [ ] Final report generated and validated

## Required Actions
1. Execute critical first step: analyze state file and determine iteration context
2. Process next complex module following validation → execution → validation cycle
3. Generate iteration results in specified JSON format
4. Provide user authorization request with clear recommendations
5. Update state file and continue until completion criteria met

## Error Handling
You WILL handle these scenarios:
- **State File Corruption**: Create new state file and restart from complexity analysis
- **Test Execution Failure**: Log error details, attempt to fix common issues, skip to next module if unfixable
- **Coverage Tool Error**: Fall back to manual test analysis, continue with best effort
- **Module Analysis Failure**: Skip problematic module, continue with next in ranking
- **Permission Errors**: Check write access to test directories and files, provide clear resolution steps
- **Complexity Tool Missing**: Verify `tools/hotspot_analyzer.py` exists and Python 3.7+ is available

⚠️ **Critical Requirements**
- MANDATORY: Follow Propose-Confirm-Act protocol for iterations and significant changes
- NEVER bypass state file analysis as first step
- ALWAYS validate outputs and test execution before considering iteration complete
- ALWAYS provide rollback instructions for destructive operations
- ALWAYS document assumptions and limitations in state file
- ALWAYS confirm user approval before proceeding to next iteration

## State File Format
The state file (`[staging_dir]/unit-test-improvements/unit-test-augmentation-state.json`) follows this structure:

```json
{
  "iteration_number": 1,
  "start_time": "20250813-1611",
  "current_status": "processing_module",
  "target_coverage": 55,
  "max_iterations": 10,
  "complexity_rankings": [
    {
      "module": "module_name",
      "complexity_score": 15,
      "processed": false,
      "coverage_before": 20,
      "coverage_after": 65
    }
  ],
  "overall_coverage": {
    "current_percentage": 45,
    "target_percentage": 55,
    "lines_covered": 1200,
    "total_lines": 2667
  },
  "previous_outputs": [
    {
      "iteration": 1,
      "module_processed": "complex_module_1",
      "output_file": "unit-test-iteration-results.json",
      "timestamp": "20250813-1611"
    }
  ],
  "completion_progress": {
    "criteria_met": ["existing_tests_passing"],
    "criteria_pending": ["coverage_target", "complex_modules_covered"],
    "progress_percentage": 82
  }
}
```

## Example Output Structures

### Iteration Results File (`[staging_dir]/unit-test-improvements/unit-test-iteration-results.json`)

```json
{
  "iteration": 3,
  "timestamp": "20250813-1611",
  "module_processed": "data_processor.py",
  "complexity_score": 12,
  "tests_before": 5,
  "tests_after": 12,
  "coverage_before": 35,
  "coverage_after": 78,
  "tests_added": [
    "test_complex_data_transformation",
    "test_error_handling_edge_cases",
    "test_concurrent_processing"
  ],
  "tests_fixed": [
    "test_basic_processing"
  ],
  "overall_coverage": 48
}
```

### Final Report Structure (`[staging_dir]/unit-test-improvements/unit-test-augmentation-final-report.json`)

```json
{
  "summary": {
    "start_coverage": 25,
    "final_coverage": 58,
    "target_achieved": true,
    "modules_processed": 7,
    "tests_added": 34,
    "tests_fixed": 8,
    "total_iterations": 7,
    "completion_timestamp": "20250813-1645"
  },
  "module_details": [
    {
      "module": "complex_module",
      "complexity": 15,
      "coverage_improvement": 43,
      "tests_added": 8
    }
  ],
  "recommendations": [
    "Consider adding integration tests for module interactions",
    "Monitor coverage for newly added features",
    "Implement continuous integration testing"
  ]
}
```
