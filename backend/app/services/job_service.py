import json
from contextlib import closing
from typing import Any, Dict, List, Optional

from app.database import get_db
from app.models.job import CompletedAnalysis, JobCreate
from app.services.fairness_engine import calculate_fairness

# Defaults used when the user has no vehicle profile stored.
_DEFAULT_MILEAGE = 40.0            # km/l  — conservative urban two-wheeler
_DEFAULT_MAINTENANCE = 1.20        # ₹/km
_DEFAULT_FUEL_PRICE = 105.0        # ₹/litre  — approximate Indian petrol price
_FAIRNESS_FLAG_THRESHOLD = 80.0    # rides below this score are flagged


def _row_to_dict(row) -> Dict[str, Any]:
    data = dict(row)
    if data.get("is_flagged") is not None:
        data["is_flagged"] = bool(data["is_flagged"])
    return data


def _get_user_vehicle(conn, user_id: int) -> Dict[str, Any]:
    """Return the stored vehicle profile for a user, or an empty dict."""
    row = conn.execute(
        "SELECT mileage, fuel_type FROM users WHERE id = ?", (user_id,)
    ).fetchone()
    return dict(row) if row else {}


def get_all_jobs(user_id: int) -> List[Dict[str, Any]]:
    conn = get_db()
    try:
        rows = conn.execute(
            "SELECT * FROM jobs WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
        return [_row_to_dict(row) for row in rows]
    finally:
        conn.close()


def get_job_by_id(job_id: int, user_id: int) -> Optional[Dict[str, Any]]:
    conn = get_db()
    try:
        row = conn.execute(
            "SELECT * FROM jobs WHERE id = ? AND user_id = ?",
            (job_id, user_id),
        ).fetchone()
        return _row_to_dict(row) if row else None
    finally:
        conn.close()


def create_job(job: JobCreate, user_id: int) -> Dict[str, Any]:
    conn = get_db()
    try:
        vehicle = _get_user_vehicle(conn, user_id)
        mileage = vehicle.get("mileage")
        if not mileage or mileage <= 0:
            mileage = _DEFAULT_MILEAGE

        result = calculate_fairness(
            offered_fare=job.fare,
            distance_km=job.distance,
            duration_minutes=job.duration,
            mileage=mileage,
            maintenance_cost_per_km=_DEFAULT_MAINTENANCE,
            fuel_price=_DEFAULT_FUEL_PRICE,
            traffic_level="Medium",
            weather="Sunny",
            platform=job.platform,
        )

        is_flagged = result.fairness_score < _FAIRNESS_FLAG_THRESHOLD
        difference = round(max(result.expected_fare - job.fare, 0), 2)

        cursor = conn.execute(
            """
            INSERT INTO jobs (
                user_id,
                platform,
                fare,
                distance,
                duration,
                expected_fare,
                difference,
                is_flagged,
                shift,
                ride_date, fairness_score, operating_cost, expected_payout
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                job.platform,
                job.fare,
                job.distance,
                job.duration,
                result.expected_fare,
                difference,
                int(is_flagged),
                job.shift,
                job.ride_date.isoformat(), result.fairness_score,
                round(result.fuel_cost + result.maintenance_cost, 2), job.fare,
            ),
        )
        conn.commit()

        created_job = conn.execute(
            "SELECT * FROM jobs WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return _row_to_dict(created_job)
    finally:
        conn.close()


def delete_job(job_id: int, user_id: int) -> bool:
    conn = get_db()
    try:
        cursor = conn.execute(
            "DELETE FROM jobs WHERE id = ? AND user_id = ?", (job_id, user_id)
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def complete_analysis(analysis_id: int, job: CompletedAnalysis, user_id: int):
    with closing(get_db()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        ride = db.execute("SELECT * FROM rides WHERE id = ? AND user_id = ?", (analysis_id, user_id)).fetchone()
        if ride is None:
            return None
        snapshot = json.loads(ride["v2_snapshot"] or "null")
        fair = snapshot["fair_compensation"] if snapshot else ride["expected_fare"]
        score = snapshot["fairness_score"] if snapshot else ride["fairness_score"]
        costs = snapshot["operating_cost"] if snapshot else round(ride["fuel_cost"] + ride["maintenance_cost"], 2)
        expected_payout = snapshot["expected_payout"] if snapshot else ride["offered_fare"]
        difference = round(max(0, fair - ride["offered_fare"]), 2) if fair is not None else None
        db.execute(
            """
            INSERT INTO jobs (
                user_id, analysis_id, platform, fare, distance, duration, expected_fare,
                difference, is_flagged, ride_date, fairness_score, operating_cost, expected_payout, actual_payout
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(analysis_id) DO NOTHING
            """,
            (user_id, analysis_id, ride["platform"], ride["offered_fare"], ride["distance_km"],
             ride["duration_minutes"], fair, difference, score is not None and score < 80,
             job.ride_date.isoformat(), score, costs, expected_payout, _round_payout(job.actual_payout)),
        )
        saved = db.execute("SELECT * FROM jobs WHERE analysis_id = ? AND user_id = ?",
                           (analysis_id, user_id)).fetchone()
        return _row_to_dict(saved) if saved else None


def _round_payout(amount: float | None) -> float | None:
    return round(amount, 2) if amount is not None else None


def update_payout(job_id: int, actual_payout: float | None, user_id: int):
    with closing(get_db()) as db, db:
        row = db.execute(
            "UPDATE jobs SET actual_payout = ? WHERE id = ? AND user_id = ? RETURNING *",
            (_round_payout(actual_payout), job_id, user_id),
        ).fetchone()
        return _row_to_dict(row) if row else None
