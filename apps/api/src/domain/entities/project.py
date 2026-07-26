from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class Project:
    id: UUID
    workspace_id: UUID
    name: str
    description: str | None
    repository_url: str | None
    default_branch: str
    created_at: datetime
    updated_at: datetime
