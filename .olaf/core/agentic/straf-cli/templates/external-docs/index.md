# Entity Manager Documentation

## Overview

Entity Manager is a full-stack application designed to manage software components, packages, and their dependencies within an enterprise environment. The system provides a centralized platform for tracking component metadata, managing versioning, and ensuring dependency integrity across multiple deployment environments.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Angular UI<br/>Components & Views]
    end
    
    subgraph "Backend Layer"
        API[Express API<br/>REST Endpoints]
        Auth[JWT Auth<br/>Middleware]
        BL[Business Logic<br/>Services]
    end
    
    subgraph "Data Layer"
        DB[(MariaDB<br/>Main Database)]
        PromoDB[(Promotion DB<br/>Read-Only)]
        Cache[(Redis<br/>Cache)]
    end
    
    subgraph "External Services"
        BB[Bitbucket<br/>Code Repository]
    end
    
    UI -->|HTTP/REST| API
    API --> Auth
    Auth --> BL
    BL --> DB
    BL -.->|Query| PromoDB
    BL <-->|Cache| Cache
    BL -->|Integration| BB
    
    style UI fill:#1a1a1a,stroke:#fff,color:#fff
    style API fill:#2d2d2d,stroke:#fff,color:#fff
    style Auth fill:#2d2d2d,stroke:#fff,color:#fff
    style BL fill:#2d2d2d,stroke:#fff,color:#fff
    style DB fill:#1a1a1a,stroke:#fff,color:#fff
    style PromoDB fill:#1a1a1a,stroke:#fff,color:#fff
    style Cache fill:#2d2d2d,stroke:#fff,color:#fff
    style BB fill:#1a1a2d,stroke:#fff,color:#fff
```

## Key Features

- **Component Management**: Create, update, and delete software components with comprehensive metadata tracking
- **Package Dependency Tracking**: Maintain relationships between packages including input APIs and client dependencies
- **Version Control Integration**: Integration with Bitbucket for code management documentation
- **Historical Auditing**: Complete audit trail of all component and package modifications
- **Status Management**: Workflow-based status transitions with validation rules
- **Machine Type Associations**: Link components to specific machine types and deployment configurations
- **Circular Dependency Detection**: Automatic detection and reporting of circular dependencies
- **Redis Caching**: Performance optimization through intelligent caching strategies
- **Role-Based Access Control**: Read-only and read-write permission levels

### Typical User Workflow

```mermaid
sequenceDiagram
    actor User
    participant UI as Angular UI
    participant API as Express API
    participant Auth as JWT Auth
    participant Cache as Redis Cache
    participant DB as MariaDB
    
    User->>UI: Login
    UI->>API: POST /auth/login
    API->>Auth: Validate credentials
    Auth->>DB: Query user
    DB-->>Auth: User data
    Auth-->>API: JWT Token
    API-->>UI: Token + User info
    
    User->>UI: View Components
    UI->>API: GET /components
    API->>Cache: Check cache
    alt Cache Hit
        Cache-->>API: Cached data
    else Cache Miss
        API->>DB: Query components
        DB-->>API: Component data
        API->>Cache: Store in cache
    end
    API-->>UI: Component list
    
    User->>UI: Create Component
    UI->>API: POST /components
    API->>Auth: Verify token
    API->>DB: Insert component
    DB-->>API: Success
    API->>Cache: Invalidate cache
    API-->>UI: Created component
```

## Technology Stack

```mermaid
graph LR
    subgraph "Frontend"
        A[Angular 11.2.6]
        AM[Angular Material]
        AT[ngx-toastr]
    end
    
    subgraph "Backend"
        N[Node.js]
        E[Express.js]
        S[Sequelize ORM]
        J[JWT Auth]
        W[Winston Logger]
    end
    
    subgraph "Data & Cache"
        M[(MariaDB)]
        R[(Redis)]
    end
    
    subgraph "DevOps"
        D[Docker]
        K[Kubernetes]
        H[Helm]
        JE[Jenkins CI/CD]
    end
    
    A --> N
    E --> S
    S --> M
    J --> E
    E --> R
    
    style A fill:#1a1a1a,stroke:#fff,color:#fff
    style AM fill:#1a1a1a,stroke:#fff,color:#fff
    style AT fill:#1a1a1a,stroke:#fff,color:#fff
    style N fill:#2d2d2d,stroke:#fff,color:#fff
    style E fill:#2d2d2d,stroke:#fff,color:#fff
    style S fill:#2d2d2d,stroke:#fff,color:#fff
    style J fill:#2d2d2d,stroke:#fff,color:#fff
    style W fill:#2d2d2d,stroke:#fff,color:#fff
    style M fill:#1a1a1a,stroke:#fff,color:#fff
    style R fill:#1a1a1a,stroke:#fff,color:#fff
    style D fill:#1a1a2d,stroke:#fff,color:#fff
    style K fill:#1a1a2d,stroke:#fff,color:#fff
    style H fill:#1a1a2d,stroke:#fff,color:#fff
    style JE fill:#1a1a2d,stroke:#fff,color:#fff
```

### Backend
- **Runtime**: Node.js
- **Framework**: Express.js
- **ORM**: Sequelize (MariaDB dialect)
- **Authentication**: JWT-based token authentication
- **Logging**: Winston
- **Caching**: Redis
- **API Documentation**: Swagger/OpenAPI

### Frontend
- **Framework**: Angular 11.2.6
- **UI Components**: Angular Material
- **Notifications**: ngx-toastr
- **HTTP Client**: Angular HttpClient
- **Routing**: Angular Router

### Infrastructure
- **Database**: MariaDB
- **Container**: Docker
- **Orchestration**: Kubernetes (Helm charts)
- **CI/CD**: Jenkins

## Project Structure

```
entity-manager/
├── backend/              # Node.js/Express API server
│   ├── authentication/   # JWT authentication middleware
│   ├── config/          # Environment configuration
│   ├── controllers/     # Request handlers
│   ├── error-handlers/  # Error middleware
│   ├── logger/          # Winston logging setup
│   ├── middlewares/     # Express middleware
│   ├── orm/             # Sequelize models and setup
│   ├── routes/          # API route definitions
│   ├── services/        # Business logic layer
│   ├── utils/           # Utility functions
│   └── server.js        # Express app bootstrap
├── frontend/            # Angular application
│   └── src/
│       └── app/
│           ├── core/    # Core services and guards
│           ├── layout/  # Layout components
│           ├── modules/ # Feature modules
│           └── shared/  # Shared components
├── helm/                # Kubernetes deployment configs
├── ops/                 # Deployment CLI tools
└── docs/                # Technical documentation
```

## Getting Started

### Prerequisites
- Node.js (v14+)
- MariaDB (v10.4+)
- Redis (for production)
- Docker (optional, for local database)

### Environment Configuration

Create a `.env` file in the backend directory:

```bash
# JWT Configuration
SSPENTITY_JWT_SECRET=your_jwt_secret

# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_PORT=3306
DB_NAME=ssp_entities

# Promotion Database (read-only)
PROMOTIONDB_HOST=promotion_db_host
PROMOTIONDB_USER=promotion_user
PROMOTIONDB_PASSWORD=promotion_password
PROMOTIONDB_NAME=promotion_db

# Redis Configuration (production)
PROD_REDIS_HOST=redis_host
PROD_REDIS_PORT=6379
PROD_REDIS_PASSWORD=redis_password

# Bitbucket Integration
BITBUCKET_USER=your_bitbucket_user
BITBUCKET_PASSWORD=your_bitbucket_password

# Logging
LOG_LEVEL=info
LOG_FILE_PATH=logs-output/all-info.log
```

### Backend Setup

```bash
cd backend
npm install
npm run start-dev  # Development mode with hot reload
```

The API server will start on `http://localhost:3000`

### Frontend Setup

```bash
cd frontend
npm install
npm run start  # Development server
```

The Angular app will be available at `http://localhost:4200`

## API Documentation

Once the backend is running, Swagger documentation is available at:
- `http://localhost:3000/api-docs`

## Testing

### Backend Tests
```bash
cd backend
npm run test        # Run all tests
npm run test-dev    # Watch mode for test development
```

### Frontend Tests
```bash
cd frontend
npm run test        # Run unit tests via Karma
npm run test-dev    # Watch mode
ng e2e              # End-to-end tests via Protractor
```

## Deployment

```mermaid
graph TB
    subgraph "Kubernetes Cluster"
        subgraph "Application Pods"
            FE1[Frontend Pod 1<br/>Angular App]
            FE2[Frontend Pod 2<br/>Angular App]
            BE1[Backend Pod 1<br/>Node.js API]
            BE2[Backend Pod 2<br/>Node.js API]
        end
        
        subgraph "Data Services"
            Redis[Redis Cache<br/>Service]
        end
        
        LB[Load Balancer<br/>Service]
    end
    
    subgraph "External Services"
        DB[(MariaDB<br/>External)]
        BB[Bitbucket<br/>API]
    end
    
    Users[Users] -->|HTTPS| LB
    LB --> FE1
    LB --> FE2
    FE1 -->|API Calls| BE1
    FE2 -->|API Calls| BE2
    BE1 --> DB
    BE2 --> DB
    BE1 <--> Redis
    BE2 <--> Redis
    BE1 -.->|Git Info| BB
    BE2 -.->|Git Info| BB
    
    style Users fill:#1a1a2d,stroke:#fff,color:#fff
    style LB fill:#2d2d2d,stroke:#fff,color:#fff
    style FE1 fill:#1a1a1a,stroke:#fff,color:#fff
    style FE2 fill:#1a1a1a,stroke:#fff,color:#fff
    style BE1 fill:#2d2d2d,stroke:#fff,color:#fff
    style BE2 fill:#2d2d2d,stroke:#fff,color:#fff
    style DB fill:#1a1a1a,stroke:#fff,color:#fff
    style Redis fill:#1a1a1a,stroke:#fff,color:#fff
    style BB fill:#1a1a2d,stroke:#fff,color:#fff
```

Refer to the deployment section in the main README for detailed instructions on building Docker images and deploying to Kubernetes using Helm charts.

## Support and Contributing

For issues, feature requests, or contributions, please contact the development team or refer to the project's internal documentation portal.
