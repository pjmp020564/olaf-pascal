# FareXpert Sequence Diagrams

## Overview

This document contains behavioral sequence diagrams showing the dynamic interactions between components over time for key FareXpert workflows and use cases.

**Document Version:** 1.0  
**Last Updated:** December 2024  
**Diagram Format:** Mermaid (text-based)

---

## Table of Contents
1. [Fare Management Workflows](#fare-management-workflows)
2. [Booking Workflows](#booking-workflows)
3. [Rule Processing Workflows](#rule-processing-workflows)
4. [Waiver Workflows](#waiver-workflows)
5. [Authentication Workflows](#authentication-workflows)
6. [Data Synchronization Workflows](#data-synchronization-workflows)

---

## Fare Management Workflows

### Create Fare - Desktop

```mermaid
sequenceDiagram
    actor User
    participant UI as Fare Editor Panel
    participant Ctrl as Fare Controller
    participant Val as Validation Service
    participant Svc as Fare Service
    participant Rule as Rule Service
    participant DAO as Fare DAO
    participant DB as Database
    
    User->>UI: Enter fare details
    User->>UI: Click Save
    UI->>Ctrl: saveFare(fareData)
    
    Ctrl->>Val: validateFare(fareData)
    alt Validation Fails
        Val-->>Ctrl: ValidationError
        Ctrl-->>UI: Show Error
        UI-->>User: Display Validation Error
    else Validation Success
        Val-->>Ctrl: Valid
        Ctrl->>Svc: createFare(fareData)
        Svc->>Rule: applyCreationRules(fare)
        Rule-->>Svc: Rules Applied
        Svc->>DAO: save(fareEntity)
        DAO->>DB: INSERT INTO fares
        DB-->>DAO: ID generated
        DAO-->>Svc: Fare saved
        Svc-->>Ctrl: Fare created
        Ctrl->>UI: updateView(fare)
        UI-->>User: Display Success
    end
```

### Create Fare - Web

```mermaid
sequenceDiagram
    actor User
    participant Browser as Angular Component
    participant Form as Reactive Form
    participant Http as HTTP Client
    participant API as REST API
    participant Svc as Fare Service
    participant Repo as Repository
    participant DB as Database
    
    User->>Browser: Enter fare details
    Browser->>Form: Update form values
    Form->>Form: Validate inputs
    
    User->>Browser: Click Submit
    Browser->>Form: Check validity
    
    alt Form Invalid
        Form-->>Browser: Invalid
        Browser-->>User: Show field errors
    else Form Valid
        Form-->>Browser: Valid
        Browser->>Http: POST /api/fares
        Http->>API: createFare(fareDTO)
        
        API->>API: Validate request
        API->>Svc: create(fareDTO)
        Svc->>Svc: Apply business rules
        Svc->>Repo: save(fareEntity)
        
        Repo->>DB: INSERT
        DB-->>Repo: Success
        Repo-->>Svc: Entity
        Svc-->>API: DTO
        
        API-->>Http: 201 Created
        Http-->>Browser: Observable<Fare>
        Browser->>Browser: Update UI
        Browser-->>User: Success notification
    end
```

### Search Fares

```mermaid
sequenceDiagram
    actor User
    participant UI as Search Panel
    participant Svc as Fare Service
    participant DAO as Fare DAO
    participant DB as Database
    participant Cache as Cache Layer
    
    User->>UI: Enter search criteria
    User->>UI: Click Search
    
    UI->>Svc: searchFares(criteria)
    Svc->>Cache: checkCache(criteria)
    
    alt Cache Hit
        Cache-->>Svc: Cached results
        Svc-->>UI: Fare list
    else Cache Miss
        Cache-->>Svc: Not found
        Svc->>DAO: findByCriteria(criteria)
        DAO->>DB: SELECT with WHERE
        DB-->>DAO: Result set
        DAO-->>Svc: Fare list
        Svc->>Cache: store(criteria, results)
        Svc-->>UI: Fare list
    end
    
    UI-->>User: Display results
    
    User->>UI: Select fare
    UI->>Svc: getFareDetails(id)
    Svc->>DAO: findById(id)
    DAO->>DB: SELECT with JOIN
    DB-->>DAO: Fare with rules
    DAO-->>Svc: Fare entity
    Svc-->>UI: Fare details
    UI-->>User: Display fare details
```

---

## Booking Workflows

### Create Booking with Fare Validation

```mermaid
sequenceDiagram
    actor User
    participant UI as Booking Panel
    participant BookingSvc as Booking Service
    participant FareSvc as Fare Service
    participant RuleSvc as Rule Service
    participant DAO as Booking DAO
    participant DB as Database
    
    User->>UI: Enter booking details
    UI->>BookingSvc: createBooking(bookingData)
    
    BookingSvc->>FareSvc: getFare(fareId)
    FareSvc-->>BookingSvc: Fare details
    
    BookingSvc->>FareSvc: validateFareForDate(fare, travelDate)
    alt Fare Not Valid
        FareSvc-->>BookingSvc: Invalid
        BookingSvc-->>UI: Fare not valid error
        UI-->>User: Show error
    else Fare Valid
        FareSvc-->>BookingSvc: Valid
        
        BookingSvc->>RuleSvc: getApplicableRules(fare)
        RuleSvc-->>BookingSvc: Rule list
        
        loop For each rule
            BookingSvc->>RuleSvc: validateRule(rule, booking)
            alt Rule Fails
                RuleSvc-->>BookingSvc: Validation failed
                BookingSvc-->>UI: Rule violation
                UI-->>User: Show rule error
                Note over BookingSvc: Stop processing
            else Rule Passes
                RuleSvc-->>BookingSvc: Passed
            end
        end
        
        BookingSvc->>DAO: save(booking)
        DAO->>DB: INSERT INTO bookings
        DB-->>DAO: Success
        DAO-->>BookingSvc: Booking saved
        BookingSvc-->>UI: Booking created
        UI-->>User: Success
    end
```

---

## Rule Processing Workflows

### Rule Validation Chain

```mermaid
sequenceDiagram
    participant Svc as Business Service
    participant RuleEng as Rule Engine
    participant Rule1 as DateRangeRule
    participant Rule2 as AmountRule
    participant Rule3 as GeographyRule
    participant Rule4 as CustomRule
    participant Log as Audit Log
    
    Svc->>RuleEng: validate(context)
    RuleEng->>Log: Start validation
    
    RuleEng->>Rule1: execute(context)
    Rule1->>Rule1: Check date range
    alt Rule1 Fails
        Rule1-->>RuleEng: FAIL: Invalid dates
        RuleEng->>Log: Rule1 failed
        RuleEng-->>Svc: ValidationResult(false)
    else Rule1 Passes
        Rule1-->>RuleEng: PASS
        RuleEng->>Log: Rule1 passed
        
        RuleEng->>Rule2: execute(context)
        Rule2->>Rule2: Check amount range
        alt Rule2 Fails
            Rule2-->>RuleEng: FAIL: Amount too high
            RuleEng->>Log: Rule2 failed
            RuleEng-->>Svc: ValidationResult(false)
        else Rule2 Passes
            Rule2-->>RuleEng: PASS
            RuleEng->>Log: Rule2 passed
            
            RuleEng->>Rule3: execute(context)
            Rule3->>Rule3: Check geography restrictions
            Rule3-->>RuleEng: PASS
            RuleEng->>Log: Rule3 passed
            
            RuleEng->>Rule4: execute(context)
            Rule4->>Rule4: Custom business logic
            Rule4-->>RuleEng: PASS
            RuleEng->>Log: Rule4 passed
            
            RuleEng->>Log: All rules passed
            RuleEng-->>Svc: ValidationResult(true)
        end
    end
```

---

## Waiver Workflows

### Dynamic Waiver Request and Approval

```mermaid
sequenceDiagram
    actor Requester
    actor Approver
    participant UI_Req as Requester UI
    participant UI_App as Approver UI
    participant WaiverSvc as Waiver Service
    participant NotifSvc as Notification Service
    participant FareSvc as Fare Service
    participant DB as Database
    
    Requester->>UI_Req: Create waiver request
    UI_Req->>WaiverSvc: createWaiver(waiverData)
    
    WaiverSvc->>FareSvc: validateFare(fareId)
    FareSvc-->>WaiverSvc: Fare valid
    
    WaiverSvc->>DB: INSERT waiver (status=PENDING)
    DB-->>WaiverSvc: Waiver created
    
    WaiverSvc->>NotifSvc: notifyApprovers(waiver)
    NotifSvc-->>Approver: Email notification
    
    WaiverSvc-->>UI_Req: Waiver submitted
    UI_Req-->>Requester: Confirmation
    
    Note over Approver,UI_App: Approver receives notification
    
    Approver->>UI_App: Open approval page
    UI_App->>WaiverSvc: getPendingWaivers()
    WaiverSvc->>DB: SELECT WHERE status=PENDING
    DB-->>WaiverSvc: Waiver list
    WaiverSvc-->>UI_App: Pending waivers
    
    Approver->>UI_App: Review waiver
    Approver->>UI_App: Approve/Reject
    
    alt Approve
        UI_App->>WaiverSvc: approveWaiver(id, comments)
        WaiverSvc->>DB: UPDATE status=APPROVED
        WaiverSvc->>FareSvc: applyWaiver(fareId, waiverId)
        FareSvc->>DB: UPDATE fare
        WaiverSvc->>NotifSvc: notifyRequester(APPROVED)
        NotifSvc-->>Requester: Approval notification
    else Reject
        UI_App->>WaiverSvc: rejectWaiver(id, reason)
        WaiverSvc->>DB: UPDATE status=REJECTED
        WaiverSvc->>NotifSvc: notifyRequester(REJECTED)
        NotifSvc-->>Requester: Rejection notification
    end
```

---

## Authentication Workflows

### Web Authentication Flow (OAuth 2.0)

```mermaid
sequenceDiagram
    actor User
    participant Browser as Angular App
    participant Guard as Auth Guard
    participant AuthSvc as Auth Service
    participant API as Auth API
    participant OAuth as OAuth Provider
    participant DB as User DB
    
    User->>Browser: Access protected route
    Browser->>Guard: canActivate()
    
    Guard->>AuthSvc: isAuthenticated()
    alt Not Authenticated
        AuthSvc-->>Guard: false
        Guard->>Browser: Redirect to login
        Browser->>OAuth: Initiate OAuth flow
        User->>OAuth: Enter credentials
        OAuth->>OAuth: Validate credentials
        OAuth-->>Browser: Authorization code
        
        Browser->>API: /auth/callback?code=xxx
        API->>OAuth: Exchange code for token
        OAuth-->>API: Access token + Refresh token
        
        API->>DB: Get user profile
        DB-->>API: User data
        API-->>Browser: JWT + User info
        
        Browser->>AuthSvc: setToken(jwt)
        Browser->>AuthSvc: setUser(userInfo)
        Browser->>Guard: canActivate()
        Guard->>AuthSvc: isAuthenticated()
        AuthSvc-->>Guard: true
        Guard-->>Browser: Allow access
        Browser-->>User: Show protected content
    else Authenticated
        AuthSvc-->>Guard: true
        Guard-->>Browser: Allow access
        Browser-->>User: Show protected content
    end
```

### Token Refresh Flow

```mermaid
sequenceDiagram
    participant Browser as Angular App
    participant Interceptor as HTTP Interceptor
    participant AuthSvc as Auth Service
    participant API as Backend API
    participant AuthAPI as Auth API
    
    Browser->>API: GET /api/fares
    Interceptor->>Interceptor: Add Authorization header
    Interceptor->>API: Request with token
    
    API->>API: Validate token
    alt Token Expired
        API-->>Interceptor: 401 Unauthorized
        Interceptor->>AuthSvc: Token expired
        
        AuthSvc->>AuthAPI: POST /auth/refresh
        Note over AuthSvc,AuthAPI: Refresh token in request
        
        AuthAPI->>AuthAPI: Validate refresh token
        alt Refresh Valid
            AuthAPI-->>AuthSvc: New access token
            AuthSvc->>AuthSvc: Store new token
            
            Interceptor->>API: Retry with new token
            API-->>Interceptor: 200 OK + Data
            Interceptor-->>Browser: Success
        else Refresh Invalid
            AuthAPI-->>AuthSvc: 401 Unauthorized
            AuthSvc->>Browser: Logout
            Browser-->>User: Redirect to login
        end
    else Token Valid
        API-->>Interceptor: 200 OK + Data
        Interceptor-->>Browser: Success
    end
```

---

## Data Synchronization Workflows

### Desktop to Web Data Migration

```mermaid
sequenceDiagram
    participant DT as Desktop Transaction
    participant Sync as Sync Service
    participant Trans as Transformation Layer
    participant Valid as Validation Service
    participant WebAPI as Web API
    participant WebDB as Web Database
    
    DT->>Sync: Trigger sync
    Sync->>DT: Extract data
    DT-->>Sync: Desktop format data
    
    Sync->>Trans: transform(desktopData)
    Trans->>Trans: Convert data structures
    Trans->>Trans: Map fields
    Trans-->>Sync: Web format data
    
    Sync->>Valid: validate(webData)
    Valid->>Valid: Check constraints
    Valid->>Valid: Verify references
    
    alt Validation Fails
        Valid-->>Sync: Validation errors
        Sync->>Sync: Log errors
        Sync-->>DT: Sync failed
    else Validation Success
        Valid-->>Sync: Valid
        
        Sync->>WebAPI: POST /api/sync
        WebAPI->>WebDB: BEGIN TRANSACTION
        
        loop For each entity
            WebAPI->>WebDB: INSERT/UPDATE
            alt DB Error
                WebDB-->>WebAPI: Error
                WebAPI->>WebDB: ROLLBACK
                WebAPI-->>Sync: Sync failed
                Sync-->>DT: Error reported
            end
        end
        
        WebAPI->>WebDB: COMMIT
        WebDB-->>WebAPI: Success
        WebAPI-->>Sync: Sync completed
        Sync-->>DT: Success
    end
```

---

## Cross-References

### Related Documentation
- **Component Diagrams**: [../structural/component-diagrams.md](../structural/component-diagrams.md)
- **Data Flow Diagrams**: [../data-flow/data-flow-diagrams.md](../data-flow/data-flow-diagrams.md)
- **Business Logic**: [../../behavior/business-logic.md](../../behavior/business-logic.md)
- **Workflows**: [../../behavior/workflows.md](../../behavior/workflows.md)

---

**Document Status**: ✅ Complete  
**Diagram Count**: 10 sequence diagrams covering major workflows  
**Format**: Mermaid (text-based, version-control friendly)

---

*Generated through static code analysis and workflow documentation*  
*Version: 1.0 | Last Updated: December 2024*
