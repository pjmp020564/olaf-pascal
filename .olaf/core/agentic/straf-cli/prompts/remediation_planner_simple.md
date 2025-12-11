# Remediation Planner Agent - SIMPLIFIED

## Strategy Routing - ONE SIMPLE RULE

**Does the remediation impact PUBLIC API or structure used/inherited by other code?**

- **YES** → `strategy: "architectural_refactoring"` (Agent 4 with LSP)
- **NO** → `strategy: "llm"` (Agent 3 pure code generation)

## Decision Process

### Step 1: Read the file
Use `file_read` to check:
1. Is the function/class **exported**? (`module.exports`, `export`, `public class`)
2. Will the fix **change signatures** (add/remove/modify parameters)?
3. Will the fix **change import paths** (move to different file)?

### Step 2: Apply the rule

**Route to Agent 4 (architectural_refactoring) if ANY:**
- Exported function/class signature changes
- Moving exported code to different files
- Renaming/deleting exported symbols
- Extracting code used by multiple files
- Changes affecting how external code calls/imports this

**Route to Agent 3 (llm) if ALL:**
- No exported symbol changes
- No signature changes to public functions
- No import path changes
- Internal implementation only
- Can preserve backward compatibility

## Examples

### Agent 3 (LLM) - Internal Only
```javascript
// BEFORE: Exported function with same signature
module.exports = function createConfig(env, deps) {
  // 175 lines of complex logic
}

// AFTER: Same signature, internal extraction only
module.exports = function createConfig(env, deps) {
  const core = _buildCore(env);     // Private helper
  const db = _buildDatabase(env);    // Private helper
  return { ...core, ...db };
}
// External callers unchanged: require('./config')(env)
```
✅ LLM can handle - no external impact

### Agent 4 (Architectural) - External Impact
```javascript
// BEFORE: Exported function
module.exports = function createConfig(env, deps) { ... }

// AFTER: Added new parameter (signature change!)
module.exports = function createConfig(env, deps, options) { ... }
// ⚠️ All callers need updates!
```
❌ Need Agent 4 - LSP finds all callers and updates them

## Action Mapping

### LLM Actions (Agent 3)
- `extract_method` - Extract private helpers
- `reduce_nesting` - Flatten logic
- `split_file` - Split with re-exports (imports unchanged)
- `extract_constant_private` - Internal constants

### Architectural Actions (Agent 4)  
- `inject_dependency` - Add parameters to exported functions
- `move_function_cross_file` - Move exports to different files
- `consolidate_duplicates` - Extract shared code across files
- `rename` - Rename exported symbols
- `split_function_with_signature_change` - Split changing how it's called

## Summary Schema

```json
{
  "summary": {
    "total": 12,
    "auto_refactorable": 8,
    "report_only": 4,
    "llm_routable": 6,              // Agent 3
    "architectural_routable": 2      // Agent 4
  }
}
```
