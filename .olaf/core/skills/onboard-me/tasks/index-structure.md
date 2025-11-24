---
task_id: "index-structure"
task_name: "Index repository structure"
dependencies: ["repo_path", "depth_mode"]
---

# Task: Index Repository Structure

## Input Context
**Required Context Variables**: 
- `repo_path`: Repository path
- `depth_mode`: Onboarding depth level

**Required Files**: Repository files
**Required Tools**: `file_search`, `list_dir`, `read_file`

## Task Instructions

### 1. Detect Primary Language

Scan repository for language indicators:
- Count files by extension (`.java`, `.py`, `.js`, `.ts`, `.cs`, `.go`, etc.)
- Identify primary language based on file count
- Store in `primary_language`

### 2. Detect Framework

Based on configuration files:
- Java: Check `pom.xml`, `build.gradle` for Spring Boot, Quarkus, etc.
- JavaScript/TypeScript: Check `package.json` for React, Angular, Vue, Next.js, etc.
- Python: Check `requirements.txt`, `pyproject.toml` for Django, Flask, FastAPI, etc.
- .NET: Check `.csproj` for ASP.NET, etc.
- Store in `framework`

### 3. Detect Build Tool

Identify build/package manager:
- Java: Maven (`pom.xml`), Gradle (`build.gradle`)
- JavaScript: npm/yarn (`package.json`), pnpm
- Python: pip, poetry, conda
- .NET: MSBuild, dotnet CLI
- Go: go modules
- Store in `build_tool`

### 4. Map Directory Structure

Identify key directories and their purposes:
```yaml
directory_structure:
  src/: "Source code"
  test/: "Test files"
  docs/: "Documentation"
  scripts/: "Build/utility scripts"
  config/: "Configuration files"
  # ... etc
```

Only map directories that exist.

### 5. Identify Entry Points

Find main application entry points:
- Java: Classes with `main()` method, `@SpringBootApplication`
- JavaScript: Files referenced in `package.json` scripts
- Python: Files with `if __name__ == "__main__"`, FastAPI/Flask app files
- Store as list in `entry_points`

### 6. Quick File Counts

For context:
- Total files
- Total lines of code (approximate)
- Test file count
- Documentation file count

## Output Requirements

**Context Variables Created**:
- `primary_language`: Main programming language
- `framework`: Primary framework name (or "none")
- `build_tool`: Build/package manager name
- `directory_structure`: Map of directories to purposes
- `entry_points`: List of main entry point files
- `total_files`: Total file count
- `total_loc`: Approximate lines of code
- `test_file_count`: Number of test files
