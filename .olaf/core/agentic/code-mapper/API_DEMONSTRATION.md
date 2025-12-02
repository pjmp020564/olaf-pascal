# Code Mapper API Demonstration

**Date:** December 1, 2025  
**Purpose:** Comprehensive API usage examples and demonstrations

---

## Table of Contents

1. [Foundation Analysis API](#1-foundation-analysis-api)
2. [Impact Query API](#2-impact-query-api)
3. [Contextual Read API](#3-contextual-read-api)
4. [Repository Map API](#4-repository-map-api)
5. [Programmatic Usage (Python)](#5-programmatic-usage-python)
6. [Real-World Scenarios](#6-real-world-scenarios)
7. [API Response Formats](#7-api-response-formats)

---

## 1. Foundation Analysis API

### Purpose
Generate three foundational documents that map your entire codebase structure.

### Command Line Usage

```bash
# Basic usage - analyze current directory
python run.py --foundation .

# Analyze specific directory
python run.py --foundation /path/to/project

# Custom output directory
python run.py --foundation . --output-dir ./docs/analysis
```

### Output Files Generated

**1. PROJECT_STRUCTURE.md**
```markdown
# Project Structure

## Directory Tree
project/
├── src/
│   ├── main.py
│   └── utils/
└── tests/

## Languages Detected
- Python: 45 files
- JavaScript: 12 files
```

**2. CODE_MAP.md**
```markdown
# Code Map

**Total files:** 57

## src/main.py
- **Language:** python
- **Size:** 2048 bytes

### class_definition: `class Application:` *(Lines 10-50)*
### function_definition: `def main():` *(Lines 52-80)*
```

**3. STRUCTURAL_FILES.md**
```markdown
# Structural/Configuration Files

## Build & Dependency Management
- package.json
- requirements.txt

## CI/CD Configuration
- .github/workflows/ci.yml
```

### Use Cases
- ✅ First-time codebase exploration
- ✅ Onboarding new developers
- ✅ Architecture documentation
- ✅ Finding all build files and entry points

---

## 2. Impact Query API

### Purpose
Find what code depends on a specific symbol (class, function, variable).

### Command Line Usage

```bash
# Query format: "FILE:SYMBOL"
python run.py --impact-query "src/main.py:Application"

# Query a specific function
python run.py --impact-query "utils/helpers.py:validate_input"

# Query a module-level variable
python run.py --impact-query "config.py:DATABASE_URL"
```

### Example Output

```
Impact Analysis: Application in src/main.py
================================================================================

Symbol Definition:
   File: src/main.py
   Line: 10
   Type: class_definition
   Signature: class Application:

Internal Dependencies (5):
   - import logging
   - from utils import helpers
   - from config import settings
   - from database import connect
   - from api import routes

Internal Function Calls (8):
   - helpers.validate_input
   - settings.load
   - connect.initialize
   - routes.register_all
   ... and 4 more

Files that IMPORT this module (3):
   - tests/test_main.py (line 5)
   - scripts/deploy.py (line 12)
   - cli/commands.py (line 8)

Files that CALL this symbol (2):
   - tests/test_main.py (line 45) → Application()
   - cli/commands.py (line 25) → Application().run()

================================================================================
Impact Summary:
   Modifying 'Application' may affect:
   - 3 file(s) that import this module
   - 2 file(s) that call this symbol
   - 5 internal dependencies
   - 8 internal function calls

Recommended testing:
   1. Run tests in tests/test_main.py
   2. Verify internal dependencies still work correctly
```

### Use Cases
- ✅ Before refactoring: "What will break if I change this?"
- ✅ API changes: "Who is using this function?"
- ✅ Dependency analysis: "What does this depend on?"
- ✅ Risk assessment: "Is this safe to modify?"

---

## 3. Contextual Read API

### Purpose
Read code WITH full context - see what it depends on and what calls it.

### Command Line Usage

```bash
# Basic contextual read
python run.py --contextual-read "src/main.py:Application"

# Include related code snippets
python run.py --contextual-read "src/main.py:Application" --show-related-code

# Show all function calls (including stdlib)
python run.py --contextual-read "src/main.py:main" --show-all-calls
```

### Example Output

```
Contextual Read: Application in src/main.py
================================================================================

Symbol Definition:
  Type: class_definition
  Line: 10
  Signature: class Application:

Code (src/main.py:10-50):
--------------------------------------------------------------------------------
class Application:
    def __init__(self, config):
        self.config = config
        self.db = None
        self.router = None
    
    def initialize(self):
        self.db = connect.initialize(self.config.db_url)
        self.router = routes.register_all()
    
    def run(self):
        logger.info("Starting application...")
        self.initialize()
        self.router.serve()

--------------------------------------------------------------------------------

DEPENDS ON (5 imports):
  - import logging
  - from utils import helpers
  - from config import settings
  - from database import connect
  - from api import routes

CALLS (4 function calls):
  (2 standard library calls hidden. Use --show-all-calls to see all)
  - connect.initialize
  - routes.register_all
  - helpers.validate_input
  - settings.load

RELATED CODE SEGMENTS:
================================================================================

Files that CALL 'Application' (2):

  tests/test_main.py
    Line: 45
    Context: def test_application_startup():
    Relationship: CALLS this symbol
    Call: Application(mock_config)
    Code snippet:
    
      def test_application_startup():
          mock_config = Config()
          app = Application(mock_config)
          app.run()
          assert app.db is not None

  cli/commands.py
    Line: 25
    Context: def start_command():
    Relationship: CALLS this symbol
    Call: Application().run()
    Code snippet:
    
      def start_command():
          config = load_config()
          app = Application(config)
          app.run()

================================================================================
SUMMARY:
  Read: src/main.py:10-50
  Dependencies: 5 imports
  Calls: 4 function calls
  Used by: 3 importers, 2 callers
```

### Use Cases
- ✅ Understanding complex code
- ✅ Seeing full context before refactoring
- ✅ Finding usage examples
- ✅ Tracing execution flow

---

## 4. Repository Map API

### Purpose
Get structured code map without generating files.

### Command Line Usage

```bash
# Default text format
python run.py /path/to/project

# JSON format (for programmatic use)
python run.py /path/to/project --format json

# Markdown format
python run.py /path/to/project --format markdown

# Filter by language
python run.py /path/to/project --languages python,javascript

# Limit directory depth
python run.py /path/to/project --max-depth 3
```

### Example JSON Output

```json
{
  "files": [
    {
      "path": "src/main.py",
      "language": "python",
      "size": 2048,
      "definitions": [
        {
          "type": "class_definition",
          "name": "Application",
          "line": 10,
          "signature": "class Application:"
        },
        {
          "type": "function_definition",
          "name": "main",
          "line": 52,
          "signature": "def main():"
        }
      ]
    }
  ],
  "total_files": 57,
  "languages": {
    "python": 45,
    "javascript": 12
  }
}
```

### Use Cases
- ✅ IDE integration
- ✅ Custom tooling
- ✅ CI/CD pipelines
- ✅ Documentation generators

---

## 5. Programmatic Usage (Python)

### Direct Python API

```python
from code_mapper.mapper import CodeMapper
from code_mapper.config import MapperConfig
from code_mapper.formatters import JSONFormatter, MarkdownFormatter

# Initialize mapper
config = MapperConfig(
    max_depth=5,
    max_file_size=1024 * 1024,  # 1MB
    languages=['python', 'javascript']
)
mapper = CodeMapper(config)

# Map a directory
result = mapper.map_paths(['./src'])

# Format output
json_formatter = JSONFormatter()
json_output = json_formatter.format(result)

markdown_formatter = MarkdownFormatter()
markdown_output = markdown_formatter.format(result)

# Access structured data
for file_result in result:
    print(f"File: {file_result.path}")
    print(f"Language: {file_result.language}")
    for definition in file_result.definitions:
        print(f"  {definition.type}: {definition.name} (line {definition.line})")
```

### Using Foundation Generator

```python
from code_mapper.foundation import run_foundation_generator

# Generate foundation files
run_foundation_generator(
    path='./project',
    output_dir='./analysis'
)

# Files created:
# - ./analysis/PROJECT_STRUCTURE.md
# - ./analysis/CODE_MAP.md
# - ./analysis/STRUCTURAL_FILES.md
```

### Using Impact Query

```python
from code_mapper.impact_query import run_impact_query

# Analyze impact
result = run_impact_query(
    query='src/main.py:Application',
    project_root='./project'
)

# Access impact data
print(f"Affected files: {len(result.importers)}")
print(f"Direct callers: {len(result.callers)}")
print(f"Dependencies: {len(result.dependencies)}")
```

### Using Contextual Read

```python
from code_mapper.contextual_read import run_contextual_read

# Read with context
result = run_contextual_read(
    query='src/main.py:Application',
    show_related_code=True,
    show_all_calls=False
)

# Access contextual data
print(f"Definition: {result.definition}")
print(f"Dependencies: {result.dependencies}")
print(f"Calls: {result.calls}")
print(f"Related segments: {len(result.related_code)}")
```

---

## 6. Real-World Scenarios

### Scenario 1: Pre-Refactoring Safety Check

**Situation:** You want to refactor the `validate_input` function.

```bash
# Step 1: Check impact
python run.py --impact-query "utils/helpers.py:validate_input"

# Output shows: 15 files call this function

# Step 2: See how it's currently implemented
python run.py --contextual-read "utils/helpers.py:validate_input" --show-related-code

# Step 3: Review each caller's usage
python run.py --contextual-read "api/routes.py:create_user" --show-related-code
python run.py --contextual-read "api/routes.py:update_user" --show-related-code
# ... repeat for critical callers

# Decision: Safe to refactor if you maintain signature compatibility
```

### Scenario 2: Understanding Unknown Codebase

**Situation:** First day on a new project.

```bash
# Step 1: Get the big picture
python run.py --foundation .

# Step 2: Read PROJECT_STRUCTURE.md to understand layout
# Step 3: Read STRUCTURAL_FILES.md to find entry points

# Step 4: Analyze main entry point
python run.py --contextual-read "src/main.py:main" --show-related-code

# Step 5: Follow the critical path
python run.py --impact-query "src/main.py:main"
python run.py --contextual-read "src/application.py:Application"
# ... follow the chain

# Result: You understand the core execution flow
```

### Scenario 3: API Deprecation Planning

**Situation:** Need to deprecate an old API method.

```bash
# Step 1: Find all usages
python run.py --impact-query "api/legacy.py:old_endpoint"

# Output shows:
# - 23 internal callers
# - 5 test files
# - Used in: web UI, mobile app, CLI tool

# Step 2: Examine each caller
python run.py --contextual-read "web/handlers.py:legacy_handler" --show-related-code

# Step 3: Create migration plan
# - Provide new API alongside old (6 months)
# - Update web UI (Sprint 1)
# - Update mobile app (Sprint 2)
# - Update CLI tool (Sprint 2)
# - Deprecate old API (Sprint 3)
# - Remove old API (Sprint 4)
```

### Scenario 4: Dead Code Detection

**Situation:** Cleaning up unused code.

```bash
# Step 1: Generate foundation
python run.py --foundation .

# Step 2: For each suspicious class/function, check impact
python run.py --impact-query "utils/old_helpers.py:deprecated_function"

# Output shows: 0 importers, 0 callers
# ✅ Safe to delete

python run.py --impact-query "models/user.py:User"

# Output shows: 45 importers, 123 callers
# ❌ Critical - DO NOT DELETE

# Result: Confidently remove dead code
```

### Scenario 5: Security Audit

**Situation:** Trace all usages of a sensitive function.

```bash
# Step 1: Find all crypto/auth usages
python run.py --impact-query "security/crypto.py:encrypt_password"

# Step 2: For each caller, verify secure usage
python run.py --contextual-read "api/auth.py:login" --show-related-code

# Step 3: Check for exposed endpoints
grep -r "encrypt_password" src/api/
python run.py --impact-query "api/endpoints.py:admin_reset_password"

# Result: Ensure no password exposure in logs, APIs, or responses
```

---

## 7. API Response Formats

### Impact Query JSON Response

```json
{
  "query": "src/main.py:Application",
  "definition": {
    "file": "src/main.py",
    "line": 10,
    "type": "class_definition",
    "signature": "class Application:"
  },
  "dependencies": [
    {
      "type": "import",
      "module": "logging",
      "line": 1
    },
    {
      "type": "import",
      "module": "utils.helpers",
      "symbols": ["validate_input"],
      "line": 3
    }
  ],
  "calls": [
    {
      "name": "connect.initialize",
      "file": "src/main.py",
      "line": 18
    }
  ],
  "importers": [
    {
      "file": "tests/test_main.py",
      "line": 5,
      "import_type": "from"
    }
  ],
  "callers": [
    {
      "file": "tests/test_main.py",
      "line": 45,
      "context": "def test_application_startup():",
      "call": "Application(mock_config)"
    }
  ],
  "impact_summary": {
    "total_importers": 3,
    "total_callers": 2,
    "total_dependencies": 5,
    "total_calls": 8,
    "risk_level": "HIGH"
  }
}
```

### Contextual Read Text Response

```
Contextual Read: Application in src/main.py
================================================================================

Symbol Definition:
  Type: class_definition
  Line: 10
  Signature: class Application:

Code (src/main.py:10-50):
--------------------------------------------------------------------------------
[full code block]
--------------------------------------------------------------------------------

DEPENDS ON (5 imports):
  [list of imports]

CALLS (4 function calls):
  [list of function calls]

RELATED CODE SEGMENTS:
  [code snippets from callers]

================================================================================
SUMMARY:
  Read: src/main.py:10-50
  Dependencies: 5 imports
  Calls: 4 function calls
  Used by: 3 importers, 2 callers
```

### Foundation Files Structure

**PROJECT_STRUCTURE.md:**
- Directory tree visualization
- File counts by language
- Size statistics

**CODE_MAP.md:**
- All code definitions (classes, functions, variables)
- Line numbers for quick navigation
- File metadata (size, language)

**STRUCTURAL_FILES.md:**
- Build files (package.json, setup.py, pom.xml, etc.)
- CI/CD configs (.github/workflows/, Jenkinsfile, etc.)
- Container configs (Dockerfile, docker-compose.yml)
- Orchestration (helm/, kubernetes/, terraform/)

---

## Best Practices

### 1. Start with Foundation
Always run `--foundation` first for new codebases:
```bash
python run.py --foundation . --output-dir ./docs/code-analysis
```

### 2. Use Impact Query Before Changes
Before any refactoring:
```bash
python run.py --impact-query "file.py:symbol"
```

### 3. Combine Tools for Deep Understanding
```bash
# 1. Impact (what depends on this?)
python run.py --impact-query "src/core.py:Engine"

# 2. Context (how is it implemented?)
python run.py --contextual-read "src/core.py:Engine" --show-related-code

# 3. Follow dependencies
python run.py --contextual-read "src/database.py:Connection" --show-related-code
```

### 4. Filter Noise
```bash
# Focus on specific languages
python run.py . --languages python,javascript

# Limit depth for large repos
python run.py . --max-depth 3

# Exclude standard library calls
python run.py --contextual-read "file.py:func"  # default: hides stdlib
```

### 5. Automate with CI/CD
```yaml
# .github/workflows/code-analysis.yml
- name: Generate Code Map
  run: |
    python code-mapper/run.py --foundation . --output-dir ./artifacts
    
- name: Upload Analysis
  uses: actions/upload-artifact@v2
  with:
    name: code-analysis
    path: ./artifacts
```

---

## Troubleshooting

### Issue: "No definitions found"
**Cause:** File not supported or parse error  
**Solution:** Check language support, verify file syntax

### Issue: "Symbol not found in query"
**Cause:** Typo in file:symbol format  
**Solution:** Check CODE_MAP.md for exact symbol name

### Issue: "Permission denied"
**Cause:** Output directory not writable  
**Solution:** Use `--output-dir` with writable path

### Issue: "Large file skipped"
**Cause:** File exceeds max size (default 1MB)  
**Solution:** Increase with `--max-file-size 10485760` (10MB)

---

## API Cheat Sheet

```bash
# Foundation Analysis
python run.py --foundation <path> [--output-dir <dir>]

# Impact Query
python run.py --impact-query "<file>:<symbol>"

# Contextual Read
python run.py --contextual-read "<file>:<symbol>" [--show-related-code] [--show-all-calls]

# Repository Map
python run.py <path> [--format json|text|markdown] [--languages L1,L2] [--max-depth N]

# Help
python run.py --help
python run.py --foundation --help
python run.py --impact-query --help
python run.py --contextual-read --help
```

---

**End of API Demonstration**

For more examples, see:
- `PROMPTS.md` - AI assistant prompts
- `USE_CASES.md` - Common use cases
- `README.md` - Quick start guide
