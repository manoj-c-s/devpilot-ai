# DevPilot AI

DevPilot AI is a self-hosted, enterprise-grade AI software engineering workspace featuring deep repository indexing, local LLM inference, and automated software workflows.

## System Architecture

DevPilot AI is structured as a light monorepo separating presentation, application services, state storage, and background processing:

* **Frontend:** Angular (Standalone Architecture, Signals, Monaco Editor)
* **Backend:** FastAPI (Python 3.12+, Clean Architecture)
* **Database:** PostgreSQL (Relational Data), Qdrant (Vector Embeddings)
* **Async Engine:** Redis + Celery (Repository Indexing & RAG Pipelines)
* **Object Storage:** MinIO (Local S3-compatible asset storage)
* **LLM Engine:** Ollama / Local Models

## Project Layout

```text
apps/
  ├── api/     # FastAPI Backend (Clean Architecture)
  └── web/     # Angular Frontend Workspace
docker/        # Service configuration blueprints
docs/          # ADRs and Architectural diagrams
scripts/       # Development automation scripts