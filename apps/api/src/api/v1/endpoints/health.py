from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dtos.health_dto import HealthReportDTO
from src.application.dtos.response_dto import StandardAPIResponse
from src.application.services.health_service import HealthService
from src.infrastructure.database.session import get_async_db_session
from src.infrastructure.repositories.health_repository import HealthRepository

router = APIRouter()


def get_health_service(db_session: AsyncSession = Depends(get_async_db_session)) -> HealthService:
    repo = HealthRepository(db_session=db_session)
    return HealthService(health_repo=repo)


@router.get(
    "/health",
    response_model=StandardAPIResponse[HealthReportDTO],
    status_code=status.HTTP_200_OK,
    summary="System Health Probe",
    description="Inspects system operational health and dependent infrastructure status (PostgreSQL & Redis).",
)
async def check_health(
    health_service: HealthService = Depends(get_health_service),
):
    health_report = await health_service.check_health()
    return StandardAPIResponse.ok(data=health_report)
