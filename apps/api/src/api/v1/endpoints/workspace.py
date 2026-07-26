import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel

from src.api.dependencies.auth import get_current_user
from src.application.services.workspace_service import WorkspaceService
from src.infrastructure.database.session import get_db_session
from src.infrastructure.models.user_model import UserModel
from src.infrastructure.repositories.workspace_repository import WorkspaceRepository

router = APIRouter()

class CreateWorkspaceDTO(BaseModel):
    name: str

def get_workspace_service(db: AsyncSession = Depends(get_db_session)) -> WorkspaceService:
    return WorkspaceService(WorkspaceRepository(db))

@router.get("")
async def list_workspaces(
    current_user: UserModel = Depends(get_current_user),
    service: WorkspaceService = Depends(get_workspace_service)
):
    workspaces = await service.list_user_workspaces(current_user.id)
    return {
        "success": True,
        "data": [
            {
                "id": str(ws.id),
                "name": ws.name,
                "slug": ws.slug,
                "owner_id": str(ws.owner_id)
            }
            for ws in workspaces
        ]
    }

@router.post("")
async def create_workspace(
    dto: CreateWorkspaceDTO,
    current_user: UserModel = Depends(get_current_user),
    service: WorkspaceService = Depends(get_workspace_service)
):
    workspace = await service.create_workspace(current_user.id, dto.name)
    return {
        "success": True,
        "data": {
            "id": str(workspace.id),
            "name": workspace.name,
            "slug": workspace.slug,
            "owner_id": str(workspace.owner_id)
        }
    }
