---
name: share-skills-with-team
description: Share custom skills, competencies, and knowledge base with your team repository
tags: [sharing, team, repository, git, collaboration, prompt-engineer]
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

## Input Parameters
You MUST request these parameters if not provided by the user:
- **selection_mode**: "interactive"|"all-custom" - How to select items to share (OPTIONAL - default: interactive)
- **include_kb**: boolean - Whether to include knowledge base articles (OPTIONAL - default: true)
- **commit_message**: string - Custom commit message (OPTIONAL - will generate if not provided)
- **auto_push**: boolean - Whether to automatically push after commit (OPTIONAL - default: false)

## User Interaction Protocol
You MUST follow the established interaction protocol strictly:
- You WILL use Propose-Confirm-Act protocol for this skill
- Committing to repository has high impact on team

## Process

### 1. Discovery Phase
You WILL scan and identify shareable items:

**Scan Skills:**
- Check `.olaf/core/skills/` for custom skills (non-kernel, user-created)
- Look for skills with `status: "experimental"` or `exposure: "public"`
- Exclude kernel/framework skills

**Scan Competencies:**
- Check `.olaf/core/competencies/` or competency directories
- Identify user-created competency packages
- Look for `my-prompts` or custom competencies

**Scan Knowledge Base (if include_kb=true):**
- Check `.olaf/data/kb/` for custom KB articles
- Look for domain-specific knowledge bases
- Identify KB index files

**Display Findings:**
You WILL present to user:
```
Found the following items to potentially share:

Skills (X found):
  ✓ skill-name-1 - Brief description
  ✓ skill-name-2 - Brief description
  
Competencies (X found):
  ✓ competency-name-1 - Brief description
  
Knowledge Base (X found):
  ✓ kb/topic-1 - Brief description
  ✓ kb/topic-2 - Brief description
```

### 2. Selection Phase
You WILL handle selection based on mode:

**If selection_mode="interactive":**
- Ask user: "Which items would you like to share with your team?"
- Accept comma-separated list or numbers
- Confirm selection with user

**If selection_mode="all-custom":**
- Select all non-kernel, user-created items automatically
- Display list and confirm with user

**Validate Selection:**
- Ensure at least one item selected
- Verify paths exist
- Check items are not already committed (optional - informational only)

### 3. Git Configuration Phase
You WILL configure version control to track selected items:

**Check Current Ignore Rules:**
- Read `.gitignore` file
- Read `.git/info/exclude` file (if exists)
- Identify rules that might ignore OLAF directories

**Update .gitignore (if needed):**
For each selected item path (e.g., `.olaf/core/skills/my-skill/`):
- Check if path is ignored by current rules
- If ignored by blanket rule (e.g., `.olaf/`), add exception:
  ```
  # OLAF framework (ignored by default)
  .olaf/
  
  # Shared team skills (tracked)
  !.olaf/core/skills/my-skill/
  !.olaf/data/kb/my-kb/
  ```

**Update .git/info/exclude (if needed):**
- Similar process but for local exclude rules
- Ensure local excludes don't override shared items

**Verify Configuration:**
- Test that selected paths are now trackable
- Run `git check-ignore` command to verify

### 4. Git Operations Phase
You WILL execute git operations:

**Stage Selected Items:**
```powershell
git add .olaf/core/skills/selected-skill/
git add .olaf/data/kb/selected-kb/
```

**Generate Commit Message (if not provided):**
Create descriptive message:
```
feat: Share team skills and knowledge base

- Add [skill-name-1]: [brief description]
- Add [skill-name-2]: [brief description]
- Add KB: [kb-topic-1]
- Enable team collaboration with curated OLAF resources
```

**Commit Changes:**
```powershell
git commit -m "[generated or user-provided message]"
```

**Push (if auto_push=true):**
```powershell
git push origin [current-branch]
```

### 5. Validation Phase
You WILL validate results:
- Confirm files are staged
- Verify commit succeeded
- Check git status shows clean state (or only unrelated changes)
- If pushed, confirm push succeeded

## Output Format
You WILL generate outputs following this structure:

**Progress Updates:**
- "✓ Discovered X skills, Y competencies, Z KB articles"
- "✓ Configured .gitignore to track selected items"
- "✓ Staged selected items for commit"
- "✓ Committed to repository"
- "✓ Pushed to origin/[branch]" (if applicable)

**Completion Summary:**
```
Successfully shared with team:

Skills:
  • .olaf/core/skills/skill-name-1/
  • .olaf/core/skills/skill-name-2/

Knowledge Base:
  • .olaf/data/kb/topic-1/

Git Configuration:
  • Updated .gitignore with X exceptions
  • Committed with message: "[message]"
  • [Pushed to origin/branch-name] (if applicable)

Team members can now pull these resources!
```

## User Communication

### Progress Updates
- Show discovery results before selection
- Confirm git configuration changes before committing
- Display commit message before executing

### Completion Summary
- List all shared items with paths
- Show git configuration changes made
- Provide next steps for team members (git pull)

### Next Steps
If part of team onboarding workflow:
- Notify team members to pull changes
- Document shared skills in team README
- Update team's OLAF onboarding guide

## Domain-Specific Rules
You MUST follow these constraints:

**Git Ignore Rules:**
- NEVER remove blanket `.olaf/` ignore without adding specific exceptions
- ALWAYS use negative patterns (`!path/`) for exceptions
- PRESERVE existing gitignore rules not related to OLAF

**Commit Safety:**
- ALWAYS verify items are ready to share (no sensitive data)
- NEVER auto-commit without Propose-Confirm-Act protocol
- VALIDATE paths exist before git operations

**Team Collaboration:**
- ENCOURAGE descriptive commit messages
- SUGGEST creating team documentation for shared skills
- RECOMMEND regular skill sharing cadence for teams

**Error Handling:**
- If git operations fail, provide clear error message and recovery steps
- If paths already committed, inform user (not an error)
- If .git directory not found, inform user to initialize git repository first

⚠️ **Critical Requirements**
- MANDATORY: Use Propose-Confirm-Act protocol before committing
- MANDATORY: Configure .gitignore properly to avoid future issues
- NEVER commit without user confirmation
- ALWAYS validate git repository exists before operations
- ALWAYS provide clear summary of what was shared
