# Share Prompt to OLAF

## Overview

The **Share Prompt to OLAF** skill enables users to contribute their custom skills from the `my-prompts` competency to the broader OLAF community. It provides a streamlined workflow for identifying unshared skills, preparing them for contribution, and pushing them to the seed repository's `user-prompt-contributions` branch using GitHub CLI.

## Purpose

Contributing to OLAF should be simple and trackable. This skill solves the challenge of:
- Identifying which custom skills haven't been shared yet
- Preventing duplicate contributions
- Maintaining contribution history and metadata
- Automating the GitHub workflow for contributions
- Ensuring proper attribution and notes for each contribution

## When to Use

Use this skill when you:
- Have created custom skills using the `create-prompt` skill
- Want to share your skills with the OLAF community
- Need to check which skills you've already shared
- Want to contribute improvements or new capabilities to OLAF

## How It Works

### Discovery Process
1. Reads `.olaf/olaf-seed.json` to identify target repository
2. Scans `my-prompts` competency for user-created skills
3. Checks each skill's manifest for `metadata.sharing.shared_date`
4. Flags skills as SHARED or UNSHARED based on tracker

### Contribution Workflow
1. Presents numbered list of unshared skills
2. User selects one or more skills to share
3. User optionally adds contribution notes
4. Confirms target repository and branch
5. Clones/updates user-prompt-contributions branch via `gh` CLI
6. Copies skill directories to cloned repository
7. Updates manifests with sharing tracker
8. Commits and pushes to user-prompt-contributions branch
9. Updates local manifests with sharing metadata

### Tracking Mechanism
Each shared skill's manifest gains a new metadata section:
```json
"sharing": {
  "shared_date": "2025-11-14",
  "shared_to_repository": "https://github.com/Amadeus-xDLC/genai.olaf",
  "shared_to_branch": "user-prompt-contributions",
  "contribution_note": "Automated daily reporting tool"
}
```

## Prerequisites

**Required**:
- `.olaf/olaf-seed.json` exists (installed via olaf.exe)
- GitHub CLI (`gh`) installed: https://cli.github.com/
- Authenticated with GitHub: `gh auth login`
- At least one skill in my-prompts competency
- Network connectivity to GitHub

**Verification Commands**:
```bash
# Check seed file
cat .olaf/olaf-seed.json

# Verify gh installation
gh --version

# Check authentication
gh auth status
```

## Parameters

### Optional Inputs
- **skill_ids**: Array of skill IDs to share
  - If omitted: Interactive selection UI is shown
  - If provided: Skips selection, proceeds with specified IDs

## Output

**Deliverables**:
- Skills pushed to `user-prompt-contributions` branch of seed repository
- Local skill manifests updated with sharing tracker
- Remote skill manifests updated with sharing tracker
- Git commits with descriptive messages
- Success report with GitHub links

**Side Effects**:
- Creates temporary clone directory (cleaned up after)
- Modifies skill manifest JSON files (local and remote)
- Creates/updates user-prompt-contributions branch in seed repository

## Protocol

**Propose-Confirm-Act**:
1. **Propose**: "Found 3 unshared skills. Select which to share..."
2. **Confirm**: "Sharing skill-x and skill-y to repo.com/user-prompt-contributions. Proceed?"
3. **Act**: Execute push operations after explicit approval

## Examples

### Example 1: Share Single Skill

**User**: "share my prompts to olaf"

**Agent**:
```
Found 2 unshared skill(s):

1. generate-daily-standup
   Description: Auto-generate daily standup from git commits
   Status: ⚠️ NOT SHARED

2. analyze-pr-complexity
   Description: Analyze PR complexity and suggest reviewers
   Status: ⚠️ NOT SHARED

Which skills would you like to share? (1,2 or all)
```

**User**: "1"

**Agent**:
```
Skill: generate-daily-standup

Add a contribution note? (optional)
```

**User**: "Useful for team standups"

**Agent**:
```
📋 Summary:
1. generate-daily-standup - "Useful for team standups"

Target: https://github.com/Amadeus-xDLC/genai.olaf/tree/user-prompt-contributions
Proceed? (yes/no)
```

**User**: "yes"

**Agent executes push and reports**:
```
✅ Successfully shared 1 skill to OLAF!

✓ generate-daily-standup - Pushed to user-prompt-contributions branch

View: https://github.com/Amadeus-xDLC/genai.olaf/tree/user-prompt-contributions
```

### Example 2: No Unshared Skills

**User**: "share prompt"

**Agent**:
```
✅ All your skills have been shared!

Your my-prompts competency has 5 skill(s), all previously shared.
```

## Error Handling

Common errors and resolutions:

| Error | Cause | Resolution |
|-------|-------|------------|
| olaf-seed.json not found | OLAF not properly installed | Run `olaf.exe` to install |
| gh not installed | GitHub CLI missing | Install from https://cli.github.com/ |
| gh not authenticated | No GitHub login | Run `gh auth login` |
| Permission denied on push | No write access to repo | Fork repo or request access |
| Network timeout | Connectivity issue | Check network, retry |

## Technical Notes

- user-prompt-contributions branch is isolated from main development
- Maintainers review contributions before merging
- Sharing tracker prevents accidental re-sharing
- Temporary clone uses `--depth 1` for efficiency
- Each skill is committed separately for clean history

## Status

**Experimental**: Schema and workflow may evolve based on community feedback.

