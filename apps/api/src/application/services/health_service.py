import logging
from src.core.config import settings
from src.domain.exceptions import ServiceUnavailableException
from src.domain.interfaces.health_repository import IHealthRepository
from src.application.dtos.health_dto import ComponentHealth, HealthReportDTO

logger = logging.getLogger(__name__)


class HealthService:

    def __init__(self, health_repo: IHealthRepository):
        self._health_repo = health_repo

    async def check_health(self) -> HealthReportDTO:
        services: dict[str, ComponentHealth] = {}
        is_all_healthy = True

        try:
            db_latency = await self._health_repo.ping_database()
            services["database"] = ComponentHealth(status="up", latency_ms=db_latency)
        except Exception as e:
            logger.error(f"PostgreSQL health check failed: {str(e)}")
            services["database"] = ComponentHealth(status="down", error=str(e))
            is_all_healthy = False

        try:
            redis_latency = await self._health_repo.ping_redis()
            services["redis"] = ComponentHealth(status="up", latency_ms=redis_latency)
        except Exception as e:
            logger.error(f"Redis health check failed: {str(e)}")
            services["redis"] = ComponentHealth(status="down", error=str(e))
            is_all_healthy = False

        report = HealthReportDTO(
            status="healthy" if is_all_healthy else "degraded",
            version=settings.VERSION,
            services=services,
        )

        if not is_all_healthy:
            raise ServiceUnavailableException(
                message="One or more dependent infrastructure services are unhealthy",
                details=report.model_dump(mode="json"),
            )

        return report
