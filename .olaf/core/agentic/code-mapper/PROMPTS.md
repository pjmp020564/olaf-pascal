# Code Mapper - AI Assistant Prompts

This document contains all the example prompts for using Code Mapper with AI assistants (GitHub Copilot, ChatGPT, Claude, etc.).

---

## ⚠️ PREREQUISITES - READ THIS FIRST

**Before using ANY prompts below, you MUST:**

1. **Read the tool manifest:** Load `LLM_TOOL_MANIFEST.md` from the code-mapper directory to understand tool syntax and capabilities
2. **Navigate to target directory:** Always `cd` to the directory you want to analyze BEFORE running commands
3. **Use relative paths:** Reference the code-mapper tool using relative paths from your working directory

**Example workflow:**
```bash
# Step 1: cd to your project directory
cd /path/to/your/project

# Step 2: Run code-mapper from there using relative path
python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis
```

**Common mistakes to avoid:**
- ❌ Running commands from code-mapper directory
- ❌ Using absolute Windows paths (C:\...) in bash
- ❌ Trying to use `--project-root` flag (doesn't exist)
- ✅ cd to target directory first, then use relative file paths

---

## 📚 Documentation Generation Prompts

### Prompt 1: Initial Documentation Request (Deep Analysis)

```
I need to generate technical documentation for this codebase. Please:

0. **FIRST: Read the code-mapper LLM_TOOL_MANIFEST.md to understand tool syntax**
1. Navigate to the project root directory (cd /path/to/project)
2. Run: python /path/to/code-mapper/run.py --foundation . --output-dir ./analysis

3. **START WITH STRUCTURAL_FILES.md - This is your system discovery map:**
   - Read STRUCTURAL_FILES.md FIRST to identify all tools/applications in the repository
   - Look for build files that indicate separate executables:
     * package.json (Node/JS/TS) → check "main" or "bin" fields
     * go.mod (Go) → look for surrounding main.go files
     * pom.xml (Java) → look for <mainClass> or Application.java
     * requirements.txt/setup.py/pyproject.toml (Python) → look for entry_points, run.py, __main__.py, cli.py
     * Cargo.toml (Rust) → look for [[bin]] sections
   - Each build file = one tool/service/application
   - Note the directory path of each build file - this tells you where to search next

4. **For EACH build file found in STRUCTURAL_FILES.md, explore its surroundings:**
   - Read the build file itself to understand:
     * Entry points (main field, bin field, entry_points, console_scripts)
     * Dependencies (what libraries/frameworks it uses)
     * Project name and purpose
   - Check PROJECT_STRUCTURE.md for the directory containing that build file
   - Use CODE_MAP.md to find code definitions in that directory
   - Example workflow for Python tool with setup.py:
     * Read setup.py → find entry_points: {"console_scripts": ["tool=module.main:main"]}
     * Check CODE_MAP.md for module/main.py definitions
     * Run: python /path/to/code-mapper/run.py --contextual-read "module/main.py:main" --show-related-code

5. **Analyze EACH identified tool/application systematically:**
   - For EACH entry point found (from build file analysis):
     * Run --contextual-read on the main entry function/class to see what it initializes
     * Run --impact-query on the main entry to see what depends on it
     * Document: Tool name, purpose, entry point, key dependencies
   - Example for VSCode extension (package.json with "main": "./dist/extension.js"):
     * Check source: look for src/extension.ts in CODE_MAP.md
     * Run: python /path/to/code-mapper/run.py --contextual-read "src/extension.ts:activate"
     * Run: python /path/to/code-mapper/run.py --impact-query "src/extension.ts:activate"

6. **Trace Core Services and Dependencies:**
   - From contextual-read results, identify core services/managers/controllers initialized
   - For EACH core service:
     * Run --impact-query to find who uses it
     * Run --contextual-read to understand its implementation
   - Build dependency graph: what imports what, what calls what

7. **Analyze Infrastructure and Configuration (from STRUCTURAL_FILES.md):**
   - CI/CD: .github/workflows/, .gitlab-ci.yml, Jenkinsfile, .circleci/
   - Containerization: Dockerfile, docker-compose.yml
   - Orchestration: helm/, kubernetes/, k8s/
   - IaC: terraform/, cloudformation/, bicep/
   - Document deployment architecture and runtime environment

8. **Create comprehensive architecture document:**
   - **System Overview**: List ALL tools/services/applications (from STRUCTURAL_FILES.md analysis)
   - **Entry Points Map**: Table with [Tool Name | Build File | Entry Point | Purpose]
   - **Technology Stack**: Languages, frameworks, build tools per application
   - **Core Services**: Key classes/modules and dependency chains (from impact analysis)
   - **Data Flow**: How components interact (from contextual-read analysis)
   - **Infrastructure**: Deployment, containerization, CI/CD pipelines
   - **Critical Dependencies**: What would break if modified (from impact-query)

**Critical workflow summary:**
1. Read STRUCTURAL_FILES.md → find all build files
2. For each build file → read it to find entry points
3. For each entry point → use CODE_MAP.md to locate source
4. For each source → use --contextual-read and --impact-query
5. Synthesize findings into architecture document

This approach ensures you discover ALL tools in the system before diving deep into any one tool.
```

### Prompt 2: Deep Dive Documentation

```
Based on the foundation files in ./analysis, I want detailed documentation for the [SPECIFIC MODULE/COMPONENT]. Please:

0. **FIRST: Ensure you've read LLM_TOOL_MANIFEST.md**
1. Navigate to the module/directory you want to analyze (cd /path/to/module)
2. Use --contextual-read to understand the main classes in this module
   Example: python /path/to/code-mapper/run.py --contextual-read "file.py:ClassName" --show-related-code
3. Use --impact-query to find all dependencies and usages
   Example: python /path/to/code-mapper/run.py --impact-query "file.py:ClassName"
3. Document:
   - Purpose and responsibilities of each class
   - Public APIs and their usage
   - Internal dependencies
   - External dependencies (what uses this module)
   - Configuration and setup requirements

Output should be in markdown format suitable for developer documentation.
```

### Prompt 3: End-to-End Flow Documentation

```
I need to document how [SPECIFIC FEATURE/WORKFLOW] works end-to-end. Please:

1. Start from the entry point in ./analysis/CODE_MAP.md
2. Use --contextual-read and --impact-query to trace the complete execution flow
3. Create a sequence diagram or flowchart showing:
   - Which modules are involved
   - Order of execution
   - Data transformations
   - External service calls
   - Error handling paths

Include code snippets for key decision points and transformations.
```

---

## 🔧 Refactoring Analysis Prompts

### Prompt 1: Refactoring Impact Assessment

```
I want to refactor [CLASS/FUNCTION] in [FILE]. Before making changes, please:

1. Run: python run.py --impact-query "[FILE]:[SYMBOL]"
2. Run: python run.py --contextual-read "[FILE]:[SYMBOL]" --show-related-code
3. Analyze and report:
   - How many files depend on this?
   - What are the current interfaces/contracts?
   - Are there any circular dependencies?
   - What's the risk level of this refactoring? (low/medium/high)
   - What's the recommended refactoring strategy?

Provide a detailed impact assessment before we proceed.
```

### Prompt 2: Safe Refactoring Plan

```
I need to [DESCRIBE REFACTORING - e.g., "split this large class", "extract this interface", "rename this function"]. Please:

1. Use --impact-query to find all usages
2. Use --contextual-read to understand current implementation
3. Create a detailed refactoring plan that includes:
   - Step-by-step execution order
   - Files that need changes (in order)
   - Interface changes and migration strategy
   - Tests that need to be updated
   - Risk mitigation strategies
   - Rollback plan if issues arise

Ensure the plan maintains backward compatibility where possible.
```

### Prompt 3: Dependency Cleanup Analysis

```
I want to clean up dependencies and remove unused code. Please:

1. Run: python run.py --foundation .
2. Analyze CODE_MAP.md to identify:
   - Classes/functions with no references in impact queries
   - Modules with circular dependencies
   - Dead code that can be safely removed
   - Overly complex dependency chains

For each issue found:
- Explain the problem
- Assess the safety of removal/refactoring
- Suggest the cleanup approach
- Provide the specific commands to execute

Prioritize by impact (remove dead code first, then simplify dependencies).
```

---

## 🎯 Impact Analysis Prompts

### Prompt 1: Change Impact Assessment

```
I need to modify [FILE]:[FUNCTION/CLASS]. Before I make changes, please assess the impact:

1. Run: python run.py --impact-query "[FILE]:[SYMBOL]"
2. For each dependent file found, run: python run.py --contextual-read "[FILE]:[SYMBOL]"
3. Generate an impact report that includes:
   - Total number of files affected
   - Risk level (low/medium/high)
   - Critical paths (if any)
   - Required test coverage
   - Recommended testing strategy
   - Safe change approach

Highlight any dependencies in production-critical code paths.
```

### Prompt 2: API Change Planning

```
I want to change the signature/behavior of [API/FUNCTION]. Please analyze:

1. Run --impact-query to find all callers
2. Run --contextual-read with --show-related-code for each caller
3. For this API change, determine:
   - Can we make it backward compatible?
   - How many callers need updates?
   - What's the migration path?
   - Are there any dangerous usage patterns?
   - What's the recommended deprecation strategy?

Provide a detailed plan for rolling out this change safely.
```

### Prompt 3: Dependency Risk Analysis

```
I'm concerned about dependencies on [MODULE/LIBRARY]. Please analyze the risk:

1. Run: python run.py --foundation .
2. Use --impact-query to trace all usages of this module
3. Generate a risk report covering:
   - How deeply embedded is this dependency?
   - What would break if we removed/replaced it?
   - Are there alternative implementations available?
   - What's the cost/effort of removing this dependency?
   - Is this dependency in critical paths?

Recommend whether to: keep as-is, isolate/wrap, or remove/replace.
```

---

## 🚀 Quick Reference Templates

### Generic Analysis Prompt

```
Please analyze [FILE/MODULE/CLASS/FUNCTION] using code_mapper:

1. Run: python run.py --foundation . (if not done yet)
2. Run: python run.py --impact-query "[TARGET]"
3. Run: python run.py --contextual-read "[TARGET]" --show-related-code
4. Summarize:
   - What this code does
   - What it depends on
   - What depends on it
   - Any notable patterns or issues
```

### Before-Change Checklist Prompt

```
Before I modify [TARGET], please complete this safety checklist:

[ ] Run --foundation to ensure we have the current state
[ ] Run --impact-query to find all dependencies
[ ] Identify test coverage for affected code
[ ] Check for circular dependencies
[ ] Note any production-critical paths
[ ] Estimate risk level (low/medium/high)
[ ] Recommend safest approach to make the change

Provide results for each checklist item.
```

### Documentation Sprint Prompt

```
I need complete documentation for this project. Please:

1. Generate foundation files for the entire codebase
2. Create documentation sections for:
   - Architecture Overview
   - Core Components
   - API Reference
   - Data Models
   - Infrastructure & Deployment
   - Testing Strategy

For each section:
- Use appropriate code_mapper commands
- Include diagrams where helpful
- Provide code examples
- Link related components

Output as markdown files ready for documentation site.
```

---

## 💡 Customization Tips

### Placeholders to Replace

When using these prompts, replace:
- `[FILE]` - with actual file path (e.g., `src/api.py`)
- `[SYMBOL]` - with class/function name (e.g., `UserController`)
- `[MODULE/COMPONENT]` - with module name (e.g., `authentication module`)
- `[SPECIFIC FEATURE/WORKFLOW]` - with feature name (e.g., `user login flow`)
- `[TARGET]` - with file:symbol (e.g., `models.py:User`)

### Adjusting Depth

Add these modifiers to prompts as needed:
- "Focus on high-level overview" - less detail, faster
- "Include implementation details" - more depth
- "Show code snippets" - add `--show-related-code`
- "Include all dependencies" - add `--show-all-calls`

### Output Format

Specify desired output format:
- "Create a markdown document"
- "Generate a JSON report"
- "Produce a text summary"
- "Draw a diagram/flowchart"

---

## 🔗 See Also

- [README.md](README.md) - Main documentation
- [USE_CASES.md](USE_CASES.md) - Detailed use case workflows
- [INSTALL.md](INSTALL.md) - Installation instructions
