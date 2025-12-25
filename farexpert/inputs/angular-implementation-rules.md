# Angular Implementation Rules (Market Best Practices)

## Purpose
These rules define **how to implement the FareExperts Swing → Angular migration** with high-quality, maintainable code aligned with **SOLID**, clean architecture principles, and common Angular industry practices.

This document is intended for **agents/LLMs** implementing features so that outputs are consistent, reviewable, and production-grade.

## Core principles
- **Correctness first**: match Swing behavior and business logic.
- **SOLID by default**: small, composable services and components.
- **Separation of concerns**: UI composition ≠ business logic ≠ infrastructure.
- **Predictable patterns**: repeatable structure per transaction/domain.
- **Testability**: code should be easy to unit test without complex harnesses.

## Project-level rules
### TypeScript + Angular configuration
- Keep **TypeScript strict mode** enabled.
- Use **standalone components** and keep imports minimal.
- Prefer `ChangeDetectionStrategy.OnPush` for presentational components.

### Dependency management
- Prefer existing libraries already used in the repo (Design Factory ecosystem).
- Do not introduce a new UI framework (e.g., Angular Material) unless explicitly requested.
- Keep dependencies up to date but **version-pin** when a version is selected.

## Architecture rules (clean boundaries)
### Layering
Use these layers (even if they map to folders differently):
- **UI layer**: Angular components, templates, styling.
- **Application layer**: orchestration and use-cases (often “facade”/state services).
- **Domain layer**: business rules/validation logic and domain types.
- **Infrastructure layer**: HTTP, storage, adapters, interceptors.

Rules:
- UI components must not contain HTTP calls.
- UI templates must not depend on raw API DTOs.
- API DTOs must be mapped into UI/domain models via adapters.

### SOLID mapping to Angular
- **S (Single responsibility)**:
  - one component = one job (page orchestration OR a reusable widget)
  - one service = one cohesive capability (do not create “god services”)
- **O (Open/closed)**:
  - prefer extension via composition/adapters, not copy-paste forks
- **L (Liskov)**:
  - if you introduce interfaces/base classes, ensure substitutability (avoid partial implementations)
- **I (Interface segregation)**:
  - split large service contracts into focused interfaces
- **D (Dependency inversion)**:
  - depend on abstractions at boundaries (e.g., wrap external APIs behind services)

## Code organization rules
### File/folder conventions
- Organize by **domain → transaction**.
- For each transaction, keep a predictable set of files:
  - page component (container)
  - state/facade service
  - API service (if needed)
  - adapter(s)
  - models
  - tests

### Naming conventions
- Components:
  - page/container: `<transaction>-page.component`
  - presentational: `<thing>.component`
- Services:
  - `*.api.service` for HTTP-facing services
  - `*.state.service` or `*.facade` for orchestration/state
- RxJS streams: suffix with `$` (e.g., `loading$`, `rows$`).

## Component rules
### Container vs presentational components
- **Container (page) component**:
  - owns route params and transaction context
  - orchestrates data loading/saving via state service
  - binds Observables to the template
- **Presentational component**:
  - only `@Input()` data and `@Output()` events
  - no navigation, no HTTP, no global services

### Template hygiene
- Avoid complex logic in templates.
- Prefer pure view models prepared in the component.
- Avoid calling non-trivial methods from templates (performance + testability).

## State + RxJS rules
- Prefer **Observable-first** design.
- Use `BehaviorSubject` only when you need a current value; expose `asObservable()` publicly.
- Avoid nested subscriptions.
  - Prefer `switchMap`, `combineLatest`, `withLatestFrom`.
- Ensure cancellation for fast-changing inputs (search/filter): use `switchMap`.
- Keep side effects isolated (e.g., in state service commands).

## HTTP / integration rules
- Use a single shared HTTP configuration:
  - base URL config
  - auth / credentials
  - standardized error mapping
- Centralize cross-cutting behavior in **interceptors**.
- Ensure **transaction code headers** are applied consistently (as per target architecture).
- Never leak HttpClient calls into components.

## Forms + validation rules
- Use Reactive Forms everywhere.
- Validators:
  - keep domain validators centralized and reusable
  - do not duplicate validation rules per transaction unless truly unique
- Treat validation messages as requirements:
  - deterministic
  - testable
  - consistent across screens

## UI / Design Factory rules
- Use Design Factory components where equivalents exist.
- Avoid global CSS overrides that break DF theming.
- Prefer consistent UI patterns across transactions (layout, sections, toolbars, grids).

## Testing rules
### Unit tests (required)
- Each transaction should have unit tests for:
  - state service success/failure flows
  - page component rendering + form initialization
  - adapter mapping (pure function tests)
- Prefer HTTP mocking using Angular HTTP testing utilities.
- Do not rely on flaky async timing; use deterministic schedulers/mocks.

### E2E tests (recommended)
- Cover major workflows per domain.
- At minimum per transaction: load page, validate input, submit/save, verify result.

## Error handling + observability
- Normalize backend errors into a small set of domain error types.
- User-facing messages must be actionable.
- Log unexpected errors consistently (and avoid swallowing errors).

## Performance + maintainability
- Use `OnPush` where possible.
- Avoid large monolithic components; refactor early.
- Keep bundle growth controlled:
  - prefer lazy loading per domain when meaningful

## Definition of Done (implementation quality)
A change is “done” only if:
- feature works and matches Swing behavior
- code follows the patterns above (container/presentational split, adapters, state service)
- unit tests exist and pass
- build passes
- no new lint/type errors

## References (local)
- Target architecture: `farexpert/target-architecture.md`
- Design Factory usage: `farexpert/design-factory-usage.md`
