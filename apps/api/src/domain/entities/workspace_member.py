from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.enums.workspace_role import WorkspaceRole


@dataclass(frozen=True, slots=True)
class WorkspaceMember:
    id: UUID
    workspace_id: UUID
    user_id: UUID
    role: WorkspaceRole
    created_at: datetime
    updated_at: datetime
