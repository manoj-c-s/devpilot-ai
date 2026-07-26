import time
import redis.asyncio as aioredis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.domain.interfaces.health_repository import IHealthRepository


class HealthRepository(IHealthRepository):

    def __init__(self, db_session: AsyncSession):
        self._db_session = db_session

    async def ping_database(self) -> float:
        start_time = time.perf_counter()
        await self._db_session.execute(text("SELECT 1"))
        return round((time.perf_counter() - start_time) * 1000, 2)

    async def ping_redis(self) -> float:
        start_time = time.perf_counter()
        redis_client = aioredis.from_url(settings.redis_url, socket_timeout=2.0)
        try:
            await redis_client.ping()
            return round((time.perf_counter() - start_time) * 1000, 2)
        finally:
            await redis_client.aclose()
