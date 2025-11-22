# Technical Changelog Template

## Template Format

```markdown
### YYYY-MM-DD
- Type: Description [Details](technical/subject.md)
```

## Entry Types
- **Refactor**: Code structure or architecture improvement
- **Performance**: Optimization or performance enhancement
- **Security**: Security-related changes or fixes
- **Infrastructure**: Deployment, build, or environment changes
- **Dependencies**: Library, framework, or tool updates
- **Bug**: Technical issue resolution
- **Cleanup**: Technical debt or code quality improvements
- **Architecture**: Structural or design pattern changes

## Detail File Structure
Create file: `technical/[subject].md`

```markdown
# [Subject] - Technical Details

## Overview
Brief summary of the technical change.

## Technical Context
- What was the technical problem or opportunity?
- Root cause analysis (if fixing an issue)
- Technical debt or maintenance considerations

## Implementation Details
- What specific changes were made?
- Technologies, patterns, or approaches used
- Code structure or architecture impact

## Technical Rationale
- Why was this technical approach chosen?
- Alternative solutions considered
- Trade-offs and technical debt implications

## Impact Assessment
- Performance implications
- Security considerations
- Compatibility or breaking changes
- Resource requirements

## Validation & Testing
- How was the change validated?
- Test coverage or verification approach
- Rollback procedures if applicable
```

## Naming Convention
- Changelog entry: Brief, technical description
- Subject file: kebab-case-subject-name.md
- Use technical terminology appropriately