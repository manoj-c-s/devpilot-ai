from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, EmailStr

from src.api.dependencies.auth import get_current_user
from src.application.services.auth_service import AuthService
from src.infrastructure.database.session import get_db_session
from src.infrastructure.models.user_model import UserModel
from src.infrastructure.repositories.user_repository import UserRepository
from src.infrastructure.repositories.workspace_repository import WorkspaceRepository

router = APIRouter()

class RegisterDTO(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class LoginDTO(BaseModel):
    email: EmailStr
    password: str

class RefreshDTO(BaseModel):
    refresh_token: str

def get_auth_service(db: AsyncSession = Depends(get_db_session)) -> AuthService:
    return AuthService(UserRepository(db), WorkspaceRepository(db))

@router.post("/register")
async def register(dto: RegisterDTO, auth_service: AuthService = Depends(get_auth_service)):
    user = await auth_service.register(dto.email, dto.password, dto.full_name)
    return {
        "success": True,
        "data": {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name
        }
    }

@router.post("/login")
async def login(dto: LoginDTO, auth_service: AuthService = Depends(get_auth_service)):
    access_token, refresh_token = await auth_service.login(dto.email, dto.password)
    return {
        "success": True,
        "data": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    }

@router.post("/refresh")
async def refresh(dto: RefreshDTO, auth_service: AuthService = Depends(get_auth_service)):
    new_access_token = await auth_service.refresh_access_token(dto.refresh_token)
    return {
        "success": True,
        "data": {
            "access_token": new_access_token,
            "token_type": "bearer"
        }
    }

@router.get("/me")
async def get_me(current_user: UserModel = Depends(get_current_user)):
    return {
        "success": True,
        "data": {
            "id": str(current_user.id),
            "email": current_user.email,
            "full_name": current_user.full_name,
            "is_active": current_user.is_active
        }
    }
