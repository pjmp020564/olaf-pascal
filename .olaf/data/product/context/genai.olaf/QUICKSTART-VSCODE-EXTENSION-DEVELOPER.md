# genai.olaf - VS Code Extension Developer Quick Start

**Get productive in 30 minutes**

## What You'll Build
Develop and debug VS Code extension features for the OLAF framework tooling.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd c:\Users\ppaccaud\coderepos\genai.olaf\vscode-extension
npm install
```

### 2. Build & Run (5 min)
```bash
npm run compile
# Press F5 in VS Code to launch Extension Development Host
```
**Verify**: Extension Development Host window opens with OLAF extension loaded.

### 3. Understand the Code (10 min)
**Key files**:
- `vscode-extension/src/extension.ts` - Extension entry point and activation
- `vscode-extension/src/commands/` - Command implementations
- `vscode-extension/src/services/` - Business logic services
- `vscode-extension/package.json` - Extension manifest and contributions

**Extension Architecture**:
```mermaid
sequenceDiagram
    participant User
    participant VSCode
    participant Extension
    participant Service
    User->>VSCode: Execute Command
    VSCode->>Extension: Activate & Call Command
    Extension->>Service: Process Logic
    Service-->>Extension: Return Result
    Extension-->>VSCode: Update UI
    VSCode-->>User: Show Notification
```

**Component Flow**:
- **Commands**: User-facing actions registered in `package.json`
- **Services**: Core business logic (installation, GitHub, file integrity)
- **UI**: Notifications and status bar updates

### 4. Make Your First Change (10 min)
**Task**: Add a new command to the extension

**Steps**:
1. Open: `vscode-extension/package.json`
2. Add command contribution:
```json
{
  "command": "olaf.helloWorld",
  "title": "OLAF: Hello World"
}
```
3. Create: `vscode-extension/src/commands/helloCommand.ts`
4. Register in: `vscode-extension/src/extension.ts`
5. Test: Press F5, run command from Command Palette

---

## Common Tasks

### Run Extension in Debug Mode
```bash
# In VS Code: Press F5
# Opens Extension Development Host with breakpoint support
```

### Run Tests
```bash
npm test
npm run test:unit
```

### Lint Code
```bash
npm run lint
```

### Package Extension
```bash
npm run package
# Outputs .vsix file
```

---

## Development Workflow

```bash
git checkout -b feature/new-command
# Edit TypeScript files
npm run compile
# Test with F5
npm test
git add .
git commit -m "feat: add new command"
git push origin feature/new-command
```

---

## Debugging

**Method 1**: F5 Debugging (Primary)  
- Set breakpoints in `.ts` files
- Press F5 to launch Extension Development Host
- Execute commands to hit breakpoints
- Inspect variables in Debug Console

**Method 2**: Output Channel logging  
- Use `vscode.window.showInformationMessage()`
- Check Output panel → Select extension channel
- Add console.log for quick debugging

**Common Issues**:
- **Error**: Command not found  
  **Fix**: Ensure command is registered in `package.json` contributions AND `extension.ts`

- **Error**: Module not found  
  **Fix**: Run `npm install` and restart Extension Development Host

- **Error**: Tests fail with module resolution  
  **Fix**: Check `tsconfig.test.json` paths and ensure test setup is correct

---

## VS Code Extension APIs

**Key APIs Used**:
- `vscode.commands.registerCommand()` - Register commands
- `vscode.window.showInformationMessage()` - Show notifications
- `vscode.workspace.fs` - File system operations
- `vscode.window.createStatusBarItem()` - Status bar items

**Documentation**: https://code.visualstudio.com/api

---

## Resources

- Extension API: https://code.visualstudio.com/api/references/vscode-api
- Extension guides: https://code.visualstudio.com/api/extension-guides/overview
- Main docs: `README.md`
- Contributing: `CONTRIBUTING.md`

---

**Quick Reference**:
```bash
npm install           # Install dependencies
npm run compile       # Build TypeScript
npm test              # Run all tests
npm run lint          # Check code quality
# Press F5            # Debug in Extension Dev Host
```
