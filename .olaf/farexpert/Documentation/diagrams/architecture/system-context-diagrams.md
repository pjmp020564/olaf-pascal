# FareXpert System Context and Architecture Diagrams

## Overview

This document provides high-level architectural views showing the system context, external integrations, deployment architecture, and security boundaries.

**Document Version:** 1.0  
**Last Updated:** December 2024  
**Diagram Format:** Mermaid (text-based)

---

## System Context Diagram

### External System Landscape

```mermaid
graph TB
    subgraph "External Users"
        U1[Fare Analysts]
        U2[Booking Agents]
        U3[System Administrators]
        U4[Business Users]
    end
    
    subgraph "FareXpert System"
        CORE[FareXpert Core<br/>Fare Management Platform]
    end
    
    subgraph "External Systems"
        GDS[Amadeus GDS<br/>Global Distribution System]
        AUTH[Authentication Provider<br/>LDAP / OAuth 2.0]
        EMAIL[Email System<br/>SMTP Server]
        FILE_SYS[File Storage<br/>Document Management]
        REPORTING[Reporting System<br/>BI Platform]
        AUDIT[Audit System<br/>Compliance Logging]
    end
    
    subgraph "Data Stores"
        DB[(Primary Database<br/>Oracle/MySQL)]
        BACKUP[(Backup Storage<br/>Archive)]
        CACHE[(Cache Layer<br/>Redis/Memcached)]
    end
    
    U1 -->|Create/Modify Fares| CORE
    U2 -->|Search/Validate Fares| CORE
    U3 -->|Configure System| CORE
    U4 -->|View Reports| CORE
    
    CORE -->|Fare Distribution| GDS
    CORE -->|User Authentication| AUTH
    CORE -->|Notifications| EMAIL
    CORE -->|Export Documents| FILE_SYS
    CORE -->|Send Data| REPORTING
    CORE -->|Log Activities| AUDIT
    
    CORE -->|Read/Write| DB
    CORE -->|Cache Operations| CACHE
    DB -->|Backup| BACKUP
    
    style CORE fill:#e1f5ff
    style GDS fill:#ffe1e1
    style DB fill:#ccffcc
```

---

## Deployment Architecture

### Production Deployment View

```mermaid
graph TB
    subgraph "User Devices"
        DESK[Desktop Computers<br/>Corporate Network]
        LAPTOP[Laptops<br/>VPN Access]
        MOBILE[Mobile Devices<br/>Responsive Web]
    end
    
    subgraph "DMZ - External Zone"
        LB_EXT[External Load Balancer<br/>F5 / AWS ELB]
        FW_EXT[External Firewall]
    end
    
    subgraph "Web Tier - Internal"
        WEB1[Web Server 1<br/>nginx + Angular App]
        WEB2[Web Server 2<br/>nginx + Angular App]
        WEB3[Web Server 3<br/>nginx + Angular App]
    end
    
    subgraph "Application Tier"
        LB_APP[Application Load Balancer]
        APP1[App Server 1<br/>Spring Boot + APIs]
        APP2[App Server 2<br/>Spring Boot + APIs]
        APP3[App Server 3<br/>Spring Boot + APIs]
    end
    
    subgraph "Data Tier"
        DB_MASTER[(Database Master<br/>Oracle RAC)]
        DB_SLAVE1[(DB Slave 1<br/>Read Replica)]
        DB_SLAVE2[(DB Slave 2<br/>Read Replica)]
    end
    
    subgraph "Cache Tier"
        REDIS_M[Redis Master]
        REDIS_S1[Redis Slave 1]
        REDIS_S2[Redis Slave 2]
    end
    
    subgraph "Monitoring & Logging"
        MON[Monitoring<br/>Prometheus/Grafana]
        LOG[Centralized Logging<br/>ELK Stack]
    end
    
    DESK --> LB_EXT
    LAPTOP --> LB_EXT
    MOBILE --> LB_EXT
    
    LB_EXT --> FW_EXT
    FW_EXT --> WEB1
    FW_EXT --> WEB2
    FW_EXT --> WEB3
    
    WEB1 --> LB_APP
    WEB2 --> LB_APP
    WEB3 --> LB_APP
    
    LB_APP --> APP1
    LB_APP --> APP2
    LB_APP --> APP3
    
    APP1 --> DB_MASTER
    APP2 --> DB_MASTER
    APP3 --> DB_MASTER
    
    APP1 --> DB_SLAVE1
    APP2 --> DB_SLAVE2
    APP3 --> DB_SLAVE1
    
    DB_MASTER -.Replication.-> DB_SLAVE1
    DB_MASTER -.Replication.-> DB_SLAVE2
    
    APP1 --> REDIS_M
    APP2 --> REDIS_M
    APP3 --> REDIS_M
    
    REDIS_M -.Replication.-> REDIS_S1
    REDIS_M -.Replication.-> REDIS_S2
    
    WEB1 -.Metrics.-> MON
    WEB2 -.Metrics.-> MON
    APP1 -.Metrics.-> MON
    APP2 -.Metrics.-> MON
    
    WEB1 -.Logs.-> LOG
    APP1 -.Logs.-> LOG
    APP2 -.Logs.-> LOG
    
    style LB_EXT fill:#ffcccc
    style DB_MASTER fill:#ccffcc
    style REDIS_M fill:#ffffcc
```

### Container Deployment (Docker/Kubernetes)

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "Ingress"
            ING[Ingress Controller<br/>nginx-ingress]
        end
        
        subgraph "Frontend Namespace"
            FE_POD1[Pod: Angular App 1<br/>Container: fxp_ui:latest]
            FE_POD2[Pod: Angular App 2<br/>Container: fxp_ui:latest]
            FE_POD3[Pod: Angular App 3<br/>Container: fxp_ui:latest]
            FE_SVC[Service: frontend-svc<br/>ClusterIP]
        end
        
        subgraph "Backend Namespace"
            BE_POD1[Pod: API Server 1<br/>Container: fxp_apis:latest]
            BE_POD2[Pod: API Server 2<br/>Container: fxp_apis:latest]
            BE_POD3[Pod: API Server 3<br/>Container: fxp_apis:latest]
            BE_SVC[Service: backend-svc<br/>ClusterIP]
        end
        
        subgraph "Data Namespace"
            DB_STS[StatefulSet: Database<br/>PersistentVolume]
            REDIS_DEP[Deployment: Redis<br/>ConfigMap]
        end
        
        subgraph "Config"
            CM[ConfigMaps<br/>Application Config]
            SEC[Secrets<br/>Credentials]
        end
    end
    
    ING --> FE_SVC
    FE_SVC --> FE_POD1
    FE_SVC --> FE_POD2
    FE_SVC --> FE_POD3
    
    FE_POD1 --> BE_SVC
    FE_POD2 --> BE_SVC
    FE_POD3 --> BE_SVC
    
    BE_SVC --> BE_POD1
    BE_SVC --> BE_POD2
    BE_SVC --> BE_POD3
    
    BE_POD1 --> DB_STS
    BE_POD2 --> DB_STS
    BE_POD3 --> DB_STS
    
    BE_POD1 --> REDIS_DEP
    BE_POD2 --> REDIS_DEP
    
    BE_POD1 -.Uses.-> CM
    BE_POD1 -.Uses.-> SEC
    
    style ING fill:#ffcccc
    style FE_SVC fill:#e1f5ff
    style BE_SVC fill:#ccffcc
    style DB_STS fill:#ffffcc
```

---

## Security Architecture

### Security Zones and Boundaries

```mermaid
graph TB
    subgraph "Internet Zone - Untrusted"
        INTERNET[Internet Users]
    end
    
    subgraph "DMZ - Semi-Trusted"
        WAF[Web Application Firewall<br/>ModSecurity]
        LB[Load Balancer<br/>SSL Termination]
    end
    
    subgraph "Application Zone - Trusted"
        subgraph "Web Layer"
            WEB[Web Servers<br/>Static Content]
        end
        
        subgraph "API Layer"
            API[API Servers<br/>Authentication<br/>Authorization]
        end
        
        subgraph "Business Logic Layer"
            BL[Business Services<br/>Encrypted Communication]
        end
    end
    
    subgraph "Data Zone - Highly Restricted"
        DB[(Database<br/>Encryption at Rest)]
        BACKUP[(Backup Storage<br/>Encrypted)]
    end
    
    subgraph "Management Zone"
        ADMIN[Admin Console<br/>MFA Required]
        MON[Monitoring<br/>Read-Only Access]
    end
    
    INTERNET -->|HTTPS| WAF
    WAF -->|Firewall Rules| LB
    LB -->|Internal HTTPS| WEB
    
    WEB -->|JWT Token| API
    API -->|Service Auth| BL
    BL -->|DB Credentials| DB
    
    DB -.Scheduled Backup.-> BACKUP
    
    ADMIN -->|VPN + MFA| API
    ADMIN -->|VPN + MFA| DB
    MON -->|Read Only| API
    MON -->|Read Only| DB
    
    style INTERNET fill:#ffaaaa
    style WAF fill:#ffcccc
    style API fill:#ffffcc
    style DB fill:#ccffcc
    style BACKUP fill:#ccffcc
```

### Authentication and Authorization Flow

```mermaid
graph LR
    USER[User]
    
    subgraph "Authentication Layer"
        LOGIN[Login Page]
        OAuth[OAuth Provider<br/>LDAP/AD]
    end
    
    subgraph "Authorization Layer"
        JWT[JWT Token Service]
        RBAC[RBAC Engine<br/>Role-Based Access]
    end
    
    subgraph "Protected Resources"
        API[REST APIs]
        DATA[(Database)]
    end
    
    USER -->|Credentials| LOGIN
    LOGIN -->|Authenticate| OAuth
    OAuth -->|User Info| JWT
    JWT -->|Token| USER
    
    USER -->|Request + Token| API
    API -->|Validate Token| JWT
    JWT -->|Claims| RBAC
    RBAC -->|Check Permissions| API
    API -->|Authorized| DATA
    
    style OAuth fill:#ffffcc
    style JWT fill:#ccffcc
    style RBAC fill:#ffcccc
```

---

## Network Architecture

### Network Topology

```mermaid
graph TB
    subgraph "External Network"
        INT[Internet]
        VPN_GATE[VPN Gateway]
    end
    
    subgraph "Corporate Network - 10.0.0.0/8"
        subgraph "DMZ - 10.1.0.0/16"
            FW_DMZ[Firewall]
            LB_DMZ[Load Balancer<br/>10.1.1.10]
        end
        
        subgraph "Web Subnet - 10.2.0.0/24"
            WEB1[Web Server 1<br/>10.2.0.10]
            WEB2[Web Server 2<br/>10.2.0.11]
        end
        
        subgraph "App Subnet - 10.3.0.0/24"
            APP1[App Server 1<br/>10.3.0.10]
            APP2[App Server 2<br/>10.3.0.11]
        end
        
        subgraph "Data Subnet - 10.4.0.0/24"
            DB_M[DB Master<br/>10.4.0.10]
            DB_S[DB Slave<br/>10.4.0.11]
        end
        
        subgraph "Management Subnet - 10.5.0.0/24"
            ADMIN[Admin Console<br/>10.5.0.10]
            MON[Monitoring<br/>10.5.0.20]
        end
    end
    
    INT --> FW_DMZ
    VPN_GATE --> FW_DMZ
    
    FW_DMZ --> LB_DMZ
    LB_DMZ --> WEB1
    LB_DMZ --> WEB2
    
    WEB1 --> APP1
    WEB2 --> APP2
    
    APP1 --> DB_M
    APP2 --> DB_M
    APP1 --> DB_S
    
    DB_M -.Replication.-> DB_S
    
    ADMIN --> APP1
    ADMIN --> DB_M
    MON --> APP1
    MON --> DB_M
    
    style FW_DMZ fill:#ffcccc
    style DB_M fill:#ccffcc
```

---

## High Availability Architecture

### HA and Disaster Recovery

```mermaid
graph TB
    subgraph "Primary Data Center"
        subgraph "Active Site"
            LB_P[Load Balancer<br/>Active]
            WEB_P1[Web Server 1]
            WEB_P2[Web Server 2]
            APP_P1[App Server 1]
            APP_P2[App Server 2]
            DB_P[(Database Master)]
        end
    end
    
    subgraph "Secondary Data Center"
        subgraph "Standby Site"
            LB_S[Load Balancer<br/>Standby]
            WEB_S1[Web Server 1<br/>Ready]
            WEB_S2[Web Server 2<br/>Ready]
            APP_S1[App Server 1<br/>Ready]
            APP_S2[App Server 2<br/>Ready]
            DB_S[(Database Replica<br/>Standby)]
        end
    end
    
    subgraph "Backup Storage"
        BACKUP[(Offsite Backup<br/>Daily)]
    end
    
    subgraph "Global Traffic Manager"
        GTM[DNS/GTM<br/>Health Checks]
    end
    
    GTM -->|Primary Route| LB_P
    GTM -.Failover Route.-> LB_S
    
    LB_P --> WEB_P1
    LB_P --> WEB_P2
    WEB_P1 --> APP_P1
    WEB_P2 --> APP_P2
    APP_P1 --> DB_P
    APP_P2 --> DB_P
    
    DB_P -.Async Replication.-> DB_S
    DB_P -.Scheduled Backup.-> BACKUP
    
    LB_S --> WEB_S1
    LB_S --> WEB_S2
    WEB_S1 --> APP_S1
    WEB_S2 --> APP_S2
    APP_S1 --> DB_S
    APP_S2 --> DB_S
    
    style GTM fill:#ffffcc
    style LB_P fill:#ccffcc
    style LB_S fill:#ffcccc
    style BACKUP fill:#ccccff
```

---

## Migration Architecture

### Parallel Run Architecture (Current State)

```mermaid
graph TB
    subgraph "User Access"
        DESK_USERS[Desktop Users<br/>Legacy]
        WEB_USERS[Web Users<br/>Modern]
    end
    
    subgraph "Desktop Stack (Legacy)"
        JNLP[JNLP Launcher]
        SWING[Swing Application]
        DESK_TRANS[Desktop Transactions<br/>4,058 files]
    end
    
    subgraph "Web Stack (Modern)"
        BROWSER[Web Browser]
        ANGULAR[Angular App<br/>532 files]
        REST[REST APIs<br/>1,149 files]
        WEB_TRANS[Web Transactions<br/>4,906 files]
    end
    
    subgraph "Shared Infrastructure"
        DB[(Shared Database)]
        SHARED[Shared Components<br/>4 files]
    end
    
    subgraph "Migration Tools"
        SYNC[Data Sync Service]
        VALIDATOR[Parallel Validator<br/>Compare Results]
    end
    
    DESK_USERS --> JNLP
    JNLP --> SWING
    SWING --> DESK_TRANS
    
    WEB_USERS --> BROWSER
    BROWSER --> ANGULAR
    ANGULAR --> REST
    REST --> WEB_TRANS
    
    DESK_TRANS --> SHARED
    WEB_TRANS --> SHARED
    
    DESK_TRANS --> DB
    WEB_TRANS --> DB
    
    DESK_TRANS -.Monitor.-> VALIDATOR
    WEB_TRANS -.Monitor.-> VALIDATOR
    
    DB --> SYNC
    SYNC -.Validate.-> VALIDATOR
    
    style DESK_TRANS fill:#ffcccc
    style WEB_TRANS fill:#ccffcc
    style DB fill:#ffffcc
    style VALIDATOR fill:#ccccff
```

---

## Cross-References

### Related Documentation
- **Component Diagrams**: [../structural/component-diagrams.md](../structural/component-diagrams.md)
- **Sequence Diagrams**: [../behavioral/sequence-diagrams.md](../behavioral/sequence-diagrams.md)
- **System Overview**: [../../architecture/system-overview.md](../../architecture/system-overview.md)
- **Dependencies**: [../../architecture/dependencies.md](../../architecture/dependencies.md)

---

**Document Status**: ✅ Complete  
**Diagram Count**: 8 architecture diagrams  
**Format**: Mermaid (text-based, version-control friendly)

---

*Generated through static code analysis and architectural documentation*  
*Version: 1.0 | Last Updated: December 2024*
