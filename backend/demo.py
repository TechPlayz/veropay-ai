"""Launch a new fictional dataset with ordinary password authentication."""

from contextlib import closing
from datetime import date, timedelta
from getpass import getpass
from pathlib import Path
from secrets import token_hex, token_urlsafe

import uvicorn

from app.config import Settings, request_settings
from app.database import get_db
from app.init_db import init_db
from app.main import create_app
from app.models.job import CompletedAnalysis
from app.routes.rides import analyze_ride
from app.schemas import RideAnalyzeRequest
from app.services.auth_service import password_hash
from app.services.earnings_models import synthetic_records
from app.services.job_service import complete_analysis
from app.services.user_service import create_user

EMAIL = "demo@veropay.example"


def seed(settings: Settings, password: str) -> None:
    directory = settings.database_path.parent
    directory.mkdir(exist_ok=True)
    settings.database_path.touch(exist_ok=False)
    init_db(settings.database_path)
    token = request_settings.set(settings)
    try:
        user = create_user(name="Asha Demo", email=EMAIL, phone="5550109001",
                           password_hash=password_hash(password),
                           vehicle_make="Honda", vehicle_model="Activa", fuel_type="Petrol", mileage=45)
        with closing(get_db()) as db, db:
            db.execute("UPDATE users SET is_demo = 1 WHERE id = ?", (user["id"],))
        for index, record in enumerate(synthetic_records(42, 41)):
            ride = analyze_ride(RideAnalyzeRequest(
                vehicle_id=1, platform=record["platform"], city="Fictional City",
                offered_fare=record["expected"], distance_km=record["distance"],
                duration_minutes=round(record["minutes"]), traffic_level="Medium", weather="Sunny",
                fuel_price=105, operating={
                    "pickup_km": 1.2, "waiting_minutes": 4, "efficiency": 42,
                    "maintenance_per_km": 1.4, "target_hourly": 240,
                },
            ), user)
            if index < 38:
                complete_analysis(ride["id"], CompletedAnalysis(
                    ride_date=date.today() - timedelta(days=12 - index // 3),
                    actual_payout=None if index in {33, 36} else record["actual"],
                ), user["id"])
    finally:
        request_settings.reset(token)


def main():
    password = getpass("Choose a new fictional demo password (8–72 bytes): ")
    if not 8 <= len(password) or len(password.encode("utf-8")) > 72 or "\x00" in password:
        raise SystemExit("Choose a password that meets the length requirements.")
    path = Path(__file__).resolve().parent / "demo-data" / f"synthetic-{token_hex(6)}.sqlite"
    settings = Settings(database_path=path, jwt_secret=token_urlsafe(48))
    seed(settings, password)
    print(f"Synthetic demo ready. Sign in as {EMAIL} with the password you just entered.")
    uvicorn.run(create_app(settings), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
