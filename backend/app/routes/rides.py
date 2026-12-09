import json

from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.schemas import RideAnalysisResponse, RideAnalyzeRequest
from app.services.auth_service import get_current_user
from app.services.fairness_engine import calculate_fairness
from app.services.fairness_v2 import Scenario, calculate_v2
from app.services.ride_decision import DecisionWeights, score_ride

router = APIRouter(prefix="/api/rides", tags=["rides"])


def _row_to_ride(row) -> dict:
    data = dict(row)
    data["v2"] = json.loads(data.pop("v2_snapshot")) if data.get("v2_snapshot") else None
    return data


@router.post("/analyze", response_model=RideAnalysisResponse, status_code=201)
def analyze_ride(payload: RideAnalyzeRequest, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    try:
        vehicle = conn.execute(
            "SELECT * FROM vehicles WHERE id = ?", (payload.vehicle_id,)
        ).fetchone()
        if vehicle is None:
            raise HTTPException(status_code=404, detail="Vehicle not found")

        mileage = payload.mileage if payload.mileage is not None else vehicle["average_mileage"]
        maintenance = (
            payload.maintenance_cost_per_km
            if payload.maintenance_cost_per_km is not None
            else vehicle["maintenance_cost_per_km"]
        )

        try:
            result = calculate_fairness(
                offered_fare=payload.offered_fare,
                distance_km=payload.distance_km,
                duration_minutes=payload.duration_minutes,
                mileage=mileage,
                maintenance_cost_per_km=maintenance,
                fuel_price=payload.fuel_price,
                traffic_level=payload.traffic_level,
                weather=payload.weather,
                platform=payload.platform,
            )
        except ValueError:
            raise HTTPException(status_code=422, detail="Invalid traffic or weather selection.") from None

        scenario = Scenario(
            offered_fare=payload.offered_fare, distance_km=payload.distance_km,
            duration_minutes=payload.duration_minutes,
            **(payload.operating.model_dump() if payload.operating else {
                "energy_price": payload.fuel_price,
                "efficiency": max(0.01, mileage),
                "maintenance_per_km": min(maintenance, 100),
            }),
        )
        snapshot = json.dumps({"inputs": scenario.model_dump(), **calculate_v2(scenario)})
        cursor = conn.execute(
            """
            INSERT INTO rides (
                user_id, platform, city, offered_fare, distance_km, duration_minutes,
                traffic_level, weather, fuel_cost, maintenance_cost, time_cost,
                expected_fare, net_profit, fairness_score, recommendation, ai_explanation, v2_snapshot
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                current_user["id"], payload.platform, payload.city, payload.offered_fare,
                payload.distance_km, payload.duration_minutes,
                payload.traffic_level, payload.weather,
                result.fuel_cost, result.maintenance_cost, result.time_cost,
                result.expected_fare, result.net_profit, result.fairness_score,
                result.recommendation, result.ai_explanation, snapshot,
            ),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM rides WHERE id = ? AND user_id = ?",
                           (cursor.lastrowid, current_user["id"])).fetchone()
        return _row_to_ride(row)
    finally:
        conn.close()


@router.get("", response_model=list[RideAnalysisResponse])
def get_rides(current_user: dict = Depends(get_current_user)):
    conn = get_db()
    try:
        rows = conn.execute("SELECT rides.*, jobs.id AS job_id FROM rides LEFT JOIN jobs ON jobs.analysis_id = rides.id AND jobs.user_id = rides.user_id WHERE rides.user_id = ? ORDER BY rides.created_at DESC, rides.id DESC",
                            (current_user["id"],)).fetchall()
        return [_row_to_ride(r) for r in rows]
    finally:
        conn.close()


@router.get("/{ride_id}", response_model=RideAnalysisResponse)
def get_ride(ride_id: int, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    try:
        row = conn.execute("SELECT rides.*, jobs.id AS job_id FROM rides LEFT JOIN jobs ON jobs.analysis_id = rides.id AND jobs.user_id = rides.user_id WHERE rides.id = ? AND rides.user_id = ?",
                           (ride_id, current_user["id"])).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Ride not found")
        return _row_to_ride(row)
    finally:
        conn.close()


@router.post("/{ride_id}/decision")
def ride_decision(ride_id: int, weights: DecisionWeights,
                  current_user: dict = Depends(get_current_user)):
    return score_ride(get_ride(ride_id, current_user), weights)
