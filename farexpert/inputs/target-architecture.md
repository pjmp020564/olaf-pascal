# FareExperts Swing -> Angular Target Architecture (Implementation Guide)

## Purpose
This document defines the **target technical architecture** and **implementation conventions** for migrating the FareExperts Swing application to an **Angular 18** web application. It is intended as **input to an LLM/agent** designing and implementing the migration, so it focuses on: boundaries, invariants, repeatable patterns, and “definition of done”.

## Non‑negotiable constraints (invariants)
- **Framework**: Angular 18 using **standalone components**.
- **UI library**: Amadeus Design Factory components + theming.
- **Look & Feel**: Preserve Swing visual patterns (spacing, colors, table density) while staying within Design Factory standards.
- **Forms**: Angular **Reactive Forms** (typed forms preferred) with centralized domain validation.
- **HTTP**: Angular `HttpClient`.
- **Transaction semantics**: Every screen/flow must carry a **transaction code** (e.g., `WXX`) through:
  - UI labeling (header/title)
  - service calls (request headers)
  - routing/navigation context
- **State**: Service-based state using `BehaviorSubject` / RxJS streams (no global state framework required unless later introduced).
- **Testing**: Jasmine/Karma for unit tests (and an E2E framework should exist for workflows).

## Architectural building blocks

### 1) Feature modules (by business domain)
Organize code primarily by **business domain**, then by **transaction**.

Recommended feature domains (examples):
- Negotiated Fares
- Market Fares
- Facilitation
- Promotions
- Hot Fares
- FareXplorer

Each feature domain owns:
- routes
- container components (smart)
- presentational components (dumb)
- transaction services
- feature-level models/adapters

### 2) Shared foundation
Centralize cross-cutting concerns in a `shared/` or `core/` area:
- **Transaction mapping** (from `transactions.xml` equivalent)
- common form validators
- API base configuration
- HTTP interceptors
- error handling utilities
- shared UI primitives

## Implementation conventions (agent-friendly rules)

### Folder layout (recommended)
Adapt names to the existing repo, but keep the structure consistent:

- `src/app/core/`
  - `http/` (interceptors, base URLs, error handling)
  - `transaction/` (transaction context, mapping utilities)
- `src/app/shared/`
  - `validators/`
  - `ui/` (shared reusable components)
  - `models/` (shared DTOs/types)
- `src/app/features/<domain>/`
  - `<transaction>/`
    - `<transaction>.routes.ts`
    - `<transaction>-page.component.ts`
    - `<transaction>.service.ts`
    - `<transaction>.models.ts` (UI models)
    - `<transaction>.adapter.ts` (API <-> UI mapping)
    - `<transaction>.spec.ts` (unit tests)

### Naming
- One transaction = one “page” container component: `<transaction>-page.component`.
- One transaction = one service entrypoint: `<transaction>.service`.
- Prefer explicit domain naming over generic names (e.g., `rule-definition.service` vs `api.service`).

### Transaction context propagation
Goal: ensure every API call is traceable to a transaction.

Recommended implementation:
- Define a transaction context contract (per page):
  - `transactionCode: string` (e.g., `WNX`)
  - optional `transactionLabel: string`
- Use an **HTTP interceptor** to attach transaction headers whenever a request is initiated from a transaction context.
  - Include `withCredentials` where required.
- All transaction services must expose a single “entrypoint API” used by the page component.

### HTTP + API boundaries
Separate:
- **API DTOs** (what backend returns)
- **UI models** (what components bind to)

Rules:
- Do not bind templates directly to raw DTOs.
- Always map via an adapter (`<transaction>.adapter.ts`) to keep templates stable and allow backend evolution.
- Implement consistent error handling (e.g., `catchError` -> domain error object -> UI notification).

### Forms
Rules:
- Use Reactive Forms for all inputs.
- Put domain validators in `shared/validators/` (or equivalent) and reuse across transactions.
- Keep form building in the page component (or a form-factory helper) and keep presentational components purely input/output.
- All validation messages must be deterministic and testable.

### Tables / Grids
Rules:
- Use a single grid technology consistently (e.g., ag-grid) across transactions.
- Encapsulate cell renderers and column definitions per transaction.
- Keep grid state (filters, selected rows) in the transaction state service.

### Dialogs / Modals
Rules:
- Standardize on one modal mechanism (Design Factory modal / Angular CDK overlay).
- Model dialogs as:
  - Input data contract
  - Output result contract
- Ensure dialogs are testable (mock overlay/modal service in unit tests).

### Routing and navigation
Rules:
- One route per transaction page.
- Domain routes group under a feature prefix (e.g., `/negotiatedfares/...`).
- Each route must set transaction context (code + label) for header display and HTTP headers.

### State management (service-based)
Pattern:
- `TransactionStateService` owns state:
  - `loading$`, `error$`, `data$` (BehaviorSubjects/Observables)
  - commands: `load()`, `save()`, `reset()`
- Page component coordinates:
  - user intents -> state service commands
  - state streams -> template bindings

## Definition of Done (per transaction)
For each transaction migrated, all must be true:
- **UI**: page renders using Design Factory components with Swing-like density.
- **Transaction code**: visible in the UI and attached to all relevant API calls.
- **Forms**: reactive forms implemented with validators and user feedback.
- **Grid** (if applicable): sorting/filtering/selection behaves like Swing.
- **Navigation**: route exists and matches menu behavior.
- **Error handling**: backend errors mapped to user-visible messages (and logged).
- **Unit tests**:
  - component tests compile and run
  - service tests cover success + failure paths
- **Integration**: `ng build` succeeds with zero TypeScript errors.

## Testing strategy
- **Unit** (Jasmine/Karma):
  - Always provide required providers in tests (translation store, form controls, HTTP testing, etc.).
  - Prefer `HttpClientTestingModule` (or Angular provided testing utilities) for service tests.
- **E2E** (recommended):
  - Use Playwright or Cypress.
  - Cover at least: load transaction, input validation, search/list grid interaction, save/submit.

## Performance and UX expectations
- Prefer lazy-loaded feature areas where meaningful.
- Keep API calls cancellable (RxJS `switchMap`) to avoid stale UI.
- Use consistent loading indicators and disable-submit patterns.