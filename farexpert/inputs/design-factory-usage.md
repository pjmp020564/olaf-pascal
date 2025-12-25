# Design Factory (Angular) - Agent Usage Guide

## Scope
This document is the **local, agent-oriented wrapper** around the official Design Factory package documentation.

- Upstream README (authoritative): https://www.npmjs.com/package/@design-factory/design-factory?activeTab=readme
- This guide adds:
  - repeatable install steps
  - repository-safe conventions
  - “do / don’t” guardrails for agents implementing the migration

## What Design Factory is
Design Factory is an Amadeus InnerSource design system providing:
- a UI component library
- design/coding best practices
- a common styling/theming approach

## Installation (preferred)
Use Angular schematics (preferred because it configures the Angular workspace):

```bash
ng add @design-factory/design-factory
```

If the workspace contains multiple Angular projects/apps:

```bash
ng add @design-factory/design-factory --project <myProject>
```

### Version pinning
- Prefer pinning the package version in `package.json` once a version is chosen.
- If you must install a specific version:

```bash
npm i -E @design-factory/design-factory@<version>
```

Then re-run any required Angular configuration steps as per the upstream README.

## Styling / Theming
### Default behavior
By default, installing via `ng add` should wire the styles/theme into the Angular build.
Always validate after install:
- the app compiles
- Design Factory styles are applied to a simple component

### CSS namespace feature (optional but recommended for controlled rollout)
Design Factory supports a **CSS namespace** mode so styles only apply under a specific selector.
The upstream README states the default selector is:
- `.design-factory-v2`

To enable namespaced styles (Brand 2023):

```scss
@import '@design-factory/design-factory/styles/scss/themes/brand2023/variables';
@import '@design-factory/design-factory/styles/scss/df-styles-namespace';
```

Then ensure the namespace selector exists on a container element (e.g., the root app shell):
- add `class="design-factory-v2"` on a wrapping element

If using the initial brand, the upstream README indicates you can import only:

```scss
@import '@design-factory/design-factory/styles/scss/df-styles-namespace';
```

## Dependencies (must be compatible)
The upstream README lists these ecosystem dependencies:
- Angular
- Bootstrap 5
- ng-bootstrap
- AgnosUI
- ng-select
- ag-grid
- ngx-slider

Rules for agents:
- Do not introduce alternative UI kits (Material, PrimeNG, etc.) unless explicitly requested.
- When dependency versions conflict, follow the upstream README supported versions first, then align the repo.

## Icons
The upstream README states:
- Icons are a mix of Font Awesome and in-house pictograms.
- Since DF 18.0.0, in-house icons and Font Awesome icons are split into different fonts.

Rules for agents:
- Prefer DF-provided icon usage patterns.
- Avoid adding new icon packs unless required.

## Usage guardrails (for migration implementation)
### Do
- Use Design Factory components for all new UI whenever an equivalent exists.
- Preserve Swing “look & feel” **via DF theming and layout choices**, not ad-hoc CSS overrides.
- Keep UI composition predictable:
  - page/container components orchestrate data + state
  - presentational components stay stateless
- Keep tables/grids consistent across transactions (one grid tech, consistent styling).

### Don’t
- Don’t copy/paste raw Bootstrap markup when a DF component exists.
- Don’t introduce new global CSS overrides that break DF theming.
- Don’t style outside the namespace container if namespace mode is enabled.

## “Definition of Done” (UI layer)
For a migrated transaction/screen:
- Design Factory styling is applied (and scoped if namespace mode is enabled).
- UI uses DF components for:
  - inputs
  - buttons
  - layout elements
  - modals/dialogs
  - tables/grids (consistent with repo standard)
- No console errors for missing styles/assets/fonts.
- Build succeeds (`ng build`) with no style pipeline errors.

## References
- Official README: https://www.npmjs.com/package/@design-factory/design-factory?activeTab=readme
