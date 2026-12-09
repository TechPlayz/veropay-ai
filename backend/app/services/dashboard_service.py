import json
from collections import defaultdict
from contextlib import closing
from datetime import date, timedelta

from app.database import get_db
from app.services.earnings_health import earnings_health


def get_dashboard(user_id: int, start: date | None = None, end: date | None = None,
                  platform: str | None = None) -> dict:
    start = start.isoformat() if start else None
    end = end.isoformat() if end else None
    with closing(get_db()) as db:
        db.execute("BEGIN")
        jobs = db.execute(
            """
            SELECT jobs.*, COALESCE(date(ride_date), date(jobs.created_at)) AS work_date,
                   rides.v2_snapshot AS health_snapshot
            FROM jobs LEFT JOIN rides ON rides.id = jobs.analysis_id AND rides.user_id = jobs.user_id
            WHERE jobs.user_id = ?
              AND (? IS NULL OR COALESCE(date(ride_date), date(jobs.created_at)) >= ?)
              AND (? IS NULL OR COALESCE(date(ride_date), date(jobs.created_at)) <= ?)
              AND (? IS NULL OR jobs.platform = ?)
            ORDER BY work_date, jobs.id
            """,
            (user_id, start, start, end, end, platform, platform),
        ).fetchall()
        recents = db.execute(
            """
            SELECT rides.id, rides.platform, rides.offered_fare, rides.fairness_score, rides.created_at,
                   jobs.id AS job_id, rides.v2_snapshot
            FROM rides LEFT JOIN jobs ON jobs.analysis_id = rides.id AND jobs.user_id = rides.user_id
            WHERE rides.user_id = ?
              AND (? IS NULL OR date(rides.created_at) >= ?)
              AND (? IS NULL OR date(rides.created_at) <= ?)
              AND (? IS NULL OR rides.platform = ?)
            ORDER BY rides.created_at DESC, rides.id DESC LIMIT 6
            """, (user_id, start, start, end, end, platform, platform),
        ).fetchall()
        platform_options = [row[0] for row in db.execute(
            "SELECT DISTINCT platform FROM jobs WHERE user_id = ? ORDER BY platform", (user_id,),
        )]

    daily = defaultdict(float)
    weekly = defaultdict(float)
    platforms = defaultdict(float)
    scores = []
    paid = 0
    net = expenses = gross = today_earnings = shortfall = 0
    cost_count = net_count = today_count = 0
    today = date.today().isoformat()
    bins = {"Below 70": 0, "70–79": 0, "80–89": 0, "90–100": 0}
    for job in jobs:
        actual, costs, score = job["actual_payout"], job["operating_cost"], job["fairness_score"]
        if job["work_date"] == today:
            today_count += 1
        if costs is not None:
            expenses += costs
            cost_count += 1
        if score is not None:
            scores.append(score)
            label = "Below 70" if score < 70 else "70–79" if score < 80 else "80–89" if score < 90 else "90–100"
            bins[label] += 1
        if job["expected_fare"] is not None:
            shortfall += max(0, job["expected_fare"] - job["fare"])
        if actual is None:
            continue
        paid += 1
        gross += actual
        if costs is not None:
            net += actual - costs
            net_count += 1
        if job["work_date"] == today:
            today_earnings += actual
        if job["work_date"]:
            day = date.fromisoformat(job["work_date"])
            daily[day.isoformat()] += actual
            weekly[(day - timedelta(days=day.weekday())).isoformat()] += actual
        platforms[job["platform"]] += actual

    def series(values):
        return [{"label": label, "amount": round(amount, 2)} for label, amount in sorted(values.items())]

    return {
        "today_earnings": round(today_earnings, 2), "ride_count": today_count,
        "gross_earnings": round(gross, 2), "net_earnings": round(net, 2) if net_count else None,
        "expenses": round(expenses, 2), "cost_count": cost_count, "net_count": net_count,
        "completed_count": len(jobs), "paid_count": paid, "scored_count": len(scores),
        "average_fairness": round(sum(scores) / len(scores), 2) if scores else None,
        "potential_lost_earnings": round(shortfall, 2),
        "daily": series(daily), "weekly": series(weekly), "platforms": series(platforms),
        "fairness_distribution": series(bins), "platform_options": platform_options,
        "recent_analyses": [_recent(row) for row in recents],
        "earnings_health": earnings_health(jobs),
    }


def _recent(row):
    data = dict(row)
    snapshot = data.pop("v2_snapshot")
    if snapshot:
        data["fairness_score"] = json.loads(snapshot)["fairness_score"]
    return data
