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
- `analysis_data_dir`: Path to JSON data from extractors (OPTIONAL - extractors often fail)
- `completed_extractors`: List of successful extractor names (OPTIONAL)

**Required Files**: Repository files
**Required Tools**: `file_search`, `grep_search`, `read_file` (agent functions - REQUIRED)

## Task Instructions

**CRITICAL**: Do NOT rely on extractors - they frequently fail. Use agent functions directly.

### 1. Detect ALL Languages Using Agent Functions

Use `file_search` to find ALL language-specific files:
```
**/package.json      # Node.js/TypeScript
**/go.mod            # Go
**/pom.xml           # Java Maven
**/build.gradle*     # Java Gradle  
**/requirements.txt  # Python
**/pyproject.toml    # Python
**/Cargo.toml        # Rust
**/*.csproj          # .NET
```

Count files by extension using `grep_search` or `file_search`:
- `.ts`, `.tsx`, `.js`, `.jsx` → TypeScript/JavaScript
- `.py` → Python
- `.go` → Go
- `.java` → Java
- `.cs` → C#
- `.md` → Markdown

**IMPORTANT**: Include ALL languages with >50 files or >5% of total files

Store:
- `primary_language`: Highest file count
- `secondary_languages`: List of other significant languages (>5% files)

### 2. Detect Framework(s) for EACH Language

**TypeScript/JavaScript**: Read `package.json`
```javascript
{
  "name": "...",
  "dependencies": {
    "@vscode/vsce": "...",  // VS Code Extension
    "react": "...",          // React
    "next": "...",           // Next.js
  }
}
```

**Python**: Check for framework files
- `grep_search` for `FastAPI`, `Flask`, `Django` imports
- Count scripts with `if __name__ == "__main__"` → CLI tools

**Go**: Read `go.mod`
```go
module github.com/owner/repo
go 1.21
```
Extract module path and Go version

**Java**: Read `pom.xml` or `build.gradle`
- Search for Spring Boot, Quarkus dependencies

Store as: `framework = {"typescript": "VS Code Extension", "python": "CLI Tools", "go": "CLI v1.21"}`


### 3. Detect Build Tool(s)

Use `file_search` to find build configuration files:
- `package.json` + `package-lock.json` → npm
- `pom.xml` → Maven
- `build.gradle*` → Gradle
- `go.mod` → Go modules
- `Cargo.toml` → Cargo
- `*.csproj` + `*.sln` → MSBuild/dotnet

Store as list: `build_tool = ["npm", "Python", "Go modules"]`

### 4. Identify ALL Entry Points

**CRITICAL**: Use `grep_search` to find ALL entry points - don't guess!

**TypeScript/JavaScript**: Read `package.json` "main" field
**Python**: `grep_search` for `if __name__ == "__main__"` in all `.py` files
**Go**: `grep_search` for `package main` and `func main()` in `.go` files
**Java**: `grep_search` for `public static void main` or `@SpringBootApplication`

Categorize by type:
- CLI tools (Python scripts, Go binaries)
- Web servers (FastAPI, Flask, Spring Boot)
- Extensions (VS Code extensions)
- Libraries/modules

Store with file paths and types in `entry_points`

### 5. Map Directory Structure

Use `list_dir` to get top-level directories.
Categorize by purpose:
- `.olaf/`, `src/`, `lib/` → Source
- `test/`, `tests/`, `spec/` → Tests
- `docs/`, `documentation/` → Documentation
- `dist/`, `build/`, `target/`, `out/` → Build outputs
- `.github/`, `.vscode/` → Configuration

Store as map in `directory_structure`

### 6. Detect CI/CD and Build Systems

Use `file_search`:
- `.github/workflows/*.yml` → GitHub Actions
- `.gitlab-ci.yml` → GitLab CI
- `Jenkinsfile` → Jenkins
- `Dockerfile` → Docker
- `docker-compose.yml` → Docker Compose

Store: `ci_cd_platform`, `docker_file_exists`

## Output Requirements

**Context Variables Created**:
- `primary_language`: String (e.g., "TypeScript")
- `secondary_languages`: List (e.g., ["Python", "Go", "Markdown"])
- `framework`: Dict (e.g., {"typescript": "VS Code Extension API", "python": "CLI Tools", "go": "CLI v1.21"})
- `build_tool`: List (e.g., ["npm", "Python", "Go modules"])
- `entry_points`: List of dicts with `path`, `type`, `language`
- `directory_structure`: Dict mapping directories to purposes
- `ci_cd_platform`: String or None
- `dockerfile_exists`: Boolean
- `task_status.index-structure`: "completed"

**Files Created**: None

**Context Passed**: All variables to subsequent tasks


**Context Variables Created**:
- `primary_language`: Main programming language
- `secondary_languages`: List of other significant languages (if multi-language project)
- `framework`: Primary framework name (or "none") - can be list for multi-language
- `build_tool`: Build/package manager name - list ALL if multi-language
- `directory_structure`: Map of directories to purposes
- `entry_points`: Structured list with file paths and types (CLI/web/extension/utility)
- `total_files`: Total file count
- `total_loc`: Approximate lines of code
- `test_file_count`: Number of test files
- `go_modules`: List of Go modules found (if Go is detected)
- `python_scripts_count`: Count of Python scripts with main entry points
