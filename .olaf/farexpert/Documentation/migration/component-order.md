# Component Migration Order - Dependency-Based Sequence

## Document Overview

**Purpose:** Define the optimal migration order for Swing components based on dependency analysis  
**Scope:** 342 Swing components → Angular components  
**Migration Status:** 130 completed (38%), 212 remaining (62%)  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Executive Summary

This document establishes the dependency-based migration sequence for transforming 342 Swing components to Angular. The order is optimized to:
- Minimize blocking dependencies
- Enable incremental validation
- Support parallel development streams
- Reduce rework from dependency changes

### Migration Waves

| Wave | Components | Status | Effort | Dependencies |
|------|-----------|--------|--------|--------------|
| **Wave 1** | Foundation (40) | ✅ COMPLETE | 2 months | None |
| **Wave 2** | Core Business (50) | ✅ COMPLETE | 2.5 months | Wave 1 |
| **Wave 3** | Complex UI (40) | ✅ COMPLETE | 2 months | Waves 1-2 |
| **Wave 4** | Business Logic (80) | ⚠️ IN PROGRESS | 3-4 months | Waves 1-3 |
| **Wave 5** | Composite (50) | ❌ NOT STARTED | 2-3 months | Waves 1-4 |
| **Wave 6** | Specialized (40) | ❌ NOT STARTED | 2 months | Waves 1-5 |
| **Wave 7** | Framework (42) | ❌ NOT STARTED | 1.5 months | All previous |

---

## Dependency Graph Overview

```mermaid
graph TD
    A[Wave 1: Foundation] --> B[Wave 2: Core Business]
    A --> C[Wave 3: Complex UI]
    B --> D[Wave 4: Business Logic]
    C --> D
    D --> E[Wave 5: Composite]
    D --> F[Wave 6: Specialized]
    E --> G[Wave 7: Framework]
    F --> G
    
    style A fill:#90EE90
    style B fill:#90EE90
    style C fill:#90EE90
    style D fill:#FFD700
    style E fill:#FFB6C1
    style F fill:#FFB6C1
    style G fill:#FFB6C1
```

---

## Wave 1: Foundation Components (COMPLETE ✅)

### Rationale
Zero-dependency base components that other components build upon. Must be completed first to unblock all other work.

### Components (40 total)

#### 1.1 Basic Input Components (15)
**Status:** ✅ COMPLETE  
**Dependencies:** None  
**Consumers:** All other waves

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| TextField | mat-input | ✅ | JFXBaseComps/component/TextField.java |
| TextArea | mat-input[multiline] | ✅ | JFXBaseComps/component/TextArea.java |
| PasswordField | mat-input[type=password] | ✅ | JFXBaseComps/component/PasswordField.java |
| NumericField | mat-input + validators | ✅ | JFXBaseComps/component/NumericField.java |
| CurrencyField | mat-input + currency pipe | ✅ | JFXBaseComps/component/CurrencyField.java |
| ComboBox | mat-select | ✅ | JFXBaseComps/component/ComboBox.java |
| AdvancedComboBox | mat-autocomplete | ✅ | JFXBaseComps/component/AdvancedComboBox.java |
| CheckBox | mat-checkbox | ✅ | JFXBaseComps/component/CheckBox.java |
| RadioButton | mat-radio-button | ✅ | JFXBaseComps/component/RadioButton.java |
| Label | Simple text element | ✅ | JFXBaseComps/component/Label.java |
| Button | mat-button | ✅ | JFXBaseComps/component/Button.java |
| IconButton | mat-icon-button | ✅ | JFXBaseComps/component/IconButton.java |
| ToggleButton | mat-slide-toggle | ✅ | JFXBaseComps/component/ToggleButton.java |
| Spinner | mat-spinner | ✅ | JFXBaseComps/component/Spinner.java |
| Separator | mat-divider | ✅ | JFXBaseComps/component/Separator.java |

#### 1.2 Container Components (8)
**Status:** ✅ COMPLETE  
**Dependencies:** None

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| Panel | div container | ✅ | JFXBaseComps/component/Panel.java |
| ScrollPane | CSS overflow | ✅ | JFXBaseComps/component/ScrollPane.java |
| TabbedPane | mat-tab-group | ✅ | JFXBaseComps/component/TabbedPane.java |
| SplitPane | Angular CDK split | ✅ | JFXBaseComps/component/SplitPane.java |
| BorderPanel | Flexbox layout | ✅ | JFXBaseComps/component/BorderPanel.java |
| FlowPanel | Flexbox layout | ✅ | JFXBaseComps/component/FlowPanel.java |
| GridPanel | CSS Grid | ✅ | JFXBaseComps/component/GridPanel.java |
| CardPanel | mat-card | ✅ | JFXBaseComps/component/CardPanel.java |

#### 1.3 Dialog Components (7)
**Status:** ✅ COMPLETE  
**Dependencies:** None

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| MessageDialog | mat-dialog | ✅ | JFXBaseComps/dialog/MessageDialog.java |
| ConfirmDialog | mat-dialog + buttons | ✅ | JFXBaseComps/dialog/ConfirmDialog.java |
| InputDialog | mat-dialog + form | ✅ | JFXBaseComps/dialog/InputDialog.java |
| ErrorDialog | mat-snackbar | ✅ | JFXBaseComps/dialog/ErrorDialog.java |
| WarningDialog | mat-snackbar[warning] | ✅ | JFXBaseComps/dialog/WarningDialog.java |
| InfoDialog | mat-snackbar[info] | ✅ | JFXBaseComps/dialog/InfoDialog.java |
| ProgressDialog | mat-progress-bar | ✅ | JFXBaseComps/dialog/ProgressDialog.java |

#### 1.4 Validation Infrastructure (10)
**Status:** ✅ COMPLETE  
**Dependencies:** None

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| IValidator | Validator interface | ✅ | JFXBaseComps/validation/IValidator.java |
| IMandatoryComponent | Required validators | ✅ | JFXBaseComps/validation/IMandatoryComponent.java |
| IValidityListener | Form status observers | ✅ | JFXBaseComps/validation/IValidityListener.java |
| ValidationManager | FormGroup | ✅ | JFXBaseComps/validation/ValidationManager.java |
| ValidationResult | ValidationErrors | ✅ | JFXBaseComps/validation/ValidationResult.java |
| MandatoryValidator | Validators.required | ✅ | JFXBaseComps/validation/MandatoryValidator.java |
| RangeValidator | Validators.min/max | ✅ | JFXBaseComps/validation/RangeValidator.java |
| PatternValidator | Validators.pattern | ✅ | JFXBaseComps/validation/PatternValidator.java |
| LengthValidator | Validators.maxLength | ✅ | JFXBaseComps/validation/LengthValidator.java |
| CompareValidator | Custom validator | ✅ | JFXBaseComps/validation/CompareValidator.java |

---

## Wave 2: Core Business Components (COMPLETE ✅)

### Rationale
Business domain components with dependencies only on Wave 1 foundation. These enable basic business functionality.

### Components (50 total)

#### 2.1 Simple Date Components (8)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1 (input components)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| DateField | mat-datepicker | ✅ | JFXBaseComps/business/date/DateField.java |
| DateChooser | mat-datepicker dialog | ✅ | JFXBaseComps/business/date/DateChooser.java |
| DateDocument | FormControl | ✅ | JFXBaseComps/business/date/DateDocument.java |
| DateRenderer | Date pipe | ✅ | JFXBaseComps/business/date/DateRenderer.java |
| DateRangeField | mat-date-range-picker | ✅ | JFXBaseComps/business/date/DateRangeField.java |
| DateValidOnComponent | Date validator | ✅ | JFXBaseComps/business/date/DateValidOnComponent.java |
| CalendarPanel | mat-calendar | ✅ | JFXBaseComps/business/date/CalendarPanel.java |
| MonthYearChooser | mat-datepicker[month] | ✅ | JFXBaseComps/business/date/MonthYearChooser.java |

#### 2.2 Basic Location Components (12)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1 (combo/autocomplete)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| BasicLocationChooser | mat-autocomplete | ✅ | JFXBaseComps/business/location/BasicLocationChooser.java |
| LocationRenderer | Custom renderer | ✅ | JFXBaseComps/business/location/LocationRenderer.java |
| LocationField | Autocomplete field | ✅ | JFXBaseComps/business/location/LocationField.java |
| CityCodeField | Text input + validator | ✅ | JFXBaseComps/business/location/CityCodeField.java |
| AirportCodeField | Text input + validator | ✅ | JFXBaseComps/business/location/AirportCodeField.java |
| CountryCodeField | mat-select | ✅ | JFXBaseComps/business/location/CountryCodeField.java |
| StateCodeField | mat-select | ✅ | JFXBaseComps/business/location/StateCodeField.java |
| ZoneCodeField | mat-select | ✅ | JFXBaseComps/business/location/ZoneCodeField.java |
| OfficeIdField | Text input + validator | ✅ | JFXBaseComps/business/location/OfficeIdField.java |
| LocationTypeSelector | mat-radio-group | ✅ | JFXBaseComps/business/location/LocationTypeSelector.java |
| LocationValidator | Custom validator | ✅ | JFXBaseComps/business/location/LocationValidator.java |
| LocationComparator | Utility class | ✅ | JFXBaseComps/business/location/LocationComparator.java |

#### 2.3 Basic Table Components (10)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1 (containers)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| BasicTable | ag-grid | ✅ | JFXBaseComps/component/BasicTable.java |
| TableHeader | ag-grid ColDef | ✅ | JFXBaseComps/component/TableHeader.java |
| TableRow | ag-grid RowData | ✅ | JFXBaseComps/component/TableRow.java |
| TableCell | ag-grid CellRenderer | ✅ | JFXBaseComps/component/TableCell.java |
| TableModel | ag-grid GridOptions | ✅ | JFXBaseComps/component/TableModel.java |
| SortableTable | ag-grid sorting | ✅ | JFXBaseComps/component/SortableTable.java |
| FilterableTable | ag-grid filtering | ✅ | JFXBaseComps/component/FilterableTable.java |
| EditableTable | ag-grid editing | ✅ | JFXBaseComps/component/EditableTable.java |
| SelectableTable | ag-grid selection | ✅ | JFXBaseComps/component/SelectableTable.java |
| PaginatedTable | ag-grid pagination | ✅ | JFXBaseComps/component/PaginatedTable.java |

#### 2.4 Currency and Amount Components (10)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1 (numeric fields)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| AmountField | mat-input + currency | ✅ | JFXBusinessComps/amount/AmountField.java |
| CurrencySelector | mat-select | ✅ | JFXBusinessComps/amount/CurrencySelector.java |
| AmountWithCurrency | Composite component | ✅ | JFXBusinessComps/amount/AmountWithCurrency.java |
| PercentageField | mat-input + % | ✅ | JFXBusinessComps/amount/PercentageField.java |
| ExchangeRateField | mat-input + validator | ✅ | JFXBusinessComps/amount/ExchangeRateField.java |
| AmountValidator | Custom validator | ✅ | JFXBusinessComps/amount/AmountValidator.java |
| CurrencyConverter | Service | ✅ | JFXBusinessComps/amount/CurrencyConverter.java |
| AmountFormatter | Pipe | ✅ | JFXBusinessComps/amount/AmountFormatter.java |
| DecimalPlacesSetter | Directive | ✅ | JFXBusinessComps/amount/DecimalPlacesSetter.java |
| AmountRangeValidator | Custom validator | ✅ | JFXBusinessComps/amount/AmountRangeValidator.java |

#### 2.5 Carrier and Flight Components (10)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1 (combo boxes)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| CarrierCodeField | mat-autocomplete | ✅ | JFXBusinessComps/carrier/CarrierCodeField.java |
| FlightNumberField | mat-input + validator | ✅ | JFXBusinessComps/carrier/FlightNumberField.java |
| ServiceClassField | mat-select | ✅ | JFXBusinessComps/carrier/ServiceClassField.java |
| CabinClassField | mat-select | ✅ | JFXBusinessComps/carrier/CabinClassField.java |
| BookingCodeField | mat-input + validator | ✅ | JFXBusinessComps/carrier/BookingCodeField.java |
| CarrierSelector | mat-autocomplete | ✅ | JFXBusinessComps/carrier/CarrierSelector.java |
| AllianceSelector | mat-select | ✅ | JFXBusinessComps/carrier/AllianceSelector.java |
| FlightInfoPanel | Custom component | ✅ | JFXBusinessComps/carrier/FlightInfoPanel.java |
| CarrierValidator | Custom validator | ✅ | JFXBusinessComps/carrier/CarrierValidator.java |
| FlightValidator | Custom validator | ✅ | JFXBusinessComps/carrier/FlightValidator.java |

---

## Wave 3: Complex UI Components (COMPLETE ✅)

### Rationale
Advanced UI patterns with dependencies on Waves 1-2. These provide enhanced user interactions.

### Components (40 total)

#### 3.1 Advanced Table Components (15)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 2 (basic tables)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| TreeTable | ag-grid TreeData | ✅ | JFXBaseComps/component/TreeTable.java |
| GroupedTable | ag-grid grouping | ✅ | JFXBaseComps/component/GroupedTable.java |
| PivotTable | ag-grid pivot | ✅ | JFXBaseComps/component/PivotTable.java |
| CustomRendererTable | ag-grid cellRenderer | ✅ | JFXBaseComps/component/CustomRendererTable.java |
| InlineEditTable | ag-grid inline editing | ✅ | JFXBaseComps/component/InlineEditTable.java |
| ContextMenuTable | ag-grid context menu | ✅ | JFXBaseComps/component/ContextMenuTable.java |
| DragDropTable | ag-grid row drag | ✅ | JFXBaseComps/component/DragDropTable.java |
| ResizableTable | ag-grid column resize | ✅ | JFXBaseComps/component/ResizableTable.java |
| FixedHeaderTable | ag-grid pinned rows | ✅ | JFXBaseComps/component/FixedHeaderTable.java |
| MultiSelectTable | ag-grid row selection | ✅ | JFXBaseComps/component/MultiSelectTable.java |
| ExportableTable | ag-grid export | ✅ | JFXBaseComps/component/ExportableTable.java |
| AggregateTable | ag-grid aggregation | ✅ | JFXBaseComps/component/AggregateTable.java |
| VirtualScrollTable | ag-grid virtual scroll | ✅ | JFXBaseComps/component/VirtualScrollTable.java |
| ColumnChooserTable | ag-grid column tool | ✅ | JFXBaseComps/component/ColumnChooserTable.java |
| FilterHeaderTable | ag-grid filter menu | ✅ | JFXBaseComps/component/FilterHeaderTable.java |

#### 3.2 Menu and Navigation (10)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1 (buttons, containers)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| MenuBar | mat-toolbar + menu | ✅ | JFXBaseComps/component/MenuBar.java |
| PopupMenu | mat-menu | ✅ | JFXBaseComps/component/PopupMenu.java |
| ContextMenu | mat-menu[contextmenu] | ✅ | JFXBaseComps/component/ContextMenu.java |
| NavigationBar | mat-sidenav | ✅ | JFXBaseComps/component/NavigationBar.java |
| Toolbar | mat-toolbar | ✅ | JFXBaseComps/component/Toolbar.java |
| StatusBar | Footer component | ✅ | JFXBaseComps/component/StatusBar.java |
| Breadcrumbs | Custom breadcrumb | ✅ | JFXBaseComps/component/Breadcrumbs.java |
| TreeMenu | mat-tree | ✅ | JFXBaseComps/component/TreeMenu.java |
| TabBar | mat-tab-group | ✅ | JFXBaseComps/component/TabBar.java |
| Ribbon | Custom toolbar | ✅ | JFXBaseComps/component/Ribbon.java |

#### 3.3 Advanced Input Components (15)
**Status:** ✅ COMPLETE  
**Dependencies:** Wave 1-2 (basic inputs)

| Component | Angular Equivalent | Status | File Path |
|-----------|-------------------|--------|-----------|
| CodeEditor | Monaco editor | ✅ | JFXBaseComps/component/CodeEditor.java |
| RichTextEditor | Quill editor | ✅ | JFXBaseComps/component/RichTextEditor.java |
| ColorPicker | mat-color-picker | ✅ | JFXBaseComps/component/ColorPicker.java |
| FileChooser | input[type=file] | ✅ | JFXBaseComps/component/FileChooser.java |
| ImageUploader | File upload + preview | ✅ | JFXBaseComps/component/ImageUploader.java |
| Slider | mat-slider | ✅ | JFXBaseComps/component/Slider.java |
| RangeSlider | mat-slider[range] | ✅ | JFXBaseComps/component/RangeSlider.java |
| Rating | mat-icon stars | ✅ | JFXBaseComps/component/Rating.java |
| TagInput | mat-chip-list | ✅ | JFXBaseComps/component/TagInput.java |
| MaskInput | Text mask directive | ✅ | JFXBaseComps/component/MaskInput.java |
| AutoComplete | mat-autocomplete | ✅ | JFXBaseComps/component/AutoComplete.java |
| MultiSelect | mat-select[multiple] | ✅ | JFXBaseComps/component/MultiSelect.java |
| TimeField | mat-timepicker | ✅ | JFXBaseComps/component/TimeField.java |
| DurationField | Custom component | ✅ | JFXBaseComps/component/DurationField.java |
| SearchField | mat-input + icon | ✅ | JFXBaseComps/component/SearchField.java |

---

## Wave 4: Business Logic Components (IN PROGRESS ⚠️)

### Rationale
Components with embedded business logic requiring Wave 1-3 foundation plus domain expertise.

### Components (80 total)

#### 4.1 INDEF Date Components (8) - 🔴 CRITICAL
**Status:** ❌ NOT STARTED  
**Dependencies:** Wave 2 (date components)  
**Blocking:** Multiple fare modules

| Component | Angular Equivalent | Status | Effort | File Path |
|-----------|-------------------|--------|--------|-----------|
| DateWithINDEFField | Custom date + INDEF | ❌ | 3 days | JFXBaseComps/business/date/DateWithINDEFField.java |
| DateWithINDEFChooser | Custom datepicker | ❌ | 4 days | JFXBaseComps/business/date/DateWithINDEFChooser.java |
| DateDocumentWithINDEF | Custom FormControl | ❌ | 2 days | JFXBaseComps/business/date/DateDocumentWithINDEF.java |
| INDEFValidator | Custom validator | ❌ | 2 days | JFXBaseComps/business/date/INDEFValidator.java |
| INDEFRenderer | Custom renderer | ❌ | 1 day | JFXBaseComps/business/date/INDEFRenderer.java |
| INDEFParser | Service | ❌ | 2 days | JFXBaseComps/business/date/INDEFParser.java |
| INDEFFormatter | Pipe | ❌ | 1 day | JFXBaseComps/business/date/INDEFFormatter.java |
| DateRangeWithINDEF | Complex component | ❌ | 5 days | JFXBaseComps/business/date/DateRangeWithINDEF.java |

**Migration Notes:**
- INDEF = "INDEFinite" - special date value meaning "no end date"
- Critical for fare validity periods and rule effective dates
- Requires custom validation logic
- Must integrate with Angular Material Datepicker

#### 4.2 Advanced Geography Components (12) - 🔴 CRITICAL
**Status:** ❌ NOT STARTED  
**Dependencies:** Wave 2 (location components)  
**Blocking:** Geographic fare rules

| Component | Angular Equivalent | Status | Effort | File Path |
|-----------|-------------------|--------|--------|-----------|
| GeographyEditor | Custom tree editor | ❌ | 10 days | JFXBaseComps/business/geo/GeographyEditor.java |
| GeographyRenderer | Custom tree renderer | ❌ | 5 days | JFXBaseComps/business/geo/GeographyRenderer.java |
| GeoDescriptionField | Text field + lookup | ❌ | 3 days | JFXBaseComps/business/geo/GeoDescriptionField.java |
| GeoNodeModel | TypeScript interface | ❌ | 2 days | JFXBaseComps/business/geo/GeoNodeModel.java |
| OfficeNodeModel | TypeScript interface | ❌ | 2 days | JFXBaseComps/business/geo/OfficeNodeModel.java |
| OfficeRenderer | Custom renderer | ❌ | 3 days | JFXBaseComps/business/geo/OfficeRenderer.java |
| OfficeIdToolTip | mat-tooltip | ❌ | 1 day | JFXBaseComps/business/geo/OfficeIdToolTip.java |
| TreeToggleUI | Custom toggle | ❌ | 2 days | JFXBaseComps/business/geo/TreeToggleUI.java |
| GeographyTreeModel | Tree data service | ❌ | 5 days | JFXBaseComps/business/geo/GeographyTreeModel.java |
| GeographyValidator | Custom validator | ❌ | 3 days | JFXBaseComps/business/geo/GeographyValidator.java |
| GeographyExpander | Tree expansion logic | ❌ | 2 days | JFXBaseComps/business/geo/GeographyExpander.java |
| GeoHierarchyBuilder | Service | ❌ | 4 days | JFXBaseComps/business/geo/GeoHierarchyBuilder.java |

**Migration Notes:**
- Complex tree editing with hierarchical geography data
- Requires TreeCellEditor equivalent in Angular
- Consider using ag-grid TreeData with custom editors
- Critical for zone-based fare rules

#### 4.3 Expert/Assisted Mode Components (20) - 🟠 HIGH
**Status:** ❌ NOT STARTED  
**Dependencies:** All Wave 1-2 choosers  
**Blocking:** Power user workflows

| Component | Angular Equivalent | Status | Effort | File Path |
|-----------|-------------------|--------|--------|-----------|
| AbstractChooserPanel | Base chooser class | ❌ | 5 days | JFXBaseComps/component/AbstractChooserPanel.java |
| IExpertChooser | Interface | ❌ | 1 day | JFXBaseComps/component/IExpertChooser.java |
| IAssistedChooser | Interface | ❌ | 1 day | JFXBaseComps/component/IAssistedChooser.java |
| LocationChooser | Dual-mode location | ❌ | 4 days | JFXBaseComps/business/location/LocationChooser.java |
| OfficeIdExpertChooser | Expert office picker | ❌ | 3 days | JFXBaseComps/business/location/OfficeIdExpertChooser.java |
| CarrierExpertChooser | Expert carrier picker | ❌ | 3 days | JFXBusinessComps/carrier/CarrierExpertChooser.java |
| FareTypeChooser | Dual-mode fare type | ❌ | 3 days | JFXBusinessComps/fare/FareTypeChooser.java |
| RuleChooser | Dual-mode rule | ❌ | 4 days | JFXBusinessComps/rule/RuleChooser.java |
| SeasonChooser | Dual-mode season | ❌ | 3 days | JFXBusinessComps/season/SeasonChooser.java |
| DayTimeChooser | Dual-mode day/time | ❌ | 3 days | JFXBusinessComps/daytime/DayTimeChooser.java |
| ModeToggleButton | Expert/Assisted toggle | ❌ | 2 days | JFXBaseComps/component/ModeToggleButton.java |
| ExpertModeService | State management | ❌ | 3 days | Service |
| ChooserWindowManager | Dialog manager | ❌ | 4 days | Service |
| ValidationModeManager | Validation per mode | ❌ | 3 days | Service |
| ExpertInputParser | Expert syntax parser | ❌ | 5 days | Service |
| AssistedSearchService | Assisted search | ❌ | 4 days | Service |
| ModePreferenceService | User preferences | ❌ | 2 days | Service |
| ChooserBaseComponent | Angular base class | ❌ | 5 days | Base component |
| ExpertValidatorDirective | Expert validation | ❌ | 3 days | Directive |
| AssistedValidatorDirective | Assisted validation | ❌ | 3 days | Directive |

**Migration Notes:**
- Expert mode: Free-text input with syntax validation
- Assisted mode: Dropdowns and guided selection
- Requires state management service
- Toggle between modes without losing data
- Different validation rules per mode

#### 4.4 Fare Business Components (20)
**Status:** ❌ NOT STARTED  
**Dependencies:** Waves 1-3  
**Blocking:** Fare management modules

| Component | Angular Equivalent | Status | Effort | File Path |
|-----------|-------------------|--------|--------|-----------|
| FareTypeSelector | mat-select + custom | ❌ | 3 days | JFXBusinessComps/fare/FareTypeSelector.java |
| FareBasisField | mat-input + validator | ❌ | 3 days | JFXBusinessComps/fare/FareBasisField.java |
| FareClassSelector | mat-select | ❌ | 2 days | JFXBusinessComps/fare/FareClassSelector.java |
| FareAmountField | Currency field | ❌ | 2 days | JFXBusinessComps/fare/FareAmountField.java |
| TariffCodeField | mat-input + validator | ❌ | 2 days | JFXBusinessComps/fare/TariffCodeField.java |
| RuleNumberField | mat-input + validator | ❌ | 2 days | JFXBusinessComps/fare/RuleNumberField.java |
| RoutingNumberField | mat-input + validator | ❌ | 2 days | JFXBusinessComps/fare/RoutingNumberField.java |
| GlobalIndicatorField | mat-select | ❌ | 2 days | JFXBusinessComps/fare/GlobalIndicatorField.java |
| FareCalculationField | Text area + parser | ❌ | 4 days | JFXBusinessComps/fare/FareCalculationField.java |
| FareComponentPanel | Composite component | ❌ | 5 days | JFXBusinessComps/fare/FareComponentPanel.java |
| FareBreakdownTable | ag-grid custom | ❌ | 5 days | JFXBusinessComps/fare/FareBreakdownTable.java |
| FareDisplayPanel | Custom panel | ❌ | 4 days | JFXBusinessComps/fare/FareDisplayPanel.java |
| FareValidator | Custom validator | ❌ | 4 days | JFXBusinessComps/fare/FareValidator.java |
| FareComparator | Service | ❌ | 3 days | JFXBusinessComps/fare/FareComparator.java |
| FareCalculator | Service | ❌ | 5 days | JFXBusinessComps/fare/FareCalculator.java |
| FareFormatter | Pipe | ❌ | 2 days | JFXBusinessComps/fare/FareFormatter.java |
| FareParser | Service | ❌ | 4 days | JFXBusinessComps/fare/FareParser.java |
| FareRuleSelector | Complex selector | ❌ | 5 days | JFXBusinessComps/fare/FareRuleSelector.java |
| FareFamilySelector | mat-select + custom | ❌ | 3 days | JFXBusinessComps/fare/FareFamilySelector.java |
| FareNoteField | Text area | ❌ | 2 days | JFXBusinessComps/fare/FareNoteField.java |

#### 4.5 Rule Components (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** Waves 1-3

| Component | Angular Equivalent | Status | Effort | File Path |
|-----------|-------------------|--------|--------|-----------|
| RulePanel | Custom panel | ❌ | 5 days | JFXBusinessComps/rule/RulePanel.java |
| RuleCategorySelector | mat-select | ❌ | 2 days | JFXBusinessComps/rule/RuleCategorySelector.java |
| RuleTextEditor | Text area + toolbar | ❌ | 4 days | JFXBusinessComps/rule/RuleTextEditor.java |
| RuleApplicationPanel | Composite component | ❌ | 5 days | JFXBusinessComps/rule/RuleApplicationPanel.java |
| RuleTable | ag-grid custom | ❌ | 4 days | JFXBusinessComps/rule/RuleTable.java |
| RuleValidator | Custom validator | ❌ | 4 days | JFXBusinessComps/rule/RuleValidator.java |
| RuleFormatter | Pipe | ❌ | 2 days | JFXBusinessComps/rule/RuleFormatter.java |
| RuleParser | Service | ❌ | 4 days | JFXBusinessComps/rule/RuleParser.java |
| RuleSearchPanel | Search component | ❌ | 4 days | JFXBusinessComps/rule/RuleSearchPanel.java |
| RuleHistoryViewer | History component | ❌ | 3 days | JFXBusinessComps/rule/RuleHistoryViewer.java |

#### 4.6 Season and Day/Time Components (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** Wave 2 (date components)

| Component | Angular Equivalent | Status | Effort | File Path |
|-----------|-------------------|--------|--------|-----------|
| SeasonPanel | Custom panel | ❌ | 4 days | JFXBusinessComps/season/SeasonPanel.java |
| SeasonDateRangeField | Date range + validator | ❌ | 3 days | JFXBusinessComps/season/SeasonDateRangeField.java |
| SeasonTypeSelector | mat-select | ❌ | 2 days | JFXBusinessComps/season/SeasonTypeSelector.java |
| SeasonTable | ag-grid custom | ❌ | 3 days | JFXBusinessComps/season/SeasonTable.java |
| DayTimePanel | Custom panel | ❌ | 4 days | JFXBusinessComps/daytime/DayTimePanel.java |
| DayOfWeekSelector | mat-checkbox group | ❌ | 2 days | JFXBusinessComps/daytime/DayOfWeekSelector.java |
| TimeRangeField | Time range picker | ❌ | 3 days | JFXBusinessComps/daytime/TimeRangeField.java |
| DayTimeTable | ag-grid custom | ❌ | 3 days | JFXBusinessComps/daytime/DayTimeTable.java |
| SeasonValidator | Custom validator | ❌ | 2 days | JFXBusinessComps/season/SeasonValidator.java |
| DayTimeValidator | Custom validator | ❌ | 2 days | JFXBusinessComps/daytime/DayTimeValidator.java |

---

## Wave 5: Composite Components (NOT STARTED ❌)

### Rationale
High-level components combining multiple Wave 1-4 components. Require all dependencies to be stable.

### Components (50 total)

#### 5.1 Fare Entry Panels (15)
**Status:** ❌ NOT STARTED  
**Dependencies:** All Wave 4 fare components  
**Effort:** 2-3 months

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| FareEntryMasterPanel | Complete fare entry form | All fare components | 10 days |
| FareHeaderPanel | Fare header section | Fare fields | 5 days |
| FareDetailsPanel | Fare details section | Fare fields | 5 days |
| FareRoutingPanel | Routing entry section | Location, fare fields | 7 days |
| FareGeographyPanel | Geography section | Geography tree | 8 days |
| FareSeasonPanel | Season rules section | Season components | 6 days |
| FareDayTimePanel | Day/time rules section | Day/time components | 6 days |
| FareRuleApplicationPanel | Rule application | Rule components | 8 days |
| FareSurchargePanel | Surcharge entry | Amount fields | 5 days |
| FareDiscountPanel | Discount entry | Amount fields | 5 days |
| FareTaxPanel | Tax configuration | Amount, rule fields | 6 days |
| FareValidationPanel | Validation display | Validators | 4 days |
| FarePreviewPanel | Fare preview | All fare components | 7 days |
| FareComparisonPanel | Fare comparison | All fare components | 8 days |
| FareWizard | Step-by-step wizard | All fare components | 12 days |

#### 5.2 Rule Definition Panels (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** Wave 4 rule components

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| RuleDefinitionPanel | Complete rule editor | All rule components | 10 days |
| RuleHeaderPanel | Rule header | Rule fields | 4 days |
| RuleContentPanel | Rule text editor | Text editor | 5 days |
| RuleApplicationPanel | Application rules | All components | 7 days |
| RuleExceptionPanel | Exception handling | All components | 6 days |
| RuleValidityPanel | Validity dates | Date components | 5 days |
| RuleGeographyPanel | Geographic rules | Geography tree | 7 days |
| RuleCategoryPanel | Category selection | Selectors | 4 days |
| RuleVersioningPanel | Version control | History viewer | 6 days |
| RuleTestPanel | Rule testing | All components | 8 days |

#### 5.3 Booking Entry Panels (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** Waves 2-4

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| BookingEntryPanel | Complete booking form | All booking fields | 10 days |
| PassengerPanel | Passenger info | Input fields | 6 days |
| ItineraryPanel | Flight itinerary | Flight, location fields | 8 days |
| FareSelectionPanel | Fare selection | Fare components | 7 days |
| PaymentPanel | Payment info | Amount, validation | 6 days |
| BookingValidationPanel | Booking validation | Validators | 5 days |
| SeatSelectionPanel | Seat selection | Custom UI | 8 days |
| AncillaryPanel | Ancillary services | Table, selectors | 6 days |
| BookingConfirmationPanel | Confirmation display | All components | 5 days |
| BookingModificationPanel | Booking changes | All components | 8 days |

#### 5.4 Search and Report Panels (15)
**Status:** ❌ NOT STARTED  
**Dependencies:** Waves 1-4

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| FareSearchPanel | Fare search interface | Fare, location fields | 8 days |
| RuleSearchPanel | Rule search interface | Rule fields | 7 days |
| BookingSearchPanel | Booking search | Booking fields | 8 days |
| AdvancedSearchPanel | Multi-criteria search | All search fields | 10 days |
| SearchResultsTable | Results display | ag-grid | 6 days |
| FareComparisonReport | Fare comparison | Fare components | 8 days |
| RuleComplianceReport | Rule compliance | Rule components | 7 days |
| BookingReport | Booking report | Booking components | 7 days |
| RevenueReport | Revenue analysis | Amount, date fields | 8 days |
| AuditReport | Audit trail | History components | 7 days |
| StatisticsPanel | Statistics display | Charts | 6 days |
| ExportPanel | Data export | All components | 5 days |
| PrintPreviewPanel | Print preview | All components | 5 days |
| ReportFiltersPanel | Report filters | Filter components | 6 days |
| ReportSchedulerPanel | Report scheduling | Date, time fields | 7 days |

---

## Wave 6: Specialized Components (NOT STARTED ❌)

### Rationale
Domain-specific specialized components requiring stable foundation from all previous waves.

### Components (40 total)

#### 6.1 Negotiated Fare Components (10)
**Status:** ✅ PARTIALLY COMPLETE  
**Dependencies:** Wave 5 fare panels

| Component | Description | Status | Effort |
|-----------|-------------|--------|--------|
| NegotiatedFarePanel | Main entry panel | ✅ | Complete |
| ContractSelector | Contract selection | ✅ | Complete |
| AccountCodeField | Account code entry | ✅ | Complete |
| NegotiatedRateField | Rate entry | ✅ | Complete |
| ContractValidityPanel | Contract dates | ❌ | 5 days |
| ContractTermsPanel | Terms display | ❌ | 6 days |
| NegotiatedFareTable | Contract table | ✅ | Complete |
| ContractApprovalPanel | Approval workflow | ❌ | 7 days |
| ContractHistoryViewer | Contract history | ❌ | 5 days |
| NegotiatedFareReport | Contract report | ❌ | 6 days |

#### 6.2 Dynamic Waiver Components (10)
**Status:** ✅ PARTIALLY COMPLETE  
**Dependencies:** Wave 4-5

| Component | Description | Status | Effort |
|-----------|-------------|--------|--------|
| DynamicWaiverPanel | Main waiver panel | ✅ | Complete |
| WaiverTypeSelector | Waiver type | ✅ | Complete |
| WaiverConditionPanel | Condition builder | ✅ | Complete |
| WaiverRulePanel | Rule definition | ✅ | Complete |
| WaiverApprovalPanel | Approval workflow | ❌ | 6 days |
| WaiverValidityPanel | Validity period | ❌ | 4 days |
| WaiverApplicationPanel | Application logic | ❌ | 7 days |
| WaiverHistoryViewer | Waiver history | ❌ | 5 days |
| WaiverTable | Waiver table | ✅ | Complete |
| WaiverReport | Waiver report | ❌ | 5 days |

#### 6.3 Commission Components (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** Wave 4 amount components

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| CommissionPanel | Commission entry | Amount fields | 6 days |
| CommissionRateField | Rate entry | Percentage field | 3 days |
| CommissionTypeSelector | Type selection | mat-select | 2 days |
| CommissionRulePanel | Commission rules | Rule components | 7 days |
| CommissionTable | Commission table | ag-grid | 5 days |
| CommissionCalculator | Calculator service | Services | 5 days |
| CommissionValidator | Validation | Validators | 4 days |
| CommissionReport | Commission report | Report components | 6 days |
| CommissionApprovalPanel | Approval workflow | Workflow components | 7 days |
| CommissionHistoryViewer | History viewer | History component | 5 days |

#### 6.4 Tax Components (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** Wave 4 amount components

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| TaxPanel | Tax entry panel | Amount fields | 6 days |
| TaxCodeSelector | Tax code selection | mat-select | 3 days |
| TaxRateField | Rate entry | Percentage field | 3 days |
| TaxApplicationPanel | Application rules | Rule components | 7 days |
| TaxBreakdownTable | Tax breakdown | ag-grid | 5 days |
| TaxCalculator | Calculator service | Services | 6 days |
| TaxValidator | Validation | Validators | 4 days |
| TaxExemptionPanel | Exemption rules | Rule components | 6 days |
| TaxReport | Tax report | Report components | 6 days |
| TaxHistoryViewer | History viewer | History component | 5 days |

---

## Wave 7: Framework Components (NOT STARTED ❌)

### Rationale
Infrastructure and framework components that tie the entire system together. Must be last to ensure all dependencies are stable.

### Components (42 total)

#### 7.1 Application Framework (12)
**Status:** ❌ NOT STARTED  
**Dependencies:** All previous waves

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| ApplicationLauncher | App initialization | Angular bootstrap | 5 days |
| ModuleLoader | Dynamic loading | Angular modules | 6 days |
| NavigationManager | Route management | Angular router | 5 days |
| MenuManager | Menu system | All modules | 6 days |
| WindowManager | Window management | Dialog system | 7 days |
| SessionManager | Session handling | Services | 5 days |
| PreferencesManager | User preferences | Services | 5 days |
| ThemeManager | Theme system | Angular Material | 4 days |
| LocaleManager | i18n management | Angular i18n | 5 days |
| SecurityManager | Security service | Auth services | 7 days |
| ConfigurationManager | Config service | Services | 4 days |
| PluginManager | Plugin system | Dynamic loading | 8 days |

#### 7.2 Data Management (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** All previous waves

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| DataService | Data service layer | HTTP client | 5 days |
| CacheManager | Caching service | Services | 5 days |
| SyncManager | Data sync | Services | 6 days |
| ValidationService | Validation service | All validators | 7 days |
| TransformationService | Data transformation | Services | 5 days |
| ImportExportService | Import/export | Services | 6 days |
| VersioningService | Version control | Services | 6 days |
| ChangeTrackingService | Change tracking | Services | 6 days |
| ConflictResolutionService | Conflict resolution | Services | 7 days |
| DataMigrationService | Data migration | Services | 8 days |

#### 7.3 UI Framework (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** All previous waves

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| LayoutManager | Layout service | Components | 5 days |
| ResponsiveService | Responsive design | Media queries | 4 days |
| AccessibilityService | a11y support | ARIA | 6 days |
| KeyboardService | Keyboard handling | Services | 4 days |
| DragDropService | Drag/drop | CDK | 5 days |
| ClipboardService | Clipboard ops | CDK | 3 days |
| PrintService | Print support | Services | 5 days |
| NotificationService | Notifications | Snackbar | 4 days |
| TooltipService | Tooltip management | Material | 3 days |
| ContextMenuService | Context menus | Menu | 4 days |

#### 7.4 Development Tools (10)
**Status:** ❌ NOT STARTED  
**Dependencies:** All previous waves

| Component | Description | Dependencies | Effort |
|-----------|-------------|--------------|--------|
| LoggingService | Logging framework | Services | 4 days |
| ErrorHandler | Error handling | Services | 5 days |
| PerformanceMonitor | Performance tracking | Services | 6 days |
| DebugPanel | Debug tools | All components | 7 days |
| TestingUtilities | Test utilities | Testing framework | 6 days |
| MockDataService | Mock data | Services | 5 days |
| DocumentationGenerator | Doc generation | All components | 8 days |
| ComponentCatalog | Component showcase | All components | 7 days |
| StyleGuide | Style guide | All components | 6 days |
| DemoBuilder | Demo builder | All components | 7 days |

---

## Parallel Development Strategy

### Team Organization

```mermaid
gantt
    title Migration Timeline - Team Allocation
    dateFormat  YYYY-MM-DD
    section Team A (Foundation)
        Wave 1 Foundation    :done, w1, 2024-01-01, 60d
        Wave 2 Core Business :done, w2, 2024-03-01, 75d
    section Team B (Complex UI)
        Wave 3 Complex UI    :done, w3, 2024-03-01, 60d
        Wave 4 Business Logic:active, w4, 2024-05-15, 120d
    section Team C (Composite)
        Wave 5 Composite     :w5, 2024-09-15, 90d
        Wave 6 Specialized   :w6, 2024-12-15, 60d
    section Team D (Framework)
        Wave 7 Framework     :w7, 2025-02-15, 45d
```

### Parallel Tracks

**Track 1: INDEF Date Components** (2 developers, 3 weeks)
- DateWithINDEFField
- DateWithINDEFChooser
- Related validators and formatters

**Track 2: Geography Components** (3 developers, 5 weeks)
- GeographyEditor
- GeographyRenderer
- Tree management services

**Track 3: Expert/Assisted Mode** (2 developers, 4 weeks)
- Mode infrastructure
- Base chooser classes
- Mode-aware validators

**Track 4: Fare Components** (3 developers, 4 weeks)
- Fare entry fields
- Fare validators
- Fare calculators

---

## Risk Mitigation

### High-Risk Components

| Component | Risk | Mitigation |
|-----------|------|------------|
| GeographyEditor | Complex tree editing | Prototype early, user testing |
| INDEF Date Support | Business logic critical | Extensive validation suite |
| Expert/Assisted Mode | State management complexity | Comprehensive state service |
| Fare Calculation | Algorithm accuracy | 100% test coverage required |

### Validation Strategy

1. **Per-Component Validation**
   - Unit tests for each component
   - Integration tests for dependencies
   - Visual regression tests

2. **Wave Validation**
   - Complete wave testing before next wave
   - User acceptance testing per wave
   - Performance benchmarking

3. **End-to-End Validation**
   - Complete workflow testing
   - Business scenario validation
   - Production data testing

---

## Completion Criteria

### Per-Wave Criteria

✅ All components implemented  
✅ All unit tests passing (>90% coverage)  
✅ Integration tests passing  
✅ Visual regression tests passing  
✅ Performance benchmarks met  
✅ Code review completed  
✅ Documentation complete  
✅ User acceptance testing passed

### Overall Completion

✅ All 342 components migrated  
✅ All business logic preserved  
✅ All workflows functional  
✅ Performance equivalent or better  
✅ Security requirements met  
✅ Accessibility standards met  
✅ Production deployment successful

---

## Next Steps

1. **Immediate Actions**
   - Start Wave 4 Track 1 (INDEF dates) - 🔴 CRITICAL
   - Prototype GeographyEditor - 🔴 CRITICAL
   - Design Expert/Assisted mode architecture - 🟠 HIGH

2. **Week 1-2**
   - Complete INDEF date components
   - Begin geography component development
   - Set up parallel development infrastructure

3. **Month 1**
   - Complete Wave 4 critical path items
   - Begin Wave 5 planning
   - User testing of completed components

---

**Document Maintained By:** Migration Team  
**Review Frequency:** Weekly  
**Last Review:** December 2024
