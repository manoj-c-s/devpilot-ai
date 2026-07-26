import uuid
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.infrastructure.models.workspace_model import WorkspaceModel, WorkspaceMemberModel

class WorkspaceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, workspace: WorkspaceModel) -> WorkspaceModel:
        self.session.add(workspace)
        await self.session.commit()
        await self.session.refresh(workspace)
        return workspace

    async def add_member(self, member: WorkspaceMemberModel) -> WorkspaceMemberModel:
        self.session.add(member)
        await self.session.commit()
        return member

    async def get_by_id(self, workspace_id: uuid.UUID) -> Optional[WorkspaceModel]:
        stmt = select(WorkspaceModel).where(WorkspaceModel.id == workspace_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_workspaces(self, user_id: uuid.UUID) -> List[WorkspaceModel]:
        stmt = (
            select(WorkspaceModel)
            .join(WorkspaceMemberModel, WorkspaceModel.id == WorkspaceMemberModel.workspace_id)
            .where(WorkspaceMemberModel.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
