# genai.olaf-pascal-clean - Architect Quick Start

**Get productive in 30 minutes**

## What You'll Build
A mental model of the OLAF workspace: core framework, VS Code extension, sample repos, and how they fit together.

---

## Your First 30 Minutes

### 1. Setup (5 min)
```bash
cd genai.olaf-pascal-clean
npm install   # for the vscode-extension package
```

### 2. Build & Test (5–10 min)
```bash
cd genai.olaf-pascal-clean/vscode-extension
npm run compile
npm test
# optionally
npm run test:unit
```
**Verify**: TypeScript compiles and the test suite passes.

### 3. Understand the Code (10–15 min)

**Key areas** (relative to repo root):
- `vscode-extension/` – VS Code extension that exposes OLAF commands and workflows.
- `.olaf/core/` – OLAF framework core: skills, competencies, scripts.
- `.olaf/your-repos/` – Sample/project repos used for demonstrations and analysis.
- `.olaf/data/` – Context and knowledge base (product, kb, practices).

```mermaid
graph TB
    VSCode[VS Code + OLAF Extension]
    Core[.olaf/core - OLAF Framework]
    Data[.olaf/data - Context & KB]
    Repos[.olaf/your-repos - Sample Repos]

    VSCode --> Core
    Core --> Data
    Core --> Repos
```

Focus on:
- How the extension activates OLAF skills.
- How `.windsurf/workflows/` and `.github/prompts/` mirror skills defined in `.olaf/core/skills/`.

### 4. Make Your First Change (10 min)

**Task**: Adjust or review a single skill/workflow end-to-end.

Steps:
1. Pick a skill, e.g. `straf-cli-launcher`:
   - Manifest: `.olaf/core/skills/straf-cli-launcher/skill-manifest.json`
   - Prompt: `.olaf/core/skills/straf-cli-launcher/prompts/straf-cli-launcher.md`
2. Inspect how it appears in:
   - `.olaf/core/reference/query-competency-index.md`
   - `.github/prompts/olaf-straf-cli-launcher.prompt.md`
   - `.windsurf/workflows/olaf-straf-cli-launcher.md`
3. Make a small, safe improvement in the prompt (e.g. wording) or manifest (metadata only).
4. Re-run the collection selector if needed:
   ```bash
   cd genai.olaf-pascal-clean
   python .olaf/core/scripts/select_collection.py --collection amadeus-internal
   ```
5. Validate that prompts/workflows regenerate as expected.

---

## Common Tasks

### Inspect OLAF Core Structure
```bash
cd genai.olaf-pascal-clean
ls .olaf/core
ls .olaf/core/skills
ls .olaf/core/competencies
```

### Explore the VS Code Extension
```bash
cd genai.olaf-pascal-clean/vscode-extension
npm run compile
# open in VS Code and run the extension in a dev host
```

### Run Onboarding / KB Tools
- `onboard-me` analyzer (you already ran this).
- Other scripts under `.olaf/core/scripts/` such as `select_collection.py`.

---

## Development Workflow (Architecture-Focused)

```bash
cd genai.olaf-pascal-clean
git checkout -b arch/<short-branch-name>
# review/change a single skill or competency mapping
python .olaf/core/scripts/select_collection.py --collection amadeus-internal
npm --prefix vscode-extension run compile
npm --prefix vscode-extension test
git commit -m "arch: clarify <area> structure"
```

---

## Debugging

**Method 1 – Trace a Skill End-to-End**
- Start from `query-competency-index.md` mapping.
- Follow to the skill prompt and manifest.
- Inspect generated `.github/prompts/` and `.windsurf/workflows/` files.

**Method 2 – Extension Debugging**
- Open `vscode-extension` in VS Code.
- Use the provided launch config to run the extension.
- Trigger OLAF commands and inspect logs/output.

**Common Issues**:
- **Missing mapping** in `query-competency-index.md`:
  - Fix: ensure the skill is listed in the right competency manifest, then rerun `select_collection.py`.
- **Broken prompt path** in workflows/prompts:
  - Fix: confirm paths under `.olaf/core/skills/<skill>/prompts/` and update manifests if needed.

---

## Resources

- Framework overview: `.olaf/core/reference/.condensed/olaf-framework-condensed.md`
- Competency collections: `.olaf/core/reference/competency-collections.json`
- Base skills competency: `.olaf/core/competencies/olaf-base-skills/competency-manifest.json`

---

**Quick Reference**
```bash
cd genai.olaf-pascal-clean
npm install
npm --prefix vscode-extension run compile
npm --prefix vscode-extension test
python .olaf/core/scripts/select_collection.py --collection amadeus-internal
```
