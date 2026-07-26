from datetime import datetime, timezone
from pydantic import BaseModel, Field


class ComponentHealth(BaseModel):
    status: str = Field(...)
    latency_ms: float | None = Field(default=None)
    error: str | None = Field(default=None)


class HealthReportDTO(BaseModel):
    status: str = Field(...)
    version: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    services: dict[str, ComponentHealth]
