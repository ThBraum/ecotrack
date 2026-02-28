from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

import validators
from pydantic import BaseModel, ConfigDict, Field, field_validator


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


class TelemetryIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sensor_id: str = Field(..., min_length=3, max_length=64)
    timestamp: datetime = Field(default_factory=_utc_now)
    temperature: float
    humidity: float
    co2: float

    @field_validator("sensor_id")
    @classmethod
    def validate_sensor_id(cls, value: str) -> str:
        if not validators.slug(value):
            raise ValueError("sensor_id must be slug-like")
        return value


class TelemetryBatchIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: List[TelemetryIn] = Field(..., min_length=1)


class TelemetryInsertResult(BaseModel):
    inserted_count: int


class TelemetryOut(BaseModel):
    sensor_id: str
    timestamp: datetime
    temperature: float
    humidity: float
    co2: float


class PageInput(BaseModel):
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    sensor_id: Optional[str] = None


class PaginatedTelemetry(BaseModel):
    items: List[TelemetryOut]
    total: int
    page: int
    size: int


class TelemetryStats(BaseModel):
    sensor_id: str
    avg_temperature: Optional[float]
    max_temperature: Optional[float]
    from_timestamp: datetime
    to_timestamp: datetime
