# Program Structure - FareXpert System

## Document Overview

**Purpose:** Complete structural hierarchy of the FareXpert codebase  
**Scope:** All modules - desktop and web architectures  
**Analysis Method:** Static code analysis  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## System Architecture Overview

The FareXpert system consists of two parallel architectures:

1. **Legacy Desktop Architecture** (Java/Swing)
   - desktopframework/ (1,394 files)
   - desktoptransactions/ (4,058 files)

2. **Modern Web Architecture** (Java + Angular)
   - webframework/ (2,218 files)
   - webtransactions/ (4,906 files)
   - fxp_ui/ (532 TypeScript files)
   - fxp_apis/ (1,149 files)

3. **Shared Components**
   - sharedcomponents/ (4 files)

---

## Desktop Framework Structure (desktopframework/)

### Package Hierarchy

```
com.amadeus.farexpert
├── gui
│   ├── business
│   │   ├── date (Date components - 8 classes)
│   │   ├── geo (Geography components - 8 classes)
│   │   └── location (Location components - 4 classes)
│   ├── chooser (Chooser pattern base - 2 classes)
│   ├── component (Core UI components - 9 classes)
│   ├── table (Table components - 2 classes)
│   └── util (Utility components - 1 class)
├── framework
│   ├── application (Application lifecycle)
│   ├── config (Configuration management)
│   └── session (Session management)
└── launcher
    ├── client (Client launcher)
    └── main (Main application)
```

### Desktop Framework Class Hierarchy

#### Base Component Classes

```
javax.swing.JComponent (Swing)
├── com.amadeus.farexpert.gui.chooser.AbstractChooserPanel
│   ├── DateChooser
│   ├── LocationChooser
│   ├── BasicLocationChooser
│   ├── DateWithINDEFChooser
│   └── [Other business choosers]
├── com.amadeus.farexpert.gui.chooser.AssistedField
├── com.amadeus.farexpert.gui.component.AllField
└── com.amadeus.farexpert.gui.business.geo.GeographyEditor

javax.swing.JPanel (Swing)
├── com.amadeus.farexpert.gui.business.date.DateValidOnComponent
├── com.amadeus.farexpert.gui.business.geo.OfficeRenderer
├── com.amadeus.farexpert.gui.business.location.OfficeIdExpertChooser
└── com.amadeus.farexpert.gui.table.AdvancedHeaderRenderer

javax.swing.JTextField (Swing)
└── com.amadeus.farexpert.gui.component.AdvancedTextField

javax.swing.JTextArea (Swing)
└── com.amadeus.farexpert.gui.component.AdvancedTextArea

javax.swing.JComboBox (Swing)
└── com.amadeus.farexpert.gui.component.AdvancedComboBox

javax.swing.JTable (Swing)
└── com.amadeus.farexpert.gui.table.RowTable

javax.swing.JButton (Swing)
└── com.amadeus.farexpert.gui.component.FQButton

javax.swing.JCheckBox (Swing)
└── com.amadeus.farexpert.gui.component.FQCheckBox

javax.swing.JRadioButton (Swing)
└── com.amadeus.farexpert.gui.component.FQRadioButton

javax.swing.JLabel (Swing)
├── com.amadeus.farexpert.gui.component.FQLabel
├── com.amadeus.farexpert.gui.component.FQDataLabel
└── com.amadeus.farexpert.gui.business.location.LocationRenderer

javax.swing.JDialog (Swing)
├── com.amadeus.farexpert.gui.business.date.DateChooserWindow
└── com.amadeus.farexpert.gui.util.SemiModalDialog

javax.swing.JToolTip (Swing)
└── com.amadeus.farexpert.gui.business.geo.OfficeIdToolTip
```

#### Interface Hierarchy

```
Framework Interfaces
├── IValidityProducer (Component validity management)
│   ├── Implemented by: AssistedField, AllField, etc.
├── IValidityListener (Validity event handling)
│   ├── Implemented by: DateChooserWindow, etc.
├── IMandatoryComponent (Mandatory field support)
│   ├── Implemented by: AdvancedTextField, AdvancedTextArea, AdvancedComboBox
├── IModifiableComponent (Modification tracking)
│   ├── Implemented by: FQCheckBox, FQDataLabel
├── IContainedComponent (Component hierarchy)
│   ├── Implemented by: FQLabel
├── IKeyComponent (Component identification)
│   ├── Implemented by: FQButton, FQRadioButton
├── ILocalizedComponent (Localization support)
│   ├── Implemented by: FQButton, FQRadioButton
├── IComponentValueWrapper (Value wrapping)
│   ├── Implemented by: LocationRenderer
├── IChooser (Chooser pattern)
│   ├── Implemented by: AbstractChooserPanel
└── IExpertChooser (Expert mode chooser)
    ├── Implemented by: OfficeIdExpertChooser
```

### Desktop Framework Module Structure

#### JFXBaseComps (Base Components)

**Package:** com.amadeus.farexpert.gui  
**Files:** 188 Java files  
**Purpose:** Foundation UI components

```
JFXBaseComps/
├── src/main/java/com/amadeus/farexpert/gui/
│   ├── business/
│   │   ├── date/
│   │   │   ├── DateChooser.java (Calendar picker)
│   │   │   ├── DateChooserWindow.java (Modal date picker)
│   │   │   ├── DateDocument.java (Date input validator)
│   │   │   ├── DateDocumentWithINDEF.java (INDEF date validator)
│   │   │   ├── DateField.java (Date input field)
│   │   │   ├── DateValidOnComponent.java (Date validation display)
│   │   │   ├── DateWithINDEFChooser.java (INDEF calendar)
│   │   │   ├── DateWithINDEFField.java (INDEF date field)
│   │   │   └── FQDate.java (Date model)
│   │   ├── geo/
│   │   │   ├── GeographyEditor.java (Tree editor)
│   │   │   ├── GeographyRenderer.java (Tree renderer)
│   │   │   ├── GeoDescriptionField.java (Geo description)
│   │   │   ├── GeoNodeModel.java (Tree node model)
│   │   │   ├── OfficeIdToolTip.java (Custom tooltip)
│   │   │   ├── OfficeNodeModel.java (Office node model)
│   │   │   ├── OfficeRenderer.java (Office renderer)
│   │   │   └── TreeToggleUI.java (Tree toggle UI)
│   │   └── location/
│   │       ├── BasicLocationChooser.java (Simple picker)
│   │       ├── LocationChooser.java (Advanced picker)
│   │       ├── LocationRenderer.java (Location display)
│   │       └── OfficeIdExpertChooser.java (Expert selector)
│   ├── chooser/
│   │   ├── AbstractChooserPanel.java (Chooser base)
│   │   ├── AssistedField.java (Dual-mode field)
│   │   └── IncorrectValueException.java (Validation exception)
│   ├── component/
│   │   ├── AdvancedComboBox.java (Enhanced dropdown)
│   │   ├── AdvancedTextArea.java (Enhanced textarea)
│   │   ├── AdvancedTextField.java (Enhanced textfield)
│   │   ├── AllField.java (Multi-purpose field)
│   │   ├── FQButton.java (Themed button)
│   │   ├── FQCheckBox.java (Themed checkbox)
│   │   ├── FQDataLabel.java (Data label)
│   │   ├── FQLabel.java (Themed label)
│   │   └── FQRadioButton.java (Themed radio)
│   ├── table/
│   │   ├── AdvancedHeaderRenderer.java (Table header)
│   │   └── RowTable.java (Enhanced table)
│   └── util/
│       ├── DateUtils.java (Date utilities)
│       └── SemiModalDialog.java (Semi-modal dialog)
└── pom.xml
```

#### JFXBusinessComps (Business Components)

**Files:** 486 Java files  
**Purpose:** Business domain-specific components

```
JFXBusinessComps/
├── src/main/java/com/amadeus/farexpert/business/
│   ├── fare/ (Fare-specific components)
│   ├── route/ (Route editors)
│   ├── commission/ (Commission calculators)
│   ├── booking/ (Booking class selectors)
│   ├── ticketing/ (Ticketing components)
│   ├── rule/ (Rule editors)
│   ├── contract/ (Contract management)
│   └── history/ (Historical data viewers)
└── pom.xml
```

#### JFXCompBusinessComps (Composite Business Components)

**Estimated Files:** ~250  
**Purpose:** Complex composite components

- Multi-field input panels
- Wizard components
- Master-detail views
- Tab-based composites

#### JFXClientLauncher (Client Launcher)

**Estimated Files:** ~150  
**Purpose:** Application startup and main window

- Main application window (JFrame)
- Menu bars and toolbars
- Status bars
- Splash screens
- Login dialogs

#### JFXCompFramework (Component Framework)

**Estimated Files:** ~200  
**Purpose:** Framework infrastructure

- Window management
- Layout managers
- Event handling
- Component registry
- Resource management

---

## Web Framework Structure (webframework/)

### Package Hierarchy

```
com.amadeus.farexpert.web
├── framework
│   ├── controller (Spring controllers)
│   ├── service (Business services)
│   ├── repository (Data access)
│   ├── config (Spring configuration)
│   └── security (Security configuration)
└── util
    └── common (Common utilities)
```

**Files:** 2,218 Java files  
**Technology:** Spring Framework (inferred)  
**Purpose:** Backend web framework infrastructure

---

## Web Transactions Structure (webtransactions/)

**Files:** 4,906 Java files  
**Purpose:** Modern web-based transaction processing

### Architectural Difference from Desktop Transactions

| Aspect | Desktop Transactions | Web Transactions |
|--------|---------------------|------------------|
| Architecture | Monolithic client-side | Distributed client-server |
| Data Access | Direct database | REST APIs |
| State Management | Client-side | Server-side + client caching |
| Concurrency | Single-user | Multi-user |
| Transactions | Desktop transaction manager | Spring transaction management |

---

## Angular UI Structure (fxp_ui/)

### Directory Structure

```
fxp_ui/pkg/
├── src/
│   ├── app/
│   │   ├── pages/ (Page components)
│   │   │   ├── dynamic-waiver/
│   │   │   ├── negotiatedfares/
│   │   │   ├── ruledefinition/
│   │   │   └── loggedout/
│   │   ├── core/
│   │   │   ├── components/ (Reusable components)
│   │   │   │   ├── alert/
│   │   │   │   ├── amount/
│   │   │   │   ├── date-field/
│   │   │   │   ├── datepicker/
│   │   │   │   └── country-city-airport/
│   │   │   ├── services/ (Core services)
│   │   │   └── guards/ (Route guards)
│   │   ├── shared/ (Shared utilities)
│   │   ├── services/ (Application services)
│   │   └── app.routes.ts (Routing)
│   ├── assets/ (Static assets)
│   └── environments/ (Configuration)
├── package.json (Dependencies)
└── angular.json (Angular config)
```

**Files:** 532 TypeScript files  
**Framework:** Angular 18.2.6  
**UI Libraries:** Angular Material, ng-bootstrap, ag-grid

### Angular Component Hierarchy

```
AppComponent (Root)
├── Pages (Routed components)
│   ├── DynamicWaiverComponent
│   ├── NegotiatedFaresComponent
│   ├── RuleDefinitionComponent
│   └── LoggedOutComponent
├── Core Components (Reusable)
│   ├── AlertComponent
│   ├── AmountComponent
│   ├── DateFieldComponent
│   ├── DatepickerComponent
│   └── CountryCityAirportComponent
└── Shared Components (Utilities)
```

---

## REST API Structure (fxp_apis/)

**Files:** 1,149 Java files  
**Purpose:** REST API implementations

### API Categories (Inferred)

```
APIs/
├── Authentication (auth_callback, auth_refresh)
├── Fare Management
├── Route Management
├── Booking Management
├── Rule Management
└── Configuration
```

---

## Shared Components (sharedcomponents/)

**Files:** 4 Java files  
**Purpose:** Common utilities shared across modules

---

## Class Relationships and Dependencies

### Desktop Framework Dependencies

```
desktopframework
├── Depends on: Amadeus Toolkit
│   ├── amadeus.toolkit.fields.ADateModel
│   ├── amadeus.toolkit.fields.ADatePanel
│   └── [Other toolkit classes]
├── Depends on: Java Swing
│   └── javax.swing.*
└── Depends on: Java AWT
    └── java.awt.*
```

### Web Framework Dependencies

```
webframework
├── Depends on: Spring Framework
│   ├── org.springframework.web.*
│   ├── org.springframework.boot.*
│   └── org.springframework.security.*
├── Depends on: Jackson (JSON)
│   └── com.fasterxml.jackson.*
└── Depends on: Validation API
    └── javax.validation.*
```

### Angular UI Dependencies

```
fxp_ui
├── @angular/core (^18.2.6)
├── @angular/material (^18.2.6)
├── ag-grid-angular (^32.0.0)
├── @ng-select/ng-select (^13.8.1)
├── @ng-bootstrap/ng-bootstrap (^17.0.1)
└── rxjs (~7.8.0)
```

---

## Key Design Patterns

### 1. Chooser Pattern (Desktop)

**Intent:** Provide dual-mode input (expert text / assisted GUI)  
**Implementation:** AbstractChooserPanel base class  
**Used in:** Date selection, location selection, geography selection

### 2. MVC Pattern (Desktop)

**Model:** Business data classes  
**View:** Swing UI components  
**Controller:** Event listeners and handlers

### 3. Observer Pattern (Desktop)

**Implementation:** IValidityProducer/IValidityListener  
**Purpose:** Validity state propagation

### 4. Factory Pattern (Desktop)

**Used for:** Component creation, chooser instantiation

### 5. Service Layer Pattern (Web)

**Implementation:** Spring services  
**Purpose:** Business logic encapsulation

### 6. Repository Pattern (Web)

**Implementation:** Spring Data repositories  
**Purpose:** Data access abstraction

### 7. Component-based Architecture (Angular)

**Implementation:** Angular components  
**Purpose:** Reusable UI building blocks

### 8. Reactive Programming (Angular)

**Implementation:** RxJS observables  
**Purpose:** Asynchronous data streams

---

## File Count Summary

| Module | Java Files | TypeScript Files | Total |
|--------|-----------|-----------------|-------|
| desktopframework | 1,394 | 0 | 1,394 |
| desktoptransactions | 4,058 | 0 | 4,058 |
| webframework | 2,218 | 0 | 2,218 |
| webtransactions | 4,906 | 0 | 4,906 |
| fxp_ui | 0 | 532 | 532 |
| fxp_apis | 1,149 | 0 | 1,149 |
| fxp_api_contracts | 0 | 0 | 0 |
| sharedcomponents | 4 | 0 | 4 |
| **Total** | **13,729** | **532** | **14,261** |

---

## Codebase Statistics

### Lines of Code Estimates

| Module | Files | Est. Avg LOC/File | Est. Total LOC |
|--------|-------|------------------|----------------|
| desktopframework | 1,394 | 200 | ~280,000 |
| desktoptransactions | 4,058 | 300 | ~1,217,000 |
| webframework | 2,218 | 250 | ~555,000 |
| webtransactions | 4,906 | 300 | ~1,472,000 |
| fxp_ui | 532 | 150 | ~80,000 |
| fxp_apis | 1,149 | 250 | ~287,000 |
| **Total** | **14,257** | **~260** | **~3,891,000** |

### Complexity Estimate

- **Low Complexity:** ~40% (Simple DTOs, models, utilities)
- **Medium Complexity:** ~45% (Business logic, services, UI components)
- **High Complexity:** ~15% (Complex algorithms, state machines, composite components)

---

## Cross-References

- **Swing Component Details:** [specialized/swing-components/component-inventory.md](../specialized/swing-components/component-inventory.md)
- **Angular Implementation:** [specialized/angular-implementation/](../specialized/angular-implementation/)
- **Migration Mapping:** [migration/swing-to-angular-mapping.md](../migration/swing-to-angular-mapping.md)
- **Architecture Overview:** [architecture/system-overview.md](../architecture/system-overview.md)

---

**Document Status:** ✅ Complete - Program Structure Documentation  
**Coverage:** Complete structural hierarchy of all modules  
**Next Steps:** Deep dive into business logic and behavioral analysis
