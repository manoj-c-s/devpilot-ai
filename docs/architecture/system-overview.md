# ADR 0001: Monorepo Structure and Clean Architecture Engine Boundary

* Status: **Accepted**
* Date: 2026-07-23
* Author: DevPilot Engineering Team

## Context
DevPilot AI requires tight coordination between its Angular client application, FastAPI backend services, local vector database pipelines, and background indexing workers. Managing separate repositories for frontend and backend during rapid early-stage development creates synchronization friction, split pull requests, and fragmented architectural documentation.

Furthermore, mixing HTTP transport logic (FastAPI decorators) directly with business logic hinders domain testability and prevents reusing core business code in async background task workers (Celery).

## Decision
1. **Monorepo Strategy:** Adopt a light, directory-segmented monorepo structure (`apps/web` and `apps/api`) without heavy monorepo tooling overhead (like Nx or Turborepo) during Phase 1.
2. **Clean Architecture in FastAPI:** Strictly enforce layer boundaries inside `apps/api/src/`:
   * `Domain`: Business rules and contracts. Zero framework dependencies.
   * `Application`: Orchestration logic and DTO contracts.
   * `Infrastructure`: Persistence drivers (PostgreSQL, Qdrant), API clients, external tools.
   * `Presentation (API)`: Controllers, FastAPI HTTP setup, routing.

## Consequences
### Positive
* Single source of truth for architectural docs and infrastructure automation.
* Pure domain logic in FastAPI can be unit-tested in isolation without mocking HTTP requests or database connections.
* Seamless transition when adding background workers (Celery) because workers can invoke `Application` layer services directly.

### Negative
* Requires developer discipline to enforce domain boundaries without automated monorepo linting rules initially.
* Git repository size will grow faster than polyrepo alternatives.