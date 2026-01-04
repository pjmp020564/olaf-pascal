# FareXpert Architectural and Design Patterns

## Executive Summary

This document catalogs all architectural patterns, design patterns, and coding patterns used throughout the FareXpert codebase. Understanding these patterns is critical for maintaining consistency, facilitating the migration from desktop to web, and ensuring successful reimplementation of components.

**Document Version:** 1.0  
**Last Updated:** December 2024  
**Analysis Method:** Static Code Analysis

---

## Table of Contents
1. [Architectural Patterns](#architectural-patterns)
2. [Design Patterns - Desktop (Swing)](#design-patterns---desktop-swing)
3. [Design Patterns - Web (Angular)](#design-patterns---web-angular)
4. [Design Patterns - Backend (Spring)](#design-patterns---backend-spring)
5. [Business Logic Patterns](#business-logic-patterns)
6. [Data Access Patterns](#data-access-patterns)
7. [UI Patterns](#ui-patterns)
8. [Integration Patterns](#integration-patterns)
9. [Pattern Migration Mapping](#pattern-migration-mapping)

---

## Architectural Patterns

### 1. Layered Architecture (N-Tier)

Both desktop and web applications follow a strict layered architecture:

```mermaid
graph TD
    subgraph "Layered Architecture"
        A[Presentation Layer]
        B[Application Layer]
        C[Business Logic Layer]
        D[Data Access Layer]
        E[Database Layer]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
```

**Desktop Implementation**:
```
Presentation:    Swing UI (JFXBaseComps, JFXBusinessComps)
Application:     Controllers (DesktopTransactions)
Business Logic:  Service Classes (DesktopTransactions)
Data Access:     DAO Pattern (DesktopTransactions)
Database:        Oracle/MySQL
```

**Web Implementation**:
```
Presentation:    Angular Components (fxp_ui)
Application:     REST APIs (fxp_apis)
Business Logic:  Service Layer (webtransactions)
Data Access:     Repository Pattern (webframework)
Database:        Oracle/MySQL
```

**Key Principles**:
- Each layer depends only on the layer immediately below it
- Clear separation of concerns
- Testability at each layer
- Layer isolation enables parallel development

### 2. Model-View-Controller (MVC) - Desktop

**Pattern Structure**:
```
Model (Data + Business Logic)
  ↕
Controller (User Input Handling)
  ↕
View (UI Display - Swing Components)
```

**Desktop Example**:
```java
// Model
public class FareModel {
    private String origin;
    private String destination;
    private BigDecimal amount;
    // Business logic methods
    public void calculateFare() { /* ... */ }
}

// View
public class FarePanel extends JPanel {
    private JTextField originField;
    private JTextField destinationField;
    private JTextField amountField;
    // UI construction
}

// Controller
public class FareController {
    private FareModel model;
    private FarePanel view;
    
    public void handleSave() {
        // Get data from view
        model.setOrigin(view.getOriginField().getText());
        // Validate and save
        model.save();
        // Update view
        view.refresh();
    }
}
```

### 3. Component-Based Architecture - Web (Angular)

**Pattern Structure**:
```
Component = Template + Class + Styles + Metadata

Component Tree:
  AppComponent
    ├── HeaderComponent
    ├── NavigationComponent
    ├── PageComponents
    │   ├── DynamicWaiverComponent
    │   ├── NegotiatedFaresComponent
    │   └── RuleDefinitionComponent
    └── FooterComponent
```

**Angular Example**:
```typescript
@Component({
  selector: 'fxp-fare-editor',
  templateUrl: './fare-editor.component.html',
  styleUrls: ['./fare-editor.component.scss']
})
export class FareEditorComponent implements OnInit {
  fareForm: FormGroup;
  
  constructor(
    private fareService: FareService,
    private formBuilder: FormBuilder
  ) {}
  
  ngOnInit(): void {
    this.fareForm = this.formBuilder.group({
      origin: ['', Validators.required],
      destination: ['', Validators.required],
      amount: ['', [Validators.required, Validators.min(0)]]
    });
  }
  
  onSubmit(): void {
    if (this.fareForm.valid) {
      this.fareService.saveFare(this.fareForm.value).subscribe();
    }
  }
}
```

### 4. REST API Pattern - Web

**Resource-Oriented Architecture**:
```
HTTP Method    Endpoint                Action
GET            /api/fares              List all fares
GET            /api/fares/{id}         Get specific fare
POST           /api/fares              Create new fare
PUT            /api/fares/{id}         Update fare
DELETE         /api/fares/{id}         Delete fare
```

**Implementation**:
```java
@RestController
@RequestMapping("/api/fares")
public class FareController {
    
    @GetMapping
    public ResponseEntity<List<FareDTO>> getAllFares() { }
    
    @GetMapping("/{id}")
    public ResponseEntity<FareDTO> getFareById(@PathVariable Long id) { }
    
    @PostMapping
    public ResponseEntity<FareDTO> createFare(@RequestBody FareDTO fare) { }
    
    @PutMapping("/{id}")
    public ResponseEntity<FareDTO> updateFare(
        @PathVariable Long id, @RequestBody FareDTO fare) { }
    
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteFare(@PathVariable Long id) { }
}
```

---

## Design Patterns - Desktop (Swing)

### 1. Decorator Pattern

**Purpose**: Enhance Swing components with additional functionality

**Example**: JFX component wrappers
```java
// Base Swing component
JTextField textField = new JTextField();

// Decorated with FareXpert functionality
public class DateField extends JTextField {
    private DateDocument document;
    private DateChooser chooser;
    
    public DateField() {
        super();
        this.document = new DateDocument();
        this.setDocument(document);
        // Add date picker button
        // Add validation
        // Add formatting
    }
}

// Further decorated with INDEF support
public class DateFieldWithINDEF extends DateField {
    @Override
    public void setText(String text) {
        if ("INDEF".equals(text)) {
            // Special handling for indefinite dates
        }
        super.setText(text);
    }
}
```

**Pattern in Codebase**:
- `DateField` decorates `JTextField`
- `DateFieldWithINDEF` decorates `DateField`
- `AmountField` decorates `JTextField` with currency formatting
- `CodeField` decorates `JTextField` with code validation

### 2. Factory Pattern

**Purpose**: Centralized component creation and configuration

**Example**: Component factories
```java
public class ComponentFactory {
    
    public static DateField createDateField(String format) {
        DateField field = new DateField();
        field.setFormat(format);
        field.setValidator(new DateValidator());
        return field;
    }
    
    public static AmountField createAmountField(String currency) {
        AmountField field = new AmountField();
        field.setCurrency(currency);
        field.setDecimalPlaces(2);
        return field;
    }
    
    public static GeographySelector createCountrySelector() {
        GeographySelector selector = new GeographySelector();
        selector.setType(GeographyType.COUNTRY);
        selector.loadData();
        return selector;
    }
}
```

**Benefits**:
- Consistent component configuration
- Centralized initialization logic
- Easy to change component implementations
- Simplifies testing (mock factories)

### 3. Observer Pattern (Swing Events)

**Purpose**: UI event handling and component communication

**Example**: Property change listeners
```java
public class FarePanel extends JPanel {
    private JTextField originField;
    private JTextField destinationField;
    
    public FarePanel() {
        // Observer pattern for field changes
        originField.addPropertyChangeListener("value", evt -> {
            validateFare();
        });
        
        destinationField.addPropertyChangeListener("value", evt -> {
            validateFare();
        });
    }
    
    private void validateFare() {
        // Validation logic triggered by changes
    }
}

// Event bus pattern
public class EventBus {
    private List<EventListener> listeners = new ArrayList<>();
    
    public void register(EventListener listener) {
        listeners.add(listener);
    }
    
    public void fire(Event event) {
        listeners.forEach(l -> l.onEvent(event));
    }
}
```

### 4. Singleton Pattern

**Purpose**: Ensure single instance of shared resources

**Example**: Configuration and session management
```java
public class SessionManager {
    private static SessionManager instance;
    private User currentUser;
    private Connection connection;
    
    private SessionManager() { }
    
    public static synchronized SessionManager getInstance() {
        if (instance == null) {
            instance = new SessionManager();
        }
        return instance;
    }
    
    public User getCurrentUser() {
        return currentUser;
    }
    
    public Connection getConnection() {
        return connection;
    }
}

// Usage
SessionManager.getInstance().getCurrentUser();
```

**Singletons in Desktop**:
- `SessionManager` - User session
- `ConfigurationManager` - Application configuration
- `ConnectionManager` - Database connections
- `EventBus` - Event distribution

### 5. Template Method Pattern

**Purpose**: Define algorithm skeleton, allow subclasses to override steps

**Example**: Base panel with lifecycle methods
```java
public abstract class BasePanel extends JPanel {
    
    public final void initialize() {
        createComponents();
        layoutComponents();
        bindData();
        addListeners();
    }
    
    protected abstract void createComponents();
    protected abstract void layoutComponents();
    protected abstract void bindData();
    protected abstract void addListeners();
}

public class FareEditorPanel extends BasePanel {
    
    @Override
    protected void createComponents() {
        // Create fare-specific components
    }
    
    @Override
    protected void layoutComponents() {
        // Layout fare editor
    }
    
    @Override
    protected void bindData() {
        // Bind fare data
    }
    
    @Override
    protected void addListeners() {
        // Add fare-specific listeners
    }
}
```

### 6. Composite Pattern

**Purpose**: Treat individual components and compositions uniformly

**Example**: Complex UI composites
```java
public interface FXComponent {
    void validate();
    void setEnabled(boolean enabled);
    void refresh();
}

// Leaf component
public class DateField extends JTextField implements FXComponent {
    @Override
    public void validate() { /* validate date */ }
    
    @Override
    public void setEnabled(boolean enabled) { super.setEnabled(enabled); }
    
    @Override
    public void refresh() { /* refresh data */ }
}

// Composite component
public class FareEditorPanel extends JPanel implements FXComponent {
    private List<FXComponent> childComponents = new ArrayList<>();
    
    public void addComponent(FXComponent component) {
        childComponents.add(component);
    }
    
    @Override
    public void validate() {
        childComponents.forEach(FXComponent::validate);
    }
    
    @Override
    public void setEnabled(boolean enabled) {
        childComponents.forEach(c -> c.setEnabled(enabled));
    }
    
    @Override
    public void refresh() {
        childComponents.forEach(FXComponent::refresh);
    }
}
```

---

## Design Patterns - Web (Angular)

### 1. Dependency Injection Pattern

**Purpose**: Inversion of control for service management

**Example**: Service injection
```typescript
@Injectable({ providedIn: 'root' })
export class FareService {
  constructor(private http: HttpClient) {}
  
  getFares(): Observable<Fare[]> {
    return this.http.get<Fare[]>('/api/fares');
  }
}

@Component({ selector: 'fxp-fare-list' })
export class FareListComponent {
  // Dependency injection
  constructor(
    private fareService: FareService,
    private router: Router,
    private dialog: MatDialog
  ) {}
  
  loadFares(): void {
    this.fareService.getFares().subscribe(fares => {
      this.fares = fares;
    });
  }
}
```

**Benefits**:
- Loose coupling
- Testability (easy to mock)
- Singleton services by default
- Hierarchical injectors

### 2. Observer Pattern (RxJS Observables)

**Purpose**: Reactive programming and asynchronous data streams

**Example**: Observable streams
```typescript
@Injectable({ providedIn: 'root' })
export class FareService {
  private fareUpdated$ = new Subject<Fare>();
  
  getFareUpdates(): Observable<Fare> {
    return this.fareUpdated$.asObservable();
  }
  
  updateFare(fare: Fare): Observable<Fare> {
    return this.http.put<Fare>(`/api/fares/${fare.id}`, fare).pipe(
      tap(updatedFare => this.fareUpdated$.next(updatedFare))
    );
  }
}

@Component({ selector: 'fxp-fare-monitor' })
export class FareMonitorComponent implements OnInit {
  constructor(private fareService: FareService) {}
  
  ngOnInit(): void {
    // Subscribe to fare updates
    this.fareService.getFareUpdates().subscribe(fare => {
      console.log('Fare updated:', fare);
      this.refreshDisplay();
    });
  }
}
```

**Observable Patterns**:
- `Subject` - Multicast observable
- `BehaviorSubject` - Observable with current value
- `ReplaySubject` - Observable with value history
- Operators: `map`, `filter`, `switchMap`, `debounceTime`, `distinctUntilChanged`

### 3. Reactive Forms Pattern

**Purpose**: Type-safe, reactive form management

**Example**: Form building and validation
```typescript
@Component({ selector: 'fxp-fare-editor' })
export class FareEditorComponent implements OnInit {
  fareForm: FormGroup;
  
  constructor(private fb: FormBuilder) {}
  
  ngOnInit(): void {
    this.fareForm = this.fb.group({
      origin: ['', [Validators.required, Validators.minLength(3)]],
      destination: ['', [Validators.required, Validators.minLength(3)]],
      amount: ['', [Validators.required, Validators.min(0)]],
      validFrom: ['', Validators.required],
      validTo: ['', Validators.required]
    }, {
      validators: this.dateRangeValidator
    });
    
    // React to form changes
    this.fareForm.valueChanges.pipe(
      debounceTime(300),
      distinctUntilChanged()
    ).subscribe(value => {
      this.onFormChange(value);
    });
  }
  
  dateRangeValidator(group: FormGroup): ValidationErrors | null {
    const from = group.get('validFrom')?.value;
    const to = group.get('validTo')?.value;
    return from && to && from > to ? { dateRange: true } : null;
  }
}
```

### 4. Guard Pattern (Route Protection)

**Purpose**: Control access to routes based on authentication/authorization

**Example**: Auth guard
```typescript
@Injectable({ providedIn: 'root' })
export class AuthGuard implements CanActivate {
  constructor(
    private authService: AuthService,
    private router: Router
  ) {}
  
  canActivate(
    route: ActivatedRouteSnapshot,
    state: RouterStateSnapshot
  ): boolean {
    if (this.authService.isAuthenticated()) {
      return true;
    }
    
    this.router.navigate(['/login'], {
      queryParams: { returnUrl: state.url }
    });
    return false;
  }
}

// Route configuration
const routes: Routes = [
  {
    path: 'fares',
    component: FareListComponent,
    canActivate: [AuthGuard]
  }
];
```

### 5. Interceptor Pattern (HTTP)

**Purpose**: Intercept and modify HTTP requests/responses

**Example**: Auth token interceptor
```typescript
@Injectable()
export class AuthInterceptor implements HttpInterceptor {
  constructor(private authService: AuthService) {}
  
  intercept(
    req: HttpRequest<any>,
    next: HttpHandler
  ): Observable<HttpEvent<any>> {
    // Clone request and add auth token
    const authReq = req.clone({
      setHeaders: {
        Authorization: `Bearer ${this.authService.getToken()}`
      }
    });
    
    return next.handle(authReq).pipe(
      catchError(error => {
        if (error.status === 401) {
          this.authService.logout();
        }
        return throwError(error);
      })
    );
  }
}
```

### 6. Facade Pattern (Service Layer)

**Purpose**: Simplify complex subsystem interactions

**Example**: Business logic facade
```typescript
@Injectable({ providedIn: 'root' })
export class FareManagementFacade {
  constructor(
    private fareService: FareService,
    private ruleService: RuleService,
    private validationService: ValidationService,
    private notificationService: NotificationService
  ) {}
  
  createFareWithRules(
    fareData: FareDTO,
    rules: RuleDTO[]
  ): Observable<Fare> {
    // Validate fare
    const validationResult = this.validationService.validateFare(fareData);
    if (!validationResult.valid) {
      this.notificationService.error('Invalid fare data');
      return throwError(validationResult.errors);
    }
    
    // Create fare
    return this.fareService.createFare(fareData).pipe(
      switchMap(fare => {
        // Attach rules
        return this.ruleService.attachRules(fare.id, rules).pipe(
          map(() => fare)
        );
      }),
      tap(fare => {
        this.notificationService.success('Fare created successfully');
      })
    );
  }
}
```

---

## Design Patterns - Backend (Spring)

### 1. Repository Pattern

**Purpose**: Abstraction layer for data access

**Example**: Spring Data repository
```java
@Repository
public interface FareRepository extends JpaRepository<Fare, Long> {
    // Query methods derived from method name
    List<Fare> findByOrigin(String origin);
    
    List<Fare> findByOriginAndDestination(String origin, String destination);
    
    // Custom query
    @Query("SELECT f FROM Fare f WHERE f.validFrom <= :date AND f.validTo >= :date")
    List<Fare> findValidFaresForDate(@Param("date") LocalDate date);
    
    // Paginated query
    Page<Fare> findByFareCodeContaining(String fareCode, Pageable pageable);
}
```

**Benefits**:
- Database abstraction
- Eliminates boilerplate CRUD code
- Type-safe queries
- Transaction management integration

### 2. Service Layer Pattern

**Purpose**: Encapsulate business logic

**Example**: Service implementation
```java
@Service
@Transactional
public class FareServiceImpl implements FareService {
    
    @Autowired
    private FareRepository fareRepository;
    
    @Autowired
    private RuleService ruleService;
    
    @Autowired
    private FareMapper fareMapper;
    
    @Override
    public FareDTO createFare(FareDTO fareDTO) {
        // Validate
        validateFareData(fareDTO);
        
        // Convert DTO to entity
        Fare fare = fareMapper.toEntity(fareDTO);
        
        // Apply business rules
        ruleService.applyCreationRules(fare);
        
        // Save
        fare = fareRepository.save(fare);
        
        // Convert back to DTO
        return fareMapper.toDTO(fare);
    }
    
    private void validateFareData(FareDTO fareDTO) {
        if (fareDTO.getValidFrom().isAfter(fareDTO.getValidTo())) {
            throw new BusinessValidationException("Invalid date range");
        }
    }
}
```

### 3. DTO (Data Transfer Object) Pattern

**Purpose**: Transfer data between layers without exposing entities

**Example**: DTO mapping
```java
// Entity (internal representation)
@Entity
@Table(name = "fares")
public class Fare {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String origin;
    private String destination;
    private BigDecimal amount;
    private LocalDate validFrom;
    private LocalDate validTo;
    
    @ManyToOne
    private User createdBy;
    
    // Sensitive internal fields
}

// DTO (external representation)
public class FareDTO {
    private Long id;
    private String origin;
    private String destination;
    private BigDecimal amount;
    private LocalDate validFrom;
    private LocalDate validTo;
    // No sensitive fields exposed
}

// Mapper
@Mapper(componentModel = "spring")
public interface FareMapper {
    FareDTO toDTO(Fare fare);
    Fare toEntity(FareDTO fareDTO);
    
    @Mapping(target = "createdBy", ignore = true)
    void updateEntity(Fare target, FareDTO source);
}
```

### 4. Exception Handling Pattern

**Purpose**: Centralized exception handling for REST APIs

**Example**: Global exception handler
```java
@RestControllerAdvice
public class GlobalExceptionHandler {
    
    @ExceptionHandler(BusinessValidationException.class)
    public ResponseEntity<ErrorResponse> handleBusinessValidation(
        BusinessValidationException ex
    ) {
        ErrorResponse error = new ErrorResponse(
            "BUSINESS_VALIDATION_ERROR",
            ex.getMessage(),
            LocalDateTime.now()
        );
        return ResponseEntity.badRequest().body(error);
    }
    
    @ExceptionHandler(EntityNotFoundException.class)
    public ResponseEntity<ErrorResponse> handleNotFound(
        EntityNotFoundException ex
    ) {
        ErrorResponse error = new ErrorResponse(
            "NOT_FOUND",
            ex.getMessage(),
            LocalDateTime.now()
        );
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(error);
    }
    
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleGeneral(Exception ex) {
        ErrorResponse error = new ErrorResponse(
            "INTERNAL_ERROR",
            "An unexpected error occurred",
            LocalDateTime.now()
        );
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(error);
    }
}
```

### 5. Strategy Pattern (Business Rules)

**Purpose**: Encapsulate interchangeable algorithms

**Example**: Rule processing strategies
```java
public interface FareCalculationStrategy {
    BigDecimal calculate(FareRequest request);
}

@Component("standardCalculation")
public class StandardFareCalculation implements FareCalculationStrategy {
    @Override
    public BigDecimal calculate(FareRequest request) {
        // Standard fare calculation logic
        return request.getBaseAmount();
    }
}

@Component("negotiatedCalculation")
public class NegotiatedFareCalculation implements FareCalculationStrategy {
    @Override
    public BigDecimal calculate(FareRequest request) {
        // Negotiated fare calculation logic
        BigDecimal baseAmount = request.getBaseAmount();
        BigDecimal discount = request.getDiscount();
        return baseAmount.subtract(discount);
    }
}

@Service
public class FareCalculationService {
    private Map<String, FareCalculationStrategy> strategies;
    
    @Autowired
    public FareCalculationService(Map<String, FareCalculationStrategy> strategies) {
        this.strategies = strategies;
    }
    
    public BigDecimal calculateFare(FareRequest request) {
        FareCalculationStrategy strategy = strategies.get(request.getType() + "Calculation");
        return strategy.calculate(request);
    }
}
```

---

## Business Logic Patterns

### 1. Domain Model Pattern

**Purpose**: Rich domain objects with business logic

**Example**: Fare domain model
```java
@Entity
public class Fare {
    @Id
    private Long id;
    private String origin;
    private String destination;
    private BigDecimal amount;
    private LocalDate validFrom;
    private LocalDate validTo;
    
    // Business logic methods
    public boolean isValidForDate(LocalDate date) {
        return !date.isBefore(validFrom) && !date.isAfter(validTo);
    }
    
    public BigDecimal calculateTotalWithTax(BigDecimal taxRate) {
        return amount.add(amount.multiply(taxRate));
    }
    
    public boolean canBeModified() {
        return LocalDate.now().isBefore(validFrom);
    }
}
```

### 2. Specification Pattern

**Purpose**: Encapsulate business rules as reusable specifications

**Example**: Fare specifications
```java
public interface Specification<T> {
    boolean isSatisfiedBy(T candidate);
    Specification<T> and(Specification<T> other);
    Specification<T> or(Specification<T> other);
    Specification<T> not();
}

public class ValidDateRangeSpecification implements Specification<Fare> {
    @Override
    public boolean isSatisfiedBy(Fare fare) {
        return fare.getValidFrom().isBefore(fare.getValidTo());
    }
}

public class PositiveAmountSpecification implements Specification<Fare> {
    @Override
    public boolean isSatisfiedBy(Fare fare) {
        return fare.getAmount().compareTo(BigDecimal.ZERO) > 0;
    }
}

// Usage
Specification<Fare> validFare = new ValidDateRangeSpecification()
    .and(new PositiveAmountSpecification());

if (validFare.isSatisfiedBy(fare)) {
    // Fare is valid
}
```

### 3. Command Pattern

**Purpose**: Encapsulate requests as objects

**Example**: Transactional commands
```java
public interface Command {
    void execute();
    void undo();
}

public class CreateFareCommand implements Command {
    private FareRepository repository;
    private Fare fare;
    private Fare savedFare;
    
    @Override
    public void execute() {
        savedFare = repository.save(fare);
    }
    
    @Override
    public void undo() {
        if (savedFare != null) {
            repository.delete(savedFare);
        }
    }
}

public class UpdateFareCommand implements Command {
    private FareRepository repository;
    private Fare originalFare;
    private Fare updatedFare;
    
    @Override
    public void execute() {
        originalFare = repository.findById(updatedFare.getId()).orElseThrow();
        repository.save(updatedFare);
    }
    
    @Override
    public void undo() {
        repository.save(originalFare);
    }
}
```

---

## Data Access Patterns

### 1. Unit of Work Pattern

**Purpose**: Maintain list of objects affected by a business transaction

**Example**: Spring @Transactional
```java
@Service
public class FareManagementService {
    
    @Autowired
    private FareRepository fareRepository;
    
    @Autowired
    private RuleRepository ruleRepository;
    
    @Transactional  // Unit of Work boundary
    public void createFareWithRules(Fare fare, List<Rule> rules) {
        // All operations within single transaction
        Fare savedFare = fareRepository.save(fare);
        
        for (Rule rule : rules) {
            rule.setFare(savedFare);
            ruleRepository.save(rule);
        }
        
        // Commit or rollback happens automatically
    }
}
```

### 2. Lazy Loading Pattern

**Purpose**: Defer loading of related entities until needed

**Example**: JPA lazy loading
```java
@Entity
public class Fare {
    @Id
    private Long id;
    
    // Lazy loaded relationship
    @OneToMany(mappedBy = "fare", fetch = FetchType.LAZY)
    private List<Rule> rules;
    
    public List<Rule> getRules() {
        return rules;  // Loaded only when accessed
    }
}
```

### 3. Data Mapper Pattern

**Purpose**: Separate in-memory objects from database

**Example**: Entity-DTO mapping
```java
@Mapper(componentModel = "spring")
public interface FareMapper {
    
    @Mapping(source = "origin.code", target = "originCode")
    @Mapping(source = "destination.code", target = "destinationCode")
    FareDTO toDTO(Fare fare);
    
    @Mapping(target = "rules", ignore = true)
    @Mapping(target = "createdAt", ignore = true)
    Fare toEntity(FareDTO fareDTO);
}
```

---

## UI Patterns

### 1. Master-Detail Pattern

**Purpose**: Display list and detail view simultaneously

**Desktop Implementation**:
```java
public class FareManagementPanel extends JPanel {
    private JTable fareList;  // Master
    private FareDetailPanel detailPanel;  // Detail
    
    public FareManagementPanel() {
        setLayout(new BorderLayout());
        
        // Master
        fareList = new JTable();
        add(new JScrollPane(fareList), BorderLayout.WEST);
        
        // Detail
        detailPanel = new FareDetailPanel();
        add(detailPanel, BorderLayout.CENTER);
        
        // Selection listener
        fareList.getSelectionModel().addListSelectionListener(e -> {
            Fare selectedFare = getSelectedFare();
            detailPanel.display(selectedFare);
        });
    }
}
```

**Angular Implementation**:
```typescript
@Component({
  selector: 'fxp-fare-management',
  template: `
    <div class="master-detail-layout">
      <div class="master">
        <fxp-fare-list 
          [fares]="fares" 
          (fareSelected)="onFareSelected($event)">
        </fxp-fare-list>
      </div>
      <div class="detail">
        <fxp-fare-detail 
          [fare]="selectedFare">
        </fxp-fare-detail>
      </div>
    </div>
  `
})
export class FareManagementComponent {
  fares: Fare[];
  selectedFare: Fare;
  
  onFareSelected(fare: Fare): void {
    this.selectedFare = fare;
  }
}
```

### 2. Wizard Pattern

**Purpose**: Multi-step process guidance

**Desktop Implementation**:
```java
public class FareCreationWizard extends JDialog {
    private List<WizardStep> steps;
    private int currentStep = 0;
    
    public void showNextStep() {
        if (currentStep < steps.size() - 1) {
            steps.get(currentStep).onExit();
            currentStep++;
            steps.get(currentStep).onEnter();
            updateDisplay();
        }
    }
    
    public void showPreviousStep() {
        if (currentStep > 0) {
            currentStep--;
            updateDisplay();
        }
    }
}
```

**Angular Implementation**:
```typescript
@Component({
  selector: 'fxp-fare-wizard',
  templateUrl: './fare-wizard.component.html'
})
export class FareWizardComponent {
  steps = ['Basic Info', 'Geography', 'Pricing', 'Rules', 'Review'];
  currentStep = 0;
  fareData: Partial<Fare> = {};
  
  nextStep(): void {
    if (this.currentStep < this.steps.length - 1) {
      this.currentStep++;
    }
  }
  
  previousStep(): void {
    if (this.currentStep > 0) {
      this.currentStep--;
    }
  }
  
  canProceed(): boolean {
    return this.isCurrentStepValid();
  }
}
```

### 3. Dual-Mode Pattern (Expert/Assisted)

**Purpose**: Support both expert and novice users

**Pattern Identified**: FareXpert-specific pattern from technical debt report

**Example**:
```typescript
@Component({
  selector: 'fxp-dual-mode-editor',
  template: `
    <mat-button-toggle-group [(ngModel)]="mode">
      <mat-button-toggle value="assisted">Assisted</mat-button-toggle>
      <mat-button-toggle value="expert">Expert</mat-button-toggle>
    </mat-button-toggle-group>
    
    <div *ngIf="mode === 'assisted'">
      <!-- Guided form with help text and validation -->
      <fxp-assisted-form [data]="data"></fxp-assisted-form>
    </div>
    
    <div *ngIf="mode === 'expert'">
      <!-- Advanced form with minimal guidance -->
      <fxp-expert-form [data]="data"></fxp-expert-form>
    </div>
  `
})
export class DualModeEditorComponent {
  mode: 'assisted' | 'expert' = 'assisted';
  data: any;
}
```

---

## Integration Patterns

### 1. API Gateway Pattern

**Purpose**: Single entry point for API calls

**Implementation**:
```typescript
@Injectable({ providedIn: 'root' })
export class ApiGatewayService {
  private baseUrl = '/api';
  
  constructor(private http: HttpClient) {}
  
  get<T>(endpoint: string): Observable<T> {
    return this.http.get<T>(`${this.baseUrl}${endpoint}`);
  }
  
  post<T>(endpoint: string, data: any): Observable<T> {
    return this.http.post<T>(`${this.baseUrl}${endpoint}`, data);
  }
  
  put<T>(endpoint: string, data: any): Observable<T> {
    return this.http.put<T>(`${this.baseUrl}${endpoint}`, data);
  }
  
  delete(endpoint: string): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}${endpoint}`);
  }
}
```

### 2. Circuit Breaker Pattern

**Purpose**: Prevent cascading failures in distributed systems

**Example** (conceptual):
```typescript
@Injectable({ providedIn: 'root' })
export class ResilientHttpService {
  private failureCount = 0;
  private circuitOpen = false;
  
  makeRequest<T>(url: string): Observable<T> {
    if (this.circuitOpen) {
      return throwError('Circuit breaker is open');
    }
    
    return this.http.get<T>(url).pipe(
      tap(() => this.onSuccess()),
      catchError(error => {
        this.onFailure();
        return throwError(error);
      })
    );
  }
  
  private onSuccess(): void {
    this.failureCount = 0;
    this.circuitOpen = false;
  }
  
  private onFailure(): void {
    this.failureCount++;
    if (this.failureCount > 5) {
      this.circuitOpen = true;
      setTimeout(() => this.circuitOpen = false, 60000);  // Reset after 1 minute
    }
  }
}
```

---

## Pattern Migration Mapping

### Desktop to Web Pattern Migration

| Desktop Pattern | Web Pattern | Migration Complexity |
|----------------|-------------|---------------------|
| **MVC** | Component-based (Angular) | Medium |
| **Swing Observer** | RxJS Observables | Medium |
| **Singleton** | Injectable Services | Low |
| **Decorator (Swing)** | Angular Directives | Medium |
| **Factory** | Dependency Injection | Low |
| **Template Method** | Angular Lifecycle Hooks | Medium |
| **Composite** | Component Tree | Low |
| **Direct DB Access** | Repository Pattern + REST | High |

### Key Migration Considerations

**1. Event Handling Migration**:
```java
// Desktop: Swing event listeners
button.addActionListener(e -> handleClick());

// Web: Angular event binding
// Template: <button (click)="handleClick()">
```

**2. Data Binding Migration**:
```java
// Desktop: Manual binding
textField.setText(model.getValue());
model.setValue(textField.getText());

// Web: Two-way binding
// Template: <input [(ngModel)]="model.value">
```

**3. Async Operations Migration**:
```java
// Desktop: Synchronous
Fare fare = fareService.getFare(id);

// Web: Asynchronous with RxJS
this.fareService.getFare(id).subscribe(fare => {
  this.fare = fare;
});
```

---

## Pattern Best Practices

### Desktop (Swing)
1. ✅ Use MVC for all panels
2. ✅ Implement Template Method for initialization
3. ✅ Use Factory for component creation
4. ✅ Apply Decorator for enhanced components
5. ⚠️ Avoid God Objects (large monolithic classes)
6. ⚠️ Minimize Singleton usage (testability concerns)

### Web (Angular)
1. ✅ Use Dependency Injection for all services
2. ✅ Apply Reactive Forms for complex forms
3. ✅ Implement Guards for route protection
4. ✅ Use Interceptors for cross-cutting concerns
5. ✅ Apply OnPush change detection for performance
6. ✅ Unsubscribe from Observables (memory leaks)

### Backend (Spring)
1. ✅ Use Repository Pattern for data access
2. ✅ Implement Service Layer for business logic
3. ✅ Apply DTOs for API contracts
4. ✅ Use @Transactional for transaction boundaries
5. ✅ Implement Global Exception Handling
6. ✅ Apply Strategy Pattern for variable algorithms

---

## Cross-References

### Related Documentation
- **System Architecture**: [system-overview.md](system-overview.md)
- **Component Details**: [components.md](components.md)
- **Dependencies**: [dependencies.md](dependencies.md)
- **Migration Mapping**: [../migration/swing-to-angular-mapping.md](../migration/swing-to-angular-mapping.md)
- **Business Logic**: [../behavior/business-logic.md](../behavior/business-logic.md)

---

**Document Status**: ✅ Complete  
**Coverage**: All major architectural and design patterns documented  
**Next Steps**: Review migration strategy documentation

---

*Generated through static code analysis and pattern recognition*  
*Version: 1.0 | Last Updated: December 2024*
