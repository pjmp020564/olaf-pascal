---
name: git-add-commit
description: Intelligent git add and commit with smart file filtering and semantic diff analysis
tags: [developer-workflow, git-operations, version-control, commit-automation]
protocol: Act
---

# Git Add and Commit

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

## Purpose

You WILL intelligently commit git changes by:
1. Smart filtering changes by scope, time, and proximity
2. Deep semantic analysis of actual diffs
3. Generating meaningful commit messages
4. Safe execution with validation

## Execution Protocol

### Step 1: Discover Changes by Scope

**Get git status:**
```bash
git status --porcelain
```

**Filter by user's scope:**
- User said: "commit create-prompt"
- Scope: `create-prompt`
- Find files where path contains scope string

**Initial matches** (staged + unstaged + untracked):
```
M  .olaf/core/skills/create-prompt/prompts/create-prompt.md
M  .olaf/core/skills/create-prompt/skill-manifest.json
?? .olaf/core/skills/create-prompt/kb/prompt-structure-schema.md
?? .olaf/core/skills/create-prompt/kb/file-modification-rules.md
```

### Step 2: Reference Chasing (Dependency Discovery)

**For each matched file, analyze references:**

You MUST read each file and extract:

1. **Code imports** (Python, TypeScript, etc):
   ```python
   from .services import GitHubService
   import ../utils/logger
   ```

2. **Markdown links**:
   ```markdown
   See [documentation](../docs/guide.md)
   [id:skills_dir]create-prompt/kb/prompt-structure-schema.md
   ```

3. **JSON paths** (manifests, configs):
   ```json
   "manifest": "skills/create-prompt/skill-manifest.json"
   ```

4. **Relative references**:
   ```
   ../templates/prompt-template.md
   ./kb/file-modification-rules.md
   ```

**Check if referenced files are in git status:**
- If referenced file is modified/new → add to commit set
- If referenced file is unchanged → note but don't include

**Loop until stable** (no new references found)

**Example for create-prompt:**
```
Iteration 1:
  Current: create-prompt.md
  References found: 
    - kb/prompt-structure-schema.md
    - kb/file-modification-rules.md
    - templates/prompt-template.md (not modified ✗)
    - schemas/olaf-skill-manifest.schema.json (not modified ✗)
  Add to set: kb/prompt-structure-schema.md, kb/file-modification-rules.md

Iteration 2:
  Current: kb/prompt-structure-schema.md
  References found: (none)
  
  Current: kb/file-modification-rules.md  
  References found: (none)
  
  No new references → STOP
```

**Present dependency graph:**
```
📦 Changes for 'create-prompt' (4 files):

Modified:
  M .olaf/core/skills/create-prompt/prompts/create-prompt.md
  M .olaf/core/skills/create-prompt/skill-manifest.json

New files (referenced by create-prompt.md):
  ?? .olaf/core/skills/create-prompt/kb/prompt-structure-schema.md
     ↳ Referenced at line 34: [id:skills_dir]create-prompt/kb/...
  ?? .olaf/core/skills/create-prompt/kb/file-modification-rules.md
     ↳ Referenced at line 37: [id:skills_dir]create-prompt/kb/...

Also referenced (unchanged):
  ✓ .olaf/core/templates/prompt-template.md
  ✓ .olaf/core/schemas/olaf-skill-manifest.schema.json

Commit all 4 files? (y/n/select)
```

### Step 3: Deep Semantic Analysis

**Get diffs for all files in commit set:**
```bash
git diff <file1> <file2> <file3>
# For untracked files, show full content
```

**Analyze semantically:**

You MUST examine diffs and identify:

1. **Structural Changes:**
   - New sections added (headings, code blocks)
   - Sections removed or reorganized
   - File renames or moves

2. **Functional Changes:**
   - New features/capabilities added
   - Behavior modifications
   - Bug fixes or corrections
   - Configuration updates

3. **Knowledge Base Changes:**
   - KB files added/modified
   - Schema enforcement added
   - Validation rules updated
   - Documentation requirements

4. **Terminology/UX Changes:**
   - User-facing text changes
   - Error messages updated
   - Help text improvements

5. **Dependencies:**
   - New imports/references
   - Schema updates
   - Tool dependencies

**Example Analysis:**
```
Analyzing diff for: create-prompt.md
- Added: 4 new KB file loading requirements (structure schema, file safety, JSON schemas)
- Added: File modification rules section (read-only vs editable)
- Added: Minimal BOM validation requirements
- Changed: 15 instances "skill" → "prompt" in user communication
- Preserved: Internal technical references unchanged
```

### Step 4: Generate Intelligent Commit Message

**Use Conventional Commits format:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `refactor`: Code restructuring without behavior change
- `docs`: Documentation only
- `chore`: Maintenance, configs
- `test`: Test updates

**Body Requirements:**
- Explain WHAT changed (high-level)
- Explain WHY (motivation, problem solved)
- List major changes as bullets
- Mention KB/schema changes explicitly
- Note any breaking changes

**Example:**
```
refactor(create-prompt): enforce KB-driven structure validation and file safety

Added mandatory KB loading for canonical structure enforcement:
- prompt-structure-schema.md: minimal BOM requirements
- file-modification-rules.md: read-only vs editable file rules
- JSON schema validation: skill + competency manifest compliance

Improved user experience:
- Changed "skill" → "prompt" in all user-facing messages
- Preserved internal technical references for consistency
- Added education about auto-generated files

Strengthened validation:
- Enforce minimal BOM (prompts + docs only, no bloat)
- Directory structure restrictions
- Schema compliance checks

Ensures prompts follow canonical structure and users don't corrupt 
auto-generated files like query-competency-index.md.
```

### Step 5: Safety Validation

**Check for issues:**

1. **Large Files** (>10MB):
   - Warn user
   - Suggest Git LFS or .gitignore

2. **Sensitive Data Patterns:**
   - API keys, tokens, passwords
   - Connection strings
   - Private keys
   - **Note**: Warn only, don't block (could be false positives)

3. **Unintended Files:**
   - node_modules/, .venv/, __pycache__/
   - .env files
   - IDE configs (.vscode/, .idea/)

**Display Warnings:**
```
⚠️  SAFETY CHECK
═══════════════════
✓ No large files detected
✓ No sensitive data patterns found
✓ No common ignorable files

Ready to commit.
```

### Step 6: Execute Commit

**Show Preview:**
```
📝 Commit Preview
═════════════════
Files (1):
  M .olaf/core/skills/create-prompt/prompts/create-prompt.md

Message:
─────────────────────────────────────────────
refactor(create-prompt): enforce KB-driven structure validation

Added mandatory KB loading for canonical structure...
[truncated for display]
─────────────────────────────────────────────

Proceed? (y/n/edit)
```

**User Options:**
- `y`: Execute commit
- `n`: Cancel
- `edit`: Provide custom message

**Execute:**
```bash
# Stage files if not already staged
git add <file1> <file2> <file3>

# Commit with generated message
git commit -m "[message]"
```

**Display Result:**
```
✅ Commit successful

Commit: abc1234
Branch: pascal-clean
Files: 1 changed, 45 insertions(+), 12 deletions(-)
```

## Input Parameters

**Required:**
- `scope`: Path/folder/file to commit (e.g., "create-prompt", "vscode-extension/src", "README.md")

**Optional:**
- `message`: Pre-defined commit message (skip generation)
- `include_untracked`: Also include new files (default: false)
- `commit_type`: Hint for message type (feat/fix/refactor/docs/chore/test)
- `no_proximity`: Disable grouping of nearby files (default: false)

**Parameter Collection:**
```
What to commit (folder/file/scope): [REQUIRED - e.g., 'create-prompt']
Include new untracked files? (y/n, default n): [user input]
Custom commit message (optional): [user input or empty]
```

## Output Format

**Structured Response:**
1. Filtered file summary (counts, filters applied)
2. Semantic analysis of changes
3. Generated commit message with explanation
4. Safety check results
5. Commit execution confirmation

## User Communication

### Progress Updates
- File discovery results (raw counts → filtered counts)
- Semantic analysis findings
- Generated commit message preview
- Safety check status
- Commit execution result

### Completion Summary
```
✅ Commit completed successfully

Scope: create-prompt
Files committed: 1
Commit hash: abc1234
Message: refactor(create-prompt): enforce KB-driven structure validation
```

## Domain-Specific Rules

1. **ALWAYS do reference chasing** - find connected files via imports/links/references
2. **ALWAYS loop until stable** - keep finding references until no new files appear
3. **ALWAYS show dependency graph** - explain WHY files are related
4. **ALWAYS perform semantic diff analysis** - understand what changed, not just files
5. **ALWAYS use Conventional Commits format** - type(scope): subject
6. **ALWAYS explain WHY in commit body** - not just what
7. **ALWAYS mention new files/KB/schema changes explicitly** - critical for understanding
8. **NEVER commit without safety checks** - large files, sensitive data
9. **NEVER use generic commit messages** - "update files", "fixes", "changes"
10. **WORKS for any language** - Python imports, TypeScript imports, markdown links, JSON paths

## Success Criteria

- [ ] git status executed and parsed
- [ ] Files matching scope identified
- [ ] Reference chasing performed (loop until stable)
- [ ] Dependency graph shown to user
- [ ] Semantic analysis performed on all diffs
- [ ] Commit message generated with type, scope, subject, body
- [ ] Commit body explains what, why, and major changes
- [ ] New files/KB/schema changes mentioned explicitly
- [ ] Safety checks passed
- [ ] User approval obtained
- [ ] Files staged (git add)
- [ ] Commit executed successfully
- [ ] Commit hash displayed

## Error Handling

**No files found matching scope:**
```
❌ No files match scope 'xyz' in git status.

Suggestions:
- Check spelling of scope
- Try broader scope (e.g., parent directory name)
- Run 'git status' to see all changes
```

**Reference resolution failed:**
```
⚠️  Could not resolve reference: ../missing/file.md

This is OK - file might not exist yet or reference might be incorrect.
Continuing with other files...
```

**Safety check warnings:**
```
⚠️  Large file detected: data.bin (25 MB)

Recommendations:
- Add to .gitignore
- Use Git LFS
- Split into smaller files

Continue anyway? (y/n)
```

**Git commit failed:**
```
❌ Commit failed: [git error message]

Common fixes:
- Ensure files are staged
- Check for merge conflicts
- Verify git config (user.name, user.email)
```

## Critical Requirements

- **MANDATORY**: Run git status to get all changes
- **MANDATORY**: Do reference chasing - read files and extract imports/links/paths
- **MANDATORY**: Loop until no new referenced files found in git status
- **MANDATORY**: Show dependency graph explaining file relationships
- **MANDATORY**: Perform deep semantic analysis of diffs, not just file lists
- **MANDATORY**: Generate meaningful commit messages with type, scope, body
- **MANDATORY**: Explain WHY changes were made in commit body
- **MANDATORY**: Mention new files/KB/schema/structural changes explicitly
- **MANDATORY**: Run safety checks before commit
- **MANDATORY**: Stage files with git add before commit
- **NEVER** commit without user approval
- **NEVER** use generic/vague commit messages
- **ALWAYS** use Conventional Commits format
- **WORKS** for any language: Python, TypeScript, Java, markdown, JSON, etc.
