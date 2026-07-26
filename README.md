# DevPilot AI - Full Stack AI-Powered Developer Platform

An enterprise-ready AI developer platform built with FastAPI, PostgreSQL, Angular 18, and real-time streaming code generation.

## 📁 Documentation by Stage
- [Stage 1 & 2: Architecture & Database](docs/stages/Stage-1-2-Architecture-and-Database.md)
- [Stage 3 & 4: Authentication & JWT Security](docs/stages/Stage-3-4-Authentication-and-JWT.md)
- [Stage 5: Angular 18 Frontend Setup](docs/stages/Stage-5-Angular-Frontend-Setup.md)
- [Stage 6: Workspace Management & Dashboard](docs/stages/Stage-6-Workspace-Management-and-Dashboard.md)
- [Stage 7: AI Streaming Prompt Engine](docs/stages/Stage-7-AI-Engine-and-Streaming.md)

## 🛠️ Stack Architecture
- **Backend**: FastAPI, SQLAlchemy Async, AsyncPG, PyJWT, Bcrypt, Python 3.14
- **Frontend**: Angular 18 (Standalone Components, Signals), Tailwind CSS
- **Database**: PostgreSQL with custom ENUM types and UUID keys
- **CI/CD**: Free GitHub Actions pipeline

## 🚀 Local Quickstart
### Backend (`apps/api`)
```bash
cd apps/api
source .venv/bin/activate
uvicorn src.main:app --reload --port 8000
```

### Frontend (`apps/web`)
```bash
cd apps/web
npm start
```
