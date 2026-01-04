# FareXpert Data Flow Diagrams

## Overview

This document illustrates how data flows through the FareXpert system, from user input through processing layers to data storage and back to presentation.

**Document Version:** 1.0  
**Last Updated:** December 2024  
**Diagram Format:** Mermaid (text-based)

---

## Table of Contents
1. [High-Level Data Flow](#high-level-data-flow)
2. [Desktop Data Flow](#desktop-data-flow)
3. [Web Data Flow](#web-data-flow)
4. [Fare Calculation Data Flow](#fare-calculation-data-flow)
5. [Rule Processing Data Flow](#rule-processing-data-flow)
6. [Data Transformation Flow](#data-transformation-flow)

---

## High-Level Data Flow

### System-Wide Data Movement

```mermaid
flowchart TB
    subgraph "Input Sources"
        U1[Desktop Users]
        U2[Web Users]
        API_EXT[External APIs]
        FILE[File Imports]
    end
    
    subgraph "Application Layer"
        DESK[Desktop Application<br/>Swing UI]
        WEB[Web Application<br/>Angular]
        REST[REST API Layer]
    end
    
    subgraph "Processing Layer"
        BL_DESK[Desktop Business Logic<br/>4,058 files]
        BL_WEB[Web Business Logic<br/>4,906 files]
        RULE[Rule Engine]
        CALC[Calculation Engine]
    end
    
    subgraph "Data Layer"
        DB[(Relational Database<br/>Oracle/MySQL)]
        CACHE[(Cache Layer)]
        FILES[File Storage]
    end
    
    U1 -->|User Input| DESK
    U2 -->|User Input| WEB
    API_EXT -->|API Calls| REST
    FILE -->|Batch Import| BL_WEB
    
    DESK -->|Command| BL_DESK
    WEB -->|HTTP Request| REST
    REST -->|DTO| BL_WEB
    
    BL_DESK -->|Query/Command| DB
    BL_DESK -->|Business Rules| RULE
    BL_DESK -->|Calculations| CALC
    
    BL_WEB -->|Query/Command| DB
    BL_WEB -->|Business Rules| RULE
    BL_WEB -->|Calculations| CALC
    BL_WEB -->|Cache Read/Write| CACHE
    
    RULE -->|Rule Results| BL_DESK
    RULE -->|Rule Results| BL_WEB
    CALC -->|Calculated Values| BL_DESK
    CALC -->|Calculated Values| BL_WEB
    
    DB -->|Query Results| BL_DESK
    DB -->|Query Results| BL_WEB
    CACHE -->|Cached Data| BL_WEB
    
    BL_DESK -->|View Update| DESK
    BL_WEB -->|DTO Response| REST
    REST -->|HTTP Response| WEB
    BL_WEB -->|File Export| FILES
    
    DESK -->|Display| U1
    WEB -->|Display| U2
    
    style DB fill:#ccffcc
    style RULE fill:#ffcccc
    style CALC fill:#ccccff
```

---

## Desktop Data Flow

### Desktop Fare Creation Flow

```mermaid
flowchart TD
    START([User Input])
    
    UI[Swing UI Components<br/>JFXBusinessComps]
    VALID_UI[UI Validation<br/>Field Validators]
    
    CTRL[Controller Layer<br/>Transaction Handler]
    VALID_BL[Business Validation<br/>Rule Checks]
    
    SVC[Service Layer<br/>Fare Service]
    RULE[Rule Application<br/>Creation Rules]
    CALC[Fare Calculation<br/>Amount, Tax, Total]
    
    TRANS[Transaction Manager<br/>Begin Transaction]
    DAO[Data Access Layer<br/>Fare DAO]
    
    DB[(Database)]
    
    COMMIT[Commit Transaction]
    ROLLBACK[Rollback]
    
    UPDATE[Update UI<br/>Display Result]
    END([Success/Error])
    
    START --> UI
    UI --> VALID_UI
    
    VALID_UI -->|Valid| CTRL
    VALID_UI -->|Invalid| UPDATE
    
    CTRL --> VALID_BL
    VALID_BL -->|Valid| SVC
    VALID_BL -->|Invalid| UPDATE
    
    SVC --> RULE
    RULE -->|Rules Applied| CALC
    CALC -->|Calculated| TRANS
    
    TRANS --> DAO
    DAO --> DB
    
    DB -->|Success| COMMIT
    DB -->|Error| ROLLBACK
    
    COMMIT --> UPDATE
    ROLLBACK --> UPDATE
    UPDATE --> END
    
    style VALID_UI fill:#ffcccc
    style VALID_BL fill:#ffcccc
    style DB fill:#ccffcc
    style CALC fill:#ccccff
```

### Desktop Data Retrieval Flow

```mermaid
flowchart LR
    USER([User<br/>Search Request])
    
    UI[Search UI<br/>Search Panel]
    CTRL[Search Controller]
    
    CACHE{Cache<br/>Check}
    
    SVC[Fare Service<br/>Search Logic]
    DAO[Fare DAO<br/>Query Builder]
    
    DB[(Database<br/>Fare Tables)]
    
    TRANSFORM[Data Transform<br/>Entity to Model]
    DISPLAY[Display Results<br/>Table View]
    
    DETAIL[Detail Panel<br/>Fare Details]
    
    USER --> UI
    UI --> CTRL
    CTRL --> CACHE
    
    CACHE -->|Hit| TRANSFORM
    CACHE -->|Miss| SVC
    
    SVC --> DAO
    DAO --> DB
    DB --> DAO
    DAO --> SVC
    SVC --> CACHE
    SVC --> TRANSFORM
    
    TRANSFORM --> DISPLAY
    DISPLAY --> USER
    
    DISPLAY -->|Select Row| DETAIL
    DETAIL --> USER
    
    style CACHE fill:#ffffcc
    style DB fill:#ccffcc
```

---

## Web Data Flow

### Web API Request-Response Flow

```mermaid
flowchart TD
    BROWSER([Browser<br/>Angular App])
    
    HTTP[HTTP Client<br/>Angular Service]
    INTER[HTTP Interceptor<br/>Add Auth Token]
    
    API[REST Controller<br/>@RestController]
    VALID[Request Validation<br/>@Valid]
    
    MAPPER[DTO Mapper<br/>MapStruct]
    SVC[Business Service<br/>@Service]
    RULE[Rule Validation]
    
    REPO[Repository<br/>Spring Data JPA]
    DB[(Database)]
    
    RESPONSE[Response DTO<br/>JSON]
    ERROR[Error Handler<br/>@ControllerAdvice]
    
    BROWSER --> HTTP
    HTTP --> INTER
    INTER --> API
    
    API --> VALID
    VALID -->|Valid| MAPPER
    VALID -->|Invalid| ERROR
    
    MAPPER --> SVC
    SVC --> RULE
    
    RULE -->|Passes| REPO
    RULE -->|Fails| ERROR
    
    REPO --> DB
    DB --> REPO
    
    REPO --> SVC
    SVC --> MAPPER
    MAPPER --> RESPONSE
    
    RESPONSE --> HTTP
    ERROR --> HTTP
    HTTP --> BROWSER
    
    style VALID fill:#ffcccc
    style RULE fill:#ffcccc
    style ERROR fill:#ffaaaa
    style DB fill:#ccffcc
```

### Web Real-Time Data Updates

```mermaid
flowchart LR
    USER_A([User A<br/>Updates Fare])
    USER_B([User B<br/>Views Fare])
    
    COMP_A[Angular Component A<br/>Editor]
    COMP_B[Angular Component B<br/>Viewer]
    
    SVC_A[Fare Service]
    SVC_B[Fare Service]
    
    SUBJECT[RxJS Subject<br/>Event Bus]
    
    API[REST API]
    DB[(Database)]
    
    WS[WebSocket<br/>Optional]
    
    USER_A --> COMP_A
    COMP_A --> SVC_A
    SVC_A --> API
    API --> DB
    
    DB --> API
    API --> SVC_A
    SVC_A --> SUBJECT
    
    SUBJECT --> SVC_B
    SVC_B --> COMP_B
    COMP_B --> USER_B
    
    API -.Optional.-> WS
    WS -.Push.-> COMP_B
    
    style SUBJECT fill:#ffffcc
    style WS fill:#ccccff
    style DB fill:#ccffcc
```

---

## Fare Calculation Data Flow

### Fare Pricing Calculation Pipeline

```mermaid
flowchart TD
    INPUT[Fare Input Data<br/>Origin, Destination, Date]
    
    BASE[Base Fare Lookup<br/>Geography + Date]
    DB_BASE[(Base Fare Table)]
    
    SEASON[Seasonal Adjustment<br/>Peak/Off-Peak]
    DB_SEASON[(Season Rules)]
    
    TAX[Tax Calculation<br/>Origin/Dest Taxes]
    DB_TAX[(Tax Rules)]
    
    DISCOUNT[Discount Application<br/>Negotiated/Promotional]
    DB_DISC[(Discount Rules)]
    
    SURCHARGE[Surcharge Addition<br/>Fuel, Security]
    DB_SURCH[(Surcharge Rules)]
    
    ROUND[Rounding Rules<br/>Currency Precision]
    
    TOTAL[Total Fare Amount]
    BREAKDOWN[Price Breakdown<br/>Itemized Components]
    
    OUTPUT[Final Fare Price]
    
    INPUT --> BASE
    BASE --> DB_BASE
    DB_BASE --> BASE
    BASE --> SEASON
    
    SEASON --> DB_SEASON
    DB_SEASON --> SEASON
    SEASON --> TAX
    
    TAX --> DB_TAX
    DB_TAX --> TAX
    TAX --> DISCOUNT
    
    DISCOUNT --> DB_DISC
    DB_DISC --> DISCOUNT
    DISCOUNT --> SURCHARGE
    
    SURCHARGE --> DB_SURCH
    DB_SURCH --> SURCHARGE
    SURCHARGE --> ROUND
    
    ROUND --> TOTAL
    TOTAL --> BREAKDOWN
    BREAKDOWN --> OUTPUT
    
    style INPUT fill:#e1f5ff
    style OUTPUT fill:#ccffcc
    style TOTAL fill:#ffffcc
```

---

## Rule Processing Data Flow

### Rule Validation Chain

```mermaid
flowchart TD
    CONTEXT[Business Context<br/>Fare, Booking, User]
    
    LOADER[Rule Loader<br/>Applicable Rules]
    DB_RULES[(Rules Database)]
    
    RULE_LIST[Rule List<br/>Sorted by Priority]
    
    EXEC[Rule Executor<br/>Sequential Processing]
    
    R1[Date Range Rule]
    R2[Amount Range Rule]
    R3[Geography Rule]
    R4[Blackout Date Rule]
    R5[Advance Purchase Rule]
    R6[Custom Rules]
    
    RESULT{All Rules<br/>Pass?}
    
    LOG[Audit Log<br/>Rule Execution History]
    
    SUCCESS[Validation Success]
    FAILURE[Validation Failure<br/>Rule Violation Details]
    
    CONTEXT --> LOADER
    LOADER --> DB_RULES
    DB_RULES --> RULE_LIST
    
    RULE_LIST --> EXEC
    
    EXEC --> R1
    R1 -->|Pass| R2
    R1 -->|Fail| LOG
    
    R2 -->|Pass| R3
    R2 -->|Fail| LOG
    
    R3 -->|Pass| R4
    R3 -->|Fail| LOG
    
    R4 -->|Pass| R5
    R4 -->|Fail| LOG
    
    R5 -->|Pass| R6
    R5 -->|Fail| LOG
    
    R6 -->|Pass| LOG
    R6 -->|Fail| LOG
    
    LOG --> RESULT
    
    RESULT -->|Yes| SUCCESS
    RESULT -->|No| FAILURE
    
    style R1 fill:#ffcccc
    style R2 fill:#ffcccc
    style R3 fill:#ffcccc
    style R4 fill:#ffcccc
    style R5 fill:#ffcccc
    style R6 fill:#ffcccc
    style SUCCESS fill:#ccffcc
    style FAILURE fill:#ffaaaa
```

---

## Data Transformation Flow

### Desktop to Web Data Migration

```mermaid
flowchart TD
    DESK_DATA[Desktop Data<br/>Swing Format]
    
    EXTRACT[Data Extractor<br/>Read from Desktop DB]
    DESK_DB[(Desktop Database<br/>Legacy Schema)]
    
    TRANS[Transformation Layer<br/>Field Mapping]
    
    MAP_ENTITY[Entity Mapping<br/>Swing → JPA]
    MAP_FIELD[Field Transformation<br/>Format Conversion]
    MAP_REL[Relationship Mapping<br/>FK Resolution]
    
    VALID[Validation Layer<br/>Schema Compliance]
    
    ENRICH[Data Enrichment<br/>Add Metadata]
    
    WEB_FORMAT[Web Data Format<br/>DTOs]
    
    LOAD[Data Loader<br/>Bulk Import API]
    WEB_DB[(Web Database<br/>Modern Schema)]
    
    VERIFY[Verification<br/>Data Integrity Check]
    
    SUCCESS[Migration Success<br/>Report]
    ERROR[Migration Errors<br/>Log & Rollback]
    
    DESK_DATA --> EXTRACT
    EXTRACT --> DESK_DB
    DESK_DB --> TRANS
    
    TRANS --> MAP_ENTITY
    TRANS --> MAP_FIELD
    TRANS --> MAP_REL
    
    MAP_ENTITY --> VALID
    MAP_FIELD --> VALID
    MAP_REL --> VALID
    
    VALID -->|Valid| ENRICH
    VALID -->|Invalid| ERROR
    
    ENRICH --> WEB_FORMAT
    WEB_FORMAT --> LOAD
    LOAD --> WEB_DB
    
    WEB_DB --> VERIFY
    VERIFY -->|Success| SUCCESS
    VERIFY -->|Failure| ERROR
    
    style DESK_DATA fill:#ffcccc
    style WEB_FORMAT fill:#ccffcc
    style VALID fill:#ffffcc
    style ERROR fill:#ffaaaa
```

### Entity-DTO Transformation

```mermaid
flowchart LR
    subgraph "Request Flow"
        REQ_DTO[Request DTO<br/>From API]
        MAPPER_REQ[Mapper<br/>DTO → Entity]
        ENTITY[JPA Entity<br/>Database Model]
    end
    
    subgraph "Database"
        DB[(Database<br/>Persistence)]
    end
    
    subgraph "Response Flow"
        ENTITY_RESP[JPA Entity<br/>From Database]
        MAPPER_RESP[Mapper<br/>Entity → DTO]
        RESP_DTO[Response DTO<br/>To API]
    end
    
    REQ_DTO --> MAPPER_REQ
    MAPPER_REQ --> ENTITY
    ENTITY --> DB
    
    DB --> ENTITY_RESP
    ENTITY_RESP --> MAPPER_RESP
    MAPPER_RESP --> RESP_DTO
    
    style REQ_DTO fill:#e1f5ff
    style ENTITY fill:#ccffcc
    style RESP_DTO fill:#ffe1e1
    style DB fill:#ffffcc
```

---

## Cross-References

### Related Documentation
- **Component Diagrams**: [../structural/component-diagrams.md](../structural/component-diagrams.md)
- **Sequence Diagrams**: [../behavioral/sequence-diagrams.md](../behavioral/sequence-diagrams.md)
- **Business Logic**: [../../behavior/business-logic.md](../../behavior/business-logic.md)
- **System Architecture**: [../../architecture/system-overview.md](../../architecture/system-overview.md)

---

**Document Status**: ✅ Complete  
**Diagram Count**: 9 data flow diagrams  
**Format**: Mermaid (text-based, version-control friendly)

---

*Generated through static code analysis and data flow documentation*  
*Version: 1.0 | Last Updated: December 2024*
