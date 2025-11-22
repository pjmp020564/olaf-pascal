---
description: "Intent-based context injector for GitHub Copilot - auto-detects development intents and loads relevant practices"
applyTo: "**"
---

# Intent-Based Context Injector for GitHub Copilot

## Auto-Detection & Loading

When user mentions specific intents, automatically load relevant practices:

### Git Operations
**Patterns**: ["git commit", "commit", "add and commit", "git add", "stage", "push", "pull", "merge", "branch"]
**Load**: 
- `.olaf/data/practices/git-guidelines.md`

### Code Review
**Patterns**: ["review code", "code review", "check code", "inspect code", "coding standards"]
**Load**:
- `.olaf/data/practices/code-review-guidelines.md`
- `.olaf/data/practices/standards/universal-coding-standards.md`

### Code Actions
**Patterns**: ["write code", "create function", "implement", "develop", "code", "programming", "refactor", "fix bug"]
**Load**:
- `.olaf/data/practices/standards/universal-coding-standards.md`
- `.olaf/data/practices/standards/coding-standards-template.md`

### Unit Testing
**Patterns**: ["unit test", "write test", "test coverage", "testing", "test case", "mock", "assert"]
**Load**:
- `.olaf/data/practices/standards/integration-testing-standards.md`
- `.olaf/data/practices/standards/universal-coding-standards.md`

## Intent Detection Logic

1. **Scan user input** for pattern matches
2. **Auto-load** corresponding practice files and say you loaded it
3. **Apply guidelines** from loaded context
4. **Inform user** which practices are active (optional)