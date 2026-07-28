from typing import Optional
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from src.api.dependencies.auth import get_current_user
from src.application.services.ai_service import AIService
from src.infrastructure.models.user_model import UserModel

router = APIRouter()

class PromptRequestDTO(BaseModel):
    prompt: str
    context: Optional[str] = ""
    provider: Optional[str] = None

def get_ai_service() -> AIService:
    return AIService()

@router.post("/generate")
async def generate_code(
    dto: PromptRequestDTO,
    current_user: UserModel = Depends(get_current_user),
    ai_service: AIService = Depends(get_ai_service)
):
    return StreamingResponse(
        ai_service.generate_code_stream(
            prompt=dto.prompt,
            context=dto.context or "",
            provider=dto.provider
        ),
        media_type="text/plain"
    )
