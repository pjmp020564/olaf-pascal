# genai.olaf - Docs Contributor Quick Start

**Get productive in 30 minutes**

## What You'll Build
Improve documentation for the OLAF framework and VS Code extension.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd c:\Users\ppaccaud\coderepos\genai.olaf

# No special tools needed for basic docs
# Markdown editor or VS Code recommended
```

### 2. Explore Documentation (5 min)
```bash
# Check existing docs
type README.md
type STARTER-GUIDE.md
type DEEP-DIVE.md
dir .olaf\docs
```
**Verify**: Understand current documentation structure.

### 3. Understand the Project (10 min)
**Key documentation areas**:
- `README.md` - Main project overview and quick start
- `STARTER-GUIDE.md` - Getting started guide
- `DEEP-DIVE.md` - Detailed architecture
- `CONTRIBUTING.md` - Contribution guidelines
- `.olaf/docs/` - Framework-specific documentation
- `vscode-extension/README.md` - Extension documentation

**Documentation Structure**:
- **User guides**: How to use the extension
- **Developer guides**: How to contribute code
- **Architecture docs**: System design
- **API docs**: TypeScript/Python documentation

### 4. Make Your First Change (10 min)
**Task**: Improve the README with clearer examples

**Steps**:
1. Open: `README.md`
2. Find section needing improvement
3. Add concrete example or clarification
4. Preview in VS Code (Ctrl+Shift+V)
5. Commit: `git commit -m "docs: clarify README examples"`

---

## Common Tasks

### Add New Documentation
```bash
# Create new doc file
New-Item -Path ".olaf\docs\new-guide.md" -ItemType File
# Edit in VS Code or preferred editor
```

### Generate TypeScript API Documentation
```bash
cd vscode-extension
npm run docs  # If configured
# Or use TypeDoc manually
npx typedoc --out docs src/
```

### Validate Markdown
```bash
# Use markdownlint
npm install -g markdownlint-cli
markdownlint *.md .olaf/docs/*.md
```

### Preview Documentation
```bash
# In VS Code: Ctrl+Shift+V
# Or install Markdown Preview Enhanced extension
```

---

## Development Workflow

```bash
git checkout -b docs/improve-architecture-guide
# Edit documentation files
# Preview changes
git add docs/ README.md
git commit -m "docs: improve architecture guide with diagrams"
git push origin docs/improve-architecture-guide
```

---

## Documentation Guidelines

**1. Code Examples**: Always include runnable snippets
```typescript
// Good: Complete, executable example
import * as vscode from 'vscode';

export function activate(context: vscode.ExtensionContext) {
    let disposable = vscode.commands.registerCommand('extension.helloWorld', () => {
        vscode.window.showInformationMessage('Hello World!');
    });
    context.subscriptions.push(disposable);
}
```

**2. Commands**: Use actual, copy-pasteable commands
```bash
# Good: Specific, tested commands
npm install
npm run compile
npm test
```

**3. Mermaid Diagrams**: Include visual aids
```mermaid
flowchart LR
    A[User] --> B[Extension]
    B --> C[Skill]
    C --> D[Output]
```

**4. File Paths**: Use correct Windows paths
```
.olaf\core\skills\onboard-me\
vscode-extension\src\extension.ts
```

---

## Documentation Types

### User Documentation
**Target**: End users of the extension
**Focus**: How to use features
**Examples**: README.md, STARTER-GUIDE.md

### Developer Documentation
**Target**: Contributors to the codebase
**Focus**: Code structure, architecture, contributing
**Examples**: CONTRIBUTING.md, DEEP-DIVE.md

### API Documentation
**Target**: Developers using the framework
**Focus**: Function signatures, parameters, examples
**Examples**: TypeScript/Python inline docs

### Architecture Documentation
**Target**: Architects and senior developers
**Focus**: System design, decisions, patterns
**Examples**: Architecture diagrams, design docs

---

## Debugging

**Method 1**: Validate links and references  
- Check all file paths mentioned in docs exist
- Test code examples actually compile/run
- Verify external links are valid

**Method 2**: Peer review  
- Ask developers to review technical accuracy
- Get feedback on clarity from new users
- Test documentation with fresh repository clone

**Common Issues**:
- **Error**: Outdated code examples  
  **Fix**: Test all examples against current codebase

- **Error**: Broken internal links  
  **Fix**: Use relative paths, verify files exist

- **Error**: Windows vs Unix path issues  
  **Fix**: Use backslashes for Windows paths consistently

---

## Documentation Priorities

1. **README.md**: Clear project overview and quick start
2. **STARTER-GUIDE.md**: Step-by-step getting started
3. **DEEP-DIVE.md**: Architecture and design decisions
4. **CONTRIBUTING.md**: How to contribute
5. **API docs**: TypeScript/Python inline documentation
6. **Competency docs**: How to create and use competencies

---

## Resources

- Markdown guide: https://www.markdownguide.org/
- Mermaid docs: https://mermaid.js.org/
- TypeDoc: https://typedoc.org/
- VS Code Markdown: https://code.visualstudio.com/docs/languages/markdown

---

**Quick Reference**:
```bash
# Edit docs in VS Code
code README.md

# Preview: Ctrl+Shift+V
# Validate: markdownlint *.md
# Commit: git commit -m "docs: improve guide"
```

**Documentation Checklist**:
- [ ] Clear, concise writing
- [ ] Tested code examples
- [ ] Correct file paths (Windows format)
- [ ] Working links
- [ ] Diagrams for complex flows
- [ ] No outdated information
