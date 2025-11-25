# genai.olaf - Backend Developer Quick Start

**Get productive in 30 minutes**

## What You'll Build
Develop and extend Python/Go backend services and CLI tools for the OLAF framework.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd c:\Users\ppaccaud\coderepos\genai.olaf

# Python setup (primary language - 64.2%)
python -m pip install -r requirements.txt  # If exists

# Go setup (CLI tools - 7.8%)
# Ensure Go 1.21+ is installed
```

### 2. Build & Run (5 min)
```bash
# Run Python scripts
python .olaf/core/skills/onboard-me/tools/analyze-repository.py --help

# Build Go CLI
cd .olaf/core/scripts/olaf
go build -o olaf.exe main.go
./olaf.exe
```
**Verify**: Scripts execute without errors, Go binary builds successfully.

### 3. Understand the Code (10 min)
**Key files**:
- `.olaf/core/skills/` - Python skill implementations
- `.olaf/core/scripts/olaf/main.go` - Go CLI entry point
- `.olaf/core/competencies/` - Competency definitions
- `.olaf/core/agentic/` - Agent tooling and scripts

**Request Flow**:
```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Skill
    participant File System
    User->>CLI: Execute skill command
    CLI->>Skill: Load skill prompt
    Skill->>File System: Read/Write files
    File System-->>Skill: Data
    Skill-->>CLI: Result
    CLI-->>User: Output
```

**Architecture**:
- **Skills**: Python scripts for specific tasks (onboard-me, analyze-repository)
- **Competencies**: LLM prompt templates for agent capabilities
- **CLI Tools**: Go binaries for system integration

### 4. Make Your First Change (10 min)
**Task**: Modify a Python skill to add new functionality

**Steps**:
1. Open: `.olaf/core/skills/onboard-me/tools/analyze-repository.py`
2. Add new detection logic or output format
3. Test: `python analyze-repository.py <test-repo> --output ./test`
4. Verify output in test directory

---

## Common Tasks

### Run Python Skills
```bash
python .olaf/core/skills/onboard-me/tools/analyze-repository.py <repo-path> --output <output-dir>
```

### Build Go CLI
```bash
cd .olaf/core/scripts/olaf
go build -o olaf.exe main.go
go test ./...
```

### Run Python Tests
```bash
python -m pytest tests/
# Or specific test
python test_func_coverage.py
```

### Validate JSON/YAML
```bash
# Validate config files
python -m json.tool olaf-config.json
```

---

## Development Workflow

```bash
git checkout -b feature/enhance-skill
# Edit Python/Go files
python <script>.py  # Test Python changes
go test ./...       # Test Go changes
git add .
git commit -m "feat: enhance skill functionality"
git push origin feature/enhance-skill
```

---

## Debugging

**Method 1**: Python debugging (VS Code)  
- Set breakpoints in `.py` files
- Use Run & Debug panel
- Inspect variables and call stack

**Method 2**: Print debugging  
- Add `print()` statements
- Use `logging` module for structured logs
- Check console output

**Method 3**: Go debugging  
- Use `fmt.Println()` for quick debugging
- Use Delve debugger: `dlv debug main.go`

**Common Issues**:
- **Error**: Module not found (Python)  
  **Fix**: Ensure virtual environment activated, install dependencies

- **Error**: Go build fails  
  **Fix**: Check Go version (requires 1.21+), run `go mod tidy`

- **Error**: File path issues  
  **Fix**: Use absolute paths or proper path resolution

---

## Code Structure

**Python Components**:
- **Skills**: Standalone tools (repository analysis, documentation generation)
- **Agents**: AI agent scripts and helpers
- **Utilities**: Shared helper functions

**Go Components**:
- **CLI**: Command-line tools for system operations
- **Main entry point**: `main.go` in respective directories

---

## Resources

- Python docs: https://docs.python.org/3/
- Go docs: https://go.dev/doc/
- Main docs: `README.md`
- Contributing: `CONTRIBUTING.md`

---

**Quick Reference**:
```bash
# Python
python <script>.py          # Run Python script
python -m pytest tests/     # Run tests

# Go
go build -o out.exe main.go # Build binary
go test ./...               # Run tests
go run main.go              # Run without building
```
