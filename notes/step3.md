# Step 3: Core Database Entities & Schema Migrations

Step 3 defined the first real data model for DevPilot AI — the tables that store **Users**, **Workspaces**, **Projects**, and **Workspace Members**. Steps 1 and 2 gave us Docker and a Clean Architecture API shell; this step gives the backend something meaningful to persist.

```text
apps/api/src/
├── domain/
│   ├── entities/          <-- Pure business objects (no SQLAlchemy)
│   └── enums/             <-- Shared role definitions
└── infrastructure/
    └── database/
        ├── base.py        <-- Shared UUID + timestamp mixins
        └── models/        <-- SQLAlchemy ORM table mappings
```

---

### 1. Domain Entities (`src/domain/entities/`)

* **What it is:** Plain Python dataclasses for `User`, `Workspace`, `Project`, and `WorkspaceMember`.
* **Why we built it this way:** In Clean Architecture, the Domain layer must not depend on FastAPI, SQLAlchemy, or PostgreSQL. These entities describe *what* our business objects are — email, workspace slug, project repo URL — without knowing *how* they are stored. That means we can unit-test business rules later without spinning up a database.
* **Golden Rule preserved:** Domain entities have zero framework imports. Only standard library types (`UUID`, `datetime`, `dataclass`).

#### The four core entities

| Entity | Purpose |
|--------|---------|
| **User** | A person who signs in — email, hashed password, full name, active flag |
| **Workspace** | A team or org container — name, URL-friendly slug, owner |
| **Project** | A code repository inside a workspace — name, git URL, default branch |
| **WorkspaceMember** | Links a user to a workspace with a role (owner / admin / member) |

---

### 2. Workspace Roles (`src/domain/enums/workspace_role.py`)

* **What it is:** A Python `Enum` with three values: `owner`, `admin`, `member`.
* **Why we built it this way:** Role-based access control (RBAC) is central to a multi-tenant workspace product. Defining roles in the Domain layer (not in a SQL string or API route) gives us one source of truth that repositories, services, and future auth middleware can all share.

---

### 3. SQLAlchemy ORM Models (`src/infrastructure/database/models/`)

* **What it is:** Infrastructure-layer table definitions — `UserModel`, `WorkspaceModel`, `ProjectModel`, `WorkspaceMemberModel` — that map domain concepts to PostgreSQL tables.
* **Why we built it this way:** The Domain layer defines *what* a User is; the Infrastructure layer defines *how* it is stored. Keeping these separate means we could swap PostgreSQL for another database later by only changing the Infrastructure layer.

#### Shared base mixins (`base.py`)

* **`UUIDPrimaryKeyMixin`:** Every row gets a UUID primary key instead of an auto-incrementing integer. UUIDs are safe to expose in APIs and work well in distributed systems.
* **`TimestampMixin`:** Every row gets `created_at` and `updated_at` timestamps with timezone support, set automatically by the database.

#### Table relationships

```text
users
  │
  ├── owns ──► workspaces (owner_id, ON DELETE RESTRICT)
  │
  └── member of ──► workspace_members ◄── workspaces
                         │
                         └── role: owner | admin | member

workspaces
  │
  └── contains ──► projects (workspace_id, ON DELETE CASCADE)
```

* **RESTRICT on workspace owner:** You cannot delete a user who still owns a workspace — prevents orphaned workspaces.
* **CASCADE on projects and members:** Deleting a workspace automatically removes its projects and membership rows.

#### The Tools

* **SQLAlchemy 2.0 ORM:** Modern typed ORM using `Mapped` and `mapped_column` — full type-checker support and async-compatible.
* **PostgreSQL UUID type:** Native UUID columns via `sqlalchemy.dialects.postgresql.UUID`.
* **String-backed Enum:** `WorkspaceRole` is stored as a string column (not a native Postgres enum at the ORM level), keeping migrations simple while still type-safe in Python.

---

### 4. Alembic Schema Migrations (`apps/api/alembic/`)

* **What it is:** Version-controlled database migration scripts that create and evolve PostgreSQL tables over time.
* **Why we built it this way:** Without migrations, developers would manually run SQL or rely on `create_all()` at startup — both break down in teams. Alembic tracks every schema change as a numbered revision (`001_create_core_entities`) so any developer can run `alembic upgrade head` and get the exact same database structure.

#### How migrations work

```text
Developer changes ORM model
  │
  └──► Alembic generates a new revision script (alembic/versions/)
        │
        └──► alembic upgrade head
              │
              └──► PostgreSQL tables created / altered
```

* **`alembic.ini`:** Config file pointing Alembic at the migration scripts folder.
* **`alembic/env.py`:** Loads our SQLAlchemy `Base.metadata` and reads the database URL from `settings.sync_postgres_url`.
* **`001_create_core_entities.py`:** The initial migration that creates all four tables, indexes, foreign keys, and the `workspace_role` enum type.

#### The Tools

* **Alembic:** The standard migration tool for SQLAlchemy projects. Tracks which revisions have been applied in an `alembic_version` table.
* **`psycopg2-binary`:** A synchronous PostgreSQL driver used only by Alembic at migration time. The running API continues to use the async `asyncpg` driver from Step 2 — migrations and runtime queries use different drivers intentionally.

---

### 5. Sync Database URL (`config.py`)

* **What it is:** A new `sync_postgres_url` property on `Settings` that builds a `postgresql+psycopg2://...` connection string.
* **Why we built it this way:** Alembic runs synchronously (it is a CLI tool, not an async web handler). The API keeps using `async_postgres_url` with `asyncpg` for non-blocking queries. Two URLs, two drivers, one database — each tool uses the driver it needs.

---

## What This Set Up For Us

Because of Step 3:

* **Real Data Model:** DevPilot AI now has a multi-tenant foundation — users belong to workspaces, workspaces contain projects.
* **Clean Separation:** Domain entities are pure Python; SQLAlchemy models live only in Infrastructure. Business logic in Step 4+ will never import ORM classes directly.
* **Reproducible Schema:** Any developer can run `alembic upgrade head` and get identical tables, indexes, and constraints.
* **Ready for Step 4:** Repository interfaces, application services, and CRUD API endpoints can now be built on top of these entities without redesigning the schema.

---

## Quick Reference

```bash
# Apply all pending migrations
cd apps/api
.venv/bin/alembic upgrade head

# Check current migration version
.venv/bin/alembic current

# Roll back one revision
.venv/bin/alembic downgrade -1
```
