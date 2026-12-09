import json
import sqlite3
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from app.config import Settings, request_settings
from app.init_db import init_db
from app.models.job import CompletedAnalysis
from app.services.dashboard_service import get_dashboard
from app.services.earnings_models import get_models, review_jobs, synthetic_records
from app.services.fairness_v2 import Scenario, calculate_v2
from app.services.job_service import complete_analysis, get_all_jobs, update_payout

TEST_DIR = Path(__file__).resolve().parent


class CalculationTests(unittest.TestCase):
    def test_operating_costs_fair_compensation_and_deductions(self):
        inputs = Scenario(offered_fare=150, distance_km=8, duration_minutes=25,
                          fuel_type="EV", efficiency=5, energy_price=10,
                          pickup_km=2, waiting_minutes=5, maintenance_per_km=1,
                          tolls=10, target_hourly=200, deduction_percent=20)
        result = calculate_v2(inputs)
        self.assertEqual(result["total_km"], 10)
        self.assertEqual(result["total_minutes"], 30)
        self.assertEqual(result["operating_cost"], 40)
        self.assertEqual(result["expected_payout"], 120)
        self.assertEqual(result["net_earnings"], 80)
        self.assertEqual(result["net_hourly"], 160)
        self.assertEqual(result["fair_compensation"], 175)
        self.assertEqual(result["compensation_gap"], 25)
        self.assertAlmostEqual(result["fairness_score"], 85.71)

    def test_validation_and_undefined_ratio(self):
        with self.assertRaises(ValidationError):
            Scenario(offered_fare=100, distance_km=5, duration_minutes=20, efficiency=0)
        value = calculate_v2(Scenario(offered_fare=100, distance_km=5, duration_minutes=20,
                                     energy_price=0, maintenance_per_km=0, target_hourly=0))
        self.assertEqual(value["fair_compensation"], 0)
        self.assertIsNone(value["fairness_score"])

    def test_evaluation_is_reproducible_and_models_return_predictions(self):
        train = synthetic_records(1500, 2026)
        holdout = synthetic_records(500, 2027)
        self.assertEqual(train, synthetic_records(1500, 2026))
        self.assertNotEqual(train[:500], holdout)
        model = get_models()
        self.assertEqual(model.metrics["evaluation_count"], 500)
        self.assertEqual(model.metrics["injected_count"], 48)
        self.assertGreater(model.metrics["f1"], 0.5)
        self.assertGreater(model.metrics["r2"], 0)
        self.assertEqual(len(model.predictions(holdout[:3])), 3)
        self.assertEqual(review_jobs([{"expected_payout": 100, "actual_payout": None}], model), [])


class CompletedJobTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=TEST_DIR, prefix="veropay-college-test-")
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "synthetic.sqlite"
        init_db(self.path)
        token = request_settings.set(Settings(self.path, token_urlsafe(48)))
        self.addCleanup(request_settings.reset, token)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO users (id, name) VALUES (1, 'Synthetic A'), (2, 'Synthetic B')")
            values = calculate_v2(Scenario(offered_fare=150, distance_km=5, duration_minutes=20))
            db.execute(
                """
                INSERT INTO rides (id, user_id, platform, offered_fare, distance_km, duration_minutes, v2_snapshot)
                VALUES (1, 1, 'Uber', 150, 5, 20, ?), (2, NULL, 'Uber', 150, 5, 20, NULL),
                       (3, 1, 'Uber', 150, 5, 20, ?)
                """, (json.dumps(values), json.dumps(values)),
            )

    def test_owner_scoping_idempotency_and_payout_accounting(self):
        completed = CompletedAnalysis(ride_date=date.today())
        self.assertIsNone(complete_analysis(1, completed, 2))
        self.assertIsNone(complete_analysis(2, completed, 1))
        self.assertEqual(get_dashboard(1)["completed_count"], 0)
        created = complete_analysis(1, completed, 1)
        repeated = complete_analysis(1, CompletedAnalysis(ride_date=date.today(), actual_payout=80), 1)
        self.assertEqual(repeated["id"], created["id"])
        self.assertIsNone(repeated["actual_payout"])
        self.assertEqual(len(get_all_jobs(1)), 1)
        self.assertEqual(get_all_jobs(2), [])
        self.assertIsNone(update_payout(created["id"], 500, 2))
        self.assertEqual(get_dashboard(1)["gross_earnings"], 0)
        update_payout(created["id"], 130, 1)
        stats = get_dashboard(1)
        self.assertEqual(stats["completed_count"], 1)
        self.assertEqual(stats["gross_earnings"], 130)
        self.assertEqual(stats["paid_count"], 1)
        self.assertEqual(stats["average_fairness"], created["fairness_score"])
        self.assertEqual(stats["weekly"][0]["amount"], 130)
        self.assertEqual(get_dashboard(1, platform="Other")["completed_count"], 0)
        self.assertEqual(get_dashboard(2)["completed_count"], 0)
        update_payout(created["id"], 0, 1)
        self.assertEqual(get_dashboard(1)["paid_count"], 1)
        update_payout(created["id"], None, 1)
        self.assertEqual(get_dashboard(1)["paid_count"], 0)

    def test_unknown_legacy_score_is_preserved(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT INTO jobs (user_id, platform, fare, distance, duration) VALUES (1, 'Uber', 42, 5, 20)")
        self.assertIsNone(get_all_jobs(1)[0]["fairness_score"])
        self.assertIsNone(get_dashboard(1)["average_fairness"])

    def test_additive_extension_on_old_job_schema(self):
        legacy_path = self.path.with_name("legacy.sqlite")
        with closing(sqlite3.connect(legacy_path)) as db, db:
            db.execute("CREATE TABLE jobs (id INTEGER PRIMARY KEY, fare REAL)")
            db.execute("INSERT INTO jobs VALUES (1, 90)")
        init_db(legacy_path)
        init_db(legacy_path)
        with closing(sqlite3.connect(legacy_path)) as db:
            self.assertEqual(db.execute(
                "SELECT fare, actual_payout, fairness_score, analysis_id FROM jobs"
            ).fetchone(), (90.0, None, None, None))
