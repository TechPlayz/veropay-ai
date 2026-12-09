"""Bounded scheduling over half-hour work slots with a mandatory rest interval."""

from functools import cache
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.services.earnings_models import get_models
from app.services.fairness_v2 import Fuel

SLOT_MINUTES = 30
MAX_STREAK = 4


class ShiftRequest(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    start: str = Field(pattern=r"^(?:[01][0-9]|2[0-3]):(?:00|30)$")
    end: str = Field(pattern=r"^(?:[01][0-9]|2[0-3]):(?:00|30)$")
    platform: Literal["Uber", "Rapido", "Swiggy", "Zomato", "Blinkit", "Porter", "Other"]
    max_work_minutes: Literal[30, 60, 90, 120, 150, 180, 210, 240]
    break_minutes: Literal[30, 60, 90, 120]
    fuel_type: Fuel
    energy_price: float = Field(ge=0, le=1000)
    efficiency: float = Field(ge=0.01, le=500)
    maintenance_per_km: float = Field(ge=0, le=100)
    distance_per_slot: float = Field(ge=1.5, le=20)


def select_slots(values: list[int], limit: int, rest: int, max_streak: int = MAX_STREAK) -> list[int]:
    """Return sorted slot indices. Values are integer minor currency units."""
    if limit < 0 or rest < 1 or max_streak < 1:
        raise ValueError("Invalid scheduling constraints.")

    @cache
    def best(i, remaining, streak):
        if i >= len(values) or remaining == 0:
            return 0, None
        next_start = i + rest if streak else i + 1
        skip = best(next_start, remaining, 0)[0]
        if streak < max_streak:
            work = values[i] + best(i + 1, remaining - 1, streak + 1)[0]
            if work >= skip and work > 0:
                return work, True
        return skip, False

    result = []
    i, streak = 0, 0
    while (choice := best(i, limit, streak)[1]) is not None:
        if choice:
            result.append(i)
            i, limit, streak = i + 1, limit - 1, streak + 1
        else:
            i, streak = (i + rest if streak else i + 1), 0
    return result


def make_shift(request: ShiftRequest) -> dict:
    def minutes(clock):
        hours, minute = map(int, clock.split(":"))
        return hours * 60 + minute

    def clock(minute):
        return f"{minute // 60:02d}:{minute % 60:02d}"

    start, end = minutes(request.start), minutes(request.end)
    if not 360 <= start < end <= 1320:
        raise ValueError("Choose a same-day availability window between 06:00 and 22:00.")

    starts = list(range(start, end, SLOT_MINUTES))
    costs = request.distance_per_slot * (request.energy_price / request.efficiency + request.maintenance_per_km)
    if costs > 125:
        raise ValueError("Estimated operating cost exceeds this model's ₹125 per-slot range.")

    def period(minute):
        if minute < 12 * 60:
            return "Morning"
        if minute < 16 * 60:
            return "Afternoon"
        if minute < 20 * 60:
            return "Evening"
        return "Night"

    models = get_models()
    estimates = models.predictions([
        {"platform": request.platform, "period": period(slot), "distance": request.distance_per_slot,
         "minutes": SLOT_MINUTES, "costs": costs} for slot in starts
    ])
    values = [round(value * 100) for value in estimates]
    rest = request.break_minutes // SLOT_MINUTES
    selected = select_slots(values, request.max_work_minutes // SLOT_MINUTES, rest)
    baseline = [i + (i // MAX_STREAK) * rest for i in range(len(selected))]

    def interval(left, right):
        return {"start": clock(left), "end": clock(right)}

    def summarize(indices):
        return {
            "slots": [{**interval(starts[i], starts[i] + SLOT_MINUTES), "net": values[i] / 100} for i in indices],
            "breaks": [interval(starts[a] + SLOT_MINUTES, starts[b])
                       for a, b in zip(indices, indices[1:]) if b > a + 1],
            "net": sum(values[i] for i in indices) / 100,
            "work_minutes": len(indices) * SLOT_MINUTES,
        }

    return {
        "method": models.methods["prediction"],
        "recommended": summarize(selected), "baseline": summarize(baseline),
        "improvement": (sum(values[i] for i in selected) - sum(values[i] for i in baseline)) / 100,
        "cost_per_slot": round(costs, 2),
    }
