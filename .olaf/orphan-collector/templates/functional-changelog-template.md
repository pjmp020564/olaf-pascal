# Functional Changelog Template

## Template Format

```markdown
### YYYY-MM-DD
- Type: Description [Details](functional/subject.md)
```

## Entry Types
- **Feature**: New business functionality or capability
- **Enhancement**: Improvement to existing feature
- **Fix**: Resolution of business logic or user experience issue
- **Process**: Business process or workflow change
- **Release**: Version or deployment milestone
- **Documentation**: User-facing documentation updates

## Detail File Structure
Create file: `functional/[subject].md`

```markdown
# [Subject] - Functional Details

## Overview
Brief summary of the functional change.

## Business Impact
- What business value does this provide?
- Which users/stakeholders are affected?
- What problem does this solve?

## Implementation Context
- Why was this approach chosen?
- What alternatives were considered?
- Dependencies or prerequisites

## User Experience Changes
- What changes will users notice?
- Training or communication needed?
- Migration/transition considerations

## Success Metrics
- How will success be measured?
- Key indicators to monitor
- Expected outcomes
```

## Naming Convention
- Changelog entry: Brief, action-oriented description
- Subject file: kebab-case-subject-name.md
- No spaces, use hyphens for readability