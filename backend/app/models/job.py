from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class RecordedPayout(BaseModel):
    actual_payout: float | None = Field(default=None, ge=0, le=100000)


class CompletedAnalysis(RecordedPayout):
    ride_date: date

    @field_validator("ride_date")
    @classmethod
    def completed_date(cls, value):
        if value > date.today():
            raise ValueError("Completion date cannot be in the future.")
        return value


class JobCreate(BaseModel):
    platform: str = Field(..., min_length=1, max_length=100)
    fare: float = Field(..., gt=0, le=100000)
    distance: float = Field(..., ge=0)
    duration: int = Field(..., ge=0)
    shift: Optional[str] = Field(default=None, max_length=50)
    ride_date: date


class JobResponse(JobCreate):
    id: int
    ride_date: date | None = None
    expected_fare: Optional[float] = None
    difference: Optional[float] = None
    is_flagged: Optional[bool] = None
    created_at: datetime
    analysis_id: int | None = None
    fairness_score: float | None = None
    operating_cost: float | None = None
    expected_payout: float | None = None
    actual_payout: float | None = None
