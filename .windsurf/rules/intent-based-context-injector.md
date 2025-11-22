---
trigger: model_decision
description: Auto-detects development intents (git operations, code actions, code review, unit testing) and automatically loads relevant practice guidelines into context for consistent application of standards ---
---

# Intent-Based Context Injector

## Auto-Detection & Loading

When user mentions specific intents, automatically load relevant practices:

### Git Operations
**Patterns**: ["git commit", "commit", "add and commit", "git add", "stage", "push", "pull", "merge", "branch"]
**Load**: 
- #[[file:.olaf/data/practices/git-guidelines.md]]

### Code Review
**Patterns**: ["review code", "code review", "check code", "inspect code", "coding standards"]
**Load**:
- #[[file:.olaf/data/practices/code-review-guidelines.md]]
- #[[file:.olaf/data/practices/standards/universal-coding-standards.md]]

### Code Actions
**Patterns**: ["write code", "create function", "implement", "develop", "code", "programming", "refactor", "fix bug"]
**Load**:
- #[[file:.olaf/data/practices/standards/universal-coding-standards.md]]
- #[[file:.olaf/data/practices/standards/coding-standards-template.md]]

### Unit Testing
**Patterns**: ["unit test", "write test", "test coverage", "testing", "test case", "mock", "assert"]
**Load**:
- #[[file:.olaf/data/practices/standards/integration-testing-standards.md]]
- #[[file:.olaf/data/practices/standards/universal-coding-standards.md]]


## Intent Detection Logic

1. **Scan user input** for pattern matches
2. **Auto-load** corresponding practice files and say you loaded it
3. **Apply guidelines** from loaded context
4. **Inform user** which practices are active (optional)