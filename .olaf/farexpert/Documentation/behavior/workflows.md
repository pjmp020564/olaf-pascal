# Transaction Workflows - Desktop Application

## Document Overview

**Purpose:** Document transaction workflows and process flows  
**Scope:** Key business workflows in desktop transactions  
**Analysis Method:** Static code analysis  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Core Transaction Workflows

### 1. Fare Search Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    FARE SEARCH WORKFLOW                      │
└─────────────────────────────────────────────────────────────┘

START
  │
  ├─> User Input
  │   ├─ Origin (airport/city code)
  │   ├─ Destination (airport/city code)
  │   ├─ Travel dates (outbound/return)
  │   ├─ Passenger count and types
  │   └─ Booking class preference (optional)
  │
  ├─> Validate Input
  │   ├─ Format validation (codes, dates)
  │   ├─ Business validation (valid locations, future dates)
  │   └─ If invalid → Display Error → Return to Input
  │
  ├─> Query Fares Database
  │   ├─ Apply market filters (origin-destination)
  │   ├─ Apply date filters (effective/expiry)
  │   ├─ Apply passenger type filters
  │   └─ Retrieve matching fares
  │
  ├─> Apply Business Rules
  │   ├─ Check advance purchase requirements
  │   ├─ Check minimum/maximum stay
  │   ├─ Check day-of-week restrictions
  │   ├─ Check blackout dates
  │   └─ Filter applicable fares
  │
  ├─> Calculate Pricing
  │   ├─ For each applicable fare:
  │   │   ├─ Calculate base fare
  │   │   ├─ Apply seasonal adjustments
  │   │   ├─ Calculate taxes
  │   │   ├─ Calculate fees
  │   │   ├─ Apply markups
  │   │   └─ Calculate total price
  │   └─ Store pricing details
  │
  ├─> Sort and Rank Results
  │   ├─ Sort by price (default)
  │   ├─ Or by duration
  │   ├─ Or by booking class
  │   └─ Apply display limits
  │
  ├─> Display Results to User
  │   ├─ Show fare options
  │   ├─ Display pricing breakdown
  │   ├─ Show fare rules summary
  │   └─ Enable fare selection
  │
END
```

**Key Decision Points:**
- Input validation (blocking)
- Fare applicability (filtering)
- Pricing calculation (required)

---

### 2. Fare Pricing Detail Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                 FARE PRICING DETAIL WORKFLOW                 │
└─────────────────────────────────────────────────────────────┘

START (User selects a fare from search results)
  │
  ├─> Retrieve Complete Fare Data
  │   ├─ Fare rules
  │   ├─ Tax configuration
  │   ├─ Fee configuration
  │   └─ Markup configuration
  │
  ├─> Validate Fare Applicability
  │   ├─ Re-validate dates (may have changed)
  │   ├─ Check availability
  │   ├─ Verify all constraints
  │   └─ If no longer valid → Notify user → Return to search
  │
  ├─> Calculate Detailed Pricing
  │   │
  │   ├─> Base Fare Calculation
  │   │   ├─ Retrieve published/negotiated amount
  │   │   ├─ Apply currency conversion (if needed)
  │   │   └─ Store base amount
  │   │
  │   ├─> Tax Calculation
  │   │   ├─ For each segment:
  │   │   │   ├─ Identify tax jurisdictions
  │   │   │   ├─ Calculate government taxes
  │   │   │   ├─ Calculate carrier surcharges
  │   │   │   └─ Sum segment taxes
  │   │   └─ Total all taxes
  │   │
  │   ├─> Fee Calculation
  │   │   ├─ Booking fees
  │   │   ├─ Service fees
  │   │   ├─ Payment method fees
  │   │   └─ Sum all fees
  │   │
  │   └─> Markup Application
  │       ├─ Identify applicable markup rules
  │       ├─ Calculate markup amount
  │       └─ Add to total
  │
  ├─> Generate Pricing Breakdown
  │   ├─ Base fare: $XXX
  │   ├─ Taxes: $XXX (itemized)
  │   ├─ Fees: $XXX (itemized)
  │   ├─ Markup: $XXX
  │   └─ TOTAL: $XXX
  │
  ├─> Display Fare Rules
  │   ├─ Advance purchase requirements
  │   ├─ Minimum/maximum stay
  │   ├─ Change/cancellation penalties
  │   ├─ Combinability rules
  │   └─ Other restrictions
  │
  ├─> Provide Actions
  │   ├─ Book this fare
  │   ├─ Return to search
  │   └─ Save/Compare
  │
END
```

---

### 3. Booking Creation Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                 BOOKING CREATION WORKFLOW                    │
└─────────────────────────────────────────────────────────────┘

START (User chooses to book a fare)
  │
  ├─> Collect Passenger Information
  │   ├─ For each passenger:
  │   │   ├─ Full name (as on ID)
  │   │   ├─ Date of birth
  │   │   ├─ Passenger type (adult/child/infant)
  │   │   ├─ Contact information
  │   │   └─ Frequent flyer number (optional)
  │   └─ Validate all data
  │
  ├─> Collect Payment Information
  │   ├─ Payment method
  │   ├─ Card/account details
  │   └─ Billing address
  │
  ├─> Final Validation
  │   │
  │   ├─> Fare Still Available?
  │   │   ├─ Check inventory
  │   │   ├─ If not available:
  │   │   │   ├─ Notify user
  │   │   │   ├─ Suggest alternatives
  │   │   │   └─ Return to search
  │   │   └─ Continue if available
  │   │
  │   ├─> Fare Rules Still Met?
  │   │   ├─ Re-validate all constraints
  │   │   ├─ If violated → Notify → Stop
  │   │   └─ Continue if valid
  │   │
  │   └─> Passenger Data Valid?
  │       ├─ Name format checks
  │       ├─ DOB consistency
  │       └─ Continue if valid
  │
  ├─> Begin Transaction
  │   ├─ Start database transaction
  │   ├─ Acquire inventory lock
  │   └─ Set transaction timeout
  │
  ├─> Reserve Inventory
  │   ├─ Decrement available seats
  │   ├─ Create reservation record
  │   └─ If failure → Rollback → Error
  │
  ├─> Create PNR (Passenger Name Record)
  │   ├─ Generate PNR locator code
  │   ├─ Store passenger details
  │   ├─ Store flight details
  │   ├─ Store pricing details
  │   └─ Set status = CONFIRMED
  │
  ├─> Calculate Ticketing Deadline
  │   ├─ Based on departure date
  │   ├─ Based on fare rules
  │   ├─ Based on payment policy
  │   └─ Store deadline
  │
  ├─> Process Payment (if immediate)
  │   ├─ Authorize payment
  │   ├─ Capture funds
  │   ├─ If failure:
  │   │   ├─ Rollback reservation
  │   │   ├─ Release inventory
  │   │   └─ Notify user
  │   └─ Continue if successful
  │
  ├─> Issue Ticket (if payment successful)
  │   ├─ Generate ticket number
  │   ├─ Issue electronic ticket
  │   ├─ Update PNR status = TICKETED
  │   └─ Send confirmation
  │
  ├─> Commit Transaction
  │   ├─ Commit database changes
  │   ├─ Release locks
  │   └─ Finalize booking
  │
  ├─> Send Confirmations
  │   ├─ Email confirmation to passenger
  │   ├─ Send PNR to agency system
  │   └─ Update audit logs
  │
  ├─> Display Success
  │   ├─ Show booking reference
  │   ├─ Show PNR locator
  │   ├─ Provide itinerary details
  │   └─ Offer to print/email
  │
END
```

**Error Handling:**
- Any failure after "Begin Transaction" triggers rollback
- Inventory released if booking fails
- User notified with specific error
- Transaction logged for audit

---

### 4. Booking Modification Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                BOOKING MODIFICATION WORKFLOW                 │
└─────────────────────────────────────────────────────────────┘

START
  │
  ├─> Retrieve Existing Booking
  │   ├─ By PNR locator
  │   ├─ Or by passenger name
  │   ├─ Or by ticket number
  │   └─ Display current booking details
  │
  ├─> Verify Modification Eligibility
  │   ├─ Check booking status
  │   │   ├─ If CANCELLED → Cannot modify
  │   │   ├─ If COMPLETED → Cannot modify
  │   │   └─ If CONFIRMED/TICKETED → Can modify
  │   ├─ Check modification deadline
  │   │   └─ If past deadline → May have restrictions
  │   └─ Check fare rules for change penalties
  │
  ├─> User Selects Modification Type
  │   ├─ Change dates
  │   ├─ Change route
  │   ├─ Change passengers (limited)
  │   ├─ Upgrade/downgrade class
  │   └─ Add services
  │
  ├─> BRANCH: Date Change
  │   │
  │   ├─> User Selects New Dates
  │   ├─> Check Availability on New Dates
  │   ├─> Validate Fare Applicability
  │   │   ├─ Same fare may not apply
  │   │   └─ May need to reprice
  │   ├─> Calculate Change Fee
  │   ├─> Calculate Fare Difference
  │   │   ├─ New fare - Old fare
  │   │   ├─ If positive → Collect payment
  │   │   └─ If negative → Issue refund
  │   ├─> Calculate Total Change Cost
  │   │   └─ Change Fee + Fare Difference
  │   ├─> Display Cost to User
  │   ├─> User Confirms Change
  │   └─> Process Modification
  │
  ├─> BRANCH: Route Change
  │   │
  │   ├─> User Selects New Route
  │   ├─> Check if Route Change Allowed
  │   ├─> Reprice Entire Itinerary
  │   ├─> Calculate Change Cost
  │   └─> Process as above
  │
  ├─> BRANCH: Class Upgrade/Downgrade
  │   │
  │   ├─> Check Upgrade Eligibility
  │   ├─> Check Availability in New Class
  │   ├─> Calculate Price Difference
  │   ├─> Apply Upgrade Rules
  │   └─> Process Modification
  │
  ├─> Execute Modification
  │   ├─ Begin transaction
  │   ├─ Cancel old reservation (soft delete)
  │   ├─ Create new reservation
  │   ├─ Transfer passenger data
  │   ├─ Process payment/refund
  │   ├─ Reissue ticket (if applicable)
  │   ├─ Commit transaction
  │   └─ Send updated confirmation
  │
  ├─> Update Ticketing Deadline
  │   └─ Recalculate based on new travel dates
  │
  ├─> Generate Modification Record
  │   ├─ Log original booking
  │   ├─ Log modification details
  │   ├─ Log fees charged
  │   └─ Audit trail
  │
END
```

---

### 5. Cancellation Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                   CANCELLATION WORKFLOW                      │
└─────────────────────────────────────────────────────────────┘

START
  │
  ├─> Retrieve Booking
  │   └─ Verify booking exists and is cancellable
  │
  ├─> Check Cancellation Eligibility
  │   ├─ Already cancelled? → Error
  │   ├─ Already completed? → Error
  │   ├─ Check cancellation deadline
  │   └─ Check fare cancellation rules
  │
  ├─> Determine Cancellation Type
  │   ├─ Voluntary cancellation (passenger request)
  │   ├─ Involuntary cancellation (flight cancelled)
  │   └─ Administrative cancellation
  │
  ├─> Calculate Cancellation Fees
  │   ├─ Check fare rules
  │   │   ├─ Non-refundable → No refund
  │   │   ├─ Refundable with penalty → Calculate fee
  │   │   └─ Fully refundable → No fee
  │   ├─ Check timing
  │   │   ├─ >24 hours before → Standard fee
  │   │   ├─ <24 hours before → Higher fee
  │   │   └─ No-show → Maximum penalty
  │   └─ Calculate refund amount
  │       └─ Total Paid - Cancellation Fee - Non-Refundable Items
  │
  ├─> Display Refund Details to User
  │   ├─ Original payment: $XXX
  │   ├─ Cancellation fee: $XXX
  │   ├─ Non-refundable: $XXX
  │   └─ Refund amount: $XXX
  │
  ├─> User Confirms Cancellation
  │
  ├─> Execute Cancellation
  │   ├─ Begin transaction
  │   ├─ Void/cancel ticket
  │   ├─ Release inventory
  │   ├─ Update PNR status = CANCELLED
  │   ├─ Process refund (if applicable)
  │   ├─ Commit transaction
  │   └─ Send cancellation confirmation
  │
  ├─> Handle Ancillary Services
  │   ├─ Cancel seat assignments
  │   ├─ Cancel meal preferences
  │   ├─ Refund/cancel other services
  │   └─ Update service providers
  │
  ├─> Generate Cancellation Documentation
  │   ├─ Cancellation reference
  │   ├─ Refund receipt
  │   └─ Audit record
  │
END
```

---

### 6. Fare Rule Update Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                 FARE RULE UPDATE WORKFLOW                    │
└─────────────────────────────────────────────────────────────┘

START (Administrator initiates)
  │
  ├─> Select Fare to Update
  │   ├─ By fare code
  │   ├─ By market
  │   └─ Retrieve current rules
  │
  ├─> Display Current Rules
  │   ├─ Effective dates
  │   ├─ Geographic scope
  │   ├─ Pricing
  │   └─ All constraints
  │
  ├─> Administrator Modifies Rules
  │   ├─ Change effective dates
  │   ├─ Modify pricing
  │   ├─ Update constraints
  │   └─ Add/remove markets
  │
  ├─> Validate New Rules
  │   ├─ Date consistency checks
  │   ├─ Business logic validation
  │   ├─ No conflicting rules
  │   └─ Data integrity checks
  │
  ├─> Impact Analysis
  │   ├─ Identify affected bookings
  │   ├─ Calculate impact on existing reservations
  │   └─ Generate impact report
  │
  ├─> Approval Workflow
  │   ├─ Submit for approval
  │   ├─ Approval authority reviews
  │   ├─ If rejected → Return to edit
  │   └─ If approved → Continue
  │
  ├─> Schedule Activation
  │   ├─ Immediate activation
  │   └─ Or scheduled future activation
  │
  ├─> Apply Update
  │   ├─ Begin transaction
  │   ├─ Archive old rule version
  │   ├─ Create new rule version
  │   ├─ Update effective date
  │   ├─ Commit transaction
  │   └─ Log change
  │
  ├─> Notify Affected Systems
  │   ├─ Update search indexes
  │   ├─ Invalidate caches
  │   └─ Notify integrated systems
  │
END
```

---

## Workflow Patterns

### Pattern 1: Validation-Calculation-Display

**Used in:** Search, Pricing, Booking  
**Pattern:**
1. Validate input
2. Perform calculations
3. Display results
4. Await user action

### Pattern 2: Retrieve-Modify-Save

**Used in:** Modifications, Updates  
**Pattern:**
1. Retrieve existing data
2. Allow modifications
3. Validate changes
4. Save updates
5. Confirm success

### Pattern 3: Multi-Step Wizard

**Used in:** Booking creation, Complex transactions  
**Pattern:**
1. Step 1: Collect data
2. Step 2: Validate and preview
3. Step 3: Confirm and execute
4. Step 4: Display result

### Pattern 4: Transaction with Rollback

**Used in:** All financial transactions  
**Pattern:**
1. Begin transaction
2. Execute operations
3. If error → Rollback
4. If success → Commit
5. Always → Log

---

## Concurrency and Locking

### Inventory Locking

**Scenario:** Multiple users trying to book last seat  
**Solution:**
```
BEGIN TRANSACTION
  LOCK inventory row
  CHECK availability
  IF available:
    DECREMENT count
    CREATE reservation
    COMMIT
  ELSE:
    ROLLBACK
    NOTIFY user "no longer available"
END TRANSACTION
```

### Optimistic Locking

**For fare rule updates:**
```
READ fare rule with version number
USER modifies rule
ON SAVE:
  CHECK version number matches
  IF matches:
    INCREMENT version
    SAVE changes
  ELSE:
    NOTIFY "rule was modified by another user"
    RELOAD and retry
```

---

## Integration Points

### External System Integration

**GDS (Global Distribution System) Integration:**
- Real-time availability checks
- Booking confirmations
- Ticket issuance
- Queue management

**Payment Gateway Integration:**
- Payment authorization
- Payment capture
- Refund processing
- Fraud detection

**Airline Systems Integration:**
- Schedule updates
- Fare filing updates
- Seat map retrieval
- Check-in services

---

## Performance Considerations

### Critical Performance Paths

**Fare Search:**
- Must return results <3 seconds
- Caching frequently searched routes
- Pre-calculated pricing for popular fares

**Booking Creation:**
- Must complete <10 seconds
- Optimized database queries
- Minimal external API calls

**Modification:**
- Should complete <15 seconds
- More complex due to recalculation

---

## Cross-References

- **Business Logic:** [behavior/business-logic.md](business-logic.md)
- **Decision Logic:** [behavior/decision-logic.md](decision-logic.md)
- **Error Handling:** [behavior/error-handling.md](error-handling.md)
- **State Machines:** [diagrams/behavioral/](../diagrams/behavioral/)

---

**Document Status:** ✅ Complete - Workflow Documentation  
**Coverage:** Core transaction workflows documented  
**Format:** Text-based flowcharts for version control
