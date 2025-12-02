# Code Mapper - LLM Tool Manifest

**What code_mapper does:** Semantic code analysis using AST parsing. Understands structure, filters stdlib noise, tracks dependencies.

---

## Available Tools

### 1. `generate_foundation`
**What it does:** Creates 3 markdown files with complete project overview

**When to use:** First step for any new codebase analysis

**Command:**
```bash
python run.py --foundation <path>
python run.py --foundation <path> --output-dir <directory>
```

**Outputs:**
- `PROJECT_STRUCTURE.md` - Directory tree, languages, file counts
- `CODE_MAP.md` - All classes/functions with line numbers
- `STRUCTURAL_FILES.md` - Build, Docker, K8s, CI/CD configs

**Function Schema:**
```json
{
  "name": "generate_foundation",
  "parameters": {
    "path": {"type": "string", "required": true},
    "output_dir": {"type": "string", "description": "Directory for generated files (default: analyzed path)"}
  }
}
```

---

### 2. `get_repository_map`
**What it does:** Maps all code definitions (classes, functions) in specified path

**When to use:** Need structured overview without generating files

**Command:**
```bash
python run.py <path> --format <json|text|markdown>
python run.py src/ --languages python,javascript
```

**Returns:** Code structure with signatures and line numbers

**Function Schema:**
```json
{
  "name": "get_repository_map",
  "parameters": {
    "path": {"type": "string", "default": "."},
    "format": {"type": "string", "enum": ["json", "text", "markdown"]},
    "languages": {"type": "array", "items": {"type": "string"}},
    "max_depth": {"type": "integer"}
  }
}
```

---

### 3. `find_impact_of_change`
**What it does:** Shows what files/code depend on a symbol (class/function)

**When to use:** Before changing code, need to know what will be affected

**Command:**
```bash
python run.py --impact-query "file.py:SymbolName"
python run.py --impact-query "auth.py:login"
```

**Returns:**
- Files that import this module
- Files that call this symbol
- Dependency chain

**Function Schema:**
```json
{
  "name": "find_impact_of_change",
  "parameters": {
    "query": {"type": "string", "pattern": "^.+:.+$", "required": true}
  }
}
```

---

### 4. `contextual_read` ⭐ MOST USEFUL
**What it does:** Reads code WITH full context - what it depends on, what calls it

**When to use:** Understanding code, refactoring, seeing complete relationships

**Command:**
```bash
python run.py --contextual-read "file.py:Symbol"
python run.py --contextual-read "file.py:100-150"
python run.py --contextual-read "api.py:handle" --show-related-code
```

**Returns:**
- The code (symbol or line range)
- What it imports (stdlib filtered out)
- What it calls (stdlib filtered out)
- Who imports it
- Who calls it (with line numbers)
- Code snippets from callers (if --show-related-code)

**Function Schema:**
```json
{
  "name": "contextual_read",
  "parameters": {
    "query": {"type": "string", "required": true},
    "show_related_code": {"type": "boolean", "default": false},
    "show_all_calls": {"type": "boolean", "default": false}
  }
}
```

**Note:** Default behavior filters out stdlib (os, sys, print, len, etc). Use `show_all_calls: true` to see everything.

---

### 5. `analyze_dependencies`
**What it does:** Full dependency graph for entire project

**When to use:** Need complete picture of all imports and calls

**Command:**
```bash
python run.py . --format impact
python run.py src/ --format impact --languages python
```

**Returns:** Complete dependency graph with all imports and function calls

**Function Schema:**
```json
{
  "name": "analyze_dependencies",
  "parameters": {
    "path": {"type": "string", "default": "."},
    "languages": {"type": "array", "items": {"type": "string"}}
  }
}
```

---

## Usage Patterns

**New codebase:**
```
1. generate_foundation(path=".")
2. Read generated files
3. Use contextual_read/find_impact as needed
```

**Before changing code:**
```
1. find_impact_of_change(query="file:symbol")
2. contextual_read(query="file:symbol")
3. Assess risk and proceed
```

**Understanding specific code:**
```
contextual_read(query="file:symbol", show_related_code=true)
```

**Bug fix:**
```
1. find_impact_of_change(query="file:function")
2. List affected files for testing
```

---

## Tool Selection Guide

| User Ask | Tool |
|----------|------|
| "What's in this repo?" | `generate_foundation` |
| "What uses this function?" | `find_impact_of_change` |
| "How does this work?" | `contextual_read` |
| "Show all classes" | `get_repository_map` |
| "Dependency graph?" | `analyze_dependencies` |
| "Safe to change X?" | `find_impact_of_change` + `contextual_read` |

---

## Output Formats

**JSON:** Machine-readable, structured data
**Markdown:** Human-readable documentation
**Text:** Simple, plain overview
**Impact:** Dependency graph format

---

## Important Notes

- **Default filtering:** Hides stdlib/built-ins (os, sys, print, len). Use `show_all_calls=true` to see all.
- **Multi-language:** Python, JavaScript, TypeScript, Go, Rust, Java, C/C++, C#, Ruby, PHP
- **Line numbers:** All tools provide exact line numbers
- **Fast:** Parallel processing, respects .gitignore

---

## ⚠️ Troubleshooting Common Issues

### Issue: "File not found" with absolute paths
**Problem:** Using absolute Windows paths in bash (e.g., `C:\Users\...`)
**Solution:** Always cd to the target directory first, then use relative file references

```bash
# ❌ DON'T: Absolute paths often fail
python run.py --contextual-read "C:\Users\project\main.py:function"

# ✅ DO: cd first, use relative paths
cd /c/Users/project
python /path/to/code-mapper/run.py --contextual-read "main.py:function"
```

### Issue: "unrecognized arguments: --project-root"
**Problem:** Using a non-existent flag
**Solution:** There is no `--project-root` flag. Navigate to the directory using `cd`

```bash
# ❌ DON'T: --project-root doesn't exist
python run.py --impact-query "file.py:symbol" --project-root /path

# ✅ DO: cd to the directory
cd /path/to/project
python /path/to/code-mapper/run.py --impact-query "file.py:symbol"
```

### Issue: Symbol not found in file
**Problem:** Wrong file path or symbol doesn't exist
**Solution:** Check available symbols using the error message output

```bash
# Error will show: "Available symbols in this file: ..."
# Use one of the listed symbols
```

### Working Directory Best Practices

**For analyzing a specific directory/module:**
```bash
cd /path/to/the/module/you/want/to/analyze
python /path/to/code-mapper/run.py --contextual-read "file.ext:symbol"
```

**For whole project foundation:**
```bash
cd /path/to/project/root
python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis
```

**Path syntax for queries:**
- Single file: `"main.py:function_name"`
- Nested file: `"internal/utils/helper.go:HelperFunc"`
- Line range: `"main.py:100-200"`
