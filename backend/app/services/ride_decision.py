from pydantic import BaseModel, ConfigDict, Field, model_validator

ECONOMIC_CRITERIA = {"profitability", "fairness"}
ECONOMIC_WEIGHT_CAP = 0.65


class DecisionWeights(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    profitability: float = Field(default=40, ge=0, le=100)
    fairness: float = Field(default=25, ge=0, le=100)
    pickup: float = Field(default=20, ge=0, le=100)
    operating: float = Field(default=15, ge=0, le=100)

    @model_validator(mode="after")
    def positive_total(self):
        if not any(self.model_dump().values()):
            raise ValueError("At least one criterion weight must be positive.")
        return self


def clamp(value: float) -> float:
    return min(100, max(0, value))


def score_ride(ride: dict, weights: DecisionWeights) -> dict:
    v2 = ride.get("v2") or {}
    inputs = v2.get("inputs") or {}
    hourly, target = v2.get("net_hourly"), inputs.get("target_hourly")
    ratio = v2.get("fairness_ratio")
    trip, total = ride.get("distance_km"), v2.get("total_km")
    energy, maintenance = v2.get("energy_cost"), v2.get("maintenance_cost")
    cost_per_km = (energy + maintenance) / total if total and energy is not None and maintenance is not None else None
    scores = {
        "profitability": clamp(100 * hourly / target) if target and hourly is not None else None,
        "fairness": clamp(ratio) if ratio is not None else None,
        "pickup": clamp(100 * trip / total) if total and trip is not None else None,
        "operating": clamp(100 * 5 / cost_per_km) if cost_per_km else (100 if cost_per_km == 0 else None),
    }
    labels = {
        "profitability": "Net hourly profitability", "fairness": "Fair compensation ratio",
        "pickup": "Unpaid pickup efficiency", "operating": "Operating cost efficiency",
    }
    raw = weights.model_dump()
    active = [key for key in scores if scores[key] is not None and raw[key] > 0]
    denominator = sum(raw[key] for key in active)
    normalized = {key: raw[key] / denominator for key in active}
    economic = sum(normalized[key] for key in active if key in ECONOMIC_CRITERIA)
    independent = [key for key in active if key not in ECONOMIC_CRITERIA]
    if independent and economic > ECONOMIC_WEIGHT_CAP:
        independent_weight = sum(normalized[key] for key in independent)
        for key in normalized:
            normalized[key] *= (ECONOMIC_WEIGHT_CAP / economic if key in ECONOMIC_CRITERIA
                                else (1 - ECONOMIC_WEIGHT_CAP) / independent_weight)
    mixed = len(independent) + int(economic > 0) >= 2
    total_score = sum(normalized[key] * scores[key] for key in active) if mixed else None
    assessment = None
    explanation = "A decision needs two available dimensions with positive weights: economics, pickup, or operating efficiency."
    if total_score is not None:
        assessment = "Favourable" if total_score >= 75 else "Borderline" if total_score >= 50 else "Unfavourable"
        ordered = sorted(active, key=lambda key: scores[key], reverse=True)
        high, low = ordered[0], ordered[-1]
        explanation = (f"All active criteria scored {scores[high]:.1f}/100."
                       if scores[high] == scores[low] else
                       f"Strongest: {labels[high]} ({scores[high]:.1f}). Weakest: {labels[low]} ({scores[low]:.1f}).")
    return {"score": round(total_score, 1) if total_score is not None else None,
            "assessment": assessment, "explanation": explanation,
            "criteria": [{"key": key, "label": labels[key],
                          "score": round(score, 1) if score is not None else None,
                          "weight": round(normalized[key] * 100, 2) if key in normalized else 0,
                          "contribution": round(normalized.get(key, 0) * score, 2) if score is not None else None}
                         for key, score in scores.items()]}
