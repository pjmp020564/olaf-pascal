# Farexpert Migration Progress Tracker

Last updated: 20251216-1336

## Scope
- Source plan: `farexpert/plan-javafx-to-angular-agentic.md`
- Repos in scope: `.olaf/your-repos/farexpert/*`
- Inputs (authoritative constraints): `farexpert/inputs/*`
- Inventories (current evidence): `farexpert/inventories/*`

## Key constraints (from inputs)
- Angular 18, standalone components
- Amadeus Design Factory for UI
- Reactive Forms
- Transaction code must propagate UI + routing + HTTP headers
- State: service-based with RxJS/BehaviorSubject (no global store unless later approved)
- Unit tests: Jasmine/Karma

## Current repo/inventory signals (observed)
- `farexpert/plans/` directory created (was previously a 0-byte file).
- `inventories/desktopframework` and `inventories/desktoptransactions`:
  - transactions are mostly detected as `candidate` with `confidence=0.4`
  - `list-migrated-*.json` currently empty
  - `link-transactions-components-endpoints` not computed yet
- `fxp_ui` Angular workspace found at: `.olaf/your-repos/farexpert/fxp_ui/pkg`
  - Angular 18 present in `package.json`
  - Design Factory present (`@design-factory/design-factory`)
  - ag-grid present (`ag-grid-angular`, `ag-grid-community`)
  - `angular.json` currently includes Angular Material prebuilt themes in `styles` (note vs input preference)
  - `tsconfig.json` has `strict: false` (note vs input preference)

## Inventory notes (webframework/webtransactions)
- `inventories/webframework/list-transactions.md` and `inventories/webtransactions/list-transactions.md` both enumerate many `W*` codes beyond what is explicitly wired in `fxp_ui` routes today.
- The presence of `WR6` in `webframework` inventory aligns with Booking Code Exception using `"wr6"` as transaction header (needs confirmation on casing and whether this transaction is always WR6).

## Current implementation patterns (fxp_ui)
- Routing:
  - `app.routes.ts` is component-heavy (many eager imports)
  - some routes pass `:transactionCode` (e.g. `ruledef/:transactionCode`)
  - `authGuard` used on many child routes
- Auth:
  - `auth.guard.ts` redirects to CLP login when required cookies missing
  - cookie/session bootstrap happens in `src/main.ts` (query params -> cookies)
- HTTP:
  - `app.config.ts` provides `serverErrorInterceptor`
  - `serverErrorInterceptor` currently adds `application-id` header to every request
  - `transaction-code` header propagation is currently done ad-hoc in API services
    - e.g. `RuledefApiService` sets `transaction-code` based on `transaction_code` param
    - e.g. `BookingCodeExceptionApiService` uses `headers: { "transaction-code": "wr6" }` for POST/PUT/DELETE (hardcoded)
  - No dedicated transaction-context service + interceptor pattern observed yet

## Potential inconsistencies to confirm
- `RuleDefMappings.ts` defines `TRANSACTION_CONST` keys as lowercase (`wnx`, `wlx`, `wdx`).
  - `RuledefinitionComponent` reads `transactionCode` from the route param and indexes `TRANSACTION_CONST[this.transactionCode]`.
  - If the route param is uppercase (`WNX`), that will not match. (May already be handled by passing lowercase codes; needs confirmation.)

## Open decisions / gates
- Gate A (strategy lock): confirm scope wording (legacy UI is Swing/AWT desktop, not JavaFX).
- Gate B (target architecture lock): confirm grid technology choice (ag-grid is already present in `fxp_ui`).
- Gate B (target architecture lock): confirm whether to remove/avoid Angular Material theme usage (currently referenced in `angular.json`).
- Gate B (target architecture lock): confirm desired approach for transaction code propagation:
  - keep explicit headers in each API service, or
  - introduce `TransactionContextService` + HTTP interceptor to attach `transaction-code` consistently.

## Next actions
1. Confirm Gate A wording (treat legacy UI as Swing/AWT desktop).
2. Build a minimal “Migration Registry” (transactions + priority + migrated status) since inventories show no registry yet.
3. Align transaction code handling:
   - remove hardcoded `"wr6"` headers where present
   - decide central interceptor vs per-service
4. Produce a first slice backlog proposal from existing `fxp_ui` routes/pages (Negotiated Fares + Dynamic Waiver appear most advanced).

## Work log
- [x] Fixed `farexpert/plans` path (was a file; now a directory).
- [x] Loaded and applied input constraints (`target-architecture.md`, `angular-implementation-rules.md`, `design-factory-usage.md`, `validation-criteria.md`).
- [x] Scanned repos to locate Angular workspace(s) and existing transactions/components (found `fxp_ui/pkg`).
- [ ] Produced first slice proposal + acceptance criteria.
