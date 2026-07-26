# Step 1: Monorepo Setup & Docker Baseline

Step 1 was all about building a resilient, reproducible foundation so that anyone on the team can clone the repository and spin up a complete local cloud in under 60 seconds.

```text
devpilot-ai/
├── apps/
│   ├── api/     <-- FastAPI Backend (Clean Architecture)
│   └── web/     <-- Angular Frontend Workspace
├── docker/      <-- Custom DB / Redis initialization blueprints
└── docker-compose.yml
```

### 1. Light Monorepo Layout (`apps/api`, `apps/web`)

* **What it is:** A single Git repository containing both our frontend Angular code and backend FastAPI code inside an `apps/` directory.
* **Why we built it this way:** Early-stage startups that use separate repos (polyrepo) waste hours coordinating pull requests across frontend and backend. A monorepo lets you modify API schemas and Angular services in a single atomic Git commit.
* **Why "Light"?:** We avoided heavy monorepo managers (like Nx or Turborepo) for now. They introduce heavy build tools and slow `node_modules` overhead. A simple folder structure gives us unified commits while letting Python and Angular use their native tools (`uvicorn` and `ng`).

---

### 2. Containerized PostgreSQL 16 & Redis 7 (`docker-compose.yml`)

* **What it is:** Declarative blueprints that pull official PostgreSQL and Redis Docker images and run them in isolated containers.
* **Why we built it this way:** "It works on my machine" is an engineering failure. By running stateful services inside Docker containers, every developer runs the exact same database engine version, network ports, and environment variables.

#### The Tools
* **PostgreSQL 16:** Our primary relational database. Stores persistent structured data (Users, Workspaces, Projects).
* **Redis 7:** An in-memory data store. We use it now as a fast health ping target and session cache, and later as our Celery task broker for background AI indexing jobs.
* **Healthchecks (`pg_isready`, `redis-cli ping`):** Docker Compose continuously pings these services inside the container. If PostgreSQL crashes, Docker reports it as unhealthy rather than letting our app fail silently.

---

### 3. Architecture Decision Record (ADR 0001)

* **What it is:** A lightweight document (`docs/adr/0001-monorepo-and-clean-architecture.md`) recording why we chose a monorepo and Clean Architecture.
* **Why we built it this way:** In production teams, code moves fast, and engineers forget why decisions were made. ADRs act as permanent engineering history so future hires don't undo critical design choices.

---
---

# Step 2: FastAPI Core Engine & Health Probe System

Step 2 established the backend runtime engine. Instead of dumping controllers, database queries, and route handlers into a single file, we enforced Clean Architecture (Onion Architecture).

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

### 1. The Clean Architecture Layers (`apps/api/src/`)

#### A. Core Layer (`src/core/`)
* **Role:** Global, domain-agnostic setup.
* **Key File:** `config.py` using `pydantic-settings`.
* **Why:** Instead of reading `os.getenv("POSTGRES_USER")` all over the codebase (which returns raw strings or `None`), `pydantic-settings` parses, validates, and types every environment variable at startup. If a variable is missing or malformed, the app fails fast on boot with a clear error message.

#### B. Domain Layer (`src/domain/`)
* **Role:** The heart of DevPilot AI. Contains pure business logic, domain exceptions (`DomainException`), and repository interfaces (`IHealthRepository`).
> **Golden Rule:** Zero external framework dependencies. The Domain layer knows nothing about FastAPI, SQLAlchemy, HTTP status codes, or PostgreSQL. This makes your business rules 100% unit-testable in isolation.

#### C. Application Layer (`src/application/`)
* **Role:** Orchestrates workflows and formats contracts.
* **Key Files:** DTOs (`HealthReportDTO`, `StandardAPIResponse`) and Services (`HealthService`).
* **Why:** The Application layer accepts data from the outside, delegates business checks to the Domain, interacts with abstractions, and returns clean Data Transfer Objects (DTOs).

#### D. Infrastructure Layer (`src/infrastructure/`)
* **Role:** Low-level physical implementations.
* **Key Files:** `session.py` (Async Database Engine) and `HealthRepository`.
* **Why:** This is where raw database queries and cache drivers live. By inheriting from `IHealthRepository` (defined in Domain), the infrastructure layer fulfills the domain's contract without exposing SQLAlchemy or Redis details to the rest of the application.

#### E. API / Presentation Layer (`src/api/`)
* **Role:** Translates HTTP requests into Application service calls.
* **Key Files:** `health.py` (Endpoints), `exception_handler.py` (Middleware).
* **Why:** Controllers (endpoints) are kept extremely thin. They only receive HTTP requests, inject services via FastAPI dependencies (`Depends`), and return responses. No business rules live here.

---

### 2. Async SQLAlchemy 2.0 Engine & `asyncpg` + `greenlet`

* **What it is:** Non-blocking relational database access using Python's `asyncio` loop.
* **Why we built it this way:** Traditional synchronous database drivers (like `psycopg2`) lock the entire Python thread while waiting for PostgreSQL to return data. Under high concurrency, your web server freezes.

#### How it works:
* **`asyncpg`:** The fastest asynchronous PostgreSQL driver for Python.
* **`greenlet`:** Micro-threads used by SQLAlchemy 2.0 to run traditional ORM mechanics inside `asyncio` without blocking.
* **`session.py`:** Manages a connection pool (`pool_size=10`) and delivers clean, auto-rolling-back `AsyncSession` context handlers per request.

---

### 3. Standard API Response Envelopes (`StandardAPIResponse[T]`)

* **What it is:** Every endpoint in DevPilot AI returns a consistent JSON payload structure:

```json
{
  "success": true,
  "data": { ... },
  "error": null
}
```

* **Why we built it this way:** In production frontend applications (Angular), receiving wildly different JSON shapes on success vs. failure causes code duplication and fragile error handling. Envelope wrappers guarantee that Angular always receives an object with predictable `success`, `data`, and `error` fields.

---

### 4. Centralized `DomainException` Middleware

* **What it is:** Global middleware (`src/api/middlewares/exception_handler.py`) that catches custom domain errors.
* **Why we built it this way:**
  * ❌ **Bad Practice:** Writing `raise HTTPException(status_code=400, detail="...")` inside business services tightly couples business logic to web protocols.
  * ✅ **Clean Practice:** Business services throw pure Python exceptions (`ServiceUnavailableException`). Our central middleware intercepts them at the boundary and translates them into RFC-compliant JSON responses with correct HTTP status codes (e.g., HTTP 503).

---

### 5. Infrastructure Health Probe API (`GET /api/v1/health`)

* **What it is:** A production health probe endpoint inspecting dependent services.

#### How the call flows:

```text
GET /api/v1/health
  │
  ├──► FastAPI Route (api/v1/endpoints/health.py)
  │     │
  │     └──► Injects HealthService (application/services/health_service.py)
  │           │
  │           └──► Calls HealthRepository (infrastructure/repositories/health_repository.py)
  │                 │
  │                 ├──► Executes "SELECT 1" on PostgreSQL (Measures latency)
  │                 └──► Executes "PING" on Redis (Measures latency)
  │
  └──► Returns StandardAPIResponse[HealthReportDTO] (HTTP 200 or HTTP 503)
```

---

## What This Set Up For Us

Because of this work in Steps 1 and 2:

* **Zero Technical Debt:** Business logic is completely decoupled from HTTP and Database details.
* **Resilience:** Database/Redis downtime is caught gracefully and reported in real-time.
* **Prepared for Scale:** Asynchronous database sessions are ready to handle thousands of concurrent requests and streaming AI payloads without locking threads.