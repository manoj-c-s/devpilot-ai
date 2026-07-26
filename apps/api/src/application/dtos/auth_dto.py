import uuid
from pydantic import BaseModel, EmailStr, Field

class UserRegisterDTO(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, description="Password must be at least 8 characters")
    full_name: str

class UserLoginDTO(BaseModel):
    email: EmailStr
    password: str

class RefreshTokenDTO(BaseModel):
    refresh_token: str

class TokenDTO(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserResponseDTO(BaseModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str
    is_active: bool

    class Config:
        from_attributes = True