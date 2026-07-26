from datetime import timedelta
import uuid
from typing import Tuple
from src.core.config import settings
from src.core.security import hash_password, verify_password, create_jwt_token, decode_jwt_token
from src.domain.exceptions import DomainException
from src.infrastructure.models.user_model import UserModel
from src.infrastructure.models.workspace_model import WorkspaceModel, WorkspaceMemberModel, WorkspaceRole
from src.infrastructure.repositories.user_repository import UserRepository
from src.infrastructure.repositories.workspace_repository import WorkspaceRepository

class AuthService:
    def __init__(self, user_repo: UserRepository, workspace_repo: WorkspaceRepository):
        self.user_repo = user_repo
        self.workspace_repo = workspace_repo

    async def register(self, email: str, password: str, full_name: str) -> UserModel:
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise DomainException("User with this email already exists.")

        user = UserModel(
            id=uuid.uuid4(),
            email=email,
            hashed_password=hash_password(password),
            full_name=full_name,
            is_active=True
        )
        created_user = await self.user_repo.create(user)

        slug_name = email.split("@")[0].lower().replace(".", "-")
        workspace = WorkspaceModel(
            id=uuid.uuid4(),
            name=f"{full_name}'s Workspace",
            slug=f"{slug_name}-ws",
            owner_id=created_user.id
        )
        created_ws = await self.workspace_repo.create(workspace)

        member = WorkspaceMemberModel(
            id=uuid.uuid4(),
            user_id=created_user.id,
            workspace_id=created_ws.id,
            role=WorkspaceRole.OWNER
        )
        await self.workspace_repo.add_member(member)

        return created_user

    async def login(self, email: str, password: str) -> Tuple[str, str]:
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise DomainException("Invalid credentials.")

        access_token = create_jwt_token(
            {"sub": str(user.id)},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            token_type="access"
        )
        refresh_token = create_jwt_token(
            {"sub": str(user.id)},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            token_type="refresh"
        )
        return access_token, refresh_token

    async def refresh_access_token(self, refresh_token: str) -> str:
        payload = decode_jwt_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise DomainException("Invalid or expired refresh token.")

        user_id = payload.get("sub")
        user = await self.user_repo.get_by_id(uuid.UUID(user_id))
        if not user or not user.is_active:
            raise DomainException("User inactive or not found.")

        return create_jwt_token(
            {"sub": str(user.id)},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            token_type="access"
        )
