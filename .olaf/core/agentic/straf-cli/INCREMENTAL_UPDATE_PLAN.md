# Incremental Update Feature Plan

## Overview

Implement smart incremental updates that only reprocess endpoints whose source files have changed since the last documentation generation, saving time and API costs.

## Current Behavior

- Every run processes ALL discovered endpoints
- Generates complete documentation from scratch
- No awareness of what changed since last run
- Wasteful for large codebases with few changes

## Target Behavior

- Detect what changed since last run
- Only process modified/new/deleted endpoints
- Preserve existing documentation for unchanged endpoints
- Reduce processing time by 80-95% for typical updates

---

## Implementation Strategy

### 1. Extract Last Run Metadata

**Source:** `documentation.md` header

```markdown
# API Documentation

**Generated:** 2025-12-04 09:56:13
**Total Endpoints:** 50
```

**Extract:**
- Last generation timestamp
- List of documented endpoints from TOC

**Method:** `_extract_documentation_metadata(doc_file: str) -> Dict`

**Returns:**
```python
{
    'last_generated': datetime(2025, 12, 4, 9, 56, 13),
    'documented_endpoints': ['sleep', 'wake_up', '/api/users', ...],
    'endpoint_metadata': {
        'sleep': {
            'file': 'examples/async_.py',
            'line': 45,
            'type': 'SOAP'
        },
        ...
    }
}
```

---

### 2. Get Changed Files from Git

**Command:** `git diff --name-only --diff-filter=AMRD {since_date}`

**Filters:**
- A = Added files
- M = Modified files  
- R = Renamed files
- D = Deleted files

**Method:** `_get_changed_files_since(repo_path: str, since_date: datetime) -> Dict`

**Returns:**
```python
{
    'added': ['src/api/new_endpoint.py'],
    'modified': ['examples/async_.py', 'handlers/user.go'],
    'renamed': [('old_path.py', 'new_path.py')],
    'deleted': ['deprecated/old_api.py']
}
```

---

### 3. Match Endpoints to Changed Files

**Logic:**
```python
for endpoint in discovered_endpoints:
    # Check if source file was modified
    if endpoint.file_path in changed_files['modified']:
        needs_update = True
    
    # Check if source file is new
    elif endpoint.file_path in changed_files['added']:
        is_new = True
    
    # Check if source file was deleted
    elif endpoint.file_path in changed_files['deleted']:
        mark_deprecated = True
    
    # Check if endpoint exists in old docs
    elif endpoint.endpoint not in old_metadata['documented_endpoints']:
        is_new = True
    
    else:
        # Unchanged - skip processing
        needs_update = False
```

**Method:** `_classify_endpoints_by_change_status(endpoints, changed_files, old_metadata) -> Dict`

**Returns:**
```python
{
    'new': [APIEndpoint(...), ...],           # Not in old docs
    'modified': [APIEndpoint(...), ...],      # Source changed
    'deleted': [APIEndpoint(...), ...],       # Source deleted
    'unchanged': [APIEndpoint(...), ...],     # Skip processing
    'renamed': [(old, new), ...]              # Handle rename
}
```

---

### 4. Process Only What Changed

**Stage 2 Modification:**

```python
def _stage2_analysis_generation(self, apis, verbose, incremental_mode=False):
    if incremental_mode:
        # Only process new + modified endpoints
        apis_to_process = [a for a in apis if a.needs_update]
        print(f"[INCREMENTAL] Processing {len(apis_to_process)} changed endpoints")
        print(f"[INCREMENTAL] Skipping {len(apis) - len(apis_to_process)} unchanged")
    else:
        # Full processing (current behavior)
        apis_to_process = apis
```

---

### 5. Merge Documentation

**Merging Strategy:**

1. **Load existing documentation** (already done in `_save_documentation`)
2. **Remove deprecated endpoints** from TOC and content
3. **Update modified endpoints** - replace old sections
4. **Add new endpoints** - append to content
5. **Preserve unchanged endpoints** - keep as-is
6. **Update header metadata** - new timestamp, updated count

**Enhancement to `_save_documentation`:**

```python
def _save_documentation(self, apis, output_file, change_status=None):
    # ... existing code ...
    
    if change_status:
        # Remove deprecated endpoints
        for endpoint in change_status['deleted']:
            if endpoint.endpoint in existing_endpoints:
                existing_endpoints.remove(endpoint.endpoint)
                # Remove from existing_content
        
        # Only add/update changed endpoints
        endpoints_to_write = change_status['new'] + change_status['modified']
    else:
        # Full mode - write all
        endpoints_to_write = apis
```

---

### 6. CLI Flag

Add `--incremental` flag to enable feature:

```bash
python cli.py document-api \
  --repo /path/to/repo \
  --output /path/to/output \
  --incremental
```

**Behavior:**
- If `--incremental` and documentation exists → incremental mode
- If `--incremental` but no existing docs → full mode (first run)
- If no flag → full mode (current behavior)

---

## Implementation Files

### New Methods in `api_documentation_agents.py`

```python
class APIDocumentationOrchestrator:
    
    def _extract_documentation_metadata(
        self, 
        doc_file: str
    ) -> Optional[Dict[str, Any]]:
        """Extract metadata from existing documentation file"""
        pass
    
    def _get_changed_files_since(
        self, 
        repo_path: str, 
        since_date: datetime
    ) -> Dict[str, List[str]]:
        """Get files changed since date using git diff"""
        pass
    
    def _classify_endpoints_by_change_status(
        self,
        endpoints: List[APIEndpoint],
        changed_files: Dict[str, List[str]],
        old_metadata: Dict[str, Any]
    ) -> Dict[str, List[APIEndpoint]]:
        """Classify endpoints as new/modified/deleted/unchanged"""
        pass
    
    def _mark_endpoint_change_status(
        self,
        endpoints: List[APIEndpoint],
        change_status: Dict[str, List[APIEndpoint]]
    ) -> List[APIEndpoint]:
        """Mark each endpoint with its change status"""
        pass
```

### Update `execute_workflow()` Method

```python
def execute_workflow(
    self,
    repo_path: str,
    output_folder: str,
    incremental: bool = False,  # NEW PARAMETER
    ...
):
    # ... existing discovery ...
    
    if incremental:
        # Check if documentation exists
        doc_file = os.path.join(output_folder, 'documentation.md')
        
        if os.path.exists(doc_file):
            # Extract metadata
            old_metadata = self._extract_documentation_metadata(doc_file)
            
            # Get changed files
            changed_files = self._get_changed_files_since(
                repo_path, 
                old_metadata['last_generated']
            )
            
            # Classify endpoints
            change_status = self._classify_endpoints_by_change_status(
                apis, changed_files, old_metadata
            )
            
            # Only process what changed
            apis_to_process = change_status['new'] + change_status['modified']
            
            print(f"[INCREMENTAL] {len(apis_to_process)} to process")
            print(f"[INCREMENTAL] {len(change_status['unchanged'])} unchanged")
            print(f"[INCREMENTAL] {len(change_status['deleted'])} deprecated")
        else:
            # First run - full mode
            print("[INCREMENTAL] No existing docs, running full mode")
            incremental = False
```

### Update CLI (`cli.py`)

```python
@app.command()
def document_api(
    repo: str = typer.Option(..., help="Repository path"),
    output: str = typer.Option(..., help="Output folder"),
    incremental: bool = typer.Option(False, "--incremental", "-i", 
                                     help="Only process changed endpoints"),
    ...
):
    result = orchestrator.execute_workflow(
        repo_path=repo,
        output_folder=output,
        incremental=incremental,  # Pass flag
        ...
    )
```

---

## Edge Cases to Handle

### 1. **Git Not Available**
- Fallback to full mode with warning
- Check: `git rev-parse --git-dir`

### 2. **Repository Not a Git Repo**
- Fallback to full mode with warning
- Detect before attempting git commands

### 3. **No Previous Documentation**
- First run → full mode automatically
- Print message: "No existing documentation, running full mode"

### 4. **Renamed Files**
- Git tracks renames (`git diff --diff-filter=R`)
- Match old endpoint to new file path
- Update documentation with new path

### 5. **Multiple Endpoints in One File**
- If file changed, update ALL endpoints in that file
- Group endpoints by file_path for efficiency

### 6. **Documentation File Manually Edited**
- Parse carefully with error handling
- If parse fails → warn and run full mode

### 7. **Endpoint Moved Between Files**
- Appears as: deleted in old file, new in new file
- Consider as "modified" if endpoint name matches

---

## Testing Strategy

### Test Case 1: First Run (No Existing Docs)
```bash
# Should run full mode
python cli.py document-api --repo /test-repo --output /out --incremental
# Expected: Full processing, creates new documentation
```

### Test Case 2: No Changes
```bash
# Run twice with no code changes
python cli.py document-api --repo /test-repo --output /out --incremental
python cli.py document-api --repo /test-repo --output /out --incremental
# Expected: Second run processes 0 endpoints
```

### Test Case 3: One File Modified
```bash
# Modify one source file
touch test-repos/spyne/examples/async_.py
python cli.py document-api --repo /test-repo --output /out --incremental
# Expected: Only endpoints in async_.py are reprocessed
```

### Test Case 4: New Endpoint Added
```bash
# Add new endpoint file
cp new_api.py test-repos/src/
python cli.py document-api --repo /test-repo --output /out --incremental
# Expected: Only new endpoint processed, added to docs
```

### Test Case 5: Endpoint Deleted
```bash
# Remove source file
rm test-repos/src/deprecated_api.py
python cli.py document-api --repo /test-repo --output /out --incremental
# Expected: Endpoint removed from documentation
```

---

## Success Criteria

- [ ] Incremental mode correctly identifies changed files
- [ ] Only changed endpoints are sent to Bedrock
- [ ] Unchanged endpoints preserved in documentation
- [ ] Deleted endpoints removed from documentation
- [ ] New endpoints added to documentation
- [ ] Token usage reduced by ~80-95% for typical updates
- [ ] Execution time reduced proportionally
- [ ] Falls back gracefully when git unavailable
- [ ] Works correctly on first run (no existing docs)
- [ ] Documentation merge preserves formatting and structure

---

## Performance Impact

### Before (Full Mode)
- 50 endpoints discovered
- 50 endpoints processed with Bedrock
- ~500K tokens consumed
- ~120 seconds execution time

### After (Incremental Mode - 3 files changed)
- 50 endpoints discovered
- 3 endpoints processed with Bedrock (94% reduction)
- ~30K tokens consumed (94% reduction)
- ~15 seconds execution time (87.5% reduction)

---

## Priority

**HIGH** - This feature dramatically improves efficiency for:
- Large codebases with many endpoints
- CI/CD pipelines (documentation on every commit)
- Iterative development (frequent small changes)
- Cost-conscious users (reduce Bedrock API costs)

---

## Implementation Order

1. ✅ **Source file references** (COMPLETED - current session)
2. **Extract documentation metadata** (read timestamp, TOC)
3. **Git integration** (get changed files since date)
4. **Endpoint classification** (new/modified/deleted/unchanged)
5. **Selective processing** (only process what changed)
6. **Smart merging** (update docs without recreating all)
7. **CLI flag** (`--incremental`)
8. **Testing** (all edge cases)
9. **Documentation** (README update)

---

## Notes

- Git integration is optional - graceful fallback to full mode
- Can be enhanced later with more sophisticated change detection
- Consider storing endpoint metadata in JSON for faster parsing
- Could add `--force-full` flag to override incremental mode
- May want to add summary report showing what was updated
