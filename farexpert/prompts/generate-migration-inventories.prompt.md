# Prompt: Generate Migration Inventories + Cross-Links (JavaFX/Swing -> Angular)

## Objective
Given a **folder containing one or more repositories**, generate the following inventories **per repository** and produce cross-links to support migration planning and progress tracking:

- **List of transactions**
- **List of UI components**
- **List of endpoints they use**
- **List of already-migrated components**
- **List of already-migrated transactions**

Use the **OLAF code-mapper** to produce a code index/map first, then derive the inventories from that index plus targeted searches.

## Constraints
- Do **not** modify product code.
- Only read/analyze repos and write outputs into staging/output folders.
- Prefer deterministic extraction (scripts/grep) over subjective interpretation.

## Output conventions (deterministic)
For each inventory you MUST produce:
- A Markdown file (human readable)
- A JSON file (machine readable) with stable schema

All extracted items MUST include:
- `id` (string)
- `type` (string)
- `status` (one of: `known`, `candidate`, `migrated`, `not_migrated`, `unknown`)
- `confidence` (number 0.0-1.0)
- `evidencePaths[]` (list of file paths)
- `notes` (string, optional)

## Tools (authoritative)
This workspace includes the OLAF code-mapper at:
- `.olaf/core/scripts/code-mapper/run.py`

It supports:
- `--foundation-lite <PATH>` (generates `code-index.md`, `project-structure.md`, `structural-files.md`)
- `--foundation <PATH>` (same + `code-map.md`)
- `--format json` (emit structured JSON)

## Inputs you must set
- `<PARENT_DIR>`: the folder that contains repos to analyze
- `<OUTPUT_ROOT>`: where to write outputs (recommended: `<workspace-root>\.olaf\work\staging\migration-inventories\`)
- `<MIGRATION_REGISTRY>` (OPTIONAL): path to a migration registry folder (recommended: `<PARENT_DIR>\migration-registry\`)

## Step 1 — Discover repositories
1. Enumerate immediate subfolders under `<PARENT_DIR>`.
2. Treat a folder as a repo candidate if it contains at least one of:
   - `.git/`
   - `package.json`
   - `pom.xml`
   - `build.gradle`
   - `go.mod`

Record the repo list as:
- `repos[] = { name, absolutePath }`

## Step 2 — Run OLAF code-mapper per repo (foundation)
For each repo `R`:

1. Create output folder:
   - `<OUT_R> = <OUTPUT_ROOT>/<R.name>/`

2. Generate a lightweight foundation (fast overview):

```bash
python .olaf/core/scripts/code-mapper/run.py --foundation-lite "<R.absolutePath>" --output-dir "<OUT_R>"
```

This should produce (at minimum):
- `<OUT_R>/code-index.md`
- `<OUT_R>/project-structure.md`
- `<OUT_R>/structural-files.md`

## Step 3 — Classify repo type (source vs target)
Using `<OUT_R>/project-structure.md` and/or file presence:

- If Angular (`angular.json` OR `*.component.ts` OR `*.routes.ts`) dominates, mark repo as **TARGET (Angular)**.
- If Java/JavaFX/Swing dominates (`*.java` AND (`*.fxml` OR Swing UI classes)) mark repo as **SOURCE (JavaFX/Swing)**.
- If both are present, mark repo as **MIXED** and treat it as TARGET + SOURCE for inventory purposes.

Write:
- `<OUT_R>/classify-repo.md`

## Step 4 — Generate a structured JSON map (for machine extraction)
After classification, generate a structured JSON map with language filtering to keep it smaller:

- For **TARGET** repos (Angular):

```bash
python .olaf/core/scripts/code-mapper/run.py "<R.absolutePath>" --format json --languages typescript,javascript -o "<OUT_R>/code-map.json"
```

- For **SOURCE** repos (JavaFX/Swing):

```bash
python .olaf/core/scripts/code-mapper/run.py "<R.absolutePath>" --format json --languages java -o "<OUT_R>/code-map.json"
```

- For **MIXED** repos:

```bash
python .olaf/core/scripts/code-mapper/run.py "<R.absolutePath>" --format json -o "<OUT_R>/code-map.json"
```

(Optional, if you need richer human navigation):

```bash
python .olaf/core/scripts/code-mapper/run.py --foundation "<R.absolutePath>" --output-dir "<OUT_R>"
```

## Step 5 — Generate inventories (write into <OUT_R>)
Create the following files in `<OUT_R>`.

### 5.1 Transactions
Write:
- `<OUT_R>/list-transactions.md`
- `<OUT_R>/list-transactions.json`

Extraction rules (prefer strongest available signal):
- If `transactions.xml` exists: parse it and list all transaction codes + names.
- If a mapping file exists (e.g., `transaction-mapping.ts`): extract codes + labels.
- Otherwise: scan code for transaction-like identifiers (example regex):
  - `\bW[A-Z0-9]{2,3}\b`

For each transaction entry include:
- `transactionCode`
- `label` (if available)
- `evidencePaths[]` (file paths where it appears)
- `status` and `confidence` (see Output conventions)

### 5.2 Components
Write:
- `<OUT_R>/list-components.md`
- `<OUT_R>/list-components.json`

Extraction rules:
- Angular: list `*.component.ts` and classify:
  - page/container components vs presentational components (by folder/name convention)
- JavaFX: list `*.fxml` and their controller classes; list `*.java` controllers

For each component entry include:
- `componentId` (file path or class name)
- `type` (angular-page | angular-presentational | javafx-fxml | javafx-controller | other)
- `status` and `confidence` (see Output conventions)

### 5.3 Endpoints used
Write:
- `<OUT_R>/list-endpoints.md`
- `<OUT_R>/list-endpoints.json`

Extraction rules:
- Angular target: locate `HttpClient` usage and/or API service classes, extract:
  - HTTP method
  - URL / path template
  - backend service name (if referenced)
- Java source: locate REST client usage OR server controller annotations (if repo contains backend):
  - `@RequestMapping`, `@GetMapping`, `@PostMapping`, etc.

If URLs are indirect (e.g., `environment.apiUrl`), extract:
- base URL key
- relative path

For each endpoint entry include:
- `direction` (client | server | unknown)
- `method` (GET/POST/PUT/DELETE/PATCH/UNKNOWN)
- `pathTemplate`
- `baseUrlKey` (optional)
- `evidencePaths[]`
- `status` and `confidence`

### 5.4 Already migrated components
Write:
- `<OUT_R>/list-migrated-components.md`
- `<OUT_R>/list-migrated-components.json`

Rules:
- **Primary source of truth** (preferred): if a registry file exists, use it.
  - Look for one of (first match wins):
    - `<R.absolutePath>/migration-status.json`
    - `<R.absolutePath>/.migration/migration-status.json`
    - `<MIGRATION_REGISTRY>/<R.name>.migration-status.json`
  - If found, it MUST contain explicit arrays for migrated components/transactions.
- **Fallback (heuristic, low confidence)** for TARGET repos:
  - A component is “migrated” if it is declared in Angular routing OR referenced by a navigation/menu configuration.
  - Mark `confidence` <= 0.5 and `status = candidate` unless registry confirms it.
- For SOURCE repos: write an empty list with `status = unknown` and `notes = N/A (source repo)`.

### 5.5 Already migrated transactions
Write:
- `<OUT_R>/list-migrated-transactions.md`
- `<OUT_R>/list-migrated-transactions.json`

Rules:
- **Primary source of truth** (preferred): registry file (same lookup rules as above).
- **Fallback (heuristic, low confidence)** for TARGET repos:
  - Consider a transaction “candidate migrated” only if:
    - it appears in routes/menu navigation AND
    - it has a page component reference
  - Do NOT require API integration for the fallback (it might be purely local UI), but include a note.
  - Mark `confidence` <= 0.5 and `status = candidate` unless registry confirms it.

## Step 6 — Build cross-links (transactions ↔ components ↔ endpoints)
Write: `<OUT_R>/link-transactions-components-endpoints.md`

Also write: `<OUT_R>/link-transactions-components-endpoints.json`

For each transaction code, list:
- related page component(s)
- related service(s)
- endpoints invoked

Linking heuristics (use all that apply):
- transaction code string present in component template/header
- transaction code passed to a service call / request headers
- mapping table reference (transaction mapping file)
- route metadata containing the transaction code

Each link MUST include:
- `from` / `to`
- `linkType` (transaction->component | component->endpoint | transaction->endpoint)
- `evidencePaths[]`
- `confidence`

## Step 7 — Aggregate overview (optional)
If multiple repos were analyzed, write a single roll-up file:
- `<OUTPUT_ROOT>/list-repos.md`

Containing:
- repo name
- repo type (SOURCE/TARGET)
- counts: transactions/components/endpoints/migrated
- links to each repo output folder

## Acceptance criteria
You are done when, for each repo `R`:
- Foundation outputs exist in `<OUT_R>`
- The five inventory lists exist (MD + JSON)
- Cross-link file exists (MD + JSON)
- Nothing in the repo source tree was modified
