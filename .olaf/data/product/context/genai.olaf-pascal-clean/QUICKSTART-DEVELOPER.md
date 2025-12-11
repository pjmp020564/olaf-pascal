# genai.olaf-pascal-clean - Developer Quick Start

**Get productive in 30 minutes**

## What You'll Build
Run and iterate on the OLAF VS Code extension and core scripts locally.

---

## Your First 30 Minutes

### 1. Install Dependencies (5–10 min)
```bash
cd genai.olaf-pascal-clean
npm install
```
This installs dependencies for the `vscode-extension` and its tooling.

### 2. Build & Test the Extension (10–15 min)
```bash
cd genai.olaf-pascal-clean/vscode-extension
npm run compile
npm test
# optionally
npm run test:unit
npm run lint
```
**Verify**: TypeScript compiles, tests pass, and linting succeeds.

### 3. Run the Extension in VS Code (5–10 min)

1. Open `genai.olaf-pascal-clean` in VS Code.
2. Go to the **Run and Debug** panel.
3. Choose the extension launch configuration (e.g. "Run Extension").
4. Start a new Extension Development Host and try OLAF commands.

---

## Understand the Code

Key locations (relative to repo root):
- `vscode-extension/src/` – Extension activation, commands, and integration with OLAF.
- `.olaf/core/skills/` – Skill prompts and manifests.
- `.olaf/core/competencies/` – How skills are grouped into competencies.
- `.olaf/core/scripts/` – Helper scripts (e.g. `select_collection.py`, onboarding tools).

For a concrete path:
- `vscode-extension/src/extension.ts` (or equivalent entry file) – activation and command registration.

---

## Make Your First Change

**Task**: Adjust or add a small extension command behavior.

1. Identify a command implementation under `vscode-extension/src/commands/`.
2. Make a small, safe change (e.g. tweak a message, adjust logging, refine behavior).
3. Rebuild and rerun tests:
   ```bash
   cd genai.olaf-pascal-clean/vscode-extension
   npm run compile
   npm test
   ```
4. Launch the extension dev host and manually verify the command.

---

## Common Tasks

### Run OLAF Core Scripts
```bash
cd genai.olaf-pascal-clean
python .olaf/core/scripts/select_collection.py --collection amadeus-internal
python .olaf/core/skills/onboard-me/tools/analyze-repository.py . --output .olaf/work/onboard-me
```

### Explore Sample Repos
```bash
cd genai.olaf-pascal-clean
ls .olaf/your-repos
```
Use these for testing onboarding and analysis skills.

---

## Development Workflow

```bash
cd genai.olaf-pascal-clean
git checkout -b feat/<short-branch-name>
# edit extension or OLAF core files
npm --prefix vscode-extension run compile
npm --prefix vscode-extension test
python .olaf/core/scripts/select_collection.py --collection amadeus-internal
git commit -m "feat: <short description>"
```

---

## Debugging

- Use VS Code breakpoints in `vscode-extension/src/`.
- Log to the extension output channel or console for quick checks.
- For Python/Go helper scripts, run them directly from the terminal with `-h` or simple arguments.

**Common Issues**:
- **Missing npm deps**:
  - Fix: `npm install` from repo root.
- **Select-collection paths**:
  - Fix: always call `python .olaf/core/scripts/select_collection.py --collection <id>` from repo root.

---

## Resources

- Extension README: `vscode-extension/README.md`
- OLAF core docs: `.olaf/docs/`
- Starter guides: `.olaf/docs/starter-guide-examples/`
