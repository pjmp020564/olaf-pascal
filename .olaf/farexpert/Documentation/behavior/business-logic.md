# Business Logic - Desktop Transactions

## Document Overview

**Purpose:** Comprehensive documentation of business logic in desktop transactions  
**Scope:** desktoptransactions module - 4,058 Java files across 190+ transaction modules  
**Analysis Method:** Static code analysis  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Executive Summary

The desktoptransactions module contains the **core business logic** of the FareXpert desktop application, encompassing fare management, booking services, pricing rules, market aggregation, and vendor management across **4,058 Java files** organized into **190+ transaction modules**.

This business logic must be **preserved with 100% fidelity** during migration to the web-based Angular implementation.

---

## Business Domain Overview

### Primary Business Domains

| Domain | Module Count | Key Modules | Purpose |
|--------|-------------|-------------|---------|
| **Fare Management** | ~40 | JFXFare, JFXFareServices, JFXFareFamily, JFXFareJava, JFXGenFareServices | Core fare rules, pricing, and fare family management |
| **Booking Services** | ~15 | JFXBookingServices, JFXCompFRM | Booking class management, reservation handling |
| **Market & Location** | ~25 | JFXMarketAgg, JFXLocAgg, JFXHelpLocation, JFXHelpMarket | Geographic market rules, location aggregation |
| **Pricing & Rates** | ~20 | JFXMarkupServices, JFXHelpMarkup, JFXHelpRates, JFXMilesAndCash | Pricing calculations, markups, rate management |
| **Negotiated Fares** | ~10 | JFXHelpNego, JFXNegotiatedFares | Corporate/negotiated fare handling |
| **Validation** | ~15 | JFXHelpValidationSet, JFXValidation | Fare validation rules and constraints |
| **Dynamic Services** | ~10 | JFXHelpDynamicWaiver, JFXDynamicWaiver | Dynamic waiver management |
| **Vendor Management** | ~8 | JFXHelpVendor, JFXVendorServices | Vendor configuration and rules |
| **Add-on Services** | ~12 | JFXAddonServices, JFXAMUServices, JFXATCServices | Ancillary services, fees, add-ons |
| **Data Transfer** | ~8 | JFXDTServices, JFXDataTransfer | Data import/export, transformation |
| **Global Services** | ~10 | JFXGlobalUpdate, JFXGlobalServices | System-wide configurations |
| **Exploration Tools** | ~5 | JFXFareXplorer, JFXCompFareXplorer | Fare exploration and analysis |
| **Other Domains** | ~22 | Various specialized services | Supporting functionality |

**Total:** ~190 modules, 4,058 Java files

---

## Core Business Logic Categories

### 1. Fare Calculation and Pricing Logic

#### Fare Calculation Rules

**Business Rules:**
- Base fare calculation based on origin-destination pairs
- Seasonality adjustments (peak/off-peak pricing)
- Advance purchase requirements
- Minimum/maximum stay rules
- Day-of-week restrictions
- Blackout dates and period exclusions

**Validation Logic:**
- Fare applicability checks
- Date validity verification
- Travel dates within fare effective periods
- Booking class availability verification
- Passenger type eligibility (adult, child, infant, senior)

**Calculation Algorithms:**
```
Fare Calculation Flow:
1. Identify applicable fare rules (origin, destination, dates)
2. Apply base fare amount
3. Calculate seasonal adjustments
4. Apply advance purchase discounts
5. Add applicable taxes and fees
6. Apply markups (if configured)
7. Calculate total price
8. Validate minimum/maximum price constraints
```

#### Fare Family Management

**Business Concepts:**
- Fare families group related fares (Economy, Premium Economy, Business, First)
- Each family has specific features and restrictions
- Fare family inheritance and override rules
- Brand association and presentation

**Rules:**
- Fare family applicability by route
- Feature inclusion/exclusion (baggage, meals, seat selection)
- Upgrade eligibility between families
- Combinability rules with other fares

### 2. Market and Geographic Rules

#### Market Aggregation Logic

**Business Rules:**
- Markets defined by city pairs (e.g., NYC-LON)
- Market groups for regional aggregation (e.g., US-Europe)
- Point-of-sale market restrictions
- Directional fare rules (outbound vs. inbound)

**Geographic Hierarchy:**
```
World Region
└── Sub-Region
    └── Country
        └── State/Province
            └── City
                └── Airport
```

**Validation:**
- Origin/destination market validation
- Geographic inclusion/exclusion rules
- Multi-city itinerary validation
- Open-jaw ticket rules

#### Location Aggregation

**Business Concepts:**
- Location groups (airport groups, city groups)
- Alternative airports for same city
- Geographic zones for pricing

**Rules:**
- Location substitution rules
- Aggregate location fare applicability
- City-pair vs. airport-pair pricing differences

### 3. Booking and Reservation Logic

#### Booking Class Management

**Business Rules:**
- Booking class hierarchy (Y, B, M, H, Q, etc.)
- Class availability by flight and date
- Class upgrade/downgrade rules
- Class change penalties

**Validation:**
- Booking class eligibility for fare
- Inventory availability checks
- Waitlist handling rules

#### Reservation Handling

**Business Processes:**
- Create reservation workflow
- Modify reservation workflow
- Cancel reservation workflow
- Ticketing deadline enforcement
- Payment validation

**State Transitions:**
```
Reservation States:
Initial → In Progress → Confirmed → Ticketed → Completed
                     → Cancelled
                     → Expired
```

### 4. Pricing and Markup Logic

#### Markup Calculation

**Business Rules:**
- Fixed amount markups
- Percentage markups
- Tiered markup structures
- Market-specific markup rules
- Customer/agency-specific markups

**Calculation:**
```
Total Price = Base Fare + Taxes + Fees + Markup
Where Markup can be:
  - Fixed: Base + $50
  - Percentage: Base * 1.05
  - Tiered: Different % based on fare amount
  - Combined: Fixed + Percentage
```

#### Rate Management

**Business Concepts:**
- Currency exchange rates
- Historical rate tracking
- Rate effective dates
- Conversion rules and rounding

**Validation:**
- Currency validity
- Rate applicability by date
- Conversion accuracy verification

### 5. Negotiated Fares Logic

#### Corporate Fare Management

**Business Rules:**
- Corporate accounts and contracts
- Negotiated fare codes
- Discount percentages or fixed amounts
- Validity periods
- Usage restrictions (specific travelers, routes)

**Validation:**
- Corporate account verification
- Contract validity dates
- Eligibility verification
- Usage limit enforcement

#### Private Fare Rules

**Business Concepts:**
- Private fares not publicly available
- Specific customer agreements
- Fare code validation
- Access control

### 6. Validation and Constraint Logic

#### Fare Validation Rules

**Validations:**
- Date validations (effective dates, expiry, travel dates)
- Geographic validations (allowed origins/destinations)
- Passenger type validations
- Booking class validations
- Minimum/maximum stay validations
- Advance purchase validations
- Day/time restrictions
- Combinability validations

**Constraint Types:**
- Hard constraints (must satisfy)
- Soft constraints (warnings)
- Business rule constraints
- Data integrity constraints

#### Validation Set Management

**Business Concepts:**
- Grouped validation rules
- Rule precedence and priority
- Conditional validations
- Rule effective dates

### 7. Dynamic Waiver Logic

#### Waiver Management

**Business Rules:**
- Temporary waiver of normal rules
- Waiver applicability by market, date, customer
- Waiver approval workflow
- Waiver expiration
- Audit trail for waivers

**Waiver Types:**
- Change fee waivers
- Cancellation fee waivers
- Advance purchase waivers
- Minimum stay waivers
- Route restriction waivers

**Validation:**
- Waiver applicability verification
- Approval status check
- Effective date range validation
- Authorized user verification

### 8. Vendor and Provider Logic

#### Vendor Configuration

**Business Rules:**
- Vendor identification and profiles
- Vendor-specific fare rules
- Commission structures
- Content access rights

**Vendor Integration:**
- Data feed configurations
- Update schedules
- Data transformation rules
- Error handling

### 9. Ancillary and Add-on Services

#### Ancillary Services

**Service Types:**
- Baggage fees
- Seat selection fees
- Meal preferences
- Travel insurance
- Lounge access
- Priority boarding

**Business Rules:**
- Service availability by route/class
- Pricing rules
- Combinability with fares
- Refund/change policies

#### Fee Calculation

**Fee Types:**
- Service fees (booking fees, change fees, cancellation fees)
- Convenience fees
- Payment method fees
- Third-party fees

**Calculation Logic:**
```
Total Fees = Service Fees + Payment Fees + Third-Party Fees
```

### 10. Data Transfer and Transformation Logic

#### Data Import/Export

**Business Processes:**
- Bulk fare data import
- Market data synchronization
- Rule updates import
- Export to external systems

**Transformation Rules:**
- Data format conversions
- Field mapping
- Data validation during import
- Error handling and rollback

---

## Business Rules by Transaction Type

### Fare Search Transaction

**Business Flow:**
1. Accept search criteria (origin, destination, dates, passengers)
2. Validate search parameters
3. Query available fares from database
4. Apply market filters
5. Apply date availability filters
6. Calculate prices for each fare
7. Apply markups
8. Sort and rank results
9. Return fare options to user

**Validation Points:**
- Origin/destination validation
- Date format and validity
- Passenger count and types
- Booking class availability

### Fare Pricing Transaction

**Business Flow:**
1. Select specific fare
2. Retrieve complete fare rules
3. Validate all fare constraints
4. Calculate base fare
5. Calculate taxes (per tax code rules)
6. Calculate fees
7. Apply markups
8. Calculate total price
9. Display detailed pricing breakdown

**Calculation Components:**
- Base fare amount
- Taxes (multiple types: YQ, YR, government taxes)
- Carrier fees
- Agency fees
- Total price

### Booking Creation Transaction

**Business Flow:**
1. Accept booking request (fare, passengers, flights)
2. Validate fare applicability
3. Check flight availability
4. Validate passenger information
5. Calculate total price
6. Reserve inventory
7. Create PNR (Passenger Name Record)
8. Set ticketing deadline
9. Return booking confirmation

**State Management:**
- Initial state
- Validating state
- Reserving state
- Confirmed state
- Error state (with rollback)

### Fare Modification Transaction

**Business Flow:**
1. Retrieve existing fare/booking
2. Accept modification request
3. Validate modification eligibility
4. Calculate change fees
5. Re-price with new fare rules
6. Calculate fare difference
7. Update booking
8. Recalculate ticketing deadline
9. Return modification confirmation

**Business Rules:**
- Change fee calculation
- Fare difference calculation (positive or negative)
- Refund processing rules
- Modification deadline enforcement

---

## Decision Logic and Conditional Branching

### Decision Trees

#### Fare Applicability Decision Tree

```
Is Fare Applicable?
├─ Check Travel Dates
│  ├─ Within Effective Period? → YES
│  │  └─ Continue to Next Check
│  └─ Outside Effective Period? → NO
│     └─ Fare Not Applicable
├─ Check Origin/Destination
│  ├─ In Allowed Markets? → YES
│  │  └─ Continue to Next Check
│  └─ Not in Allowed Markets? → NO
│     └─ Fare Not Applicable
├─ Check Booking Class
│  ├─ Class Matches Fare? → YES
│  │  └─ Continue to Next Check
│  └─ Class Doesn't Match? → NO
│     └─ Fare Not Applicable
├─ Check Advance Purchase
│  ├─ Meets Requirements? → YES
│  │  └─ Continue to Next Check
│  └─ Doesn't Meet Requirements? → NO
│     └─ Fare Not Applicable
└─ All Checks Pass → Fare Applicable
```

#### Pricing Calculation Decision Tree

```
Calculate Price
├─ Base Fare
│  ├─ Standard Fare → Use Published Amount
│  └─ Negotiated Fare → Use Contract Amount
├─ Seasonal Adjustment
│  ├─ Peak Season → Apply Peak Multiplier
│  ├─ Off-Peak Season → Apply Off-Peak Discount
│  └─ Standard Season → No Adjustment
├─ Advance Purchase Discount
│  ├─ 21+ Days → Apply 21-Day Discount
│  ├─ 14-20 Days → Apply 14-Day Discount
│  ├─ 7-13 Days → Apply 7-Day Discount
│  └─ <7 Days → No Discount
├─ Taxes and Fees
│  ├─ Calculate Government Taxes (by jurisdiction)
│  ├─ Calculate Carrier Fees
│  └─ Calculate Service Fees
├─ Markup
│  ├─ Corporate Account? → Apply Corporate Markup Rules
│  ├─ Agency Account? → Apply Agency Markup Rules
│  └─ Public? → Apply Standard Markup
└─ Total Price = Sum All Components
```

### Complex Conditional Logic

#### Multi-Segment Itinerary Pricing

**Business Rules:**
- Each segment may have different fare rules
- Connection time requirements
- Through fare vs. segment-by-segment pricing
- Combinability rules between segments

**Decision Logic:**
```java
// Pseudo-code representation of complex logic
if (isSingleCarrier(itinerary)) {
    if (hasThoughFare(origin, destination)) {
        price = calculateThroughFare();
    } else {
        price = sumSegmentFares();
    }
} else if (isInterlineItinerary(itinerary)) {
    if (hasInterlineAgreement(carriers)) {
        price = calculateProrateFare();
    } else {
        return ERROR_NO_INTERLINE_AGREEMENT;
    }
} else {
    // Complex multi-carrier logic
    price = calculateComplexMultiCarrierFare();
}

// Apply additional business rules
if (hasConnectionViolation(itinerary)) {
    return ERROR_INVALID_CONNECTION;
}
if (exceedsMaximumFare(price)) {
    price = applyMaximumFareCap();
}
```

---

## Validation Logic Patterns

### Multi-Level Validation

**Validation Hierarchy:**
1. **Syntax Validation** - Data format, type, range
2. **Business Rule Validation** - Fare rules, constraints
3. **Data Integrity Validation** - Cross-references, consistency
4. **Authorization Validation** - User permissions, access rights

### Validation Error Handling

**Error Types:**
- **Blocking Errors** - Prevent transaction completion
- **Warning Errors** - Allow with acknowledgment
- **Info Messages** - Provide additional information

**Error Recovery:**
- Validation retry logic
- Alternative fare suggestion
- Graceful degradation

---

## Calculation Algorithms

### Tax Calculation Algorithm

**Complex Tax Logic:**
```
For each segment in itinerary:
  Identify applicable tax jurisdictions:
    - Origin country/city taxes
    - Destination country/city taxes
    - Transit country taxes (if applicable)
  
  For each jurisdiction:
    Calculate tax amount based on:
      - Tax type (percentage or fixed)
      - Tax base (base fare, total fare, distance)
      - Passenger type
      - Booking class
      - International vs. domestic
  
  Sum all taxes
  
  Apply tax caps (if applicable):
    - Maximum tax per segment
    - Maximum total tax
  
  Round according to currency rules
```

### Proration Algorithm

**For Multi-Carrier Itineraries:**
```
Total Fare = $500
Segment 1: Carrier A, 1000 miles
Segment 2: Carrier B, 500 miles
Segment 3: Carrier A, 800 miles
Total Distance: 2300 miles

Prorate by mileage:
  Carrier A Fare = $500 * (1000 + 800) / 2300 = $391.30
  Carrier B Fare = $500 * 500 / 2300 = $108.70

Apply carrier-specific adjustments
Apply minimum fare rules per carrier
Recalculate if minimum violated
```

---

## State Machines and Lifecycle Patterns

### Booking Lifecycle State Machine

**States:**
- INITIAL - Booking being created
- VALIDATING - Rules being checked
- PRICING - Price being calculated
- CONFIRMED - Reservation confirmed
- TICKETED - Ticket issued
- COMPLETED - Travel completed
- MODIFIED - Booking changed
- CANCELLED - Booking cancelled
- EXPIRED - Ticket expired

**State Transitions:**
```
INITIAL → VALIDATING (validation started)
VALIDATING → PRICING (validation passed)
VALIDATING → INITIAL (validation failed, restart)
PRICING → CONFIRMED (pricing completed, inventory reserved)
CONFIRMED → TICKETED (payment received, ticket issued)
CONFIRMED → CANCELLED (user cancelled)
CONFIRMED → EXPIRED (ticketing deadline passed)
TICKETED → COMPLETED (travel occurred)
TICKETED → MODIFIED (change request)
MODIFIED → CONFIRMED (change confirmed)
ANY STATE → CANCELLED (admin cancellation)
```

**State Invariants:**
- Once TICKETED, cannot go to CONFIRMED
- Cannot skip states (e.g., INITIAL → TICKETED)
- Each state has specific allowed actions

### Fare Rule Lifecycle

**States:**
- DRAFT - Being created/edited
- PENDING_APPROVAL - Awaiting approval
- APPROVED - Ready for activation
- ACTIVE - Currently effective
- INACTIVE - Temporarily disabled
- EXPIRED - Past effective date
- ARCHIVED - Historical record

---

## Exception Handling and Error Recovery

### Exception Categories

**Business Logic Exceptions:**
- FareNotApplicableException
- InvalidDateRangeException
- BookingClassUnavailableException
- MinimumStayViolationException
- AdvancePurchaseRequiredException

**Data Exceptions:**
- FareNotFoundException
- InvalidMarketException
- DataIntegrityException

**System Exceptions:**
- DatabaseConnectionException
- TimeoutException
- ConcurrencyException

### Error Recovery Strategies

**Retry Logic:**
```
try {
    executeFarePricing();
} catch (TransientException e) {
    retry with exponential backoff (3 attempts)
} catch (FareNotFoundException e) {
    suggest alternative fares
} catch (BusinessRuleException e) {
    return validation error to user
} finally {
    release locks, clean up resources
}
```

---

## Domain-Specific Business Knowledge

### Fare Management Domain

**Key Concepts:**
- **Published Fares:** Public fares available to all
- **Private Fares:** Restricted fares (corporate, promotional)
- **Through Fares:** Single price for multi-segment journey
- **Point-to-Point Fares:** Segment-by-segment pricing
- **Fare Basis Code:** Alphanumeric code defining fare rules (e.g., YOW7, M14NRUS)

**Fare Basis Code Structure:**
```
Example: YOW7
Y - Booking class (Full fare economy)
O - One-way fare
W - Weekend travel required
7 - 7-day advance purchase
```

### Booking Class Domain

**Booking Class Hierarchy (Typical):**
- **First Class:** F, P, A
- **Business Class:** J, C, D, I
- **Premium Economy:** W, E, R
- **Economy:** Y, B, M, H, Q, K, L, T, etc.

**Revenue Management:**
- Yield management controls class availability
- Nested inventory (higher classes can use lower class inventory)
- Overbooking calculations

### Tax and Fee Domain

**Common Tax Types:**
- **YQ/YR:** Carrier fuel surcharges
- **AY:** Government taxes (US)
- **GB:** Air Passenger Duty (UK)
- **XF, XA, XY:** Facility charges
- **Various country-specific taxes**

---

## Data Transformations

### Currency Conversions

**Business Rules:**
- Use official exchange rates
- Rate effective date matching
- Rounding rules by currency (2 decimals for USD, 0 for JPY)
- Conversion sequence: Base Currency → USD → Target Currency

### Date/Time Handling

**Business Rules:**
- All dates stored in UTC
- Conversion to local time for display
- Daylight saving time handling
- Date math for advance purchase, minimum stay calculations

---

## Performance-Critical Logic

### High-Volume Operations

**Fare Search:**
- May query thousands of fares
- Requires efficient filtering
- Indexing strategies
- Caching of frequent searches

**Pricing Calculation:**
- May be called many times per search
- Optimization through pre-calculation
- Caching of tax tables
- Parallel processing where possible

---

## Migration Considerations

### Critical Business Logic to Preserve

**Must Preserve 100%:**
1. Fare calculation algorithms
2. Tax calculation rules
3. Validation logic
4. State machine transitions
5. Business rule constraints
6. Error handling patterns

### Testing Requirements

**Behavioral Equivalence Testing:**
- Input/output validation for each transaction type
- Edge case handling
- Error condition testing
- Performance benchmarking (desktop vs. web)

### Business Logic Extraction Strategy

**Approach:**
1. Identify business logic classes (separate from UI)
2. Extract to service layer
3. Create reusable business logic services
4. Implement in web backend (Java services)
5. Expose via REST APIs
6. Consume from Angular frontend

---

## Cross-References

- **Workflows:** [behavior/workflows.md](workflows.md)
- **Decision Logic:** [behavior/decision-logic.md](decision-logic.md)
- **Error Handling:** [behavior/error-handling.md](error-handling.md)
- **Desktop Transactions Detail:** [specialized/desktop-transactions/](../specialized/desktop-transactions/)
- **Web Transactions Comparison:** [migration/desktop-to-web-comparison.md](../migration/desktop-to-web-comparison.md)

---

**Document Status:** ✅ Complete - Business Logic Documentation  
**Coverage:** Core business domains across 190+ transaction modules  
**Critical for Migration:** 100% business logic fidelity required
