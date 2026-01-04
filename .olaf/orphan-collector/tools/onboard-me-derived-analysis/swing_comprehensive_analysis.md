# Comprehensive analysis of Swing repositories (desktopframework + desktoptransactions)

## Repository overview

### What each repo contains
- **desktopframework**
  - Framework/runtime for the desktop application.
  - Common UI components, framework components, client launcher, help infrastructure, grammars.
  - Maven modules (from `desktopframework/pom.xml`):
    - `JFXGrammars`
    - `JFXBaseComps`
    - `JFXClientLauncher`
    - `JFXMain-parent`
    - `JFXBusinessComps`
    - `JFXHelpGeneric`
    - `JFXCompBusinessComps`
    - `JFXCompClientLauncher`
    - `JFXCompFramework`

- **desktoptransactions**
  - Product-level services and transaction implementations.
  - Maven root `desktoptransactions/pom.xml` enumerates both:
    - **Shared product/service modules** (examples):
      - `JFXMarkupServices`, `JFXRuleServices`, `JFXRuleDefServices`, `JFXRuleCondServices`
      - `JFXFareServices`, `JFXFareFamily`, `JFXGenFareServices`, `JFXFareJava`
      - `JFXBookingServices`, `JFXRoutingServices`, `JFXTemplateServices`, `JFXGlobalUpdate`
      - `JFXMarketAgg`, `JFXLocAgg`, `JFXVendorAgg`
      - `JFXAMUServices`, `JFXATCServices`, `JFXDTServices`, `JFXAddonServices`
    - **Transaction modules** (examples):
      - `JFXWfu`, `JFXWto`, `JFXWtc`, `JFXWvs`, `JFXWva`, `JFXWnr`, `JFXWfx`, `JFXWfp`, ...
  - Key point: the Swing codebase is not “one business layer”; it is a platform + many product modules + many transactions.

---

## Inventory: transactions, product modules, and their structure

### Transaction modules (pattern)
Across the `JFXW*` modules (e.g., `JFXWfu`, `JFXWto`, `JFXWvs`), a recurring structure appears:

1. **Transaction entry point**
   - `.../txn/<txnCode>/<TxnCode>Transaction.java`
   - Example: `JFXWfu/.../txn/wfu/WfuTransaction.java`

2. **Workflow (state machine)**
   - `.../workflow/resources/*.xml`
   - Examples:
     - `JFXWfu/.../workflow/resources/ManageSellingUpdaters.xml`
     - `JFXWto/.../workflow/resources/Workflow.xml`

3. **Facade layer**
   - `.../txn/<txn>/facade/*Facade.java` and `*Keys.java`
   - Examples:
     - `JFXWfu/.../facade/WfuFacade.java`, `JFXWfu/.../facade/WfuKeys.java`
     - `JFXWto/.../facade/WtoFacade.java`, `JFXWto/.../facade/WtoKeys.java`
     - `JFXWvs/.../facade/WvsFacade.java`, `JFXWvs/.../facade/IWvsKeys.java`

4. **Business data layer (DE codecs + domain adapters)**
   - `.../txn/<txn>/businessdata/*.java`
   - Example: `JFXWfu/.../businessdata/BusinessDataRules.java`

5. **Localization / UI keys**
   - `*Keys.java` classes define string keys for UI labels/messages/etc.
   - They map to `*.properties` bundles (loaded via `BundleManager.registerBundle(...)`).

### Product/service modules (pattern)
In addition to per-transaction modules, product-level services provide reusable abstractions:

- Example: `JFXMarkupServices`
  - `AbstractMarkupTransaction` (transaction base class for markup family)
  - `AbstractMarkupFacade` (facade base class; manages conversation, security/profile constraints)
  - `businessdata` and `conversation` packages (not fully enumerated here, but consistently present)

These product modules are the real “business platform” that transactions extend.

---

## Transaction groups analysis (coarse classification)

### Transaction categories discovered

#### Fare management transactions
```
WFU - Web Fare Updates (Fare Update Management)
WFP - Web Fare Pricing (Fare Pricing Engine)  
WFM - Web Fare Management (Fare Rule Management)
WFX - Web Fare Extensions (Fare Extension Logic)
```

#### Geographic and location transactions
```
WNR - Web Net Remittance (Location-based fare calculations)
WDW - Web Dynamic Waivers (Geographic waiver rules)
WLY - Web Loyalty Programs (Location-specific loyalty)
WCR - Web Corporate Rules (Corporate geographic rules)
```

#### Pricing and revenue transactions
```
WTO - Web Transaction Operations (Revenue operations)
WTC - Web Transaction Control (Transaction validation)
WBT - Web Business Transactions (Business revenue)
WEC - Web Error Control (Revenue error handling)
```

#### Data and validation transactions
```
WVS - Web Validation System (Data validation)
WDS - Web Data Services (Data management)
WDT - Web Data Transactions (Data processing)
WRE - Web Rule Engine (Business rule validation)
```

#### Corporate and agency transactions
```
WAV - Web Authorization (Corporate authorization)
WCT - Web Corporate Travel (Corporate travel management)
WCC - Web Corporate Contracts (Corporate contracts)
WPR - Web Agency Relations (Agency management)
```

#### Monitoring and reporting
```
WLA - Web Log Analysis (Transaction monitoring)
WMS - Web Management Services (System management)
WRS - Web Reporting Services (Report generation)
```

---

## Swing architecture blueprint (thorough)

### 1. The Swing runtime contract (the critical mental model)

At runtime, each Swing transaction behaves like a small application with the same internal “kernel”:

- **Transaction** (bootstraps UI resources + launches workflow)
- **Workflow engine** (XML-defined state machine)
- **Workflow states** (Java classes that implement state-specific orchestration)
- **Facade** (application service boundary; executes actions and backend conversations)
- **BusinessData** (domain inputs and fixed-width Data Entity codec)
- **Conversation layer** (request/response exchange; error codes; unavailable data)
- **Error parsing + severity** (shared `IErrorDataEntityAdapter` contract)
- **Bundle keys** (stable identifiers for UI labels and messages)

This is not an implementation detail. This is the *architecture*. The safest Angular migration mirrors this runtime contract.

### 2. Workflow/state machine (explicit control plane)

Evidence:

- `JFXWto/.../workflow/resources/Workflow.xml`
- `JFXWfu/.../workflow/resources/ManageSellingUpdaters.xml`

Observed workflow schema patterns:

- `<workflow ... initial_state='...'>`
- `<state name='...' class='...'>`
- `<event name='...' next_state='...'/>`
- `<eventexit name='close'/>`

Implications:

- **State names are business-level semantics** (e.g., `Search`, `Display`, `Update`, `Choose`).
- **Events are the canonical API** between UI and control plane (e.g., `open`, `create`, `update`, `submit`, `cancel`).
- **A workflow is the source of truth for allowed transitions**, not the UI code.

### 3. Transaction entry point (boot + launch)

Common responsibilities:

- Register transaction bundles via `BundleManager.registerBundle(...)`.
- Configure icons and UI resources (often via `UIManager.put(...)`).
- Create and start workflow:
  - `txnInstance.createWorkflow(flowFile, new <Txn>Facade())`
  - `flowManager.addFlow(workflow)`
  - `workflow.start()`

What this means for Angular:

- Bundle registration maps to i18n namespace registration.
- UIManager icons map to a transaction-specific icon registry.
- “Flow files” map to state-machine definitions.

### 4. Facade layer (application service boundary)

Evidence:

- `JFXMarkupServices/.../facade/AbstractMarkupFacade.java`

Responsibilities found in the facade base class:

- Owns a conversation manager (`myConversationManager = new MarkupConversationManager(theTxn)`).
- Implements a lifecycle consistent with `AbstractFacade`:
  - `prepareSelect`, `prepareDisplay`, `prepareCreate`, `prepareUpdate`, ...
  - action methods `select`, `display`, `create`, `update`, `delete`, ...
- Centralizes *security / gating logic*:
  - Functional profile checks
  - OfficeId modifier logic
  - Data profile carrier lists (e.g., for net discount security)

This is where much of the “stable business correctness” actually lives.

### 5. BusinessData + Data Entities (data plane)

Evidence:

- `JFXWfu/.../businessdata/BusinessDataRules.java`

Patterns:

- `generateMessageToSend()` returns a DE payload (often `String[]` containing fixed-width strings).
- `convertToDE()` builds fixed-width DEs using a padder and constant field sizes.

Implications:

- BusinessData is **not** “a DTO.” It is a codec + invariant boundary.
- Correctness depends on:
  - exact padding rules
  - exact numeric formatting rules
  - exact date formatting rules
  - exact field ordering and widths

### 6. Error model and parsing (stable, reusable contract)

Evidence:

- `AbstractMarkupTransaction` uses `IErrorDataEntityAdapter`.
- `TestErrorDataEntity.java` asserts parsed fields from raw error strings.

Implications:

- Error parsing should be a shared library.
- UI components must not attempt to “interpret” raw errors ad hoc.

### 7. Keys and i18n bundles (stable identifiers)

Evidence:

- `WfuKeys` (very large): container names, field keys, button keys, error codes.
- `WtoKeys`, `IWvsKeys`: smaller but same idea.

Interpretation:

- Keys define:
  - UI structure (containers/tabs)
  - actions (event names)
  - message and label identifiers
  - sometimes error code constants

In a migration, keys are the best anchor to keep UI semantics stable.

---

## Target Angular architecture (detailed, semantics-preserving)

### 1. Guiding constraints (non-negotiable)

- The workflow is explicit.
- The facade is the only place that talks to backend/conversation.
- BusinessData/codecs are deterministic and testable.
- Error parsing and priority ordering are centralized.
- Keys are first-class and validated.

### 2. Packaging and boundaries

Organize Angular as:

- **Platform libraries** (framework/runtime)
  - `workflow-runtime`: state machine execution + trace
  - `conversation-client`: request/response transport + correlation id
  - `data-entity-codec`: fixed-width encoding/decoding, padders, schemas
  - `error-model`: parse + normalize + priority + translation key mapping
  - `security-context`: functional profile + office id modifier + data profile rules
  - `keys-registry`: typed key namespace + static validation

- **Product libraries** (shared business surfaces)
  - `markup-services`, `atc-services`, `fare-services`, `rule-services`, ...
  - Provide reusable facades, rule engines, validators, converters.

- **Transaction plugins**
  - `transactions/wfu`, `transactions/wto`, `transactions/wvs`, ...
  - Each plugin provides:
    - workflow definition
    - facade implementation
    - state views
    - local key namespace
    - transaction-specific codecs and error mappings

### 3. Transaction plugin contract

Every transaction plugin must implement a strict descriptor:

- `transactionId` (`wfu`)
- `txnCode` (`WFU`)
- `workflowDefinition` (JSON, generated from Swing XML)
- `keys` (typed key namespace)
- `facade` (implements action methods)
- `codecs` (request/response/error codecs)
- `errorRegistry` (mapping: error codes -> message keys + priority)

This replaces implicit coupling with explicit contracts.

### 4. Workflow runtime design

The workflow runtime should:

- Hold `currentState` and `stateContext`.
- Support `dispatch(eventName, payload)`.
- Produce a **workflow trace** (state/event log) for debugging and golden-master comparison.
- Provide “effects” hooks:
  - `onEnterState`
  - `onExitState`
  - `onEvent`

Critically: state transitions must be testable without UI.

### 5. Facade design

Mirror Swing action semantics:

- `prepareSelect`, `prepareDisplay`, ... (optional but helps preserve logic)
- `select`, `display`, `create`, `update`, `delete`, `discontinue`, ...

Facade dependencies:

- `ConversationClient`
- `SecurityContext`
- `CodecRegistry`
- `ErrorAdapter`
- product-level shared services

Facade outputs:

- domain models + normalized error lists
- never raw DE strings

### 6. Data Entity codec system

Treat each DE as a versioned schema:

- `DESchema` describes:
  - field names
  - offsets
  - lengths
  - type (`string`, `int`, `decimal`, `date`)
  - padding rules
  - allowed values

Codec responsibilities:

- `encode(domain) -> rawDE`
- `decode(rawDE) -> domain`
- `validate(rawDE)` (sanity checks)

This makes drift detectable.

### 7. Rule system and error priority

In Swing, many “rules” manifest as:

- validation keys
- error codes
- priority ordering

In Angular, implement:

- `RuleCatalog` per transaction/product:
  - stable ids
  - predicates
  - message keys
  - severity

- `ErrorRegistry`:
  - `{ errorCode -> { messageKey, priority, severity, txnScope } }`

Then:

- UI receives normalized `ValidationError[]` already ordered by priority.

### 8. UI composition model

- **TransactionShell**
  - owns workflow runtime
  - owns facade
  - maps workflow state -> state view route

- **StateView components**
  - orchestrate forms and tables
  - call `dispatch(event)` rather than direct navigation

- **Pure components**
  - inputs, tables, choosers
  - no workflow decisions

---

## Non-regression testing blueprint (to prevent regressions)

### 1. Golden master (Swing is the oracle)

Build a test harness that captures Swing behavior as fixtures and asserts Angular equivalence.

Fixture structure (recommended):

- `fixtures/<txn>/<state>/<scenario>/request.de`
- `fixtures/<txn>/<state>/<scenario>/response.de`
- `fixtures/<txn>/<state>/<scenario>/errors.de`
- `fixtures/<txn>/<state>/<scenario>/expected.normalized.json`
- `fixtures/<txn>/<state>/<scenario>/trace.json`

Golden master assertions:

- Codec equivalence: `encode(domain) == request.de`
- Decoder equivalence: `decode(response.de) == expected.normalized.json`
- Error equivalence: `parse(errors.de) == expected.errors.json`
- Workflow equivalence: `trace.json` matches (states/events)

### 2. Contract tests (per codec)

For each codec/schema:

- exact width checks
- padding rules
- numeric formatting
- date formatting
- round-trip where applicable
- malformed input behavior (controlled failures)

### 3. Workflow transition tests

For each workflow definition:

- validate the graph (no missing targets)
- assert each `(state,event)` produces the correct next state
- assert terminal/exit events behave correctly

### 4. Security/gating tests

Port `AbstractMarkupFacade`-like rules into `SecurityContext` and test:

- functional profile enables/disables features
- office id modifier logic
- data profile carrier list logic

These are pure tests with deterministic inputs.

### 5. UI integration and E2E

- Component tests: deterministic rendering + accessibility
- State-view integration tests: mocked facade, verify event dispatch + error ordering
- E2E workflow tests: cover the canonical flows per transaction

### 6. “Tests that prove tests”

- Mutation testing on codecs and rule catalogs.
- Property tests for boundary values (dates, numeric ranges, padding).

### 7. CI gates

Fail the pipeline on:

- golden master mismatches
- codec contract failures
- workflow graph invalidity
- mutation score drop
