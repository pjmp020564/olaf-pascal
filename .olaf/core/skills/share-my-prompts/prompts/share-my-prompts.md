---
name: share-my-prompts
description: This skill enables users to contribute their custom prompts/skills to the OLAF registry. It scans your my-prompts competency, shows unshared prompts, lets you select which to share, and pushes them to the seed repository's user-prompt-contributions branch.
tags: [community-contribution, sharing-workflow, registry-management, prompt-distribution, collaboration]
aliases: [share prompts, contribute prompts, publish prompts]
---

CRITICAL: Ensure the OLAF condensed framework is loaded and applied: <olaf-work-instructions>, <olaf-framework-validation>. If not loaded, read the full .olaf/core/reference/.condensed/olaf-framework-condensed.md.

# Share My Prompts

## Objective
Share your custom prompts with the OLAF community by contributing them to the seed registry.

## Context
You have created custom prompts in your local `[id:competencies_dir]my-prompts/` competency. This skill helps you contribute selected prompts to the community registry for others to benefit from your work.

## Instructions

### Step 1: Scan My Prompts
Read the competency manifest at `[id:competencies_dir]my-prompts/competency-manifest.json` to discover all available user-created prompts.

For each skill listed in the manifest:
1. Read its `skill-manifest.json` 
2. Check the `metadata.shared` field (defaults to `false` if not present)
3. Build a list of unshared prompts

### Step 2: Present Selection List
Show the user a numbered list of unshared prompts:

```
Available prompts to share:
1. [skill-id-1] - Short description2. [skill-id-2] - Short description
3. [skill-id-3] - Short description

Which prompts would you like to share? (comma-separated numbers, or 'all')
```

### Step 3: Collect User Selection
Parse the user's response:
- Numbers: `1,3,5` → specific skills
- Keyword: `all` → all unshared skills
- Empty: abort

Build a list of skill IDs to share.

### Step 4: Validate Prerequisites
Before proceeding, check:
1. **Seed repository configured**: Read `olaf-config.json` for `registry-repo` and `branch`
2. **GitHub token available**: Check `GITHUB_TOKEN` or `GH_TOKEN` environment variable3. **Git working directory clean**: Ensure no uncommitted changes in `[id:competencies_dir]`

If any check fails, inform the user with specific remediation steps.

### Step 5: Execute Python Script
Call the Python script with the selected skills:

```bash
python .olaf/core/skills/share-my-prompts/scripts/push_to_contributions.py \
  --skills "skill-id-1,skill-id-2" \
  --seed-repo "owner/repo" \
  --branch "user-prompt-contributions" \
  --token "$GITHUB_TOKEN"
```

### Step 6: Report Results
The script will:
1. Create/checkout branch `user-prompt-contributions` in a temp directory2. Copy selected skills to `.olaf/core/skills/`
3. Update each skill's manifest: `metadata.shared = true`
4. Commit with message: "Community contribution: [skill names]"
5. Push to seed repository6. Mark skills as shared in local manifest

Report to user:
```
✓ Successfully shared 3 prompts:
  - skill-id-1: Pushed and marked as shared
  - skill-id-2: Pushed and marked as shared
  - skill-id-3: Pushed and marked as shared

Your contributions are now in the user-prompt-contributions branch.
An expert will review them before merging to distribution.
```

## Error Handling
- **No unshared prompts**: "All your prompts are already shared! Create new prompts to contribute."
- **Missing seed config**: "Seed repository not configured. Run: olaf seed --repo <your-registry>"
- **No GitHub token**: "GitHub token required. Set GITHUB_TOKEN environment variable."
- **Git errors**: Show detailed error from Python script

## Success Criteria
- User understands which prompts are shared vs. unshared
- Selected prompts are pushed to `user-prompt-contributions` branch
- Local skill manifests updated with `shared: true`
- User receives confirmation of successful contribution
