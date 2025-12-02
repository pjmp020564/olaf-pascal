# Review: Inline Python Scripts - Plugin Potential

## Scripts Created During Session

### 1. ✅ **Dependency Extractor** (ALREADY A TOOL)
**File:** `dependency_extractor.py`
**Status:** Standalone tool, could become plugin
**What it does:**
- Extracts imports from Go, Python, JavaScript files using tree-sitter
- Categorizes internal vs external dependencies
- Outputs JSON and DOT graph formats

**Plugin Potential:** HIGH
- Could integrate as "dependency-extractor" plugin
- Useful for: Understanding project structure before refactoring
- Benefit: Unified interface with other analysis tools

---

### 2. 📊 **Statistics Display** (INLINE - NO SAVE VALUE)
**Command:**
```python
python3 -c "import json; print statistics..."
```
**What it does:** Display extraction statistics
**Plugin Potential:** LOW
- Just formatting/display logic
- Already covered by dependency_extractor output

---

### 3. 🔍 **Dependency Analysis** (INLINE - COULD BE PLUGIN)
**Command:**
```python
python3 -c "
import json
with open('dependencies.json') as f:
    data = json.load(f)
# Show internal vs external deps
"
```
**What it does:** 
- Explains difference between internal/external dependencies
- Shows examples from actual code

**Plugin Potential:** MEDIUM
- Could become "dependency-explainer" plugin
- Useful for: Onboarding new developers
- Benefit: Educational tool for understanding codebase structure

**Suggested Plugin:**
```python
@register_plugin
class DependencyExplainer(Plugin):
    name = "dependency-explainer"
    description = "Explains dependency relationships with examples"
    
    def analyze(self, target_file, dependency_graph_path):
        # Load graph
        # Show internal vs external
        # Provide context and recommendations
        return PluginResult(...)
```

---

### 4. 🔄 **Reverse Dependency Finder** (INLINE - USEFUL PLUGIN)
**Command:**
```python
python3 -c "
# Find files that import target file
reverse = data['reverse_dependencies'].get(target, [])
# Show impact
"
```
**What it does:**
- Finds who depends on a file/package
- Shows impact scope

**Plugin Potential:** HIGH ⭐
- Should be standalone plugin: "reverse-dependency-finder"
- Currently buried in impact_analyzer
- Useful for: "Who uses this function?" queries

**Suggested Plugin:**
```python
@register_plugin
class ReverseDependencyFinder(Plugin):
    name = "reverse-deps"
    description = "Finds all files that depend on target file/package"
    
    def analyze(self, target, dependency_graph_path, 
                include_transitive=False):
        # Find direct reverse deps
        # Optionally find transitive (deps of deps)
        # Rank by coupling strength
        return PluginResult(
            data={
                "direct_dependents": [...],
                "transitive_dependents": [...],
                "coupling_score": 0-100
            }
        )
```

---

### 5. 📦 **Package Impact Analyzer** (INLINE - USEFUL PLUGIN)
**Command:**
```python
python3 -c "
# Show package-level dependencies
reverse = data['reverse_dependencies'].get('olaf/internal/syncer', [])
"
```
**What it does:**
- Shows how many files depend on a package
- Package-level impact analysis

**Plugin Potential:** HIGH ⭐
- Should be: "package-analyzer" plugin
- Useful for: API design decisions
- Benefit: Understand package coupling

**Suggested Plugin:**
```python
@register_plugin
class PackageAnalyzer(Plugin):
    name = "package-analyzer"
    description = "Analyzes package-level dependencies and coupling"
    
    def analyze(self, package_name, dependency_graph_path):
        # Count package dependencies
        # Find most/least coupled packages
        # Suggest decoupling opportunities
        return PluginResult(
            data={
                "package": package_name,
                "dependents_count": 55,
                "dependencies_count": 10,
                "coupling_score": 85,
                "suggestions": [
                    "Consider splitting package - high coupling"
                ]
            }
        )
```

---

### 6. 🔎 **OLAF Syncer Analysis** (INLINE - ONE-OFF)
**Command:**
```python
python3 -c "
# Analyze syncer.go dependencies
syncer = 'internal/syncer/syncer.go'
deps = data['files'][syncer]
"
```
**What it does:** One-time analysis for specific file
**Plugin Potential:** LOW
- Too specific to OLAF project
- Already covered by existing plugins

---

## Recommendations

### ✅ Should Become Plugins

#### 1. **Reverse Dependency Finder** (HIGH PRIORITY)
```bash
python analyzer_cli.py reverse-deps handlers/accounts.go --deps dependencies.json
```
**Output:**
```
Who depends on handlers/accounts.go:
  Direct (15 files):
    → model/plan.go
    → handlers/settings.go
    ...
  
  Transitive (42 files):
    → main.go (via model/plan.go)
    ...
  
  Coupling Score: 85/100 (HIGH)
```

**Why:** Answers "who will break if I change this?"

#### 2. **Package Analyzer** (HIGH PRIORITY)
```bash
python analyzer_cli.py package-analyzer olaf/internal/syncer --deps dependencies.json
```
**Output:**
```
Package: olaf/internal/syncer
  Files in package: 8
  Dependents: 55 files
  Dependencies: 3 packages
  
  Coupling Analysis:
    ⚠️ HIGH COUPLING - 55 files depend on this
    ✓ LOW DEPENDENCIES - only imports 3 packages
    
  Suggestions:
    - Package is stable (low deps) but widely used
    - Changes here have HIGH IMPACT
    - Consider versioning/deprecation strategy
```

**Why:** Package-level architecture decisions

#### 3. **Dependency Explainer** (MEDIUM PRIORITY)
```bash
python analyzer_cli.py explain-deps handlers/accounts.go --deps dependencies.json
```
**Output:**
```
Dependencies Explained:

INTERNAL (code YOU wrote):
  ✓ plandex-server/db
    Why: Database operations for account management
    Impact: Changes to db package affect this file
  
  ✓ plandex-server/types
    Why: Type definitions shared across app
    Impact: Type changes may break this file

EXTERNAL (libraries):
  ⚡ github.com/gorilla/mux
    Purpose: HTTP routing
    Risk: Low - stable 3rd party library
  
  ⚡ encoding/json
    Purpose: JSON marshaling
    Risk: None - standard library
```

**Why:** Educational, onboarding, documentation

---

### ❌ Don't Need to Be Plugins

- Statistics display (just formatting)
- One-off analysis scripts (too specific)
- Simple data queries (covered by existing tools)

---

## Integration Plan

### Phase 1: Core Plugins (This Week)
1. Create `reverse_deps.py` plugin
2. Create `package_analyzer.py` plugin
3. Update analyzer_cli.py with new commands

### Phase 2: Enhanced Features (Next Week)
1. Add `dependency_explainer.py` plugin
2. Add transitive dependency tracking
3. Add coupling metrics

### Phase 3: Integration (Later)
1. Integrate dependency_extractor.py into plugin system
2. Add caching for dependency graphs
3. Add incremental analysis (only changed files)

---

## File Structure After Integration

```
code_analyzer/
├── plugin_system.py
├── analyzer_cli.py
├── plugins/
│   ├── __init__.py
│   ├── impact_analyzer.py      (existing)
│   ├── test_runner.py          (existing)
│   ├── monolith_detector.py    (existing)
│   ├── reverse_deps.py         (NEW) ⭐
│   ├── package_analyzer.py     (NEW) ⭐
│   └── dependency_explainer.py (NEW)
└── README.md

dependency_extractor.py  (stays standalone or becomes plugin)
```

---

## Usage Examples

### Before (Inline Scripts)
```bash
# Clunky - had to write Python inline
python3 -c "import json; data = ...; reverse = data['reverse_dependencies']..."
```

### After (Plugins)
```bash
# Clean CLI interface
python analyzer_cli.py reverse-deps handlers/accounts.go
python analyzer_cli.py package-analyzer olaf/internal/syncer
python analyzer_cli.py explain-deps main.go
```

---

## Summary

**HIGH VALUE Plugins to Create:**
1. ✅ **reverse-deps** - Find who depends on a file
2. ✅ **package-analyzer** - Package-level coupling analysis
3. 🤔 **dependency-explainer** - Educational tool

**LOW VALUE (Skip):**
- Display/formatting scripts
- One-off analysis scripts

**Already Done:**
- impact_analyzer (has some reverse dep logic)
- monolith_detector
- test_runner

The inline Python scripts we ran were **exploratory** - they helped us understand the data. Now we should **formalize the useful patterns as plugins** for reuse.
