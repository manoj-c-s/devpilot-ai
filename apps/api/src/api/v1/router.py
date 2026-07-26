from fastapi import APIRouter
from src.api.v1.endpoints import health, auth, workspace, ai

api_v1_router = APIRouter()
api_v1_router.include_router(health.router, tags=["Health Probe"])
api_v1_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_v1_router.include_router(workspace.router, prefix="/workspaces", tags=["Workspaces"])
api_v1_router.include_router(ai.router, prefix="/ai", tags=["AI Engine"])
