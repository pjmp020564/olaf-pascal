---
name: share-prompt-to-olaf
description: Share user-created prompts from my-prompts to OLAF seed repository contributions branch
tags: [contribution, sharing, prompt, my-prompts, community]
protocol: Propose-Confirm-Act
---

**CRITICAL: MANDATORY FRAMEWORK LOADING**

You MUST check for these markers in context: `<olaf-work-instructions>`, `<olaf-framework-validation>`

If NOT present, you MUST IMMEDIATELY read:
```
[id:ack_dir]reference/.condensed/olaf-framework-condensed.md
```

DO NOT proceed without loading the complete framework (110 lines). The memory map contains ALL path references you need.

---

# Share Prompt to OLAF

Share your custom prompts from the my-prompts competency to the OLAF community via the seed repository's user-prompt-contributions branch.

## Prerequisites

**CRITICAL**: You MUST verify:
- `[id:core_olaf_dir]olaf-seed.json` exists (contains seed repository URL)
- GitHub CLI (`gh`) is installed and authenticated
- User has my-prompts competency with at least one skill
- Network connectivity to GitHub

## Input Parameters

**Optional**:
- **skill_ids**: Array of skill IDs to share (if not provided, show selection UI)

## Process

### 1. Validation Phase

You MUST verify:

```validation1. Check `[id:core_olaf_dir]olaf-seed.json` exists
   - File: `[id:core_olaf_dir]olaf-seed.json`
   - Required fields: repository, branch
   - If missing: HALT with error "OLAF seed file not found. Run olaf.exe to install OLAF properly."
2. Verify gh CLI installed
   - Command: `gh --version`
   - If not installed: HALT with error "GitHub CLI required. Install from https://cli.github.com/"
3. Check gh authentication
   - Command: `gh auth status`
   - If not authenticated: Guide user to run `gh auth login`
4. Verify my-prompts competency exists
   - Path: `[id:competencies_dir]my-prompts/`
   - If missing: HALT with error "my-prompts competency not found"
```

### 2. Discovery Phase - List Unshared Skills

You MUST:

```discovery1. Read seed repository information
   - File: `[id:core_olaf_dir]olaf-seed.json`
   - Extract: repository URL, branch (for reference)
2. Scan my-prompts competency manifest
   - File: `[id:competencies_dir]my-prompts/competency-manifest.json`
   - Extract: all skill IDs from entry_points array
3. For each skill ID:
   - Read skill manifest: `[id:skills_dir]{skill_id}/skill-manifest.json`
   - Check: metadata.sharing.shared_date exists
   - Flag: UNSHARED if sharing section missing or shared_date is null/empty
   - Flag: SHARED if shared_date has value
4. Filter: Keep only UNSHARED skills
```

### 3. Selection Phase - Present Unshared Skills

You MUST present numbered list:

```presentation
Found {count} unshared skill(s) in my-prompts:
1. skill-id-one
   Name: Skill Display Name
   Description: Short description
   Created: 2025-11-14
   Status: ⚠️ NOT SHARED
2. skill-id-two
   Name: Another Skill
   Description: Another description
   Created: 2025-11-13
   Status: ⚠️ NOT SHARED

Which skills would you like to share? (comma-separated numbers, e.g., "1,2" or "all")
```

If NO unshared skills found:
```
✅ All your skills have been shared!

Your my-prompts competency has {total_count} skill(s), all previously shared.
```

### 4. Confirmation Phase - Gather Details

For each selected skill, you MUST request:

```confirmation
Skill: {skill_name}

Would you like to add a contribution note? (optional)
Note: [user input or empty]

---

📋 Summary - Skills to Share:
1. {skill_id_1} - "{note_1}"
2. {skill_id_2} - "{note_2}"

Target Repository: {seed_repository_url}
Target Branch: user-prompt-contributions

Proceed with sharing? (yes/no)
```

You MUST use **Propose-Confirm-Act** protocol - wait for explicit approval.

### 5. Execution Phase - Push to Repository

You MUST execute these steps for EACH approved skill:

```execution
For each skill_id:

STEP 1: Clone/Update user-prompt-contributions branch
  Command: gh repo clone {owner}/{repo} temp-olaf-contrib -- --branch user-prompt-contributions --depth 1
  Fallback: If branch doesn't exist:
    - Clone main/default branch
    - Create new branch: git checkout -b user-prompt-contributions

STEP 2: Ensure target directory exists
  Create: temp-olaf-contrib/[id:ack_dir]skills/

STEP 3: Copy skill directory
  Source: [id:skills_dir]{skill_id}/
  Destination: temp-olaf-contrib/[id:ack_dir]skills/{skill_id}/
  Method: Full directory copy (recursive)

STEP 4: Update remote skill manifest with sharing info
  File: temp-olaf-contrib/[id:ack_dir]skills/{skill_id}/skill-manifest.json
  Add/Update:
    metadata.sharing = {
      "shared_date": "{current_date_ISO8601}",
      "shared_to_repository": "{seed_repository_url}",
      "shared_to_branch": "user-prompt-contributions",
      "contribution_note": "{user_note_or_empty}"
    }

STEP 5: Commit changes
  Command: cd temp-olaf-contrib && git add [id:ack_dir]skills/{skill_id}
  Command: git commit -m "feat: add community skill {skill_id}\n\n{contribution_note}"

STEP 6: Push to user-prompt-contributions branch
  Command: git push origin user-prompt-contributions

STEP 7: Update LOCAL skill manifest with sharing tracker
  File: [id:skills_dir]{skill_id}/skill-manifest.json
  Add/Update: Same metadata.sharing object as remote

STEP 8: Cleanup
  Command: Remove temp-olaf-contrib directory
```

### 6. Error Handling

You MUST handle these error scenarios:

```error_handling
ERROR: olaf-seed.json missing
  → "Cannot determine seed repository. Reinstall OLAF using olaf.exe"

ERROR: gh CLI not installed
  → "Install GitHub CLI: https://cli.github.com/ then run 'gh auth login'"

ERROR: gh not authenticated
  → "Run: gh auth login"

ERROR: Network failure during clone
  → "Check network connection. Repository: {repo_url}"

ERROR: Permission denied on push
  → "You may not have write access to {repo}. Fork the repo or request access."

ERROR: user-prompt-contributions branch doesn't exist and can't create
  → "Repository may not allow branch creation. Contact maintainer."

ERROR: Skill manifest validation fails
  → "Skill manifest invalid. Check against olaf-skill-manifest.schema.json"
```

### 7. Success Reporting

On successful completion:

```success
✅ Successfully shared {count} skill(s) to OLAF!

Shared Skills:
1. ✓ {skill_id_1} - Pushed to {repo}/tree/user-prompt-contributions/[id:ack_dir]skills/{skill_id_1}
2. ✓ {skill_id_2} - Pushed to {repo}/tree/user-prompt-contributions/[id:ack_dir]skills/{skill_id_2}

📌 Next Steps:
- Your skills are now in the user-prompt-contributions branch
- Maintainers will review your contribution
- Track sharing status in local skill manifests (metadata.sharing)

View contributions: {repo_url}/tree/user-prompt-contributions
```

## Technical Details

### Sharing Tracker Schema

Added to skill manifest metadata:
```json
{
  "metadata": {
    "sharing": {
      "shared_date": "2025-11-14",
      "shared_to_repository": "https://github.com/Amadeus-xDLC/genai.olaf",
      "shared_to_branch": "user-prompt-contributions",
      "contribution_note": "Useful for automated reporting"
    }
  }
}
```

### GitHub CLI Commands Used

```bash
# Authentication check
gh auth status

# Clone specific branch
gh repo clone owner/repo target-dir -- --branch user-prompt-contributions --depth 1

# Standard git operations in cloned repo
cd target-dir
git add [id:ack_dir]skills/{skill_id}
git commit -m "feat: add community skill {skill_id}"
git push origin user-prompt-contributions
```

## Protocol Adherence

**Protocol**: Propose-Confirm-Act1. **Propose**: Show list of unshared skills, request selection
2. **Confirm**: Display summary with targets, wait for explicit approval3. **Act**: Execute push operations only after confirmation

## Validation Checklist

Before completion, verify:
- [ ] All selected skills copied to contributions branch
- [ ] Remote skill manifests updated with sharing tracker
- [ ] Local skill manifests updated with sharing tracker
- [ ] Git commits successful with descriptive messages
- [ ] Temporary clone directory cleaned up
- [ ] Success report displayed with actionable links

## Dependencies

**Required**:
- `[id:core_olaf_dir]olaf-seed.json` (created by olaf.exe)
- GitHub CLI (`gh`) installed and authenticated
- Git configured locally
- Network access to GitHub
**Schema**:
- `olaf-skill-manifest.schema.json` (with sharing field)

## Notes
- This skill is **experimental** - schema changes may occur
- Only skills in `my-prompts` competency are eligible for sharing
- Sharing tracker prevents duplicate sharing attempts
- user-prompt-contributions branch is separate from main/develop workflows
- Maintainers review contributions before merging to main competencies
