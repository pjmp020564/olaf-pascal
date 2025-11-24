---
task_id: "generate-commit-message"
task_name: "Generate Commit Message"
dependencies: ["context.files_for_commit", "context.message"]
conditions: []
---

# Generate Commit Message

## Input Context
**Required Context Variables**: 
- `context.files_for_commit`: Array of files to commit
- `context.message`: Pre-defined message (or null)
- `context.commit_context`: Additional context (or null)
- `context.commit_type`: Type hint (or null)
- `context.message_template`: Template style (conventional|descriptive|minimal)
- `context.auto_confirm`: Skip user approval (boolean)
**Required Files**: None
**Required Tools**: git diff (to analyze changes)

## Task Instructions

### Generate or Use Message

1. **Check for Pre-Defined Message**:
   - If `context.message` exists, use it directly
   - Skip generation steps, go to step 5

2. **Analyze Changes**:
   - Run `git diff --cached --stat` to see change summary
   - Count files added, modified, deleted
   - Identify affected areas (directories, components)

3. **Determine Message Pattern**:
   
   **For Single File**:
   - Format: `Update [filename]: [description]`
   - Or: `Add [filename]` for new files
   - Or: `Fix [filename]` if commit_type is "fix"
   
   **For Multiple Files in Same Area**:
   - Format: `Update [area]: [description]`
   - Example: "Update review-diff skill: add task decomposition"
   
   **For New Features**:
   - Format: `Add [functionality]`
   - Or use conventional: `feat: [description]`
   
   **For Bug Fixes**:
   - Format: `Fix [issue]`
   - Or use conventional: `fix: [description]`
   
   **For Documentation**:
   - Format: `docs: [description]`
   
   **For Configuration**:
   - Format: `chore: [description]`

4. **Apply Template Style**:
   
   **Conventional Commits**:
   ```
   <type>(<scope>): <subject>
   
   <body>
   
   <footer>
   ```
   
   **Descriptive** (default):
   ```
   <action> <target>: <description>
   
   - Detail 1
   - Detail 2
   ```
   
   **Minimal**:
   ```
   <short description>
   ```

5. **Show Proposed Message** (if not auto_confirm):
   ```
   Proposed commit message:
   ─────────────────────────
   [generated message]
   ─────────────────────────
   
   Accept this message? (y/n/edit)
   - y: Use as-is
   - n: Provide your own
   - edit: Modify this message
   ```

6. **Handle User Response**:
   - If accepted: Use generated message
   - If rejected: Prompt for user message
   - If edit: Allow inline editing

## Output Requirements

**State Updates**:
- `context.commit_message`: Final commit message to use
- `context.message_source`: String ("pre-defined"|"generated"|"user-provided"|"edited")
- `context.message_approved`: Boolean
- `task_status.generate-commit-message`: "completed"

**Files Created**: None

**Context Passed to Next Tasks**:
- `commit_message` will be used in git commit command
