# Code Mapper

**A powerful tree-sitter based code analysis tool for understanding, documenting, and refactoring codebases.**

Code Mapper provides intelligent code analysis that goes beyond simple grep or find. It builds a semantic understanding of your codebase using AST parsing, enabling accurate dependency tracking, impact analysis, and contextual code reading.

## 🎯 What Can Code Mapper Do?

### 1. **Documentation Generation**
Automatically generate comprehensive technical documentation by understanding your code's structure, dependencies, and relationships.

### 2. **Refactoring Analysis**
Safely plan refactorings by identifying all dependencies and usages of classes, functions, and modules before making changes.

### 3. **Impact Analysis**
Understand the blast radius of changes - see exactly what will be affected when you modify a function, class, or module.

## ✨ Key Features

- 🌳 **AST-Level Parsing** – Tree-sitter based structural code analysis (more robust than plain regex)
- 🚀 **Multi-Language Support** – Python, JavaScript/TypeScript, Go, Rust, Java, C/C++, and others (as grammars are available)
- 🔍 **Structural Search** – Find definitions, calls, and imports using syntax trees rather than text-only grep
- 📊 **Multiple Formats** – Output as JSON, Markdown, or plain text for downstream tools and LLMs
- ⚡ **Parallel File Processing** – Uses a thread pool to process many files in one run (within normal Python limits)
- 🎯 **Smart Filtering** – Respects .gitignore and filters out common noise (e.g., stdlib, third-party paths)

## 🚀 Quick Start

### Installation (recommended: use the shared OLAF virtual environment)

When running code-mapper **as part of OLAF**, the recommended setup is to
use the single shared virtual environment at the repository root, managed
by the helper script `setup-olaf-venv.ps1` (see `README-INSTALLATION.md`).

From the repo root:

```powershell
./setup-olaf-venv.ps1
```

This creates/activates `.venv/` at the root and installs the dependencies
listed in this folder's `requirements.txt` into that shared environment.

If you are using code-mapper **standalone**, outside of OLAF, you can
create a local venv here instead:

```powershell
# 1) Create a virtual environment (only once)
python -m venv .venv

# 2) Activate it
./.venv/Scripts/Activate.ps1

# 3) Install dependencies for code-mapper
pip install -r requirements.txt

# 4) Run code-mapper scripts inside this venv
python run.py --help
```

If you prefer to install as a package or build a standalone binary,
typical workflows look like:

```bash
# Install as editable package (from a venv or your chosen environment)
pip install -e .
code-mapper --help

# Or build standalone binary (requires build toolchain)
./build.sh
./dist/code-mapper --help
```

## 📖 Basic Usage

### Generate Foundation Files (Recommended First Step)

```bash
# Create comprehensive project overview
python run.py --foundation <project_path>

# This generates 3 essential files:
# - PROJECT_STRUCTURE.md    # Directory tree, languages, entry points
# - CODE_MAP.md            # All classes/functions with signatures
# - STRUCTURAL_FILES.md    # Build/CI/CD/Docker/K8s configs
```

### Analyze Code Structure

```bash
# Map current directory
python run.py .

# Map with specific format
python run.py . --format json
python run.py . --format markdown

# Save to file
python run.py . -o output.json --format json

# Filter by language
python run.py . --languages python,javascript
```

### Impact Analysis

```bash
# Find what uses a specific symbol
python run.py --impact-query "file.py:MyClass"

# Find what would break if you change a function
python run.py --impact-query "utils.py:calculate_total"
```

### Contextual Code Reading

```bash
# Read code with full context (what it uses, what uses it)
python run.py --contextual-read "file.py:MyClass"

# Include code snippets from callers
python run.py --contextual-read "file.py:my_function" --show-related-code

# Read specific line range with context
python run.py --contextual-read "file.py:100-150"
```

## 📚 Documentation

- **[USE_CASES.md](USE_CASES.md)** - Detailed guide for the 3 main use cases with workflows
- **[PROMPTS.md](PROMPTS.md)** - All AI assistant prompts in one place for easy copy-paste
- **[LLM_TOOL_MANIFEST.md](LLM_TOOL_MANIFEST.md)** - Tool manifest for LLM/AI integration
- **[INSTALL.md](INSTALL.md)** - Complete installation and setup instructions
- **[PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md)** - Understanding code_mapper's own structure

## 🔧 Common Commands

```bash
# Get full codebase overview
python run.py --foundation .

# Find all usages of a class
python run.py --impact-query "models.py:User"

# Understand a function with its dependencies
python run.py --contextual-read "api.py:handle_request" --show-related-code

# Generate documentation-ready output
python run.py . --format markdown -o ARCHITECTURE.md

# Analyze dependencies
python run.py . --format impact
```

## 🎓 Use Cases

See **[USE_CASES.md](USE_CASES.md)** for detailed workflows including:

1. **Documentation Generation** - Generate comprehensive technical docs
2. **Refactoring Analysis** - Plan safe refactorings with full impact visibility
3. **Impact Analysis** - Understand change blast radius before coding

Each use case includes:
- Step-by-step workflow
- Example commands
- Sample prompts for AI assistants
- Best practices

## 🏗️ Why Code Mapper?

**Better than grep/find:**
- Understands code semantically (not just text matching)
- Filters out noise (comments, strings, third-party code)
- Tracks actual dependencies and usages

**Better than IDE "Find References":**
- Works across entire codebase, not just open files
- Generates reusable documentation
- Provides multiple output formats for different tools

**Better than manual documentation:**
- Always up-to-date with current code
- Comprehensive - never misses a dependency
- Consistent format across all projects

## 📄 License

See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Code Mapper is part of the Plandex project. Contributions welcome!

---

**Quick Links:**
- [Use Cases & Workflows →](USE_CASES.md)
- [AI Assistant Prompts →](PROMPTS.md)
- [LLM Tool Integration →](LLM_TOOL_MANIFEST.md)
- [Installation Guide →](INSTALL.md)
- [Project Structure →](PROJECT_STRUCTURE.md)
