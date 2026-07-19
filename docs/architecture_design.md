# AI Stadium Operations Copilot - Production-Grade Architecture Design

This document details the production-ready architecture and directory organization for the **AI Stadium Operations Copilot** platform. It has been designed following the SOLID principles, DRY (Don't Repeat Yourself), KISS (Keep It Simple, Stupid), Separation of Concerns (SoC), and a Feature-First domain isolation model.

---

## 1. Root Folder Structure

The project utilizes a monorepo setup to align frontend, backend, database migrations, and configurations in a single version-controlled repository.

```
/ (Root)
├── .github/                   # CI/CD pipelines (GitHub Actions), lint/test workflows
├── backend/                   # FastAPI application
├── database/                  # Supabase PostgreSQL schemas, migrations, seeds
│   ├── migrations/            # SQL migration scripts
│   ├── seed/                  # Seed files for local development/testing
│   └── config.toml            # Supabase CLI configuration
├── docs/                      # Architectural designs, runbooks, and API specs
├── frontend/                  # Next.js 15 web application
├── .gitignore                 # Global gitignore file
├── pnpm-workspace.yaml        # Monorepo workspaces definition (if using pnpm)
└── package.json               # Root monorepo configuration & lint tasks
```

---

## 2. Frontend Folder Structure (Next.js 15, TS, Tailwind, shadcn/ui)

The frontend uses Next.js 15 (App Router) combined with a **Feature-First** architecture. Standard cross-cutting components and hooks are kept in global directories, while domain-specific assets are encapsulated in a `features/` directory.

```
frontend/
├── app/                       # Next.js App Router (Routing & Pages Layer)
│   ├── layout.tsx             # Global layout & Context Providers (Auth, Theme, QueryClient)
│   ├── page.tsx               # Main landing / unified dashboard landing page
│   ├── incidents/             # Incident management routes
│   │   ├── page.tsx           # Incident queue list page (RSC)
│   │   ├── [id]/
│   │   │   └── page.tsx       # Incident detail page
│   │   └── layout.tsx         # Incident sub-layout (e.g. incident navigation panel)
│   ├── globals.css            # Global CSS, Tailwind directives, and CSS variables
│   └── favicon.ico
├── components/                # Shared UI Components (Domain-Agnostic)
│   ├── ui/                    # atomic shadcn/ui design primitives (Button, Card, Input)
│   └── shared/                # Layout components (Navbar, Sidebar, GlobalModal)
├── features/                  # Domain/Feature-First Encapsulation
│   └── incident-intelligence/ # Self-contained Incident Intelligence module
│       ├── components/        # Feature-specific components (e.g., TriageCard, IncidentMap)
│       ├── hooks/             # Feature-specific custom hooks (e.g., useIncidentQuery)
│       ├── services/          # Incident specific API integrations (fetchIncidents, triageIncident)
│       ├── types/             # Feature specific TypeScript definitions (Incident, Alert)
│       └── utils/             # Helper utilities unique to Incident Intelligence
├── hooks/                     # Global reusable hooks (useAuth, useLocalStorage)
├── lib/                       # Third-party library initializations
│   ├── supabase.ts            # Supabase client instance configuration
│   └── query-client.ts        # TanStack Query Client configuration
├── services/                  # Global API services (HTTP client instances, global auth flow)
│   └── api-client.ts          # Axios wrapper configured with interceptors
├── types/                     # Global shared TypeScript schemas and models
├── utils/                     # Pure utility functions (formatting, date parsers, validators)
│   └── cn.ts                  # Tailwind class merge utility
├── next.config.ts             # Next.js configuration
├── tailwind.config.ts         # Tailwind CSS styling design system variables
├── tsconfig.json              # Strict compiler configs
└── package.json
```

---

## 3. Backend Folder Structure (FastAPI, Uvicorn, Python)

The backend is built with FastAPI. It maps clean architectural patterns to Python's ecosystem, isolating business domain logic from infrastructure details (like HTTP frameworks or database libraries).

```
backend/
├── app/
│   ├── api/                   # Interface Adapters (Web/HTTP Layer)
│   │   ├── v1/
│   │   │   ├── endpoints/     # Feature endpoint handlers (e.g., incidents.py, agents.py)
│   │   │   └── router.py      # Core V1 router mounting individual endpoints
│   │   └── deps.py            # Dependency injection definitions (Auth context, DB session)
│   ├── core/                  # Application Core Settings & Configuration
│   │   ├── config.py          # Pydantic BaseSettings environment loader
│   │   ├── security.py        # Token validation & security operations
│   │   └── exceptions.py      # Application-wide custom exception definitions
│   ├── domain/                # Enterprise Business Logic Layer (Entities)
│   │   └── models.py          # Database Entity definitions (SQLAlchemy / SQLModel)
│   ├── schemas/               # Application Schemas (DTO / Validation Layer)
│   │   ├── common.py          # Shared response schemas (pagination, base errors)
│   │   └── incident.py        # Pydantic validation schemas for incidents
│   ├── services/              # Application Business Rules Layer (Orchestration)
│   │   ├── base.py            # Common base service setup
│   │   ├── incident.py        # Orchestrates incident routing, triage workflow execution
│   │   └── ai_agent.py        # Connects business data to AI prompt execution
│   ├── repositories/          # Interface Adapters (Data Access Layer)
│   │   ├── base.py            # Generic base repository implementing standard CRUD operations
│   │   └── incident.py        # Database execution specific to Incident entity
│   ├── ai/                    # Dedicated AI Engines Layer
│   │   ├── client.py          # Google GenAI SDK (Gemini) client initializer
│   │   ├── schemas.py         # Gemini Structured Output Pydantic schemas
│   │   └── prompts/           # Parameterized raw prompt files
│   │       ├── triage.txt
│   │       └── response.txt
│   └── utils/                 # Cross-cutting utility helpers (logging setups, custom formatters)
│       └── logger.py          # Structured JSON logging initialization
├── tests/                     # Test Suites (Pytest)
├── main.py                    # Application Entrypoint (FastAPI app factory and middleware)
├── requirements.txt           # Python application dependencies
└── Dockerfile                 # Multi-stage production container setup
```

---

## 4. Responsibilities of Every Folder

### Root Level
- **`.github/`**: Houses DevOps automation scripts, such as GitHub Actions, to run automated testing, linting checks, and deploy components to staging or production environments.
- **`database/`**: Single source of truth for the database state. This ensures database versioning (migrations) is kept side-by-side with backend and frontend code to prevent drift.
- **`docs/`**: Holds developer documentation, architectural decisions records (ADRs), system runbooks, and api blueprints.

### Frontend
- **`frontend/app/`**: Standard Next.js route directory. Handles URL routing, Server Components initial data loading, and layouts.
- **`frontend/components/`**: Houses global, domain-agnostic UI elements. Sub-folder `ui/` hosts atomic building blocks generated by shadcn/ui.
- **`frontend/features/`**: The core domain layer. Features are siloed here to ensure developers can build, refactor, or delete a feature (e.g. incident triage) without mutating unrelated system nodes.
- **`frontend/lib/`**: Holds global configurations and singletons for third-party libraries (e.g., initializing Supabase client or configuring QueryClient caches).
- **`frontend/services/`**: Holds global, cross-cutting client network service objects, such as the base API Client wrapper that attaches authorization headers.
- **`frontend/types/`** & **`utils/`**: Standardizes shared TypeScript declarations and pure stateless helper functions.

### Backend
- **`backend/app/api/`**: The entry point for HTTP requests. Validates routing logic, extracts query parameters, handles request authentication, and returns HTTP-compliant answers.
- **`backend/app/core/`**: Houses security algorithms, global error registries, and runtime environment parsing definitions.
- **`backend/app/domain/`**: The core model definition. Contains database entity classes representing the system state mapping to physical PostgreSQL tables.
- **`backend/app/schemas/`**: Pydantic schemas validating input payloads (Request) and defining exact serialization templates (Response).
- **`backend/app/services/`**: Business logic engines. Contains services that query databases, invoke AI tasks, evaluate operational rules, and coordinates data transitions.
- **`backend/app/repositories/`**: Decouples the database access from services. Provides interface methods (e.g., `find_by_severity()`) to querying libraries.
- **`backend/app/ai/`**: Controls all interactions with Gemini 2.5 Flash, housing system prompts and enforcing output formatting structure models.

---

## 5. Extensibility & Future Features Directory Mapping

When expanding the application to support new features (e.g., *Crowd Density Analytics* or *Staff Allocation Optimization*), the architecture mandates strict containment rules:

```
├── frontend/
│   ├── app/
│   │   └── crowd-density/             # Route endpoint folder
│   │       └── page.tsx               # Main View Page
│   └── features/
│       └── crowd-density/             # Siloed Feature directory
│           ├── components/            # e.g., DensityHeatmap.tsx, CrowdChart.tsx
│           ├── hooks/                 # e.g., useCrowdData.ts
│           ├── services/              # API callers specific to crowd logic
│           └── types/                 # Crowd density interfaces
│
├── backend/
│   └── app/
│       ├── api/v1/endpoints/
│       │   └── crowd_density.py       # FastAPI routing endpoints
│       ├── schemas/
│       │   └── crowd_density.py       # Crowd density payload validator classes
│       ├── services/
│       │   └── crowd_density.py       # Core business logic / computation routines
│       ├── repositories/
│       │   └── crowd_density.py       # Custom database queries for sensor telemetry
│       └── ai/prompts/
│           └── crowd_prediction.txt   # Gemini prompt templates for anomaly forecasting
```

---

## 6. Dependency Flow

To maintain a clean separation of concerns, data and import dependencies must only flow in one direction.

### Frontend Dependency Flow
Next.js Routing nodes (`app/`) import feature components and hooks. Feature elements are forbidden from importing components from other features to prevent coupling. Both import from global atomic widgets (`components/ui`) and shared modules.

```mermaid
graph TD
    AppRoute["App Routes (app/*)"] --> FeatureComp["Feature Components (features/incident/*)"]
    FeatureComp --> FeatureHook["Feature Hooks & Services (features/incident/hooks/*)"]
    FeatureHook --> Libs["Shared Configs (lib/*, services/*)"]
    FeatureComp --> SharedUI["Shared UI Elements (components/shared/*)"]
    SharedUI --> AtomicUI["Atomic UI (components/ui/*)"]
```

### Backend Dependency Flow (Clean Architecture Layers)
Dependencies flow inward toward the domain layer. Infrastructure adapters (Routers, Databases) depend on services, which depend on domain configurations. Outer layers cannot be imported directly by inner layers.

```mermaid
graph TD
    Router["HTTP Routing (app/api/*)"] --> Service["Application Services (app/services/*)"]
    Service --> Repo["Data Access Repository (app/repositories/*)"]
    Service --> AIEngine["AI Orchestrator (app/ai/*)"]
    Repo --> DB["Supabase DB Interface"]
    AIEngine --> GeminiSDK["Google GenAI SDK"]
    Service --> DomainModel["Domain Models (app/domain/*)"]
```

---

## 7. Naming Conventions

Consistent naming rules ensure readability and predictability across the repository.

### Frontend Standards
- **Directory Names**: `kebab-case` (e.g., `incident-intelligence/`, `crowd-density/`).
- **React Components**: `PascalCase` (e.g., `IncidentList.tsx`, `TriagePanel.tsx`).
- **Hooks**: `camelCase` starting with `use` (e.g., `useIncidentQuery.ts`).
- **Services & Utils**: `camelCase` (e.g., `apiClient.ts`, `dateTime.ts`).
- **TypeScript Types/Interfaces**: `PascalCase` matching domain schemas (e.g., `IncidentSchema`, `TriageResult`).

### Backend Standards
- **Python Packages/Files**: `snake_case` (e.g., `incident_service.py`, `ai_agent.py`).
- **Classes**: `PascalCase` (e.g., `IncidentService`, `DatabaseRepository`).
- **Variables/Functions/Methods**: `snake_case` (e.g., `get_active_incidents()`, `triage_id`).
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `GEMINI_MAX_TOKENS`).
- **FastAPI Endpoint Paths**: Plural `kebab-case` nouns (e.g., `/api/v1/stadium-incidents/`).

### Database Standards
- **Table Names**: Plural `snake_case` (e.g., `incidents`, `stadium_sectors`).
- **Column Names**: Singular `snake_case` (e.g., `severity_level`, `created_at`).
- **Foreign Keys**: `singular_parent_table_id` (e.g., `reporter_id` referencing `users.id`).

---

## 8. Configuration Strategy

Configuring variables must be environment-driven and strictly validated at initialization time to avoid runtime crashes.

### Frontend Configuration (Zod + next.config)
Environment variables are parsed and validated utilizing a validation schema at startup.

```typescript
// Sample schema structure (frontend/lib/env.ts)
import { z } from "zod";

const envSchema = z.object({
  NEXT_PUBLIC_SUPABASE_URL: z.string().url(),
  NEXT_PUBLIC_SUPABASE_ANON_KEY: z.string().min(1),
  NEXT_PUBLIC_API_URL: z.string().url(),
  NODE_ENV: z.enum(["development", "production", "test"]),
});

export const env = envSchema.parse({
  NEXT_PUBLIC_SUPABASE_URL: process.env.NEXT_PUBLIC_SUPABASE_URL,
  NEXT_PUBLIC_SUPABASE_ANON_KEY: process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY,
  NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
  NODE_ENV: process.env.NODE_ENV,
});
```

### Backend Configuration (Pydantic Settings)
Config variables are parsed by Pydantic's `BaseSettings`. Type casting, validation checks, and default values are resolved at server boot.

```python
# Sample structure (backend/app/core/config.py)
from pydantic_settings import BaseSettings
from pydantic import HttpUrl

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI Stadium Operations Copilot"
    API_V1_STR: str = "/api/v1"
    
    SUPABASE_URL: HttpUrl
    SUPABASE_SERVICE_ROLE_KEY: str
    
    GEMINI_API_KEY: str
    GEMINI_MODEL_NAME: str = "gemini-2.5-flash"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

---

## 9. State Management Strategy

To ensure optimal performance, server-side caching is separated from local UI state.

```mermaid
flowchart TD
    subgraph Client State
        Zustand["Zustand Store<br>(UI toggles, filters, visual states)"]
    end
    subgraph Server Cache
        ReactQuery["TanStack Query Cache<br>(API fetches, paginated lists, mutations)"]
    end
    subgraph Server Data Loading
        RSC["React Server Components<br>(Initial static page render data)"]
    end
    
    RSC -->|Hydrates| ReactQuery
    ReactQuery -->|Provides data to| View["UI View Layer"]
    Zustand -->|Provides interaction state to| View
```

1. **Server Components (RSC)**: Fetch initial data on the server. Reduces client-side bundle size and improves Search Engine Optimization (SEO).
2. **Server State Cache (TanStack Query)**: Manages caching, query deduping, background refetching, and state mutations for API data.
3. **Global Client State (Zustand)**: A lightweight state engine used for simple, globally shared client properties (e.g., toggling sidebar navigation, active page filter configurations).
4. **Real-time State Sync**: Integrates Supabase real-time database listeners to trigger invalidation updates inside the TanStack Query cache.

---

## 10. API Layer Strategy

The client API layer acts as a standardized gatekeeper, routing requests and handling authentication transparently.

```typescript
// Sample API client setup blueprint (frontend/services/api-client.ts)
import axios from "axios";
import { env } from "@/lib/env";

export const apiClient = axios.create({
  baseURL: env.NEXT_PUBLIC_API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Axios Request Interceptor injection logic
apiClient.interceptors.request.use(async (config) => {
  // Retrieve Active Session Token via Supabase Auth
  const token = await getActiveSupabaseToken(); 
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => Promise.reject(error));
```

- **Feature Services**: Feature directories contain individual endpoint service methods (e.g., `features/incident-intelligence/services/incidentService.ts`) mapping payloads directly to typings.
- **Interceptors**: Catch 401 response errors to trigger automatic token refresh cycles via Supabase.

---

## 11. Component Organization

Component design adheres strictly to atomic modular layout rules.

| Category | Location | Responsibility | Example |
| :--- | :--- | :--- | :--- |
| **Atoms (UI Primitives)** | `components/ui/` | Standard design system layout utilities. Style-focused, logic-free, highly reusable. | `Button`, `Input`, `Dialog` |
| **Shared Molecules** | `components/shared/` | Cross-domain interface elements used across multiple layouts. | `SidebarNav`, `UserProfileDropdown` |
| **Feature Components** | `features/{domain}/components/` | Domain-specific widgets that bind API data and apply feature-specific business logic. | `IncidentTriageCard`, `LiveStreamViewer` |

---

## 12. Reusable Utilities

Utilities must remain **pure, side-effect-free, and stateless**. They do not maintain internal state or read/write external storage.

- **Frontend (`frontend/utils/`)**:
  - `cn.ts`: Classname utility combining `clsx` and `tailwind-merge` to resolve styling overrides.
  - `formatters.ts`: Date, time, and currency helpers (e.g. converting incident severity scores to color-coded badges).
  - `validators.ts`: Input parsing structures.
- **Backend (`backend/app/utils/`)**:
  - `datetime_utils.py`: Timestamp formatting matching stadium timezone offsets.
  - `string_utils.py`: Slug generators and query parsing tools.

---

## 13. AI Module Organization (Gemini 2.5 Flash Setup)

All AI features route through a dedicated module to ensure decoupling from standard HTTP request logic.

```
backend/app/ai/
├── client.py           # Configures and instantiates Google GenAI Client
├── schemas.py          # Pydantic schemas validating structured JSON outcomes
└── prompts/            # Raw text prompt storage templates
    ├── triage.txt      # Formats incoming incident alerts
    └── emergency.txt   # Generates immediate safety action plans
```

### Structured Output Configuration
FastAPI relies on Pydantic models to guarantee response structures from Gemini.

```python
# Sample structure (backend/app/ai/schemas.py)
from pydantic import BaseModel, Field
from typing import List

class IncidentAnalysis(BaseModel):
    category: str = Field(description="Categorized incident (e.g., FIRE, Crowd Density, Medical)")
    severity_score: int = Field(description="Severity rating from 1 (low) to 10 (critical)")
    suggested_action_steps: List[str] = Field(description="Ordered list of responder actions")
    requires_evacuation: bool = Field(description="True if immediate crowd evacuation is recommended")
```

### AI Orchestration flow
1. **Service Layer** loads raw prompt templates from `ai/prompts/` and formats variables.
2. The prompt and input data are passed to the Gemini Client with the configured response schema.
3. The Gemini model returns a response validating against the schema, which is parsed by the service layer.

---

## 14. Database Layer Organization (Supabase PostgreSQL)

Supabase PostgreSQL is utilized as the persistent storage engine, leveraging Row-Level Security (RLS) and the repository design pattern.

### Row-Level Security (RLS) Policies
Database security is enforced at the database level using RLS policies. This ensures that even if application logic fails, data access is locked down based on user claims.

```sql
-- Example RLS Policy
ALTER TABLE incidents ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Stadium operators can manage all local incidents" 
ON incidents 
FOR ALL 
TO authenticated
USING (auth.jwt() ->> 'role' = 'operator')
WITH CHECK (auth.jwt() ->> 'role' = 'operator');
```

### Repository Pattern (FastAPI)
Repositories act as an abstraction layer over database sessions, decoupling operations from SQL constructs.

```mermaid
graph LR
    Service["Service Layer"] -->|Calls method| Repo["IncidentRepository"]
    Repo -->|Executes query| Session["Database Session (SQLAlchemy/Postgres)"]
```

- **Supabase CLI Integration**: SQL migrations are stored under `/database/migrations/` and applied sequentially via `supabase db push`.

---

## 15. Error Handling Architecture

Robust error boundary layers handle runtime exceptions gracefully.

### Frontend Strategy
- **Global Error Page (`app/error.tsx`)**: Catch unexpected component failures and show a user-friendly fallback screen with an option to retry.
- **Route-level Boundaries**: Isolate UI crashes to specific components (e.g., a map error won't crash the sidebar menu).
- **API Error Interceptor**: Formats network issues into readable notifications:

```typescript
// sample interceptor middleware mapping
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || "An unexpected system error occurred.";
    toast.error(`Operation Failed: ${message}`);
    return Promise.reject(error);
  }
);
```

### Backend Strategy
- **Custom App Exceptions (`app/core/exceptions.py`)**: Define granular, domain-specific application errors (e.g. `IncidentNotFoundException`).
- **Global Middleware Handlers**: Capture app exceptions and map them to HTTP status codes.

```python
# Sample exception registration (backend/app/main.py)
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.exceptions import IncidentNotFoundException

app = FastAPI()

@app.exception_handler(IncidentNotFoundException)
async def incident_not_found_handler(request: Request, exc: IncidentNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc), "code": "INCIDENT_NOT_FOUND"},
    )
```

---

## 16. Logging & Observability Architecture

Logging operations use a structured JSON format to enable querying and aggregation.

```json
{
  "timestamp": "2026-07-19T14:10:00Z",
  "level": "INFO",
  "message": "Incident classified by AI engine",
  "correlation_id": "8a7fbc1d-2394-4d8b-9d41-e1234a5d89b3",
  "incident_id": "456",
  "severity": 8,
  "execution_ms": 342
}
```

- **Correlation ID Middleware**: A middleware assigns a unique `x-correlation-id` to every request. This ID is passed to all logs generated within the request lifecycle.
- **Structured Loggers**: Standard standard streams (stdout) output clean JSON logs using `structlog` or `loguru` to simplify ingestion by log management platforms.
- **Frontend Telemetry**: Collects frontend client errors and sends them to monitoring agents (e.g., Sentry) to trace errors across the network.

---

## 17. Scalability & Performance Decisions

### AI Request Congestion Management
- **Background Workers**: Heavy processing tasks—such as processing multimodal video feeds via Gemini or generating multi-step response guides—are processed asynchronously using a queue manager (e.g., `Celery` or `arq`).
- **Rate-Limiting Middleware**: Limits API access at the FastAPI route level using token-bucket rate limits to prevent API exhaustion.

### Connection Pooling
- **Supabase Pooling**: The frontend client and backend FastAPI application connect to the database via Supabase's transaction pooler (port `6543`) to prevent socket exhaustion during high-concurrency stadium events.

### Spatial Data Optimization
- **Vector Search Cache**: For RAG search and looking up historical incidents, similarity searches are optimized with HNSW indexes in the `pgvector` extension.

### Monorepo Tooling
- **Turborepo Integration**: Speeds up build and test pipelines by caching tasks and sharing compilation artifacts across the monorepo.
