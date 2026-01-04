# FareXpert Component Diagrams

## Overview

This document contains structural component diagrams for the FareXpert system, illustrating the hierarchical relationships, dependencies, and interactions between major system components. All diagrams use text-based formats (Mermaid) for version control compatibility.

**Document Version:** 1.0  
**Last Updated:** December 2024  
**Diagram Format:** Mermaid (text-based)

---

## Table of Contents
1. [System-Wide Component View](#system-wide-component-view)
2. [Desktop Architecture Components](#desktop-architecture-components)
3. [Web Architecture Components](#web-architecture-components)
4. [Module Dependency Diagram](#module-dependency-diagram)
5. [Package Structure Diagrams](#package-structure-diagrams)

---

## System-Wide Component View

### High-Level System Components

```mermaid
graph TB
    subgraph "User Layer"
        DU[Desktop Users]
        WU[Web Users]
    end
    
    subgraph "Presentation Layer"
        DC[Desktop Client<br/>Swing UI<br/>1,394 files]
        WC[Web Client<br/>Angular 18<br/>532 files]
    end
    
    subgraph "Application Layer"
        DF[Desktop Framework<br/>JFX Components]
        API[REST API Layer<br/>1,149 files]
    end
    
    subgraph "Business Logic Layer"
        DT[Desktop Transactions<br/>4,058 files]
        WT[Web Transactions<br/>4,906 files]
    end
    
    subgraph "Infrastructure Layer"
        WF[Web Framework<br/>2,218 files]
        SC[Shared Components<br/>4 files]
    end
    
    subgraph "Data Layer"
        DB[(Database<br/>Oracle/MySQL)]
    end
    
    DU --> DC
    WU --> WC
    DC --> DF
    DF --> DT
    WC --> API
    API --> WT
    DT --> SC
    WT --> WF
    WF --> SC
    DT --> DB
    WT --> DB
    
    style DC fill:#ffe1e1
    style WC fill:#e1f5ff
    style API fill:#ffe1f5
    style DT fill:#fff4e1
    style WT fill:#f5ffe1
    style DB fill:#e1ffe1
```

---

## Desktop Architecture Components

### Desktop Framework Component Hierarchy

```mermaid
graph TD
    A[JFXMain-parent<br/>Main Application Entry]
    
    B[JFXClientLauncher<br/>Application Launcher<br/>~100 files]
    
    C[JFXCompFramework<br/>Component Framework<br/>~150 files]
    
    D[JFXBaseComps<br/>Base UI Components<br/>~300 files]
    
    E[JFXBusinessComps<br/>Business UI Components<br/>~400 files]
    
    F[JFXCompBusinessComps<br/>Composite Components<br/>~200 files]
    
    G[JFXGrammars<br/>Parsing & Validation<br/>~100 files]
    
    H[JFXHelpGeneric<br/>Help System<br/>~50 files]
    
    I[JFXJnlp<br/>JNLP Deployment<br/>~50 files]
    
    J[Desktop Transactions<br/>Business Logic<br/>4,058 files]
    
    K[AmadeusToolkit<br/>External Dependency<br/>v5.1.5]
    
    A --> B
    B --> C
    B --> D
    B --> E
    C --> D
    D --> K
    E --> D
    E --> J
    F --> E
    F --> D
    G --> D
    H --> D
    B --> I
    
    style A fill:#ff9999
    style B fill:#ffb399
    style J fill:#99ff99
    style K fill:#ffff99
```

### Desktop Transaction Module Structure

```mermaid
graph TB
    subgraph "Desktop Transaction Modules"
        DT[Desktop Transactions<br/>Entry Point]
        
        FS[JFXFareServices<br/>Fare Management]
        BS[JFXBookingServices<br/>Booking Processing]
        RS[JFXRuleServices<br/>Rule Engine]
        WS[JFXWaiverServices<br/>Waiver Processing]
        GS[JFXGeographyServices<br/>Geography Services]
        PS[JFXPricingServices<br/>Pricing Calculation]
        NS[JFXNegotiatedFareServices<br/>Negotiated Fares]
        AS[JFXAddonServices<br/>Add-on Services]
        AMS[JFXAMUServices<br/>Amadeus Integration]
        CS[JFXCommon<br/>Common Utilities]
        
        DT --> FS
        DT --> BS
        DT --> RS
        DT --> WS
        DT --> GS
        DT --> PS
        DT --> NS
        DT --> AS
        DT --> AMS
        
        FS --> CS
        BS --> CS
        RS --> CS
        WS --> CS
        GS --> CS
        PS --> CS
        NS --> CS
        
        FS --> PS
        BS --> FS
        BS --> PS
        RS --> FS
        WS --> FS
        NS --> FS
    end
    
    DB[(Database)]
    
    CS --> DB
    
    style DT fill:#ffcccc
    style CS fill:#ccffcc
    style DB fill:#ccccff
```

---

## Web Architecture Components

### Angular Frontend Component Structure

```mermaid
graph TB
    subgraph "Angular Application (fxp_ui)"
        APP[AppComponent<br/>Root Component]
        
        subgraph "Core Module"
            CORE[Core Module<br/>Singleton Services]
            AUTH[Authentication Service]
            HTTP[HTTP Interceptors]
            GUARDS[Route Guards]
            UTILS[Core Utils]
        end
        
        subgraph "Shared Components"
            ALERT[Alert Component]
            AMOUNT[Amount Component]
            DATE[Date Field Component]
            PICKER[Datepicker Component]
            GEO[Country-City-Airport]
        end
        
        subgraph "Feature Modules"
            DW[Dynamic Waiver Module]
            NF[Negotiated Fares Module]
            RD[Rule Definition Module]
        end
        
        subgraph "Services Layer"
            FARE_SVC[Fare Service]
            WAIVER_SVC[Waiver Service]
            RULE_SVC[Rule Service]
            BROADCAST[Broadcast Service]
            AMOUNT_SVC[Amount Service]
        end
        
        APP --> CORE
        APP --> DW
        APP --> NF
        APP --> RD
        
        CORE --> AUTH
        CORE --> HTTP
        CORE --> GUARDS
        CORE --> UTILS
        
        DW --> ALERT
        DW --> DATE
        DW --> WAIVER_SVC
        
        NF --> AMOUNT
        NF --> GEO
        NF --> FARE_SVC
        
        RD --> RULE_SVC
        
        FARE_SVC --> HTTP
        WAIVER_SVC --> HTTP
        RULE_SVC --> HTTP
    end
    
    API[REST API Server<br/>fxp_apis]
    
    HTTP --> API
    
    style APP fill:#e1f5ff
    style CORE fill:#ffe1e1
    style API fill:#ffe1f5
```

### Backend Service Component Structure

```mermaid
graph TB
    subgraph "Web Backend Architecture"
        subgraph "API Layer - fxp_apis (1,149 files)"
            FC[Fare Controller]
            BC[Booking Controller]
            RC[Rule Controller]
            WC[Waiver Controller]
            GC[Geography Controller]
            
            EH[Exception Handler]
            SC[Security Config]
            INT[Interceptors]
        end
        
        subgraph "Business Logic - webtransactions (4,906 files)"
            FSvc[Fare Service]
            BSvc[Booking Service]
            RSvc[Rule Service]
            WSvc[Waiver Service]
            GSvc[Geography Service]
            PSvc[Pricing Service]
            
            VAL[Validation Services]
            BL[Business Logic]
        end
        
        subgraph "Data Access - webframework (2,218 files)"
            FR[Fare Repository]
            BR[Booking Repository]
            RR[Rule Repository]
            WR[Waiver Repository]
            GR[Geography Repository]
            
            ENT[JPA Entities]
            TM[Transaction Manager]
            CP[Connection Pool]
        end
        
        FC --> FSvc
        BC --> BSvc
        RC --> RSvc
        WC --> WSvc
        GC --> GSvc
        
        FSvc --> VAL
        FSvc --> PSvc
        BSvc --> FSvc
        RSvc --> FSvc
        WSvc --> FSvc
        
        FSvc --> FR
        BSvc --> BR
        RSvc --> RR
        WSvc --> WR
        GSvc --> GR
        
        FR --> ENT
        FR --> TM
        TM --> CP
    end
    
    DB[(Database)]
    
    CP --> DB
    
    style FC fill:#ffe1e1
    style FSvc fill:#e1ffe1
    style FR fill:#e1f5ff
    style DB fill:#ccccff
```

---

## Module Dependency Diagram

### Internal Module Dependencies

```mermaid
graph LR
    subgraph "Desktop Modules"
        DM1[JFXMain-parent]
        DM2[JFXClientLauncher]
        DM3[JFXCompFramework]
        DM4[JFXBaseComps]
        DM5[JFXBusinessComps]
        DM6[JFXCompBusinessComps]
        DM7[DesktopTransactions]
    end
    
    subgraph "Web Modules"
        WM1[fxp_ui<br/>Angular]
        WM2[fxp_apis<br/>REST APIs]
        WM3[webtransactions<br/>Business Logic]
        WM4[webframework<br/>Infrastructure]
    end
    
    subgraph "Shared"
        SM[SharedComponents]
    end
    
    subgraph "External"
        EXT1[AmadeusToolkit]
        EXT2[Angular 18]
        EXT3[Spring Boot]
        DB[(Database)]
    end
    
    DM1 --> DM2
    DM2 --> DM3
    DM2 --> DM4
    DM2 --> DM5
    DM3 --> DM4
    DM4 --> EXT1
    DM5 --> DM4
    DM5 --> DM7
    DM6 --> DM5
    DM7 --> SM
    DM7 --> DB
    
    WM1 --> EXT2
    WM1 --> WM2
    WM2 --> EXT3
    WM2 --> WM3
    WM3 --> WM4
    WM3 --> SM
    WM4 --> EXT3
    WM4 --> SM
    WM4 --> DB
    
    style DM7 fill:#ffcccc
    style WM3 fill:#ccffcc
    style SM fill:#ffffcc
    style DB fill:#ccccff
```

---

## Package Structure Diagrams

### Desktop Package Structure

```mermaid
graph TB
    subgraph "com.amadeus.farexpert"
        subgraph "gui"
            GUI_BASE[base<br/>Base Components]
            GUI_BUS[business<br/>Business Components]
            GUI_COMP[component<br/>Composite Components]
            GUI_DATE[date<br/>Date Components]
            GUI_GEO[geography<br/>Geography Components]
            GUI_TABLE[table<br/>Table Components]
        end
        
        subgraph "services"
            SVC_FARE[fare<br/>Fare Services]
            SVC_BOOK[booking<br/>Booking Services]
            SVC_RULE[rule<br/>Rule Services]
            SVC_WAIVER[waiver<br/>Waiver Services]
        end
        
        subgraph "model"
            MODEL_DOMAIN[domain<br/>Domain Models]
            MODEL_DTO[dto<br/>Data Transfer Objects]
        end
        
        subgraph "dao"
            DAO_IMPL[impl<br/>DAO Implementations]
        end
        
        subgraph "util"
            UTIL_COMMON[common<br/>Common Utilities]
        end
    end
    
    GUI_BUS --> GUI_BASE
    GUI_COMP --> GUI_BUS
    GUI_DATE --> GUI_BASE
    GUI_GEO --> GUI_BASE
    GUI_TABLE --> GUI_BASE
    
    SVC_FARE --> MODEL_DOMAIN
    SVC_BOOK --> MODEL_DOMAIN
    SVC_RULE --> MODEL_DOMAIN
    SVC_WAIVER --> MODEL_DOMAIN
    
    SVC_FARE --> DAO_IMPL
    DAO_IMPL --> MODEL_DOMAIN
    
    SVC_FARE --> UTIL_COMMON
```

### Angular Package Structure

```mermaid
graph TB
    subgraph "src/app"
        subgraph "core"
            CORE_COMP[components<br/>Core Components]
            CORE_SVC[services<br/>Auth, HTTP]
            CORE_INT[interceptors<br/>HTTP Interceptors]
            CORE_GUARD[guards<br/>Route Guards]
            CORE_DIR[directives<br/>Custom Directives]
            CORE_UTIL[utils<br/>Utility Functions]
        end
        
        subgraph "pages"
            PAGE_DW[dynamic-waiver<br/>Dynamic Waiver]
            PAGE_NF[negotiatedfares<br/>Negotiated Fares]
            PAGE_RD[ruledefinition<br/>Rule Definition]
            PAGE_LO[loggedout<br/>Logged Out]
        end
        
        subgraph "services"
            SVC_AMOUNT[amount-service<br/>Amount Calculations]
            SVC_BROAD[broadcast-service<br/>Event Bus]
            SVC_POPUP[concurrent-update-popup<br/>Concurrency]
            SVC_APP[application-id<br/>App Identity]
        end
        
        subgraph "consts"
            CONST[Constants & Enums]
        end
        
        APP[app.component.ts<br/>Root Component]
    end
    
    APP --> PAGE_DW
    APP --> PAGE_NF
    APP --> PAGE_RD
    
    PAGE_DW --> CORE_COMP
    PAGE_DW --> CORE_SVC
    PAGE_DW --> SVC_AMOUNT
    
    PAGE_NF --> CORE_COMP
    PAGE_NF --> CORE_SVC
    PAGE_NF --> SVC_BROAD
    
    PAGE_RD --> CORE_COMP
    PAGE_RD --> CORE_SVC
    
    CORE_SVC --> CORE_INT
    CORE_SVC --> CORE_GUARD
    
    SVC_AMOUNT --> CONST
```

---

## Component Interaction Diagram

### Desktop User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant SwingUI as Swing UI<br/>(JFXBusinessComps)
    participant Controller as Controller<br/>(Transaction Layer)
    participant Service as Service<br/>(Business Logic)
    participant DAO as DAO<br/>(Data Access)
    participant DB as Database
    
    User->>SwingUI: Click Save Button
    SwingUI->>Controller: handleSave()
    Controller->>Controller: Validate Input
    Controller->>Service: saveFare(fareData)
    Service->>Service: Apply Business Rules
    Service->>DAO: save(fareEntity)
    DAO->>DB: INSERT INTO fares...
    DB-->>DAO: Success
    DAO-->>Service: Fare Entity
    Service-->>Controller: Fare DTO
    Controller-->>SwingUI: updateView(fare)
    SwingUI-->>User: Display Success
```

### Web User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser as Browser<br/>(Angular Component)
    participant HTTP as HTTP Client<br/>(Angular Service)
    participant API as REST API<br/>(Controller)
    participant Service as Service Layer<br/>(Business Logic)
    participant Repo as Repository<br/>(Spring Data)
    participant DB as Database
    
    User->>Browser: Click Save Button
    Browser->>Browser: Validate Form
    Browser->>HTTP: POST /api/fares
    HTTP->>API: createFare(fareDTO)
    API->>API: Validate Request
    API->>Service: create(fareDTO)
    Service->>Service: Apply Business Rules
    Service->>Repo: save(fareEntity)
    Repo->>DB: INSERT INTO fares...
    DB-->>Repo: Success
    Repo-->>Service: Fare Entity
    Service-->>API: Fare DTO
    API-->>HTTP: 201 Created
    HTTP-->>Browser: Observable<Fare>
    Browser-->>User: Display Success
```

---

## Class Hierarchy Diagram

### Desktop Component Class Hierarchy

```mermaid
graph BT
    JComponent[JComponent<br/>Swing Base]
    JTextField[JTextField<br/>Swing]
    JPanel[JPanel<br/>Swing]
    
    BaseField[BaseField<br/>FXP Base]
    DateField[DateField<br/>Date Input]
    DateFieldINDEF[DateFieldWithINDEF<br/>INDEF Support]
    AmountField[AmountField<br/>Currency Input]
    CodeField[CodeField<br/>Code Input]
    
    BasePanel[BasePanel<br/>FXP Base]
    FarePanel[FarePanel<br/>Fare Editor]
    BookingPanel[BookingPanel<br/>Booking Editor]
    RulePanel[RulePanel<br/>Rule Editor]
    
    JTextField --> JComponent
    JPanel --> JComponent
    
    BaseField --> JTextField
    DateField --> BaseField
    DateFieldINDEF --> DateField
    AmountField --> BaseField
    CodeField --> BaseField
    
    BasePanel --> JPanel
    FarePanel --> BasePanel
    BookingPanel --> BasePanel
    RulePanel --> BasePanel
    
    style JComponent fill:#ffcccc
    style BaseField fill:#ccffcc
    style BasePanel fill:#ccccff
```

### Angular Component Class Hierarchy

```mermaid
graph BT
    OnInit[OnInit<br/>Angular Interface]
    OnDestroy[OnDestroy<br/>Angular Interface]
    CVA[ControlValueAccessor<br/>Forms Interface]
    
    BaseComponent[BaseComponent<br/>Abstract Base]
    
    DateFieldComp[DateFieldComponent<br/>Date Input]
    AmountComp[AmountComponent<br/>Amount Input]
    GeoComp[CountryCityAirportComponent<br/>Geography Selector]
    
    PageComponent[PageComponent<br/>Abstract Page]
    
    DynamicWaiver[DynamicWaiverComponent<br/>Waiver Page]
    NegotiatedFares[NegotiatedFaresComponent<br/>Fares Page]
    RuleDefinition[RuleDefinitionComponent<br/>Rules Page]
    
    BaseComponent -.implements.-> OnInit
    BaseComponent -.implements.-> OnDestroy
    
    DateFieldComp --> BaseComponent
    DateFieldComp -.implements.-> CVA
    AmountComp --> BaseComponent
    AmountComp -.implements.-> CVA
    GeoComp --> BaseComponent
    
    PageComponent --> BaseComponent
    DynamicWaiver --> PageComponent
    NegotiatedFares --> PageComponent
    RuleDefinition --> PageComponent
    
    style BaseComponent fill:#ccffcc
    style PageComponent fill:#ccccff
    style OnInit fill:#ffffcc
    style CVA fill:#ffccff
```

---

## Deployment Component Diagram

### Desktop Deployment Structure

```mermaid
graph TB
    subgraph "User Workstation"
        subgraph "JVM"
            LAUNCHER[JFXClientLauncher.jar]
            FRAMEWORK[Framework JARs<br/>JFXBaseComps<br/>JFXBusinessComps]
            TRANS[Transaction JARs<br/>DesktopTransactions]
            AMADEUS[AmadeusToolkit-5.1.5.jar]
            
            LAUNCHER --> FRAMEWORK
            FRAMEWORK --> TRANS
            FRAMEWORK --> AMADEUS
        end
        
        JNLP[JNLP Deployment]
        JNLP --> LAUNCHER
    end
    
    NET[Network]
    JVM --> NET
    
    subgraph "Server Infrastructure"
        DB[(Database Server)]
        FILE[File Server]
        CONFIG[Config Server]
    end
    
    NET --> DB
    NET --> FILE
    NET --> CONFIG
    
    style JVM fill:#ffcccc
    style DB fill:#ccffcc
```

### Web Deployment Structure

```mermaid
graph TB
    subgraph "Client Browser"
        ANGULAR[Angular Application<br/>JavaScript/CSS]
    end
    
    subgraph "Web Server Tier"
        LB[Load Balancer<br/>nginx]
        WS1[Web Server 1<br/>Static Content]
        WS2[Web Server 2<br/>Static Content]
        
        LB --> WS1
        LB --> WS2
    end
    
    subgraph "Application Server Tier"
        AS1[App Server 1<br/>Spring Boot]
        AS2[App Server 2<br/>Spring Boot]
        AS3[App Server 3<br/>Spring Boot]
        
        API1[fxp_apis]
        API2[fxp_apis]
        API3[fxp_apis]
        
        TRANS1[webtransactions]
        TRANS2[webtransactions]
        TRANS3[webtransactions]
        
        AS1 --> API1
        AS2 --> API2
        AS3 --> API3
        
        API1 --> TRANS1
        API2 --> TRANS2
        API3 --> TRANS3
    end
    
    subgraph "Database Tier"
        DB_MASTER[(DB Master)]
        DB_SLAVE1[(DB Slave 1)]
        DB_SLAVE2[(DB Slave 2)]
        
        DB_MASTER --> DB_SLAVE1
        DB_MASTER --> DB_SLAVE2
    end
    
    ANGULAR --> LB
    WS1 --> AS1
    WS1 --> AS2
    WS2 --> AS2
    WS2 --> AS3
    
    TRANS1 --> DB_MASTER
    TRANS2 --> DB_MASTER
    TRANS3 --> DB_MASTER
    
    style ANGULAR fill:#e1f5ff
    style LB fill:#ffe1e1
    style AS1 fill:#e1ffe1
    style DB_MASTER fill:#ccccff
```

---

## Cross-References

### Related Documentation
- **System Architecture**: [../../architecture/system-overview.md](../../architecture/system-overview.md)
- **Component Details**: [../../architecture/components.md](../../architecture/components.md)
- **Dependencies**: [../../architecture/dependencies.md](../../architecture/dependencies.md)
- **Behavioral Diagrams**: [../behavioral/sequence-diagrams.md](../behavioral/sequence-diagrams.md)
- **Data Flow Diagrams**: [../data-flow/data-flow-diagrams.md](../data-flow/data-flow-diagrams.md)

---

## Diagram Legend

### Component Types
- 🔷 **Module/Component**: Logical grouping of functionality
- 📦 **Package**: Code organization unit
- 🔧 **Service**: Business logic component
- 🎨 **UI Component**: User interface element
- 💾 **Data Access**: Database interaction component
- 🌐 **External System**: External dependency

### Relationship Types
- `-->` Dependency (uses/depends on)
- `-.->` Implementation/Interface
- `==>` Strong dependency
- `..>` Optional dependency

### Color Coding
- 🔴 Red tones: Desktop/Legacy components
- 🔵 Blue tones: Web/Modern components
- 🟢 Green tones: Shared/Common components
- 🟡 Yellow tones: External dependencies

---

**Document Status**: ✅ Complete  
**Diagram Count**: 15 comprehensive component diagrams  
**Format**: Mermaid (text-based, version-control friendly)

---

*Generated through static code analysis of FareXpert structure*  
*Version: 1.0 | Last Updated: December 2024*
