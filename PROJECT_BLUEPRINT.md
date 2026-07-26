# DevPilot AI — Master Project Blueprint

> Living roadmap for humans and Cursor agents.  
> **Rule:** Inspect the codebase before generating code. Do not recreate what already exists.

---

## Agent execution rules

1. **Search first** — Read existing files under `apps/api/src/` before adding new ones.
2. **Clean Architecture** — Dependencies point inward only:
   - `src/domain/` — Pure Python. **No** FastAPI, SQLAlchemy, HTTP.
   - `src/application/` — Services, DTOs, orchestration.
   - `src/infrastructure/` — ORM models, repositories, Alembic, Redis.
   - `src/api/` — Routes, middleware, FastAPI `Depends` only.
3. **No business logic in controllers** — Endpoints delegate to application services.
4. **Envelope pattern** — Every API returns `StandardAPIResponse[T]` (`success`, `data`, `error`).
5. **Domain exceptions** — Services raise `DomainException` subclasses; middleware maps to HTTP.
6. **IDs & timestamps** — UUID v4 primary keys; timezone-aware UTC timestamps.
7. **One logical feature per commit** — Do not commit unless the user asks.
8. **After each stage** — Add or update `notes/stepN.md` (what / why / how + commands to run).
9. **Wait for approval** — Do not start the next stage until the user confirms.

---

## Tech stack

| Layer | Technology |
|-------|------------|
| Frontend | Angular 18+, TypeScript, Signals, Monaco Editor |
| Backend | Python 3.12+, FastAPI, Pydantic v2, pydantic-settings |
| Database | PostgreSQL 16, SQLAlchemy 2.0 async, asyncpg, greenlet |
| Migrations | Alembic (sync driver `psycopg2` for CLI) |
| Cache / broker | Redis 7 |
| Future workers | Celery |
| Future vectors | Qdrant |
| Future LLM | Ollama / local models |
| Future storage | MinIO |
| Infra | Docker Compose, GitHub Actions (later) |

---

## Repository layout

```text
devpilot-ai/
├── apps/
│   ├── api/          # FastAPI — Clean Architecture
│   └── web/          # Angular (future stages)
├── docker/
├── docs/
│   ├── adr/
│   └── architecture/
├── notes/            # Step-by-step learning notes (step1-2.md, step3.md, …)
├── scripts/
├── PROJECT_BLUEPRINT.md
└── docker-compose.yml
```

### API layer map (`apps/api/src/`)

```text
core/           → config.py (Settings)
domain/         → entities/, enums/, interfaces/, exceptions.py
application/    → dtos/, services/
infrastructure/ → database/ (session, base, models), repositories/
api/            → middlewares/, v1/endpoints/
```

---

## Phase 1 — Core backend foundation

### Stage 1: Monorepo & Docker baseline — **DONE**

- [x] Monorepo layout (`apps/api`, `apps/web`)
- [x] `docker-compose.yml` — PostgreSQL 16, Redis 7
- [x] ADR 0001
- [x] `scripts/check-prereqs.sh`
- **Notes:** `notes/step1-2.md` (Step 1 section)

### Stage 2: FastAPI core engine & health probe — **DONE**

- [x] `pydantic-settings` configuration
- [x] Async SQLAlchemy session factory (`session.py`)
- [x] `StandardAPIResponse[T]` envelope
- [x] Domain exception middleware
- [x] `GET /api/v1/health` (PostgreSQL + Redis)
- **Notes:** `notes/step1-2.md` (Step 2 section)

### Stage 3: Alembic, domain entities & ORM schema — **DONE**

- [x] Alembic (`alembic.ini`, `alembic/env.py`, `001_create_core_entities`)
- [x] Domain entities: `User`, `Workspace`, `Project`, `WorkspaceMember`
- [x] Enum: `WorkspaceRole` (owner, admin, member)
- [x] ORM: `UserModel`, `WorkspaceModel`, `ProjectModel`, `WorkspaceMemberModel`
- [x] Base mixins: `UUIDPrimaryKeyMixin`, `TimestampMixin`
- [x] `sync_postgres_url` in Settings for migrations
- [ ] Repository interfaces (`IUserRepository`, `IWorkspaceRepository`) — **next**
- [ ] Repository implementations — **next**
- [ ] Idempotent dev seed script (`seed.py`) — **next**
- **Notes:** `notes/step3.md`

### Stage 4: Authentication, JWT & RBAC — **NOT STARTED**

- [ ] Password hashing (Argon2 / bcrypt via passlib)
- [ ] `POST /api/v1/auth/register`, `/login`, `/refresh`
- [ ] JWT access + refresh tokens
- [ ] `get_current_user` dependency
- [ ] Workspace RBAC enforcement using `WorkspaceRole`

### Stage 5: User & workspace management APIs — **NOT STARTED**

- [ ] CRUD workspaces, projects, members
- [ ] Application services + repository wiring
- [ ] OpenAPI / Swagger tags

---

## Phase 2 — Frontend & API integration — **NOT STARTED**

- [ ] Angular app in `apps/web/`
- [ ] Auth interceptor + route guards
- [ ] Typed API client for `StandardAPIResponse[T]`
- [ ] Dashboard shell layout

---

## Phase 3 — Background jobs & AI pipeline — **NOT STARTED**

- [ ] Celery + Redis broker
- [ ] Qdrant / vector indexing
- [ ] RAG pipeline, Ollama integration
- [ ] Repository indexing workers

---

## Phase 4 — Production hardening — **NOT STARTED**

- [ ] pytest unit / integration / API tests
- [ ] Multi-stage Dockerfiles
- [ ] GitHub Actions CI
- [ ] Cloud deployment baseline

---

## Cursor command cheat sheet

| You say | Agent should |
|---------|----------------|
| `Execute Stage 4` | Read this file + codebase; implement auth only |
| `Complete Stage 3 repositories` | Add domain interfaces + infra repositories + tests |
| `Update step notes for Stage N` | Write `notes/stepN.md` in same style as step1-2 |
| `Refactor X` | Preserve Clean Architecture boundaries |

---

## Local dev quick start

```bash
# Infrastructure
docker compose up -d postgres redis

# API
cd apps/api
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python3 -m uvicorn src.main:app --reload --port 8000

# Health check
open http://localhost:8000/docs
```

---

## Documentation map

| File | Purpose |
|------|---------|
| `notes/step1-2.md` | Steps 1 & 2 — what / why / how |
| `notes/step3.md` | Step 3 — entities, migrations, commands |
| `docs/adr/0001-*.md` | Monorepo & Clean Architecture decision |
| `docs/architecture/system-overview.md` | Index to notes + handbook |
| `PROJECT_BLUEPRINT.md` | This file — roadmap for agents |
