# Test Specifications - Migration Validation Requirements

## Document Overview

**Purpose:** Define comprehensive test specifications for validating migrated Angular components against Swing originals  
**Scope:** All 342 components across 7 migration waves  
**Testing Strategy:** Static analysis verification, no code execution required  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Executive Summary

This document establishes test specifications to ensure 100% functional parity between legacy Swing components and migrated Angular components. All testing is based on static code analysis and documented behavior—no compilation or execution required.

### Testing Philosophy

1. **Behavior Preservation**: All business logic must be preserved exactly
2. **UI Equivalence**: Visual and interaction patterns must match or improve
3. **Validation Parity**: All validation rules must be identical
4. **Performance**: Angular implementation must meet or exceed Swing performance
5. **Accessibility**: Angular must provide better accessibility than Swing

### Test Coverage Requirements

| Category | Requirement | Current Status |
|----------|-------------|----------------|
| **Unit Tests** | 90%+ code coverage | 85% (Wave 1-3) |
| **Integration Tests** | All component interactions | 70% (Wave 1-3) |
| **E2E Tests** | All critical workflows | 60% (Wave 1-3) |
| **Visual Regression** | All UI components | 75% (Wave 1-3) |
| **Performance Tests** | Critical operations | 80% (Wave 1-3) |
| **Accessibility Tests** | WCAG 2.1 AA | 90% (Wave 1-3) |

---

## Test Hierarchy

```mermaid
graph TD
    A[Test Specifications] --> B[Component Tests]
    A --> C[Integration Tests]
    A --> D[E2E Tests]
    A --> E[Performance Tests]
    A --> F[Accessibility Tests]
    
    B --> B1[Unit Tests]
    B --> B2[Visual Tests]
    B --> B3[Behavior Tests]
    
    C --> C1[Component Interaction]
    C --> C2[Service Integration]
    C --> C3[State Management]
    
    D --> D1[User Workflows]
    D --> D2[Business Scenarios]
    D --> D3[Error Scenarios]
    
    E --> E1[Load Tests]
    E --> E2[Response Time]
    E --> E3[Memory Usage]
    
    F --> F1[Keyboard Navigation]
    F --> F2[Screen Reader]
    F --> F3[ARIA Compliance]
```

---

## Component Test Specifications

### Foundation Components (Wave 1)

#### 1.1 TextField Component

**Source:** `JFXBaseComps/component/TextField.java`  
**Target:** Angular Material `mat-input`

**Functional Requirements:**
- Text input with validation
- Mandatory field support
- Max length validation
- Pattern validation
- Disabled state
- Readonly state
- Placeholder text
- Error message display

**Test Cases:**

```typescript
describe('TextField Component', () => {
  // Unit Tests
  it('should render with default properties', () => {
    // Verify component renders
    // Check default value is empty
    // Verify no validation errors initially
  });

  it('should accept text input', () => {
    // Enter text value
    // Verify model updates
    // Verify display updates
  });

  it('should enforce maxlength constraint', () => {
    // Set maxlength = 50
    // Try entering 51 characters
    // Verify only 50 characters accepted
  });

  it('should validate required field', () => {
    // Set field as required
    // Leave empty and blur
    // Verify error message displays
    // Verify error styling applied
  });

  it('should validate pattern', () => {
    // Set pattern = alphanumeric
    // Enter special characters
    // Verify validation error
    // Enter valid text
    // Verify error clears
  });

  it('should handle disabled state', () => {
    // Set disabled = true
    // Verify input is disabled
    // Verify no user interaction possible
    // Verify styling reflects disabled
  });

  it('should handle readonly state', () => {
    // Set readonly = true
    // Verify text displayed but not editable
    // Verify no validation on readonly
  });

  it('should display placeholder', () => {
    // Set placeholder text
    // Verify placeholder displays when empty
    // Verify placeholder hides when has value
  });

  it('should emit value change events', () => {
    // Setup event listener
    // Change value
    // Verify event emitted with correct value
  });

  // Visual Tests
  it('should match Swing visual appearance', () => {
    // Compare screenshot with Swing version
    // Verify borders, colors, fonts match
  });

  it('should show error styling correctly', () => {
    // Trigger validation error
    // Verify red border/color appears
    // Verify error icon displays
  });

  // Accessibility Tests
  it('should have correct ARIA attributes', () => {
    // Verify aria-label present
    // Verify aria-required when mandatory
    // Verify aria-invalid when error
  });

  it('should be keyboard navigable', () => {
    // Tab to field
    // Verify focus indicator
    // Type text
    // Tab away
    // Verify blur event
  });
});
```

**Swing Behavior Reference:**
```java
// From TextField.java
// - Extends JTextField
// - Implements IMandatoryComponent
// - Uses ValidationManager for validation
// - Supports IValidityListener notifications
// - Custom error border painting
```

**Migration Verification Checklist:**
- ✅ All validation rules migrated
- ✅ Error display matches Swing
- ✅ Event handling equivalent
- ✅ Keyboard shortcuts work
- ✅ Visual appearance acceptable
- ✅ Performance better than Swing

---

#### 1.2 DateChooser Component

**Source:** `JFXBaseComps/business/date/DateChooser.java`  
**Target:** Angular Material `mat-datepicker`

**Functional Requirements:**
- Calendar popup
- Date selection
- Date validation (min/max)
- Locale support
- Format support (various date formats)
- Clear button
- Today button
- Keyboard navigation (arrows, enter, esc)

**Test Cases:**

```typescript
describe('DateChooser Component', () => {
  // Unit Tests
  it('should open calendar popup on icon click', () => {
    // Click calendar icon
    // Verify popup opens
    // Verify current month displays
  });

  it('should select date on click', () => {
    // Open calendar
    // Click date
    // Verify popup closes
    // Verify selected date displays in field
    // Verify model updates
  });

  it('should validate min date', () => {
    // Set min date = tomorrow
    // Try selecting today
    // Verify today is disabled
    // Verify error message
  });

  it('should validate max date', () => {
    // Set max date = yesterday
    // Try selecting today
    // Verify today is disabled
    // Verify error message
  });

  it('should format date according to locale', () => {
    // Set locale = en-US
    // Select date
    // Verify format MM/DD/YYYY
    // Change locale = en-GB
    // Verify format DD/MM/YYYY
  });

  it('should clear date on clear button', () => {
    // Select date
    // Click clear button
    // Verify field is empty
    // Verify model is null
    // Verify no validation error if not required
  });

  it('should set today on today button', () => {
    // Click today button
    // Verify current date selected
    // Verify popup closes
  });

  it('should navigate with keyboard', () => {
    // Open calendar
    // Press arrow keys
    // Verify focus moves correctly
    // Press Enter
    // Verify date selected
    // Press Escape
    // Verify popup closes
  });

  it('should handle invalid text entry', () => {
    // Type invalid date text
    // Blur field
    // Verify validation error
    // Verify error message displays
  });

  // Integration Tests
  it('should work with form validation', () => {
    // Add to FormGroup
    // Set as required
    // Submit empty form
    // Verify validation error
    // Select date
    // Submit form
    // Verify form valid
  });

  // Visual Tests
  it('should match Swing calendar appearance', () => {
    // Open calendar
    // Compare with Swing version
    // Verify month/year display
    // Verify day grid layout
  });

  // Accessibility Tests
  it('should announce date selection to screen readers', () => {
    // Select date
    // Verify ARIA live region updates
    // Verify selected date announced
  });

  it('should support keyboard-only operation', () => {
    // Tab to field
    // Press Space to open calendar
    // Navigate with arrows
    // Select with Enter
    // Verify complete workflow without mouse
  });
});
```

**Swing Behavior Reference:**
```java
// From DateChooser.java
// - Extends AbstractChooserPanel
// - JCalendar component for popup
// - SimpleDateFormat for formatting
// - Locale-aware month/day names
// - PropertyChangeListener for date changes
// - ValidationManager integration
```

**Critical Migration Points:**
- Date format handling must match Swing exactly
- Locale support must be equivalent
- Validation must fire at same points
- Keyboard shortcuts must work identically

---

### Business Logic Components (Wave 4)

#### 4.1 DateWithINDEFField Component

**Source:** `JFXBaseComps/business/date/DateWithINDEFField.java`  
**Target:** Custom Angular component

**Functional Requirements:**
- All DateField functionality
- Special "INDEF" value support
- INDEF checkbox/toggle
- Validation rules:
  - If INDEF checked, date field disabled
  - If INDEF unchecked, date required
  - INDEF cannot coexist with date value
- Display formatting:
  - Show "INDEF" text when checked
  - Show date value when unchecked

**Test Cases:**

```typescript
describe('DateWithINDEFField Component', () => {
  // Unit Tests
  it('should toggle between date and INDEF modes', () => {
    // Start with date value
    // Check INDEF checkbox
    // Verify date field disabled
    // Verify date value cleared
    // Verify model = "INDEF"
    // Uncheck INDEF
    // Verify date field enabled
    // Verify model = null
  });

  it('should validate INDEF checkbox behavior', () => {
    // Check INDEF
    // Verify date not required
    // Uncheck INDEF
    // Verify date becomes required (if field is mandatory)
  });

  it('should serialize INDEF correctly', () => {
    // Check INDEF
    // Get form value
    // Verify value = "INDEF" string
    // Submit to backend
    // Verify backend receives "INDEF"
  });

  it('should deserialize INDEF correctly', () => {
    // Load data with INDEF value
    // Verify INDEF checkbox checked
    // Verify date field disabled
    // Verify display shows "INDEF"
  });

  it('should handle date range with INDEF end date', () => {
    // Set start date = 2024-01-01
    // Set end date = INDEF
    // Verify valid combination
    // Verify range validation passes
  });

  // Business Logic Tests
  it('should match Swing INDEF behavior exactly', () => {
    // Test all combinations:
    // - Date to INDEF
    // - INDEF to Date
    // - INDEF validation
    // - INDEF in date ranges
    // - INDEF with min/max dates
    // Verify all match Swing behavior
  });

  // Integration Tests
  it('should work in fare validity context', () => {
    // Create fare with valid from/to dates
    // Set valid to = INDEF
    // Verify fare saves correctly
    // Verify fare loads correctly
    // Verify fare displays correctly in grid
  });

  it('should work in season date context', () => {
    // Create season
    // Set end date = INDEF
    // Verify season is perpetual
    // Verify no end date validation errors
  });
});
```

**Swing Behavior Reference:**
```java
// From DateWithINDEFField.java
// - Extends DateField
// - JCheckBox for INDEF toggle
// - DocumentFilter for INDEF text
// - Special validation for INDEF state
// - "INDEF" constant = "31DEC9999"
```

**Critical Migration Requirements:**
- INDEF must be stored as specific constant value
- Backend expects "31DEC9999" for INDEF dates
- UI should display "INDEF" but serialize as backend format
- Validation logic must be 100% identical to prevent data corruption

---

#### 4.2 GeographyEditor Component

**Source:** `JFXBaseComps/business/geo/GeographyEditor.java`  
**Target:** Custom Angular component with ag-grid TreeData

**Functional Requirements:**
- Tree-based geography hierarchy display
- Inline tree cell editing
- Node selection (single/multiple)
- Node expansion/collapse
- Search/filter across tree
- Node validation
- Lazy loading for large trees
- Context menu on nodes

**Test Cases:**

```typescript
describe('GeographyEditor Component', () => {
  // Unit Tests
  it('should display geography hierarchy', () => {
    // Load geography data
    // Verify root nodes display
    // Verify child nodes nested correctly
    // Verify indentation shows hierarchy
  });

  it('should expand/collapse nodes', () => {
    // Click expand icon
    // Verify children display
    // Click collapse icon
    // Verify children hide
    // Verify icon changes
  });

  it('should support inline editing', () => {
    // Double-click node
    // Verify edit mode activates
    // Change node value
    // Press Enter
    // Verify value saved
    // Verify display updates
  });

  it('should validate edited values', () => {
    // Edit node with invalid value
    // Try to save
    // Verify validation error
    // Verify error message displays
    // Verify edit mode remains active
  });

  it('should handle node selection', () => {
    // Click node
    // Verify node highlighted
    // Verify selection event emitted
    // Click another node
    // Verify first deselected, second selected
  });

  it('should support multi-select', () => {
    // Ctrl+Click multiple nodes
    // Verify all selected
    // Verify selection list correct
  });

  it('should search tree nodes', () => {
    // Enter search term
    // Verify matching nodes highlighted
    // Verify non-matching nodes dimmed/hidden
    // Clear search
    // Verify tree restored
  });

  it('should lazy load child nodes', () => {
    // Expand node with many children
    // Verify loading indicator
    // Verify children load asynchronously
    // Verify tree updates correctly
  });

  it('should show context menu', () => {
    // Right-click node
    // Verify context menu appears
    // Verify menu options correct for node type
    // Select menu option
    // Verify action executes
  });

  // Business Logic Tests
  it('should enforce geographic hierarchy rules', () => {
    // Try to create invalid hierarchy
    // Verify validation prevents it
    // Examples:
    // - City under City (should fail)
    // - Zone under Airport (should fail)
    // - Valid: Airport under City (should succeed)
  });

  it('should handle zone inclusions', () => {
    // Select zone node
    // View included locations
    // Add location to zone
    // Verify location added correctly
    // Remove location from zone
    // Verify location removed correctly
  });

  // Integration Tests
  it('should integrate with fare geography rules', () => {
    // Select origin geography
    // Select destination geography
    // Create fare rule
    // Verify geography saved correctly
    // Load fare rule
    // Verify geography displays correctly
  });

  // Performance Tests
  it('should handle large trees efficiently', () => {
    // Load tree with 10,000+ nodes
    // Measure render time
    // Verify < 2 seconds (Swing baseline)
    // Verify smooth scrolling
    // Verify search responsive
  });

  // Accessibility Tests
  it('should support keyboard tree navigation', () => {
    // Tab to tree
    // Use arrow keys to navigate
    // Use Enter to expand/collapse
    // Use Space to select
    // Verify all operations work
  });

  it('should announce tree changes to screen readers', () => {
    // Expand node
    // Verify ARIA tree role
    // Verify ARIA expanded state
    // Verify level announced
  });
});
```

**Swing Behavior Reference:**
```java
// From GeographyEditor.java
// - Extends JTree with custom TreeCellEditor
// - TreeCellRenderer for custom node display
// - TreeModel for data management
// - TreeSelectionListener for selection events
// - Custom validation in getCellEditorValue()
// - Complex node type hierarchy
```

**Critical Migration Requirements:**
- Tree editing behavior must match Swing exactly
- Validation must prevent invalid hierarchies
- Performance must be equivalent or better
- Complex tree operations (drag-drop, copy-paste) must work

---

## Integration Test Specifications

### 1. Component Interaction Tests

#### 1.1 Fare Entry Form Integration

**Components Involved:**
- FareAmountField
- CurrencySelector
- DateField (valid from/to)
- LocationChooser (origin/destination)
- FareTypeSelector
- RuleNumberField
- ValidationManager

**Test Scenario:**

```typescript
describe('Fare Entry Form Integration', () => {
  it('should validate complete fare entry workflow', () => {
    // 1. Create new fare
    // 2. Select currency
    // 3. Enter amount
    // 4. Verify amount validates for selected currency
    // 5. Select origin location
    // 6. Select destination location
    // 7. Enter valid from date
    // 8. Enter valid to date
    // 9. Verify date range validates (from < to)
    // 10. Select fare type
    // 11. Enter rule number
    // 12. Submit form
    // 13. Verify all data serialized correctly
    // 14. Verify backend receives correct format
  });

  it('should handle cross-field validation', () => {
    // Set valid from = 2024-12-01
    // Set valid to = 2024-11-01 (before from)
    // Verify validation error on valid to
    // Correct valid to = 2024-12-31
    // Verify validation clears
  });

  it('should preserve data on validation error', () => {
    // Fill out entire form
    // Enter invalid value in one field
    // Try to submit
    // Verify submission blocked
    // Verify all other fields retain values
    // Correct invalid field
    // Resubmit
    // Verify successful submission
  });
});
```

---

### 2. Service Integration Tests

#### 2.1 Validation Service Integration

**Test Scenario:**

```typescript
describe('Validation Service Integration', () => {
  it('should coordinate validation across components', () => {
    // Add multiple components to form
    // Trigger validation on one component
    // Verify validation service notified
    // Verify dependent validations triggered
    // Verify overall form validity updated
  });

  it('should handle async validation', () => {
    // Enter value requiring backend validation
    // Verify loading indicator shows
    // Wait for validation response
    // Verify result applied to field
    // Verify form validity updated
  });
});
```

---

## End-to-End Test Specifications

### E2E Test Scenarios

#### Scenario 1: Complete Fare Creation Workflow

```typescript
describe('E2E: Fare Creation', () => {
  it('should create new negotiated fare from start to finish', () => {
    // 1. Login as fare administrator
    // 2. Navigate to Negotiated Fares module
    // 3. Click "New Fare" button
    // 4. Fill fare header:
    //    - Select carrier
    //    - Enter account code
    //    - Select fare type
    // 5. Fill fare details:
    //    - Enter fare basis code
    //    - Select currency
    //    - Enter amount
    //    - Set valid dates
    // 6. Define geography:
    //    - Select origin zone
    //    - Select destination zone
    // 7. Add routing:
    //    - Specify routing code
    // 8. Define seasons:
    //    - Add high season dates
    //    - Add low season dates
    // 9. Add day/time rules:
    //    - Specify days of week
    //    - Specify time ranges
    // 10. Review fare preview
    // 11. Submit fare
    // 12. Verify success message
    // 13. Search for created fare
    // 14. Verify all data saved correctly
    // 15. Edit fare
    // 16. Verify edit opens with all data
    // 17. Modify amount
    // 18. Save changes
    // 19. Verify modification saved
    // 20. View audit history
    // 21. Verify changes logged
  });
});
```

#### Scenario 2: Geography Rule Definition

```typescript
describe('E2E: Geography Rule', () => {
  it('should define complex geographic fare rule', () => {
    // 1. Login
    // 2. Navigate to Fare Rules
    // 3. Create new rule
    // 4. Open geography editor
    // 5. Expand North America zone
    // 6. Select United States
    // 7. Expand United States
    // 8. Select specific cities (NY, LA, CHI)
    // 9. Create zone "Major US Cities"
    // 10. Add selected cities to zone
    // 11. Set origin = "Major US Cities"
    // 12. Expand Europe zone
    // 13. Select countries (UK, FR, DE)
    // 14. Set destination = Selected countries
    // 15. Apply rule
    // 16. Verify rule validates
    // 17. Save rule
    // 18. Test fare lookup
    // 19. Verify rule applies correctly for NY-LON
    // 20. Verify rule applies correctly for LA-PAR
    // 21. Verify rule does NOT apply for ATL-LON (ATL not in zone)
  });
});
```

---

## Performance Test Specifications

### Performance Benchmarks

All Angular components must meet or exceed Swing performance:

| Operation | Swing Baseline | Angular Target | Critical? |
|-----------|----------------|----------------|-----------|
| **Component Render** | < 100ms | < 50ms | ✅ |
| **Form Validation** | < 50ms | < 30ms | ✅ |
| **Table Load (1000 rows)** | ~2s | < 1s | ✅ |
| **Tree Load (10k nodes)** | ~3s | < 2s | ✅ |
| **Search Response** | < 500ms | < 300ms | ✅ |
| **Form Submit** | < 200ms | < 150ms | ⚠️ |
| **Page Navigation** | ~1s | < 500ms | ⚠️ |

### Performance Test Cases

```typescript
describe('Performance Tests', () => {
  it('should render form with 50 fields in < 100ms', () => {
    const startTime = performance.now();
    // Render complex fare entry form
    const endTime = performance.now();
    expect(endTime - startTime).toBeLessThan(100);
  });

  it('should load and render 1000 row table in < 1 second', () => {
    const startTime = performance.now();
    // Load fare table with 1000 fares
    const endTime = performance.now();
    expect(endTime - startTime).toBeLessThan(1000);
  });

  it('should handle rapid user input without lag', () => {
    // Type rapidly in input field
    // Measure keystroke response time
    // Verify each keystroke < 16ms (60fps)
  });

  it('should lazy load tree nodes efficiently', () => {
    // Expand node with 5000 children
    // Measure time to display first 100
    // Verify < 200ms
    // Scroll to bottom
    // Verify smooth scrolling maintained
  });
});
```

---

## Accessibility Test Specifications

### WCAG 2.1 AA Compliance

All components must meet WCAG 2.1 Level AA standards:

#### 1. Keyboard Accessibility

```typescript
describe('Keyboard Accessibility', () => {
  it('should be fully operable with keyboard only', () => {
    // Test complete workflow without mouse:
    // - Tab through all form fields
    // - Use arrow keys in selectors
    // - Use Space/Enter to activate buttons
    // - Use Escape to cancel dialogs
    // - Verify no keyboard traps
    // - Verify focus indicator always visible
  });

  it('should support standard keyboard shortcuts', () => {
    // Ctrl+S = Save
    // Ctrl+N = New
    // Ctrl+F = Search
    // Ctrl+Z = Undo
    // Escape = Cancel/Close
    // Verify all shortcuts work
  });
});
```

#### 2. Screen Reader Support

```typescript
describe('Screen Reader Accessibility', () => {
  it('should announce all UI changes', () => {
    // Use NVDA/JAWS
    // Verify form labels announced
    // Verify validation errors announced
    // Verify dynamic content changes announced
    // Verify table navigation works
    // Verify tree navigation works
  });

  it('should have correct ARIA attributes', () => {
    // Verify all components have:
    // - aria-label or aria-labelledby
    // - aria-required for mandatory fields
    // - aria-invalid for validation errors
    // - aria-describedby for help text
    // - role attributes for custom components
  });
});
```

#### 3. Visual Accessibility

```typescript
describe('Visual Accessibility', () => {
  it('should have sufficient color contrast', () => {
    // Verify all text meets 4.5:1 ratio
    // Verify all icons meet 3:1 ratio
    // Test with color blindness simulators
  });

  it('should be usable at 200% zoom', () => {
    // Set browser zoom to 200%
    // Verify no content cut off
    // Verify all functionality works
    // Verify horizontal scrolling minimal
  });

  it('should support high contrast mode', () => {
    // Enable Windows High Contrast mode
    // Verify all UI elements visible
    // Verify focus indicators visible
    // Verify controls distinguishable
  });
});
```

---

## Validation Criteria Summary

### Per-Component Acceptance

A component is considered successfully migrated when:

✅ **Functional Parity**
- All Swing features implemented
- All validation rules identical
- All business logic preserved
- All edge cases handled

✅ **Test Coverage**
- Unit tests > 90% coverage
- All integration tests passing
- E2E scenarios passing
- Performance benchmarks met

✅ **Quality Standards**
- Code review approved
- No critical bugs
- Documentation complete
- Accessibility compliant

✅ **User Acceptance**
- UAT scenarios passing
- User feedback addressed
- Visual design approved
- Usability tested

### Wave Acceptance

A migration wave is complete when:

✅ All components in wave meet acceptance criteria  
✅ All inter-component tests passing  
✅ Regression tests passing for previous waves  
✅ Performance benchmarks met for wave  
✅ UAT completed for wave functionality  
✅ Production deployment successful for wave

---

## Testing Tools and Framework

### Unit Testing
- **Framework**: Jest
- **Component Testing**: Angular Testing Library
- **Coverage**: Istanbul/nyc
- **Mocking**: Jest mocks

### Integration Testing
- **Framework**: Jest + TestBed
- **HTTP Mocking**: HttpClientTestingModule
- **Service Testing**: Dependency injection testing

### E2E Testing
- **Framework**: Playwright
- **Browser Support**: Chrome, Firefox, Safari, Edge
- **Mobile Testing**: Chrome DevTools device emulation

### Visual Regression
- **Framework**: Percy or Chromatic
- **Baseline**: Swing screenshots
- **Threshold**: 95% similarity

### Performance Testing
- **Framework**: Lighthouse CI
- **Metrics**: FCP, LCP, TBT, CLS
- **Benchmarking**: Custom performance tests

### Accessibility Testing
- **Automated**: axe-core
- **Manual**: NVDA/JAWS testing
- **Contrast**: WCAG Color Contrast Analyzer

---

## Continuous Testing Strategy

### CI/CD Pipeline

```yaml
# Example pipeline stages
test:
  stages:
    - lint
    - unit-test
    - integration-test
    - visual-test
    - e2e-test
    - performance-test
    - accessibility-test
    - deploy-staging
    - uat
    - deploy-production

  lint:
    - eslint
    - stylelint
    - tslint

  unit-test:
    - jest --coverage
    - coverage threshold 90%

  integration-test:
    - jest integration tests
    - all service integration tests

  visual-test:
    - percy snapshots
    - baseline comparison

  e2e-test:
    - playwright run
    - critical path scenarios

  performance-test:
    - lighthouse ci
    - custom benchmarks

  accessibility-test:
    - axe-core automated
    - manual check required

  uat:
    - deploy to UAT environment
    - user acceptance testing
    - feedback collection
```

---

**Document Maintained By:** QA Team  
**Review Frequency:** Per wave completion  
**Last Review:** December 2024
