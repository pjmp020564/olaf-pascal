# JavaFX to Angular Migration Plan

## Overview
Strategic migration plan using Tree-sitter, Java LSP, TypeScript LSP, and LLM to automatically migrate JavaFX desktop applications to Angular web applications.

---
The 2 following repositories contain JavaFX applications to be migrated:

https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/desktopframework.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/desktoptransactions.git


The 2 following repositories contain supporting APIs and UI components  resulting from teh current manual conversion from JavaFX to Angular:

https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/fxp_apis.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/fxp_ui.git


Thos repositories contain shared libraries used by the JavaFX applications and else :

https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/fxp_api_contracts.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/sharedcomponents.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/sts_masterjenkins.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/sts_resources.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/webframework.git
https://git-ssp.cicd.rnd.amadeus.net/git/scm/fxp/webtransactions.git



You are  autohrized to use those repositories to analyze the JavaFX applications and to generate the Angular applications.

SO you can  clone in a subfolder called your-repositories all those repositories to perform your analysis and code generation.





## Phase 1: Analyze JavaFX Application (Tree-sitter + Java LSP)

**Goals:** Understand architecture, UI patterns, data flow

```bash
# Extract JavaFX structure
python find_callers_by_name.py Stage show      # Entry points
python find_callers_by_name.py Scene Controller # UI structure
python find_callers_by_name.py ObservableList   # Data binding patterns
```

**What we'll discover:**
- **UI hierarchy:** Stage → Scene → Pane → Controls
- **Data binding:** Observable collections, PropertyBindings
- **Event handling:** Button clicks, text changes, etc.
- **State management:** Model classes, business logic
- **Network calls:** API integration points

---

## Phase 2: Map JavaFX → Angular Equivalents

**JavaFX Architecture → Angular Equivalent:**

| JavaFX | Angular | How LSP Helps |
|--------|---------|---|
| Stage | Angular App shell | LSP finds Stage creation → identifies root |
| Scene | Component | LSP tracks @FXML → maps to Angular templates |
| Controllers | Components (class) | 1-to-1 mapping, LSP finds controllers |
| ObservableList | RxJS Observable[] | LSP shows data binding patterns |
| PropertyBinding | ngModel, [(ngModel)] | LSP shows binding setup |
| EventHandler | (click)="handler()" | LSP finds all event handlers |
| FXML (XML) | Angular template (HTML) | Convert structure automatically |

---

## Phase 3: Detailed Code Extraction (LSP for Semantics)

**For each JavaFX Controller:**

```bash
# Find controller class
lsp_client.textDocument_definition("MyController.java")

# Get all bound properties
lsp_client.textDocument_references("@FXML TextField")

# Find event handlers
lsp_client.textDocument_references("onButtonClick")

# Trace business logic calls
lsp_client.textDocument_references("calculateTotal")
```

**What LSP gives us:**
- Exact type of each property (TextField, Button, etc.)
- All event handlers (which methods handle which events)
- Business logic separation from UI
- Data model structure (POJO classes)

---

## Phase 4: Generate Angular Structure (LLM + LSP Context)

**LLM generates Angular from LSP context:**

### JavaFX Input (from LSP):
```java
@FXML private TextField nameField;
@FXML private Button submitButton;
@FXML private Label resultLabel;

@FXML
private void onSubmit() {
    String name = nameField.getText();
    String result = service.validate(name);
    resultLabel.setText(result);
}
```

### LLM generates Angular automatically:

**component.ts:**
```typescript
export class MyComponent {
  @ViewChild('nameField') nameField: ElementRef;
  resultLabel: string = '';

  constructor(private service: ValidationService) {}

  onSubmit() {
    const name = this.nameField.nativeElement.value;
    this.service.validate(name).subscribe(result => {
      this.resultLabel = result;
    });
  }
}
```

**template.html:**
```html
<input #nameField type="text">
<button (click)="onSubmit()">Submit</button>
<label>{{ resultLabel }}</label>
```

---

## Phase 5: TypeScript LSP for Angular (TS LSP)

**Validate generated Angular code:**

```bash
# Check TypeScript signatures match expected API
lsp_client.textDocument_hover("service.validate")

# Find all subscribers to ensure RxJS patterns correct
lsp_client.textDocument_references("this.service")

# Ensure component inputs/outputs are typed
lsp_client.textDocument_definition("ValidationService")
```

---

## Complete Migration Timeline

### Stage 1: Analysis (Week 1)
```
1. Java LSP: Extract all JavaFX controllers
   - List all @FXML bindings
   - Map UI hierarchy
   - Identify business logic calls
   
2. Generate mapping document:
   Controller → Component
   FXML layout → Angular template
   ObservableList → RxJS Observable
```

### Stage 2: Code Generation (Week 2)
```
1. For each JavaFX controller:
   - LLM receives: Controller class + LSP context
   - Generates: Angular component (TS + HTML)
   
2. For each FXML file:
   - Convert XML structure to HTML template
   - Map @FXML bindings to [(ngModel)]
   - Map event handlers to (click), (change), etc.
```

### Stage 3: Service Migration (Week 3)
```
1. Java LSP: Analyze business logic services
   - Extract public methods with signatures
   - Map return types
   
2. LLM: Generate Angular services
   - Create Service classes
   - Convert method calls to HTTP calls (if API-based)
   - Convert to RxJS Observables
```

### Stage 4: Testing & Validation (Week 4)
```
1. TypeScript LSP: Validate generated code
   - Type checking
   - API contracts
   - Import resolution
   
2. Run Angular app
   - Compare UI to JavaFX
   - Validate data flow
   - Test business logic
```

---

## Key Advantages

### ✅ What LSP Provides

1. **Exact Component Mapping**
   - Every @FXML binding → exact Angular input
   - No guessing about types

2. **Event Handler Precision**
   - All buttons/fields → all handlers identified
   - 100% coverage, no missed functionality

3. **Service Contract Clarity**
   - Method signatures with exact types
   - Angular services match Java interface contracts

4. **Validation at Each Step**
   - TypeScript LSP validates generated code
   - Catches type errors before runtime

### ✅ What LLM Provides

1. **Semantic Translation**
   - ObservableList → RxJS Observable (not just syntax)
   - PropertyBinding → ngModel (understands intent)
   - Javadoc → JSDoc comments

2. **Idiom Conversion**
   - JavaFX event handling → Angular events
   - Observable chains → RxJS operators
   - Getter/setter → Angular properties

3. **Complete Code Generation**
   - Full working components, not fragments
   - Proper dependency injection
   - Error handling patterns

---

## Required Tooling

```python
# In your code-mapper:

1. JavaFX Analyzer (LSP)
   - Extract @FXML annotations
   - Find controller methods
   - Map UI hierarchy

2. Angular Generator (LLM + LSP)
   - Convert controllers to components
   - Convert FXML to HTML templates
   - Convert services to Angular services

3. TypeScript Validator (LSP)
   - Validate generated code
   - Check type safety
   - Verify service contracts
```

---

## Migration Size Estimation

For typical JavaFX app:

- **50 FXML files** → 50 Angular components (auto-generated)
- **100 @FXML bindings** → 100 Angular inputs (auto-mapped)
- **75 event handlers** → 75 methods (code-generated)
- **20 services** → 20 Angular services (converted)

**Manual effort: ~20%** (complex logic, styling, testing)
**Automated: ~80%** (boilerplate, mapping, structure)

---

## Why This Approach Works

This migration is **ideal** for code-mapper because:

1. ✅ **Java LSP** - Precise JavaFX structure extraction
2. ✅ **TypeScript LSP** - Validate generated Angular code
3. ✅ **Tree-sitter** - Quick pattern matching for FXML parsing
4. ✅ **LLM** - Semantic translation of patterns & idioms

**Result:** 80% automated migration, high quality output, minimal manual work.

---

## Next Steps

1. Test with sample JavaFX application
2. Refine mapping rules based on real-world patterns
3. Implement automated FXML → HTML converter
4. Build JavaFX analyzer module
5. Create Angular generator templates
6. Validate with TypeScript LSP
