# DevPilot AI - Complete Architecture & Engineering Notes

---

## Steps 1 & 2: Monorepo Setup, Docker Baseline & FastAPI Core Engine

Steps 1 and 2 established a resilient, reproducible foundation so that developers can clone the repository and spin up a complete local environment in seconds, while enforcing Clean Architecture on the backend.

```text
devpilot-ai/
├── apps/
│   ├── api/     <-- FastAPI Backend (Clean Architecture)
│   └── web/     <-- Angular Frontend Workspace
├── docker/      <-- Custom DB / Redis initialization blueprints
└── docker-compose.yml
```

### 1. Light Monorepo Layout (`apps/api`, `apps/web`)
* **What it is:** A single Git repository containing both frontend Angular code and backend FastAPI code inside an `apps/` directory.
* **Why we built it this way:** Polyrepos waste hours coordinating pull requests across frontend and backend. A monorepo lets you modify API schemas and Angular services in a single atomic Git commit.
* **Why "Light"?:** Avoids heavy monorepo managers (like Nx or Turborepo) that introduce heavy build tools and slow `node_modules` overhead. A simple folder structure gives unified commits while letting Python and Angular use native tools (`uvicorn` and `ng`).

---

### 2. Containerized PostgreSQL 16 & Redis 7 (`docker-compose.yml`)
* **What it is:** Declarative blueprints pulling official PostgreSQL and Redis Docker images running in isolated containers.
* **Why we built it this way:** Eliminates "works on my machine" issues. Every developer runs the exact same database engine version, network ports, and environment variables.

#### The Tools
* **PostgreSQL 16:** Primary relational database storing persistent structured data (Users, Workspaces, Projects).
* **Redis 7:** In-memory data store used as a fast health ping target and session cache, and later as a task broker for background jobs.
* **Healthchecks (`pg_isready`, `redis-cli ping`):** Docker Compose continuously pings these services inside the container to report health status accurately.

---

### 3. Architecture Decision Record (ADR 0001)
* **What it is:** A document (`docs/adr/0001-monorepo-and-clean-architecture.md`) recording why a monorepo and Clean Architecture were chosen.
* **Why we built it this way:** Records engineering decisions permanently so future hires understand critical design choices.

---

### 4. FastAPI Core Engine & Clean Architecture (Onion Architecture)

```text
       ┌─────────────────────────────────────────┐
       │   API / Presentation Layer (FastAPI)    │
       └────────────────────┬────────────────────┘
                            │
       ┌────────────────────▼────────────────────┐
       │   Application Layer (Use-Cases, DTOs)   │
       └────────────────────┬────────────────────┘
                            │
       ┌────────────────────▼────────────────────┐
       │    Domain Layer (Pure Business Rules)   │
       └────────────────────▲────────────────────┘
                            │
       ┌────────────────────┴────────────────────┐
       │ Infrastructure Layer (SQLAlchemy, Redis)│
       └─────────────────────────────────────────┘
```

#### Layer Breakdown (`apps/api/src/`)
1. **Core Layer (`src/core/`):** Global, domain-agnostic setup. Configured using `pydantic-settings` in `config.py` to parse, validate, and type environment variables on boot.
2. **Domain Layer (`src/domain/`):** Contains pure business logic, domain exceptions (`DomainException`), and repository interfaces (`IHealthRepository`). Zero external framework dependencies.
3. **Application Layer (`src/application/`):** Orchestrates workflows and formats contracts via DTOs (`HealthReportDTO`, `StandardAPIResponse`) and services (`HealthService`).
4. **Infrastructure Layer (`src/infrastructure/`):** Physical implementations containing raw database queries (`session.py`, `HealthRepository`). Inherits from interfaces defined in Domain.
5. **API / Presentation Layer (`src/api/`):** Translates HTTP requests into Application service calls. Controllers are kept thin via FastAPI dependency injection (`Depends`).

---

### 5. Async Database Engine & Response Envelopes
* **Async SQLAlchemy 2.0 + `asyncpg`:** Non-blocking relational database driver utilizing Python's `asyncio` event loop and `greenlet` micro-threads to handle high concurrency.
* **Standard API Response Envelopes (`StandardAPIResponse[T]`):** Standardizes JSON payloads:
  ```json
  {
    "success": true,
    "data": { ... },
    "error": null
  }
  ```
* **Centralized `DomainException` Middleware:** Intercepts domain errors (`ServiceUnavailableException`) at the boundary and maps them to RFC-compliant HTTP status codes.
* **Infrastructure Health Probe (`GET /api/v1/health`):** Verifies dependent service health by executing `"SELECT 1"` on PostgreSQL and `"PING"` on Redis.

---
---

## Stage 3 & 4: Database Migrations, User Auth & Multi-Tenant Security Engine

Stages 3 and 4 introduced persistent database schema migrations using Alembic, user identity management, password hashing, and multi-tenant security using JWTs and native PostgreSQL ENUMs.

```text
┌────────────────────────────────────────────────────────────────────────┐
│                          FastAPI Security Gate                         │
│                                                                        │
│   POST /auth/login ──────► Verify Bcrypt Hash ──► Generate Access/     │
│                                                  Refresh JWT Tokens    │
│                                                                        │
│   GET /auth/me    ──────► HTTPBearer Check   ──► Decode Sub UUID     │
│                           (Authorization Header)  ──► Fetch User & WS  │
└────────────────────────────────────────────────────────────────────────┘
```

---

### 1. Database Migrations with Alembic & Async Engine
* **What it is:** Version-controlled database schema management using Alembic configured for asynchronous database execution via `asyncpg`.
* **Why we built it this way:** Alembic tracks every database change as Python revision files in `alembic/versions/`, making schema evolution deterministic and rollback-safe.
* **Async Pipeline (`env.py`):** Configured with `async_engine_from_config` and `asyncio.run()`, allowing Alembic to inspect `Base.metadata` asynchronously.

---

### 2. Native PostgreSQL ENUMs & Relational Schema Design

```text
    ┌──────────────────┐               ┌───────────────────────┐
    │    UserModel     │1             *│    WorkspaceModel     │
    ├──────────────────┤───────────────├───────────────────────┤
    │ id (UUID)        │               │ id (UUID)             │
    │ email (Unique)   │               │ owner_id (FK->User)   │
    │ hashed_password  │               │ slug (Unique Index)   │
    └─────────┬────────┘               └───────────┬───────────┘
              │                                    │
             1│                                   1│
              │   ┌────────────────────────────┐   │
              └───┤    WorkspaceMemberModel    ├───┘
                 *├────────────────────────────┤*
                  │ id (UUID)                  │
                  │ user_id (FK->User)         │
                  │ workspace_id (FK->WS)      │
                  │ role (workspace_role ENUM) │
                  └────────────────────────────┘
```

#### Schema Specifications
* **`UserModel` (`users` table):** Stores user credentials. Email addresses are indexed for $O(1)$ login lookups.
* **`WorkspaceModel` (`workspaces` table):** Multi-tenant boundaries utilizing URL-safe `slug` fields.
* **`WorkspaceMemberModel` (`workspace_members` table):** Junction table linking users to workspaces with role-based authorization (`owner`, `admin`, `member`).
* **Native ENUM (`workspace_role`):** Uses `SQLEnum(WorkspaceRole, name="workspace_role")` so PostgreSQL natively validates role strings at the database driver level.

---

### 3. Password Security & Dual JWT Token Architecture
* **Direct Bcrypt Hashing:** Replaced legacy contexts with direct native `bcrypt` calls (`bcrypt.hashpw` / `bcrypt.checkpw`) for Python 3.14 runtime compatibility.
* **Access Tokens (Short-Lived):** Expire in 30 minutes. Sent via `Authorization: Bearer <token>` headers.
* **Refresh Tokens (Long-Lived):** Expire in 7 days. Used exclusively at `POST /auth/refresh` to issue new access tokens.
* **Explicit UUID v4 Primary Keys:** Replaced auto-incrementing integers with `uuid.uuid4()` across all tables to prevent primary key enumeration attacks.

---

### 4. Custom Error Handling & Swagger UI Security (`HTTPBearer`)
* **Swagger Authorization:** Configured `HTTPBearer()` dependency so developers can test protected routes in Swagger UI by entering raw JWT tokens directly.
* **Domain Exception Interception:** Unhandled auth exceptions (e.g., duplicate registration emails) return clean JSON envelopes rather than raw Python stack traces.

---
---

## Stage 5: Reactive Angular 18 Standalone Application & Auth Integration

Stage 5 established the client application under `apps/web/`, using Angular 18's Standalone paradigm, reactive Signals, functional HTTP interceptors, and Tailwind CSS.

```text
  ┌──────────────────────────────────────────────────────────────────┐
  │                   Angular 18 Client Runtime                      │
  │                                                                  │
  │   Login/Register View ──► AuthService (Signals State)           │
  │                                │                                 │
  │                                ▼                                 │
  │                      authInterceptor Pipeline                    │
  │                                │                                 │
  │                                ▼ (Attaches Authorization Header) │
  │                      FastAPI Backend Endpoint                    │
  └──────────────────────────────────────────────────────────────────┘
```

---

### 1. Modern Standalone Architecture & Signal State Engine
* **No `NgModule` Overhead:** Standalone components directly declare dependencies in `imports: [CommonModule, FormsModule]`, reducing bundle size and streamlining tree-shaking.
* **Reactive Auth State (`AuthService`):**
  ```typescript
  currentUser = signal<User null |>(null);
  isAuthenticated = computed(() => !!this.currentUser());
  ```
  Updating `currentUser` causes Angular to update only the specific DOM nodes bound to that state.

---

### 2. Functional HTTP Interceptor & Route Guards
* **`authInterceptor` (`HttpInterceptorFn`):** Centralized interceptor checking for stored access tokens and automatically cloning outgoing HTTP requests with the `Authorization` header.
* **`authGuard` (`CanActivateFn`):** Functional route guard protecting routes like `/dashboard` by evaluating `authService.isAuthenticated()` and redirecting unauthorized visits to `/auth/login`.
* **API Envelope Alignment:** Client TypeScript interfaces mirror the backend `StandardAPIResponse` format for end-to-end type safety.

---
---

## Stage 6: Multi-Tenant Workspace Engine & Glassmorphic Dashboard

Stage 6 introduced full multi-tenant workspace management, active workspace switching, and a dark-mode glassmorphic dashboard interface.

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        Dashboard Shell Layout                          │
│                                                                        │
│   ┌────────────────────┬───────────────────────────────────────────┐   │
│   │ Sidebar            │ Top Navbar                                │   │
│   │ ┌────────────────┐ │ Active Workspace: [ Mobile App Dev ▼ ]     │   │
│   │ │ Workspace      │ ├───────────────────────────────────────────┤   │
│   │ │ Switcher  ▼    │ │ Main Content Area                         │   │
│   │ └────────────────┘ │ ┌───────────────────────────────────────┐ │   │
│   │ • Dashboard        │ │ Glassmorphic Workspace Status Card    │ │   │
│   │ • AI Engine        │ │ • Account: Authenticated               │ │   │
│   │ • Settings         │ │ • Active Slug: mobile-app-dev-a1b2    │ │   │
│   │                    │ └───────────────────────────────────────┘ │   │
│   │ [User Profile]     │                                           │   │
│   └────────────────────┴───────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

---

### 1. Multi-Tenant Backend Workspace Service
* **Workspace Isolation:** `WorkspaceService` and `WorkspaceRepository` manage workspace listings, ownership assignments, and tenant boundaries.
* **Automated Slug Generation:** For a workspace named `"Mobile App Dev"`, the service generates a unique, URL-safe slug:
  $$\text{slug} = \text{"mobile-app-dev"} + \text{"-"} + \text{uuid4()[:4]}$$

---

### 2. Reactive Client Workspace State & Glassmorphic UI
* **State Signals:** `WorkspaceService` holds `workspaces` (array of joined workspaces) and `activeWorkspace` (currently selected tenant context).
* **Glassmorphic Styling:** `styles.css` uses Tailwind backdrop blurs, subtle borders, and glow effects:
  ```css
  .glass-panel {
    background: rgba(30, 41, 59, 0.7);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.08);
  }
  .glow-indigo {
    box-shadow: 0 0 25px -5px rgba(99, 102, 241, 0.25);
  }
  ```
* **Workspace Switcher:** Sidebar dropdown allowing developers to switch context or trigger a modal to create new workspaces without full page refreshes.

---
---

## Stage 7: Real-Time SSE AI Streaming Engine & Terminal Prompt Workspace

Stage 7 delivered the core AI code generation engine, enabling real-time token streaming from FastAPI to Angular via Server-Sent Events (SSE) and HTTP stream readers.

```text
FastAPI AIService (Async Generator)
       │
       │ Yields text tokens chunk-by-chunk (Transfer-Encoding: chunked)
       ▼
HTTP Streaming Response (POST /api/v1/ai/generate)
       │
       ▼
Angular AiService (ReadableStreamReader + TextDecoder)
       │
       │ Emits chunks asynchronously
       ▼
AiPromptComponent (Signal Buffer)
       │
       ▼
Terminal UI (Real-time token rendering with pulsing cursor)
```

---

### 1. FastAPI Streaming Response & Browser Stream Reader
* **FastAPI `StreamingResponse`:** `POST /api/v1/ai/generate` uses Python async generators (`AsyncGenerator[str, None]`) to yield text tokens as they are produced, achieving initial token latency under **50ms**.
* **Browser Stream Reader (`fetch` + `ReadableStreamReader`):** Bypasses standard buffering in favor of direct stream decoding:
  ```typescript
  async *streamPrompt(prompt: string, context: string = ""): AsyncGenerator<string, void, unknown> {
    const response = await fetch(`${environment.apiUrl}/ai/generate`, { ... });
    const reader = response.body!.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      yield decoder.decode(value, { stream: true });
    }
  }
  ```

---

### 2. Interactive Terminal UI (`AiPromptComponent`)
* **Terminal Display:** Displays streaming code generation live with an active blinking cursor indicator.
* **Signal Text Buffer:** Uses Angular Signals (`generatedCode = signal('')`) to handle rapid DOM text appends.
* **Clipboard Integration:** Provides a quick copy action via `navigator.clipboard.writeText()`.

---
---

## Summary Matrix of Completed Architecture

| Stage | Domain / Focus | Key Technologies | Architectural Outcome |
|---|---|---|---|
| **Steps 1–2** | Monorepo Setup & Health System | FastAPI, PostgreSQL, Redis, Docker Compose | Clean Architecture layers, Async Engine, Global Exception Handler |
| **Stage 3–4** | Database Migrations & JWT Auth | Alembic, Bcrypt, PyJWT, Native PostgreSQL ENUMs | Persistent migrations, dual access/refresh JWT tokens, UUID keys |
| **Stage 5** | Standalone Angular Application | Angular 18, Signals, Tailwind CSS | Reactive client runtime, functional HTTP auth interceptor & guards |
| **Stage 6** | Multi-Tenant Workspaces | FastAPI Services, Glassmorphic UI | Tenant data boundary, workspace slug generator, dynamic UI switcher |
| **Stage 7** | Streaming AI Engine | FastAPI `StreamingResponse`, SSE, Web Streams API | Low-latency token streaming, real-time code generation playground |