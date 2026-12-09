import json
from collections import defaultdict
from statistics import mean, pstdev

COMPONENTS = (
    ("Payment reliability", 25, "Review jobs where the recorded payout was below the expected payout."),
    ("Hourly target attainment", 25, "Compare your lowest net-hourly jobs with their saved hourly targets."),
    ("Fairness", 20, "Compare offers and fair-fare estimates before accepting similar jobs."),
    ("Operating cost efficiency", 15, "Review operating expenses on jobs with recorded payouts."),
    ("Earnings consistency", 15, "Compare higher- and lower-earning work dates for patterns."),
)
MIN_SAMPLE = 3


def _bound(value):
    return min(100, max(0, value))


def _snapshot(raw):
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except (ValueError, TypeError):
        return {}


def earnings_health(jobs) -> dict:
    comparable = []
    hourly = []
    fairness = []
    expense_pairs = []
    days = defaultdict(list)
    count = 0
    paid = 0

    for job in jobs:
        count += 1
        received, expected = job["actual_payout"], job["expected_payout"]
        cost, score = job["operating_cost"], job["fairness_score"]
        if job["work_date"]:
            days[job["work_date"]].append(received)
        if score is not None:
            fairness.append(_bound(score))
        if received is None:
            continue
        paid += 1
        if expected is not None and expected > 0:
            comparable.append(received >= 0.95 * expected)
        if cost is None:
            continue
        expense_pairs.append((received, cost))
        snapshot = _snapshot(job["health_snapshot"])
        minutes = snapshot.get("total_minutes")
        target = (snapshot.get("inputs") or {}).get("target_hourly")
        if minutes and target and minutes > 0 and target > 0:
            target_amount = minutes * target / 60
            if target_amount > 0:
                hourly.append((received - cost, target_amount))

    complete_days = [sum(payments) for payments in days.values() if None not in payments]
    gross = sum(received for received, _ in expense_pairs)
    daily_average = mean(complete_days) if complete_days else 0
    measurements = (
        (100 * mean(comparable) if len(comparable) >= MIN_SAMPLE else None, len(comparable), count, "jobs"),
        (100 * sum(net for net, _ in hourly) / sum(target for _, target in hourly) if len(hourly) >= MIN_SAMPLE else None,
         len(hourly), count, "jobs"),
        (mean(fairness) if len(fairness) >= MIN_SAMPLE else None, len(fairness), count, "jobs"),
        (100 * (1 - sum(cost for _, cost in expense_pairs) / gross) if len(expense_pairs) >= MIN_SAMPLE and gross > 0 else None,
         len(expense_pairs), count, "jobs"),
        (100 * (1 - pstdev(complete_days) / daily_average) if len(complete_days) >= MIN_SAMPLE and daily_average > 0 else None,
         len(complete_days), len(days), "work dates"),
    )
    components = [
        {"name": name, "weight": weight, "score": round(_bound(score), 1) if score is not None else None,
         "sample": sample, "eligible": eligible, "unit": unit}
        for (name, weight, _), (score, sample, eligible, unit) in zip(COMPONENTS, measurements)
    ]
    available = [component for component in components if component["score"] is not None]
    coverage = sum(component["weight"] for component in available)
    score = (sum(component["score"] * component["weight"] for component in available) / coverage
             if len(available) >= 3 else None)
    suggestions = []
    if paid < count:
        suggestions.append("Record missing payouts to improve coverage.")
    if len(available) < 3:
        suggestions.append("Keep recording completed jobs, costs, and payouts across work dates.")
    elif min(item["score"] for item in available) < 100:
        weakest = min(available, key=lambda item: item["score"])["name"]
        suggestions.append(next(suggestion for name, _, suggestion in COMPONENTS if name == weakest))
    return {"score": round(score, 1) if score is not None else None, "components": components,
            "coverage": coverage, "paid_count": paid, "job_count": count, "suggestions": suggestions}
