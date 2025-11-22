# Share Prompt to OLAF - Tutorial

## Step-by-Step Guide

### Step 1: Verify Prerequisites

Before sharing skills, ensure you have the required tools:

```bash
# Check OLAF seed file exists
cat .olaf/olaf-seed.json

# Expected output:
# {
#   "repository": "https://github.com/Amadeus-xDLC/genai.olaf",
#   "branch": "restructure-olaf",
#   "installed_at": "2025-11-14T10:30:00Z",
#   "version": "0.0.1"
# }

# Verify GitHub CLI
gh --version
# Expected: gh version 2.x.x

# Check authentication
gh auth status
# Expected: Logged in to github.com as <username>
```

**If Missing**:
- **No seed file**: Run `olaf.exe sync` to install OLAF
- **No gh CLI**: Install from https://cli.github.com/
- **Not authenticated**: Run `gh auth login`

### Step 2: Create Skills to Share

First, you need skills in your my-prompts competency:

**Option A: Use create-prompt skill**
```
User: "create a prompt for analyzing code complexity"
Agent: [guides through prompt creation]
```

**Option B: Manually create skill**
- Create directory: `[id:skills_dir]your-skill-id/`
- Add manifest: `skill-manifest.json`
- Add prompt: `prompts/your-skill-id.md`

### Step 3: Invoke Share Skill

Simply say:
```
share my prompts to olaf
```

or use aliases:
```
contribute skill
share prompt
push to olaf
```

### Step 4: Review Unshared Skills

The agent will scan and present:
```
Found 3 unshared skill(s) in my-prompts:

1. analyze-code-complexity
   Name: Analyze Code Complexity
   Description: Calculate cyclomatic complexity and suggest refactoring
   Created: 2025-11-14
   Status: ⚠️ NOT SHARED

2. generate-test-cases
   Name: Generate Test Cases
   Description: Auto-generate unit test cases from function signatures
   Created: 2025-11-13
   Status: ⚠️ NOT SHARED

3. format-commit-messages
   Name: Format Commit Messages
   Description: Format git commits following conventional commits
   Created: 2025-11-12
   Status: ⚠️ NOT SHARED

Which skills would you like to share? (comma-separated numbers, e.g., "1,2" or "all")
```

### Step 5: Select Skills

**Option A: Select specific skills**
```
User: "1,3"
```

**Option B: Share all**
```
User: "all"
```

### Step 6: Add Contribution Notes (Optional)

For each selected skill:
```
Skill: analyze-code-complexity

Would you like to add a contribution note? (optional)
Note: _
```

Example notes:
- "Useful for identifying refactoring opportunities"
- "Integrates with SonarQube metrics"
- "Supports Java, Python, JavaScript"
- "" (leave empty if no note)

### Step 7: Confirm Sharing

Review summary:
```
📋 Summary - Skills to Share:
1. analyze-code-complexity - "Useful for identifying refactoring opportunities"
2. format-commit-messages - ""

Target Repository: https://github.com/Amadeus-xDLC/genai.olaf
Target Branch: user-prompt-contributions

Proceed with sharing? (yes/no)
```

**Important**: This uses **Propose-Confirm-Act** protocol. Type `yes` to proceed.

### Step 8: Watch Progress

The agent executes:
```
Cloning user-prompt-contributions branch...
✓ Cloned repository

Copying skill: analyze-code-complexity
✓ Copied to temp-olaf-contrib/core/skills/

Updating remote manifest with sharing tracker...
✓ Manifest updated

Committing changes...
✓ Committed: feat: add community skill analyze-code-complexity

Pushing to user-prompt-contributions branch...
✓ Pushed to origin/user-prompt-contributions

Updating local manifest...
✓ Local tracking updated

Cleaning up...
✓ Temporary directory removed
```

### Step 9: Review Success Report

```
✅ Successfully shared 2 skill(s) to OLAF!

Shared Skills:
1. ✓ analyze-code-complexity
   URL: https://github.com/Amadeus-xDLC/genai.olaf/tree/user-prompt-contributions/core/skills/analyze-code-complexity

2. ✓ format-commit-messages
   URL: https://github.com/Amadeus-xDLC/genai.olaf/tree/user-prompt-contributions/core/skills/format-commit-messages

📌 Next Steps:
- Your skills are now in the user-prompt-contributions branch
- Maintainers will review your contribution
- Track sharing status in local skill manifests (metadata.sharing)

View all contributions: https://github.com/Amadeus-xDLC/genai.olaf/tree/user-prompt-contributions
```

## Understanding the Sharing Tracker

After sharing, your skill manifest gains tracking information:

**Before Sharing**:
```json
{
  "metadata": {
    "id": "analyze-code-complexity",
    "name": "Analyze Code Complexity",
    "version": "1.0.0",
    ...
  }
}
```

**After Sharing**:
```json
{
  "metadata": {
    "id": "analyze-code-complexity",
    "name": "Analyze Code Complexity",
    "version": "1.0.0",
    ...
    "sharing": {
      "shared_date": "2025-11-14",
      "shared_to_repository": "https://github.com/Amadeus-xDLC/genai.olaf",
      "shared_to_branch": "user-prompt-contributions",
      "contribution_note": "Useful for identifying refactoring opportunities"
    }
  }
}
```

This prevents re-sharing and tracks contribution history.

## Advanced Scenarios

### Scenario 1: Update Already-Shared Skill

If you improve a skill after sharing:

1. The skill will still appear as SHARED (has `shared_date`)
2. Manually remove `metadata.sharing` section if you want to re-share
3. Run share-prompt-to-olaf again
4. New version will be pushed with updated date

### Scenario 2: Share to Different Repository

If your `.olaf/olaf-seed.json` points to a fork:
```json
{
  "repository": "https://github.com/YourUsername/olaf-fork",
  "branch": "main"
}
```

Skills will be shared to `YourUsername/olaf-fork` user-prompt-contributions branch instead.

### Scenario 3: Contribution Branch Doesn't Exist

The skill handles this:
1. Clones default branch (main/master)
2. Creates new `user-prompt-contributions` branch locally
3. Adds your skill
4. Pushes new branch to remote

First-time contributors automatically create the branch.

## Troubleshooting

### Error: "olaf-seed.json not found"

**Cause**: OLAF not installed via olaf.exe

**Solution**:
```bash
cd scripts/olaf
./olaf.exe sync
```

### Error: "gh: command not found"

**Cause**: GitHub CLI not installed

**Solution**:
```bash
# Windows (winget)
winget install GitHub.cli

# macOS
brew install gh

# Linux
# See https://github.com/cli/cli/blob/trunk/docs/install_linux.md
```

### Error: "gh auth status: not logged in"

**Cause**: Not authenticated with GitHub

**Solution**:
```bash
gh auth login
# Follow interactive prompts
```

### Error: "Permission denied (publickey)"

**Cause**: No SSH key configured or no write access to repository

**Solution**:
```bash
# Option 1: Use HTTPS (gh handles auth)
gh auth refresh -h github.com -s write:repo

# Option 2: Add SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"
gh ssh-key add ~/.ssh/id_ed25519.pub
```

### Error: "failed to push: rejected"

**Cause**: Repository requires pull request workflow or you don't have write access

**Solution**:
1. Fork the repository: `gh repo fork Amadeus-xDLC/genai.olaf`
2. Update `.olaf/olaf-seed.json` to point to your fork
3. Re-run share-prompt-to-olaf
4. Create PR from your fork's user-prompt-contributions branch

## Best Practices

### Contribution Notes

Good notes include:
- **Use case**: "Automates daily standup generation"
- **Integration**: "Works with Jira API for ticket linking"
- **Language support**: "Supports Java, Python, TypeScript"
- **Dependencies**: "Requires SonarQube CLI installed"

Avoid:
- Generic notes: "A useful skill"
- Empty notes when context would help
- Marketing language: "The best skill ever!"

### Skill Quality

Before sharing, ensure:
- [ ] Skill manifest validates against schema
- [ ] Prompt follows OLAF template structure
- [ ] Documentation (description.md, tutorial.md) included
- [ ] Clear objectives and tags in manifest
- [ ] Tested locally and works as expected

### Maintaining Contributions

After sharing:
- Monitor user-prompt-contributions branch for maintainer feedback
- If skill is updated, consider re-sharing (remove sharing tracker first)
- Engage with community if others use your skill

## Expected Timeline

- **Skill listing**: < 5 seconds
- **User selection**: Variable (user input)
- **Clone + Push**: 10-30 seconds (depends on network)
- **Manifest updates**: < 2 seconds
- **Total**: ~1-2 minutes for interactive workflow

## Success Criteria

You'll know it worked when:
1. Success message displays with GitHub URLs
2. Skills visible at `{repo}/tree/user-prompt-contributions/core/skills/`
3. Local manifests show `metadata.sharing` section
4. Re-running shows "All your skills have been shared!"

## Related Skills

- **create-prompt**: Create new skills to share
- **use-skill**: Discover and use shared skills
- **validate-olaf-artifacts**: Validate skill manifests before sharing

## Notes

- **Status**: Experimental - workflow may evolve
- **Privacy**: Only skills in my-prompts are eligible (not core competencies)
- **Review Process**: Maintainers review user-prompt-contributions branch periodically
- **Attribution**: Your contribution notes are preserved in manifest

