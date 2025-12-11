# genai.olaf-pascal-clean - Docs Contributor Quick Start

**Get productive in 30 minutes**

## Goal
Improve the documentation so new users quickly understand OLAF, the VS Code extension, and how to run key workflows.

---

## Your First 30 Minutes

### 1. Discover Existing Docs (10 min)

From repo root:
```bash
cd genai.olaf-pascal-clean
ls
ls .olaf/docs
```
Open:
- `README.md`
- `STARTER-GUIDE.md`
- `.olaf/docs/` (core feature docs, examples)

### 2. Capture Core Commands (10–15 min)

Based on current tooling, ensure these appear clearly in docs:

```bash
# From repo root
npm install
npm --prefix vscode-extension run compile
npm --prefix vscode-extension test
python .olaf/core/scripts/select_collection.py --collection amadeus-internal
python .olaf/core/skills/onboard-me/tools/analyze-repository.py . --output .olaf/work/onboard-me
```

Add or refine sections in `README.md` or `STARTER-GUIDE.md`:
- **Prerequisites** (Node, Python, etc.)
- **Install & Build** (npm install, compile)
- **Run Extension** (VS Code launch config)
- **Core OLAF Commands** (select-collection, onboarding, straf examples)

### 3. Document Structure (5–10 min)

Add a "Repository Structure" section highlighting:
- `vscode-extension/` – VS Code extension for OLAF.
- `.olaf/core/` – Framework core (skills, competencies, scripts).
- `.olaf/data/` – Context and knowledge base.
- `.olaf/your-repos/` – Sample repositories.

Include a simple diagram (optional):

```mermaid
graph TB
    User --> VSCode[VS Code + OLAF Extension]
    VSCode --> Core[.olaf/core]
    Core --> Data[.olaf/data]
    Core --> Repos[.olaf/your-repos]
```

---

## Common Tasks

### Improve Quick Start Guides
- Align `STARTER-GUIDE.md` and other examples with the latest commands.
- Make sure all commands are copy-pasteable and tested.

### Clarify Contribution Flow
- How to build & test before opening a PR.
- Where to add or edit skill prompts and competency manifests.

### Keep OLAF Docs in Sync
- When new skills or workflows are added, cross-link them in the docs.
- Reference `.olaf/core/reference/query-competency-index.md` where helpful.

---

## Quick Reference

```bash
cd genai.olaf-pascal-clean
npm install
npm --prefix vscode-extension run compile
npm --prefix vscode-extension test
python .olaf/core/scripts/select_collection.py --collection amadeus-internal
```

Keep docs:
- Short and concrete
- Focused on first-30-minutes productivity
- Updated whenever workflows or commands change
