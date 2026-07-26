import uuid
from typing import List
from src.domain.exceptions import DomainException
from src.infrastructure.models.workspace_model import WorkspaceModel, WorkspaceMemberModel, WorkspaceRole
from src.infrastructure.repositories.workspace_repository import WorkspaceRepository

class WorkspaceService:
    def __init__(self, workspace_repo: WorkspaceRepository):
        self.workspace_repo = workspace_repo

    async def create_workspace(self, user_id: uuid.UUID, name: str) -> WorkspaceModel:
        slug = name.lower().replace(" ", "-").replace(".", "-") + f"-{str(uuid.uuid4())[:4]}"
        workspace = WorkspaceModel(
            id=uuid.uuid4(),
            name=name,
            slug=slug,
            owner_id=user_id
        )
        created_ws = await self.workspace_repo.create(workspace)

        member = WorkspaceMemberModel(
            id=uuid.uuid4(),
            user_id=user_id,
            workspace_id=created_ws.id,
            role=WorkspaceRole.OWNER
        )
        await self.workspace_repo.add_member(member)
        return created_ws

    async def list_user_workspaces(self, user_id: uuid.UUID) -> List[WorkspaceModel]:
        return await self.workspace_repo.get_user_workspaces(user_id)
