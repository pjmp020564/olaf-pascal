# {{PROJECT_NAME}}

**INSTRUCTIONS**: Extract ALL information from actual code files. Follow example formats exactly.

**CRITICAL DIAGRAM RULES**:
- DO NOT add theme configuration (%%{init: {...}}%%) to any Mermaid diagram
- DO NOT add custom colors, styling, or themeVariables
- Use ONLY default Mermaid syntax without any styling directives
- Keep all diagrams simple, clean, and readable with default black-on-white appearance

Generate visual diagrams to illustrate:
- High-level system architecture
- Component relationships
- Data flow overview
- Deployment topology
Use clean, simple Mermaid diagrams with black-on-white styling (NO dark colors).

## Overview

{{PROJECT_DESCRIPTION}}

**Key Technologies**: {{MAIN_TECHNOLOGIES}}

**EXAMPLE - Project Description**:
"Entity Manager is a full-stack application for managing software components and their package dependencies. Built with Angular frontend and Express.js backend, it provides a centralized system for tracking component metadata, status workflows, and historical changes across development environments."

### System Architecture Overview

**Generate a high-level system architecture diagram**:

```mermaid
graph TB
    subgraph "Client"
        A[Web Browser]
    end
    
    subgraph "Frontend"
        B[Angular App]
    end
    
    subgraph "Backend"
        C[Express API]
        D[Business Services]
    end
    
    subgraph "Data Layer"
        E[(Database)]
        F[(Cache)]
    end
    
    A -->|HTTPS| B
    B -->|REST API| C
    C --> D
    D --> E
    D --> F
```

## Key Features

{{FEATURE_LIST}}

**EXAMPLE - Feature List**:
- **Component Management**: Create, update, and track software components with metadata (Source: component.controller.js)
- **Package Dependency Tracking**: Manage dependencies between packages and components (Source: package.service.js)
- **Status Workflow**: Track component lifecycle through Draft → Review → Approved states (Source: status.controller.js)
- **Historical Audit**: Complete audit trail of all changes with timestamps and user attribution (Source: history.service.js)
- **Search & Filtering**: Advanced search with multiple filter criteria (Source: search.controller.js)
- **Caching Layer**: Redis-based caching for performance optimization (Source: cache.controller.js)

## Technology Stack

### Technology Stack Diagram

**Generate a diagram showing the technology stack layers**:

```mermaid
graph TD
    subgraph "Frontend Layer"
        A[Angular]
        B[TypeScript]
        C[RxJS]
    end
    
    subgraph "Backend Layer"
        D[Express.js]
        E[Node.js]
    end
    
    subgraph "Data Layer"
        F[Sequelize ORM]
        G[(MariaDB)]
        H[(Redis)]
    end
    
    subgraph "DevOps"
        I[Docker]
        J[Kubernetes]
        K[Helm]
    end
    
    A --> D
    D --> F
    F --> G
    D --> H
    I --> J
    J --> K
```

### Backend
{{BACKEND_STACK}}

**EXAMPLE FORMAT**:
- **Express.js 4.17.1** - Web framework
- **Sequelize 6.3.5** - ORM for MySQL/MariaDB
- **Winston 3.3.3** - Structured logging
- **Redis 3.1.2** - Caching layer
- **JWT** - Authentication tokens

### Frontend
{{FRONTEND_STACK}}

**EXAMPLE FORMAT**:
- **Angular 12.2.0** - Frontend framework
- **Angular Material** - UI component library
- **RxJS 6.6.0** - Reactive programming
- **TypeScript 4.3.5** - Type-safe development

### Database
{{DATABASE_STACK}}

**EXAMPLE FORMAT**:
- **MariaDB 10.5** - Primary database (SSP Entities)
- **MariaDB 10.5** - Secondary database (Promotion DB)
- **Redis 6.2** - In-memory cache

### Testing & Quality
{{TESTING_STACK}}

**EXAMPLE FORMAT**:
- **Jest 27.0.6** - Unit testing framework
- **Supertest 6.1.3** - API integration testing
- **ESLint 7.32.0** - Code linting
- **Prettier 2.3.2** - Code formatting

### DevOps & Deployment
{{DEVOPS_STACK}}

**EXAMPLE FORMAT**:
- **Docker** - Containerization
- **Kubernetes** - Container orchestration
- **Helm** - Kubernetes package manager
- **Jenkins** - CI/CD pipeline

## Project Structure

### Module Relationships

**Generate a diagram showing module/component relationships**:

```mermaid
graph TD
    A[Main Application] --> B[Backend Module]
    A --> C[Frontend Module]
    B --> D[Controllers]
    B --> E[Services]
    B --> F[Models]
    C --> G[Components]
    C --> H[Services]
    C --> I[Routing]
    D --> E
    E --> F
    G --> H
```

```
{{PROJECT_STRUCTURE}}
```

{{STRUCTURE_EXPLANATION}}

**EXAMPLE - Project Structure**:
```
entity-manager/
├── backend/               # Express.js API server
│   ├── controllers/       # Route handlers and business logic
│   ├── services/          # Business services layer
│   ├── models/            # Sequelize database models
│   ├── config/            # Configuration files
│   ├── middleware/        # Custom middleware (auth, logging)
│   ├── exceptions/        # Custom error classes
│   └── server.js          # Application entry point
├── frontend/              # Angular application
│   ├── src/
│   │   ├── app/           # Application components
│   │   ├── assets/        # Static assets
│   │   └── environments/  # Environment configs
│   └── package.json
├── config/                # Environment configurations
├── scripts/               # Deployment and utility scripts
└── package.json           # Dependencies and scripts
```

**Directory Purposes**:
- **backend/controllers/**: Handle HTTP requests, validate input, call services
- **backend/services/**: Implement business logic, interact with database
- **backend/models/**: Define database schema and relationships
- **frontend/src/app/**: Angular components, services, and routing
- **config/**: Environment-specific settings (dev, staging, prod)

## Getting Started

### Quick Start Flow

**Generate a diagram showing the quick start process**:

```mermaid
graph LR
    A[Clone Repo] --> B[Install Dependencies]
    B --> C[Configure Environment]
    C --> D[Start Database]
    D --> E[Run Application]
    E --> F[Access UI]
```

### Prerequisites

{{PREREQUISITES}}

**EXAMPLE FORMAT**:
- **Node.js** 14.x or higher
- **npm** 6.x or higher
- **MariaDB** 10.5 or higher
- **Redis** 6.x or higher
- **Git** for version control

### Installation

{{INSTALLATION_STEPS}}

**EXAMPLE FORMAT**:
1. Clone the repository:
```bash
git clone https://github.com/org/entity-manager.git
cd entity-manager
```

2. Install backend dependencies:
```bash
cd backend
npm install
```

3. Install frontend dependencies:
```bash
cd ../frontend
npm install
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

### Configuration

{{CONFIGURATION_STEPS}}

**EXAMPLE FORMAT**:
Create `.env` file in the backend directory:
```env
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_NAME=ssp_entities
DB_USER=your_user
DB_PASSWORD=your_password

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379

# JWT Configuration
JWT_SECRET=your_secret_key
JWT_EXPIRATION=24h

# Application
NODE_ENV=development
PORT=3000
```

### Running the Application

{{RUN_COMMANDS}}

**EXAMPLE FORMAT**:

**Development Mode**:
```bash
# Start backend (with hot reload)
cd backend
npm run dev

# Start frontend (in separate terminal)
cd frontend
npm start
```

**Production Mode**:
```bash
# Build and start
npm run build
npm start
```

Access the application:
- Frontend: http://localhost:4200
- Backend API: http://localhost:3000/api

## API Documentation

{{API_DOCUMENTATION_REFERENCE}}

**EXAMPLE - API Documentation Reference**:
Once the backend is running, Swagger documentation is available at:
- `http://localhost:3000/api-docs`

The Swagger UI provides:
- Interactive API testing
- Request/response schemas
- Authentication details
- Example requests and responses

## Testing

{{TESTING_COMMANDS}}

**EXAMPLE - Testing Commands**:

**Backend Tests**:
```bash
cd backend
npm run test        # Run all tests
npm run test-dev    # Watch mode for test development
npm run coverage    # Generate coverage report
```

**Frontend Tests**:
```bash
cd frontend
npm run test        # Run unit tests via Karma
npm run test-dev    # Watch mode
ng e2e              # End-to-end tests via Protractor
```

**Test Output Example**:
```
PASS  tests/component.service.test.js
  Component Service
    ✓ should create a new component (45ms)
    ✓ should validate duplicate names (23ms)
    ✓ should handle invalid owner (18ms)

Test Suites: 12 passed, 12 total
Tests:       87 passed, 87 total
Coverage:    82.5% statements, 78.3% branches
```

## Deployment

{{DEPLOYMENT_INSTRUCTIONS}}

### Deployment Architecture

**Generate a diagram showing the deployment topology**:

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[Ingress/Load Balancer]
    end
    
    subgraph "Application Tier"
        APP1[App Instance 1]
        APP2[App Instance 2]
        APP3[App Instance 3]
    end
    
    subgraph "Data Tier"
        DB[(Primary DB)]
        DBR[(Read Replica)]
        CACHE[(Redis Cluster)]
    end
    
    LB --> APP1
    LB --> APP2
    LB --> APP3
    
    APP1 --> DB
    APP2 --> DB
    APP3 --> DB
    
    APP1 --> DBR
    APP2 --> DBR
    APP3 --> DBR
    
    APP1 --> CACHE
    APP2 --> CACHE
    APP3 --> CACHE
```

**EXAMPLE - Deployment Instructions**:

**Docker Deployment**:
```bash
# Build Docker image
docker build -t entity-manager:latest .

# Run container
docker run -d \
  -p 3000:3000 \
  -e DB_HOST=db.company.com \
  -e DB_PASSWORD=secret \
  --name entity-manager \
  entity-manager:latest
```

**Kubernetes/Helm Deployment**:
```bash
# Install with Helm
helm install entity-manager ./helm \
  --set database.host=db.company.com \
  --set database.password=secret \
  --namespace production

# Upgrade existing deployment
helm upgrade entity-manager ./helm \
  --namespace production
```

**Build Steps**:
1. Build frontend: `cd frontend && npm run build`
2. Build Docker image: `docker build -t entity-manager .`
3. Push to registry: `docker push registry.company.com/entity-manager:latest`
4. Deploy to Kubernetes: `kubectl apply -f k8s/`

Refer to the `helm/` directory for detailed Kubernetes deployment configurations and the `ops/` directory for deployment CLI tools.

## Support and Contributing

{{SUPPORT_INFO}}

---
*Generated from source code analysis*
