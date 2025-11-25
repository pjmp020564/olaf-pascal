---
name: share-skills-with-team
description: Share selected OLAF competency collections with team via dedicated git branch
tags: [sharing, team, repository, git, collaboration, onboarding, collections]
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

## Overview
This skill delegates to `.olaf/tools/share-olaf-with-team.py` which automates the complete sharing workflow.

## Input Parameters
- **collections**: Collection names to share (OPTIONAL - will prompt if not provided)
- **branch_name**: Share branch name (OPTIONAL - default: "olaf-team-share")  
- **create_pr**: Create PR instead of direct push (OPTIONAL - default: false)

## Protocol
Use Propose-Confirm-Act - sharing OLAF has HIGH IMPACT on team.

## ⚠️ WARNING - Display Before Execution

```
╔═══════════════════════════════════════════════════════════════════╗
║  ⚠️  SHARING OLAF COLLECTIONS WITH TEAM                          ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  This will:                                                       ║
║  • Create branch: [branch-name]                                  ║
║  • Filter .olaf/core/ to selected collections only               ║
║  • Commit filtered OLAF + IDE integrations                       ║
║  • Push to remote (or create PR)                                 ║
║  • Restore full OLAF locally                                     ║
║                                                                   ║
║  ✅ Your local: Full OLAF framework                              ║
║  📤 Team gets: Filtered collections only                         ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝

Continue? (yes/no)
```

If not "yes" → EXIT

## Process

### 1. Select Collections
- Read `.olaf/data/competencies/competency-collections.json`
- Display available collections
- Get user selection (or use provided `collections` parameter)
- Validate selections exist

### 2. Execute Script
Run the automation script:

```bash
python .olaf/tools/share-olaf-with-team.py \
  --collections "[collection1,collection2]" \
  --branch-name "[branch_name]" \
  [--create-pr]
```

### 3. Monitor & Report
- Display script output to user
- Report success/failure
- Show branch/PR information

## Output

**Success:**
```
✅ Shared OLAF collections with team!

Collections: [list]
Branch: [name]
PR: #[number] (if created)

Your local: Full OLAF ✅
Team gets: Filtered OLAF ✅
```

**Error:**
- Display script error
- Suggest recovery steps

## Domain Rules

**What Script Handles:**
- All git operations
- Collection filtering
- .gitignore configuration
- Branch management
- Cleanup

**What You Handle:**
- Collection selection UI
- Warning display
- User confirmation
- Script execution
- Result reporting

⚠️ **Critical:**
- ALWAYS show warning first
- ALWAYS get "yes" confirmation  
- NEVER execute without confirmation
- ALWAYS delegate to script
- NEVER do manual git operations

