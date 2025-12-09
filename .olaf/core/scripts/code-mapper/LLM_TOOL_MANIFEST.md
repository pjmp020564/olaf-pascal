# Code-Mapper LLM Tool Manifest

This document helps AI assistants understand how to use the code-mapper tools effectively.

## Overview

Code-mapper is a **Tree-sitter based** code analysis toolkit. It provides:
- Fast syntactic analysis of codebases
- Multi-language support (Python, Java, JavaScript, TypeScript, Go, Rust, C/C++, etc.)
- Foundation file generation for codebase understanding
- Impact analysis for change planning
- Contextual code reading

**Important**: Code-mapper uses **syntactic analysis only** (not semantic/LSP). For refactoring validation, use IDE tools and tests.

---

## Quick Start

```bash
# Navigate to the project you want to analyze
cd /path/to/your/project

# Run code-mapper (adjust path to where code-mapper is installed)
python /path/to/code-mapper/run.py --foundation-lite .

# Output goes to: .olaf/work/staging/code-mapper/<repo-name>/
```

---

## Main Commands

### 1. Foundation Generation (Recommended First Step)

Generate overview files for understanding a codebase:

```bash
# Lite mode (fast) - generates 3 files
python run.py --foundation-lite .

# Full mode - generates 4 files (includes detailed code-map.md)
python run.py --foundation .

# Custom output directory (optional)
python run.py --foundation-lite . --output-dir ./my-analysis
```

**Default output location:** `.olaf/work/staging/code-mapper/<repo-name>/`

**Output files:**
| File | Description |
|------|-------------|
| `project-structure.md` | Directory tree (4 levels) + language breakdown |
| `code-index.md` | Concise index: file → definitions, imports, calls |
| `structural-files.md` | Build files, CI/CD, Docker, K8s configs |
| `code-map.md` | (Full mode only) Detailed definitions with signatures |

### 2. Impact Query

Analyze what would be affected by modifying a symbol:

```bash
python run.py --impact-query "path/to/file.py:ClassName"
python run.py --impact-query "path/to/file.py:function_name"
```

**Shows:**
- Files that import the module
- Files that call the symbol
- Internal dependencies
- Recommended testing scope

### 3. Contextual Read

Read code with full context of its dependencies:

```bash
# Read a specific symbol
python run.py --contextual-read "path/to/file.py:ClassName"

# Read specific lines
python run.py --contextual-read "path/to/file.py:100-150"

# Include related code from other files
python run.py --contextual-read "path/to/file.py:ClassName" --show-related-code
```

### 4. Direct Mapping

Map code structure to various formats:

```bash
# JSON output (for programmatic use)
python run.py . -f json -o code_map.json

# Markdown output
python run.py . -f markdown -o code_map.md

# Concise index format
python run.py . -f md-index -o code_index.md

# Tree format (full AST)
python run.py . -f tree
```

---

## Common Options

| Option | Description |
|--------|-------------|
| `-o FILE` | Output to file instead of stdout |
| `-f FORMAT` | Output format: `json`, `text`, `markdown`, `tree`, `md-index` |
| `--max-depth N` | Limit directory recursion depth |
| `--languages python,java` | Filter to specific languages |
| `-v` | Verbose output |
| `--output-dir DIR` | Output directory for foundation files |

---

## Typical Workflows

### Understanding a New Codebase

```bash
cd /path/to/project
python /path/to/code-mapper/run.py --foundation-lite .

# Output is in: .olaf/work/staging/code-mapper/<project-name>/
# Read the generated files:
# 1. project-structure.md - directory layout
# 2. code-index.md - what's in each file
# 3. structural-files.md - build/CI/CD setup
```

### Planning a Refactoring

```bash
# 1. Check what depends on the symbol you want to change
python run.py --impact-query "module/file.py:OldClassName"

# 2. Read the symbol with context
python run.py --contextual-read "module/file.py:OldClassName" --show-related-code
```

### Exploring a Specific Module

```bash
# Map just one directory
python run.py src/module/ -f md-index

# Or with full details
python run.py src/module/ -f markdown
```

---

## Supported Languages

Tree-sitter grammars are loaded for:
- Python (`.py`)
- JavaScript (`.js`, `.mjs`)
- TypeScript (`.ts`, `.tsx`)
- Java (`.java`)
- Go (`.go`)
- Rust (`.rs`)
- C/C++ (`.c`, `.cpp`, `.h`, `.hpp`)
- C# (`.cs`)
- Ruby (`.rb`)
- PHP (`.php`)
- Bash (`.sh`)
- Kotlin (`.kt`)
- Swift (`.swift`)
- Scala (`.scala`)
- And more...

---

## Limitations

Code-mapper uses **syntactic analysis** (Tree-sitter), not semantic analysis:

| Can Do | Cannot Do |
|--------|-----------|
| Find all definitions | Resolve types across files |
| Extract imports as written | Understand inheritance chains |
| Detect function calls syntactically | Know which implementation is called |
| Fast parallel processing | Guarantee 100% cross-file accuracy |

**For semantic validation**, use:
- IDE refactoring tools
- Type checkers (mypy, pyright, tsc)
- Automated tests
