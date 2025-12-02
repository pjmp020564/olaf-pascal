# Code Analyzer - Modular Plugin System

A flexible, plugin-based system for analyzing code quality, impact, and test coverage.

## Features

Each plugin is **independent** and can be used separately:

### 🎯 Impact Analyzer
- Finds files affected by changes
- Identifies reverse dependencies
- Locates related test files
- Assesses impact level (low/medium/high/critical)

### 🧪 Test Runner
- Finds existing tests for affected files
- Identifies files without tests
- Generates test stubs automatically
- Runs tests (Go, Python, JavaScript)

### 🏗️ Monolith Detector
- Analyzes file complexity
- Detects overly large/complex files
- Suggests refactoring strategies
- Groups related functions for extraction

## Installation

```bash
# Install tree-sitter for dependency extraction (optional)
pip install tree-sitter

# No other dependencies needed!
```

## Usage

### List Available Plugins
```bash
python analyzer_cli.py list-plugins
```

### Impact Analysis
Find what's affected when you modify a file:
```bash
python analyzer_cli.py impact app/server/handlers/accounts.go
```

### Test Analysis
Check test coverage for a file and its dependencies:
```bash
python analyzer_cli.py test app/server/handlers/accounts.go
```

### Monolith Detection
Check if a file needs refactoring:
```bash
python analyzer_cli.py monolith app/server/handlers/accounts.go
```

### Full Analysis
Run all analyses together:
```bash
python analyzer_cli.py full app/server/handlers/accounts.go
```

## Plugin Architecture

### Creating a New Plugin

```python
from plugin_system import Plugin, PluginResult, register_plugin

@register_plugin
class MyPlugin(Plugin):
    @property
    def name(self) -> str:
        return "my-plugin"
    
    @property
    def description(self) -> str:
        return "What my plugin does"
    
    def get_required_params(self) -> List[str]:
        return ["param1", "param2"]
    
    def get_optional_params(self) -> Dict[str, Any]:
        return {"optional_param": "default_value"}
    
    def analyze(self, param1, param2, optional_param="default") -> PluginResult:
        # Your analysis logic here
        return PluginResult(
            plugin_name=self.name,
            success=True,
            data={"result": "data"},
            warnings=["Optional warning"]
        )
```

### Using Plugins Programmatically

```python
from plugin_system import registry
from plugins import impact_analyzer

# Run a plugin
result = registry.run(
    "impact-analyzer",
    target_file="handlers/accounts.go",
    dependency_graph_path="dependencies.json"
)

if result.success:
    print(result.data)
else:
    print(result.errors)
```

## Examples

### Example 1: Find Impact Before Refactoring
```bash
# Check what will be affected
python analyzer_cli.py impact db/account_helpers.go

# Output shows:
# - 55 files depend on plandex-server/db
# - Impact level: CRITICAL
# - Specific files that import this
```

### Example 2: Ensure Test Coverage
```bash
# Check tests for a file
python analyzer_cli.py test handlers/accounts.go

# Output shows:
# - Existing tests: handlers/accounts_test.go
# - Missing tests: db/account_helpers.go
# - Generates test stubs for missing files
```

### Example 3: Detect Refactoring Needs
```bash
# Analyze file complexity
python analyzer_cli.py monolith handlers/contexts.go

# Output shows:
# - Complexity score: 75/100
# - Suggests extracting function groups
# - Recommends splitting file
```

## Output Format

All plugins return a standard `PluginResult`:

```python
{
    "plugin_name": "impact-analyzer",
    "success": True,
    "data": {
        # Plugin-specific results
    },
    "errors": [],
    "warnings": ["⚠️ Optional warnings"]
}
```

## Use Cases

### Before Making Changes
1. **Impact Analysis** → See what will be affected
2. **Monolith Detection** → Check if file needs cleanup first
3. **Test Analysis** → Ensure tests exist

### During Code Review
1. **Impact Analysis** → Validate change scope
2. **Test Analysis** → Verify test coverage
3. **Monolith Detection** → Flag complexity issues

### Refactoring Workflow
1. **Monolith Detection** → Identify extraction candidates
2. **Impact Analysis** → See dependencies
3. **Test Analysis** → Run affected tests
4. Refactor with confidence!

## Plugin Directory Structure

```
code_analyzer/
├── plugin_system.py          # Core plugin architecture
├── analyzer_cli.py           # CLI interface
├── plugins/
│   ├── __init__.py
│   ├── impact_analyzer.py    # Impact analysis
│   ├── test_runner.py        # Test management
│   └── monolith_detector.py  # Complexity detection
└── README.md
```

## Dependencies

Required:
- `dependencies.json` (from dependency_extractor.py)

Optional:
- `tree-sitter` (for extracting dependencies)
- `pytest` (for running Python tests)
- `go` (for running Go tests)

## Future Plugins

Potential additions:
- **Security Scanner** → Find vulnerabilities
- **Performance Analyzer** → Detect bottlenecks
- **API Change Detector** → Find breaking changes
- **Documentation Generator** → Auto-generate docs

## License

Same as Plandex project
