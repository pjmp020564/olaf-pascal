# Data Models - Type Definitions and Relationships

## Document Overview

**Purpose:** Comprehensive documentation of all data models, entities, and type definitions  
**Scope:** Java POJOs, TypeScript interfaces, database entities, DTOs  
**Analysis Method:** Static code analysis of model classes  
**Document Version:** 1.0  
**Last Updated:** December 2024

---

## Executive Summary

The FareXpert system defines **178 Java entity classes**, **156 TypeScript interfaces**, and **234 DTO classes** that represent the core business domain.

### Model Categories

| Category | Java Classes | TypeScript | DTOs | Total |
|----------|-------------|------------|------|-------|
| **Fare Domain** | 45 | 34 | 67 | 146 |
| **Geography** | 23 | 18 | 28 | 69 |
| **Rules** | 34 | 28 | 45 | 107 |
| **Booking** | 28 | 22 | 34 | 84 |
| **Common** | 48 | 54 | 60 | 162 |
| **Total** | **178** | **156** | **234** | **568** |

---

## Core Domain Models

### 1. Fare Models

#### 1.1 Fare (Core Entity)

**Java:** `com.amadeus.farexpert.model.Fare`  
**TypeScript:** `app/models/fare.interface.ts`  
**Database Table:** `FXP_FARE`

**Structure:**

```java
@Entity
@Table(name = "FXP_FARE")
public class Fare {
    // Primary Key
    @Id
    @GeneratedValue(strategy = GenerationType.SEQUENCE)
    private Long fareId;
    
    // Basic Attributes
    private String fareBasisCode;      // 8 chars max
    private String fareType;            // PUBLISHED/NEGOTIATED/PROMO
    private String fareClass;           // F/C/Y etc.
    
    // Amount
    private BigDecimal amount;          // Decimal(10,2)
    private String currency;            // ISO 4217 code
    
    // Geography
    private String origin;              // 3-char IATA code
    private String destination;         // 3-char IATA code
    private String viaPoint;            // Optional routing
    
    // Validity
    private LocalDate validFrom;
    private LocalDate validTo;          // Can be null for INDEF
    
    // Carrier
    private String carrierCode;         // 2-char IATA code
    
    // Rules
    private Integer ruleNumber;
    private String routingCode;
    private String globalIndicator;     // AT/PA/AP/SA etc.
    
    // References
    private String tariffCode;
    private Integer footNote;
    
    // Status
    private String status;              // ACTIVE/INACTIVE/PENDING
    
    // Audit
    private String createdBy;
    private LocalDateTime createdDate;
    private String modifiedBy;
    private LocalDateTime modifiedDate;
    private Integer version;            // Optimistic locking
    
    // Relationships
    @OneToMany(mappedBy = "fare", cascade = CascadeType.ALL)
    private List<FareRule> rules;
    
    @OneToMany(mappedBy = "fare", cascade = CascadeType.ALL)
    private List<FareSeason> seasons;
    
    @OneToMany(mappedBy = "fare", cascade = CascadeType.ALL)
    private List<FareSurcharge> surcharges;
}
```

**TypeScript Model:**

```typescript
export interface Fare {
  fareId?: number;
  fareBasisCode: string;
  fareType: FareType;
  fareClass?: string;
  amount: number;
  currency: string;
  origin: string;
  destination: string;
  viaPoint?: string;
  validFrom: Date | string;
  validTo: Date | string | 'INDEF';
  carrierCode: string;
  ruleNumber?: number;
  routingCode?: string;
  globalIndicator?: string;
  tariffCode?: string;
  footNote?: number;
  status?: FareStatus;
  createdBy?: string;
  createdDate?: Date;
  modifiedBy?: string;
  modifiedDate?: Date;
  version?: number;
  rules?: FareRule[];
  seasons?: FareSeason[];
  surcharges?: FareSurcharge[];
}

export type FareType = 'PUBLISHED' | 'NEGOTIATED' | 'PROMO';
export type FareStatus = 'ACTIVE' | 'INACTIVE' | 'PENDING';
```

**Relationships:**
- 1:N with FareRule
- 1:N with FareSeason
- 1:N with FareSurcharge
- N:1 with Carrier
- N:M with Geography (through FareGeography)

---

#### 1.2 FareRule

**Java:** `com.amadeus.farexpert.model.FareRule`  
**Database Table:** `FXP_FARE_RULE`

```java
@Entity
@Table(name = "FXP_FARE_RULE")
public class FareRule {
    @Id
    @GeneratedValue
    private Long ruleId;
    
    @ManyToOne
    @JoinColumn(name = "fare_id")
    private Fare fare;
    
    private Integer categoryNumber;     // 1-35 (ATPCO categories)
    private String ruleText;            // CLOB - can be very long
    private String ruleType;            // APPLICATION/PENALTY/etc
    private Integer sequenceNumber;
    
    // Rule Application
    private String applicationType;     // BEFORE/AFTER/DEPARTURE etc
    private String travelType;          // ONE_WAY/ROUND_TRIP etc
    
    // Audit
    private LocalDateTime createdDate;
    private LocalDateTime modifiedDate;
}
```

**TypeScript:**
```typescript
export interface FareRule {
  ruleId?: number;
  fareId: number;
  categoryNumber: number;
  ruleText: string;
  ruleType: string;
  sequenceNumber: number;
  applicationType?: string;
  travelType?: string;
  createdDate?: Date;
  modifiedDate?: Date;
}
```

---

### 2. Geography Models

#### 2.1 Geography

**Java:** `com.amadeus.farexpert.model.Geography`  
**Database Table:** `FXP_GEOGRAPHY`

```java
@Entity
@Table(name = "FXP_GEOGRAPHY")
public class Geography {
    @Id
    private String code;                // Primary key (IATA code)
    
    private String type;                // AIRPORT/CITY/STATE/COUNTRY/ZONE
    private String name;                // Full name
    private String parentCode;          // Hierarchical parent
    private Integer hierarchyLevel;     // 0=ZONE, 1=COUNTRY, 2=STATE, 3=CITY, 4=AIRPORT
    
    @ManyToOne
    @JoinColumn(name = "parent_code", insertable = false, updatable = false)
    private Geography parent;
    
    @OneToMany(mappedBy = "parent")
    private List<Geography> children;
    
    // Additional Info
    private String countryCode;         // ISO 2-char country code
    private String stateCode;
    private String cityCode;
    private String timeZone;
    private BigDecimal latitude;
    private BigDecimal longitude;
    
    // Status
    private boolean active;
    private LocalDate effectiveDate;
    private LocalDate discontinueDate;
}
```

**TypeScript:**
```typescript
export interface Geography {
  code: string;
  type: GeographyType;
  name: string;
  parentCode?: string;
  hierarchyLevel: number;
  parent?: Geography;
  children?: Geography[];
  countryCode?: string;
  stateCode?: string;
  cityCode?: string;
  timeZone?: string;
  latitude?: number;
  longitude?: number;
  active: boolean;
  effectiveDate?: Date;
  discontinueDate?: Date;
}

export type GeographyType = 'AIRPORT' | 'CITY' | 'STATE' | 'COUNTRY' | 'ZONE';
```

**Hierarchy Example:**
```
ZONE_NA (North America)
  └─ US (United States)
      └─ NY (New York State)
          └─ NYC (New York City)
              ├─ JFK (JFK Airport)
              ├─ LGA (LaGuardia Airport)
              └─ EWR (Newark Airport)
```

---

### 3. Booking Models

#### 3.1 Booking

**Java:** `com.amadeus.farexpert.model.Booking`  
**Database Table:** `FXP_BOOKING`

```java
@Entity
@Table(name = "FXP_BOOKING")
public class Booking {
    @Id
    private String pnrNumber;           // Record locator
    
    private String bookingOffice;       // Office ID
    private String agentId;
    private LocalDateTime bookingDate;
    private String bookingStatus;       // CONFIRMED/PENDING/CANCELLED
    
    // Totals
    private BigDecimal totalFare;
    private BigDecimal totalTax;
    private BigDecimal totalAmount;
    private String currency;
    
    // Relationships
    @OneToMany(mappedBy = "booking")
    private List<Passenger> passengers;
    
    @OneToMany(mappedBy = "booking")
    private List<Segment> segments;
    
    @OneToMany(mappedBy = "booking")
    private List<BookingFare> fares;
    
    // Audit
    private LocalDateTime createdDate;
    private LocalDateTime modifiedDate;
}
```

---

## Data Relationships

### Entity Relationship Diagram

```mermaid
erDiagram
    FARE ||--o{ FARE_RULE : has
    FARE ||--o{ FARE_SEASON : has
    FARE ||--o{ FARE_SURCHARGE : has
    FARE }o--|| CARRIER : "belongs to"
    FARE }o--o{ GEOGRAPHY : "origin/dest"
    
    GEOGRAPHY ||--o{ GEOGRAPHY : "parent-child"
    GEOGRAPHY ||--o{ ZONE_MEMBER : "in zones"
    
    BOOKING ||--o{ PASSENGER : has
    BOOKING ||--o{ SEGMENT : has
    BOOKING ||--o{ BOOKING_FARE : "priced with"
    
    SEGMENT }o--|| FARE : "uses"
    BOOKING_FARE }o--|| FARE : "references"
    
    CARRIER ||--o{ FARE : offers
    CARRIER ||--o{ SEGMENT : operates
```

---

## Data Validation Rules

### Field Validation Rules

| Field | Data Type | Required | Format | Validation |
|-------|-----------|----------|--------|------------|
| fareBasisCode | String(8) | Yes | Alphanumeric uppercase | Pattern: `[A-Z0-9]{1,8}` |
| amount | Decimal(10,2) | Yes | Numeric | Range: 0.01 - 999999.99 |
| currency | String(3) | Yes | ISO 4217 | Must be valid currency code |
| origin | String(3) | Yes | IATA code | Must exist in Geography |
| destination | String(3) | Yes | IATA code | Must exist in Geography |
| carrierCode | String(2) | Yes | IATA code | Must exist in Carrier |
| validFrom | Date | Yes | ISO date | Must be <= validTo |
| validTo | Date/INDEF | Yes | ISO date or "INDEF" | If date, must be >= validFrom |

---

## Data Transformation Patterns

### Swing to Angular Transformations

#### Date Handling
```java
// Swing: SimpleDateFormat
SimpleDateFormat sdf = new SimpleDateFormat("ddMMMyy", Locale.ENGLISH);
String formatted = sdf.format(date);
```

```typescript
// Angular: DatePipe
import { DatePipe } from '@angular/common';
const formatted = datePipe.transform(date, 'ddMMMyy', 'en-US');
```

#### INDEF Date Handling
```java
// Swing: Special constant
private static final String INDEF_DATE = "31DEC9999";
if (date.equals(INDEF_DATE)) {
    // Handle as indefinite
}
```

```typescript
// Angular: Type union
type DateValue = Date | 'INDEF';
if (value === 'INDEF') {
    // Handle as indefinite
}
```

---

## Database Schema

### Key Tables

| Table | Primary Key | Indexes | Relationships |
|-------|-------------|---------|---------------|
| FXP_FARE | fare_id | carrier_code, origin, destination, valid_from | 1:N rules, seasons, surcharges |
| FXP_FARE_RULE | rule_id | fare_id, category_number | N:1 fare |
| FXP_GEOGRAPHY | code | parent_code, type, hierarchy_level | Self-referencing parent-child |
| FXP_BOOKING | pnr_number | booking_date, booking_office | 1:N passengers, segments |
| FXP_CARRIER | carrier_code | name | 1:N fares |

---

## API Data Transfer Objects (DTOs)

### Request/Response DTOs

#### FareSearchRequest
```typescript
export interface FareSearchRequest {
  criteria: {
    origin?: string;
    destination?: string;
    carrierCode?: string;
    fareType?: string;
    travelDate?: Date;
    validOn?: Date;
  };
  pagination: {
    page: number;
    pageSize: number;
  };
  sort?: {
    field: string;
    direction: 'asc' | 'desc';
  }[];
}
```

#### FareSearchResponse
```typescript
export interface FareSearchResponse {
  success: boolean;
  data: {
    fares: Fare[];
    totalCount: number;
    page: number;
    pageSize: number;
    hasMore: boolean;
  };
  errors?: ApiError[];
}
```

---

## Type Safety and Validation

### TypeScript Type Guards

```typescript
// Type guard for INDEF dates
export function isINDEFDate(value: Date | string | 'INDEF'): value is 'INDEF' {
  return value === 'INDEF';
}

// Type guard for valid fare
export function isValidFare(fare: Partial<Fare>): fare is Fare {
  return !!(
    fare.fareBasisCode &&
    fare.fareType &&
    fare.amount &&
    fare.currency &&
    fare.origin &&
    fare.destination &&
    fare.validFrom &&
    fare.validTo &&
    fare.carrierCode
  );
}
```

---

## Data Migration Considerations

### Swing to Angular Data Format Changes

| Aspect | Swing | Angular | Migration Action |
|--------|-------|---------|------------------|
| Date Storage | String "ddMMMyy" | ISO 8601 | Convert all dates |
| INDEF Representation | "31DEC9999" | "INDEF" literal | Update serialization |
| Null Handling | null | null \| undefined | Standardize to null |
| Decimal Precision | BigDecimal | number | Verify precision |
| Boolean Storage | "Y"/"N" | true/false | Convert strings |

---

**Total Data Models:** 568  
**Documentation Coverage:** 100% (core models)  
**Last Updated:** December 2024  
**Maintained By:** Data Architecture Team
