# Swing (Desktop)  Angular 18 Migration Plan (Agentic + Human Approval)

## 0) Purpose
Migrate a Swing/AWT-based desktop frontend to Angular 18 using an **agentic, LLM-driven loop** for heavy lifting (discovery, scaffolding, repetitive conversions, test generation), with **human approvals** at explicit gates and **human-led polishing** at the end of each slice.

This plan assumes you can run an LLM agent with broad access to:
- source repos
- build/test execution
- static analysis
- runtime instrumentation

…but **humans remain accountable** for:
- requirements & parity decisions
- security/compliance approvals
- UX and product acceptance
- production cutover

---

## 1) Operating Model: Agentic Loop + Human Gates

### 1.1 Roles
- **Agent (LLM + tools)**
  - Extracts inventories, proposes backlog, generates code, proposes PRs, runs tests.
- **Human Reviewer(s)**
  - Approves scope, approves architectural decisions, approves PRs, validates parity on key journeys.
- **SME / Product Owner**
  - Confirms what a transaction is, priorities, and acceptance criteria.
- **Platform/Security**
  - Approves auth, secrets handling, CSP, vulnerability posture.

### 1.2 Approval Gates (interactive checkpoints)
At the end of each gate, the agent must produce a short decision packet (diffs + evidence) and wait for human approval.

- **Gate A  Strategy Lock**
  - Success criteria, constraints, incremental vs big-bang, cutover model.
- **Gate B  Target Architecture Lock**
  - Angular app structure, state strategy, API integration approach, UI kit/design system.
- **Gate C  Slice Plan Approval**
  - Which vertical slice next, acceptance criteria, test plan.
- **Gate D  PR Approval**
  - Code review + CI green + minimum parity checklist.
- **Gate E  Cutover Approval**
  - Operational readiness, rollback strategy, release window.

### 1.3 Agent Execution Cycle (repeats per slice)
For each slice, the agent runs:
1. **Discover** (inventory + runtime traces + confirm constraints)
2. **Plan** (task breakdown + risk notes + acceptance criteria)
3. **Implement** (code + tests + docs-as-needed)
4. **Verify** (unit/component/e2e, performance spot checks)
5. **Propose** (PR + changelog + rollout notes)
6. **Human Review** (approval or change requests)
7. **Polish** (human-led, agent-assisted fixes)

---

## 2) Phase 0  Define Target + Constraints (11 days)

### Objectives
- Align on scope, constraints, and what done means.

### Outputs
- **Success criteria** (parity definition, NFRs, rollout expectations)
- **Constraints** (offline, printing, file system access, keyboard shortcuts, accessibility)
- **Deployment target** (browser vs desktop shell)
- **Risk register v1**

### Human Gate A
Humans approve the scope and success criteria.

---

## 3) Phase 1  Discovery / Build the Authoritative Knowledge Base (14 weeks)

### 3.1 Inventory Strategy (hybrid, not static-only)
Static-only inventory extraction is not reliable enough for Swing desktop apps. Use 3 sources:

1. **Static extraction (source code)**
   - Parse Swing UI classes (panels, dialogs, containers), layout wiring, resource bundles.
   - Scan service/client layers for calls, DTOs, error patterns.

2. **Runtime tracing (high value)**
   - Instrument the desktop app to log:
     - screen transitions
     - backend calls (method, path, latency, response codes)
     - exceptions and error flows
   - Record the top 2060 user journeys and produce trace artifacts.

3. **SME registry (source of truth)**
   - A small curated registry (YAML/JSON/CSV) for:
     - transactions/journeys
     - priority and criticality
     - migrated status (when migration begins)

### 3.2 What the agent produces
- Screen catalog (Swing views/containers + controllers where applicable)
- Journey/transaction graph
- Endpoint catalog (server + client calls)
- Data model/DTO inventory (where feasible)
- Non-functional hotspots (tables, performance sensitive flows)

### Human Gate B (Architecture prereqs)
Humans confirm:
- what a transaction/journey means
- top priority journeys
- constraints that affect web feasibility

---

## 4) Phase 2  Target Angular 18 Architecture (12 weeks)

### Decisions to lock
- Angular workspace structure (apps/libs, feature boundaries)
- Routing strategy and lazy loading
- State strategy (services vs store, caching rules)
- API integration (direct vs BFF)
- AuthN/AuthZ model, session handling
- UI kit/design system + a11y baseline
- Observability (errors, metrics, tracing)

### Agent tasks
- Propose architecture + reference patterns
- Build a small reference prototype:
  - login/session
  - one list/table page
  - one complex form
  - one modal/dialog
  - one API call pattern with errors/retries

### Human Gate B
Humans approve the architecture choices and reference patterns.

---

## 5) Phase 3  Build the Migration Factory (24 weeks)

### Goal
Make migration repeatable and safe.

### Deliverables
- CI/CD, preview envs
- Lint/format, codegen patterns
- Testing stack (unit + component + e2e)
- Shared libraries:
  - API client
  - error handling
  - auth utilities
  - UI primitives
- Developer golden path for adding a new screen

### Human Gate C
Approve the first migration slice plan.

---

## 6) Phase 4  Iterative Migration via Vertical Slices (26+ months)

### Slice selection rules
- Start with a slice that is representative but not the hardest.
- Prefer journeys that validate:
  - auth
  - API integration
  - table+form patterns
  - error handling

### Per-slice acceptance checklist
- Feature parity for the slice
- Error flows covered
- Accessibility baseline met
- Performance acceptable
- Observability events emitted
- E2E test(s) for the journey

### Agent workflow per slice
1. Select slice candidate(s) and propose plan
2. Generate / refactor Angular implementation
3. Create tests
4. Run builds/tests
5. Propose PR

### Human Gate D
PR review and acceptance sign-off.

### Human polishing (explicit)
Even if the agent generates 8090%:
- Humans do UX polishing
- Humans adjust edge cases
- Humans approve final wording, messages, and domain correctness

---

## 7) Phase 5  Cutover, Decommission, Hardening (26 weeks)

### Cutover options
- Feature-flag / user cohort rollout
- Parallel run with controlled switching
- Hard cutover with rollback window

### Operational readiness
- Monitoring, alerting, runbooks
- Rollback plan
- Security validation (SAST/DAST, dependency scanning)

### Human Gate E
Approve cutover readiness.

---

## 8) Practical Notes (what the agent should NOT do alone)
- Do not change product behavior without explicit approval.
- Do not change auth/security posture without security review.
- Do not infer transaction definitions: require SME confirmation.

---

## 9) Minimal Artifacts to Keep the Program Healthy
- **Migration Registry** (transactions, ownership, priority, migrated status)
- **Slice backlog** with estimates and risks
- **Reference patterns** (UI, API, state, testing)
- **E2E suite for critical journeys**

