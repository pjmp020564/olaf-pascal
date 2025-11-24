---
task_id: "analyze-testing"
task_name: "Analyze testing setup"
dependencies: ["repo_path", "primary_language", "depth_mode"]
---

# Task: Analyze Testing Setup

## Input Context
**Required Context Variables**: 
- `repo_path`: Repository path
- `primary_language`: Main language
- `depth_mode`: Onboarding depth level

**Required Files**: Test files, build configuration
**Required Tools**: `file_search`, `grep_search`, `read_file`

## Task Instructions

### 1. Detect Test Framework (All Modes)

Identify testing framework from dependencies or imports:
- Java: JUnit, TestNG, Mockito, AssertJ
- JavaScript: Jest, Mocha, Chai, Jasmine, Vitest
- Python: pytest, unittest, nose
- .NET: xUnit, NUnit, MSTest

Store in `test_framework`.

### 2. Analyze Test Structure (All Modes)

Map test directories:
- Unit test location
- Integration test location
- E2E test location (if separate)

Count tests:
- Number of test files
- Approximate number of test cases (search for `@Test`, `it(`, `test_`, etc.)

### 3. Extract Test Commands (All Modes)

Identify commands to run tests:
- `mvn test`, `./gradlew test`
- `npm test`, `npm run test`
- `pytest`, `python -m pytest`
- `dotnet test`

Store in `test_commands` list.

### 4. Analyze Test Coverage (Standard & Deep Modes)

If `depth_mode` in ["standard", "deep"]:
- Check for coverage configuration (JaCoCo, Istanbul, coverage.py, etc.)
- Check for coverage reports in build files
- Note coverage tool if configured

### 5. Analyze Mocking & Test Utilities (Deep Mode Only)

If `depth_mode == "deep"`:
- Identify mocking libraries (Mockito, Sinon, unittest.mock)
- Identify test data builders/factories
- Check for test containers or test database setup

## Output Requirements

**Context Variables Created**:
- `test_framework`: Testing framework name
- `test_directories`: Map of test directory types
- `test_file_count`: Number of test files (from index-structure task)
- `test_case_count`: Approximate number of test cases
- `test_commands`: List of commands to run tests
- `coverage_tool`: Coverage tool name (standard/deep modes)
- `mocking_libraries`: List of mocking libraries (deep mode)
