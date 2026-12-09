from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Fuel = Literal["Petrol", "Diesel", "CNG", "EV"]


class OperatingInputs(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    fuel_type: Fuel = "Petrol"
    energy_price: float = Field(default=105, ge=0, le=1000)
    efficiency: float = Field(default=40, ge=0.01, le=500)
    maintenance_per_km: float = Field(default=1.2, ge=0, le=100)
    pickup_km: float = Field(default=0, ge=0, le=300)
    pickup_minutes: float = Field(default=0, ge=0, le=600)
    waiting_minutes: float = Field(default=0, ge=0, le=600)
    tolls: float = Field(default=0, ge=0, le=10000)
    deduction_percent: float = Field(default=0, ge=0, le=75)
    target_hourly: float = Field(default=180, ge=0, le=5000)


class Scenario(OperatingInputs):
    offered_fare: float = Field(gt=0, le=100000)
    distance_km: float = Field(gt=0, le=1000)
    duration_minutes: float = Field(ge=0.01, le=1440)


def calculate_v2(scenario: Scenario) -> dict:
    distance = scenario.distance_km + scenario.pickup_km
    hours = (scenario.duration_minutes + scenario.pickup_minutes + scenario.waiting_minutes) / 60
    energy = distance / scenario.efficiency * scenario.energy_price
    maintenance = distance * scenario.maintenance_per_km
    operating = energy + maintenance + scenario.tolls
    deduction_rate = scenario.deduction_percent / 100
    deduction = scenario.offered_fare * deduction_rate
    earned = scenario.offered_fare - deduction
    net = earned - operating
    target = scenario.target_hourly * hours
    fair = (operating + target) / (1 - deduction_rate)
    ratio = 100 * scenario.offered_fare / fair if round(fair, 2) > 0 else None
    values = {
        "total_km": distance,
        "total_minutes": hours * 60,
        "energy_cost": energy,
        "maintenance_cost": maintenance,
        "tolls": scenario.tolls,
        "operating_cost": operating,
        "platform_deduction": deduction,
        "expected_payout": earned,
        "net_earnings": net,
        "net_hourly": net / hours,
        "time_value": target,
        "fair_compensation": fair,
        "compensation_gap": max(0, fair - scenario.offered_fare),
        "fairness_ratio": ratio,
        "fairness_score": min(ratio, 100) if ratio is not None else None,
    }
    return {key: round(value, 2) if value is not None else None for key, value in values.items()}
