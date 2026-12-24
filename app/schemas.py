from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Status = Literal["too_low", "runnable", "high", "dangerous", "unknown"]


class StatusOut(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "runnable",
                "trend": "falling",
                "level_cm": 87.0,
                "measured_at": "2026-12-18T10:00:00+01:00",
            }
        },
    )

    status: str
    trend: str
    level_cm: float | None
    measured_at: datetime


class SectionOut(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "river": "Soča",
                "name": "Example section",
                "gauge_id": "8080",
                "difficulty": "II",
                "put_in_lat": None,
                "put_in_lon": None,
                "take_out_lat": None,
                "take_out_lon": None,
                "min_runnable_cm": 50.0,
                "high_cm": 150.0,
                "dangerous_cm": 250.0,
                "current": {
                    "status": "runnable",
                    "trend": "falling",
                    "level_cm": 87.0,
                    "measured_at": "2026-12-18T10:00:00+01:00",
                },
            }
        },
    )

    id: int
    river: str
    name: str
    gauge_id: str
    difficulty: str | None
    put_in_lat: float | None
    put_in_lon: float | None
    take_out_lat: float | None
    take_out_lon: float | None
    min_runnable_cm: float
    high_cm: float
    dangerous_cm: float
    current: StatusOut | None = None

class SectionIn(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "river": "Soča",
                "name": "Example section",
                "gauge_id": "8080",
                "difficulty": "II",
                "put_in_lat": None,
                "put_in_lon": None,
                "take_out_lat": None,
                "take_out_lon": None,
                "min_runnable_cm": 60.0,
                "high_cm": 160.0,
                "dangerous_cm": 260.0,
            }
        }
    )

    river: str = Field(min_length=1)
    name: str = Field(min_length=1)
    gauge_id: str = Field(min_length=1)
    difficulty: str | None = None
    put_in_lat: float | None = None
    put_in_lon: float | None = None
    take_out_lat: float | None = None
    take_out_lon: float | None = None
    min_runnable_cm: float
    high_cm: float
    dangerous_cm: float