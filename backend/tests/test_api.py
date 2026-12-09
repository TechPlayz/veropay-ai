import json
import sqlite3
import unittest
from contextlib import ExitStack, closing
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from secrets import token_urlsafe
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import jwt
from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings
from app.main import create_app

TEST_DIR = Path(__file__).resolve().parent
RIDE = {
    "platform": "Uber", "city": "Synthetic City", "vehicle_id": 1, "offered_fare": 135,
    "distance_km": 6, "duration_minutes": 22, "traffic_level": "Medium", "weather": "Sunny",
    "fuel_price": 100,
}
ROUTE = {"pickup": "Synthetic pickup", "dropoff": "Synthetic dropoff"}
CHAT = {"messages": [{"role": "user", "content": "Summarize this ride"}]}
PASSWORD = "synthetic-test-password"


def png(width=8, height=8):
    stream = BytesIO()
    with Image.new("RGB", (width, height)) as image:
        image.save(stream, format="PNG")
    return stream.getvalue()


class APITests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        directory = stack.enter_context(TemporaryDirectory(dir=TEST_DIR, prefix="veropay-test-"))
        self.path = Path(directory) / "synthetic.sqlite"
        self.settings = Settings(self.path, token_urlsafe(48), upload_bytes=1024, image_dimension=64)
        self.network = stack.enter_context(patch(
            "requests.sessions.Session.request", side_effect=AssertionError("Unexpected network call"),
        ))
        self.gemini = stack.enter_context(patch(
            "app.services.ai_service.chat_with_system", return_value="Synthetic response",
        ))
        self.client = stack.enter_context(TestClient(create_app(self.settings)))

    def register(self, number, client=None):
        client = client or self.client
        response = client.post("/api/auth/register", data={
            "name": f"Synthetic {number}", "email": f"synthetic{number}@example.test",
            "phone": f"555010{number:04}", "password": PASSWORD, "vehicle_make": "Honda",
        })
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertNotIn("password_hash", body["user"])
        return {"Authorization": "Bearer " + body["access_token"]}, body["user"]["id"]

    def test_startup_and_database_isolation(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertTrue(self.path.is_relative_to(TEST_DIR))
        other = replace(self.settings, database_path=self.path.with_name("other.sqlite"))
        identity, _ = self.register(1)
        with TestClient(create_app(other)) as second:
            self.assertEqual(second.get("/api/auth/me", headers=identity).status_code, 401)
            self.assertTrue(other.database_path.is_file())

    def test_default_startup_rejects_missing_secret_before_opening_db(self):
        unused = self.path.with_name("unused.sqlite")
        with patch("app.main.BACKEND_ENV_PATH", self.path.with_name(".env")), patch(
            "app.main.os.environ", {"VEROPAY_DATABASE_PATH": str(unused)}
        ):
            with self.assertRaisesRegex(RuntimeError, "VEROPAY_JWT_SECRET"):
                with TestClient(create_app()):
                    self.fail("Startup must reject missing signing configuration.")
        self.assertFalse(unused.exists())

    def test_dotenv_loads_fictional_settings_without_overriding_process_values(self):
        fixture = self.path.with_name(".env")
        fixture.write_text(
            "VEROPAY_DATABASE_PATH=dotenv-fixture.sqlite\n"
            f"VEROPAY_JWT_SECRET={self.settings.jwt_secret}\n"
            "VEROPAY_JWT_EXPIRE_MINUTES=30\n",
            encoding="utf-8",
        )
        with patch("app.main.BACKEND_ENV_PATH", fixture), patch(
            "app.main.os.environ", {"VEROPAY_JWT_EXPIRE_MINUTES": "90"}
        ):
            app = create_app()
        self.assertEqual(app.state.settings.database_path, Path("dotenv-fixture.sqlite"))
        self.assertEqual(app.state.settings.token_minutes, 90)

    def test_explicit_settings_skip_dotenv_and_provider_environment(self):
        with patch("app.main.load_dotenv") as loader, patch(
            "app.main.os.environ",
            {"GEMINI_API_KEY": "fictional", "ORS_API_KEY": "fictional", "VEROPAY_WEATHER_ENABLED": "true"},
        ):
            configured = create_app(self.settings).state.settings
        loader.assert_not_called()
        self.assertIs(configured, self.settings)
        self.assertFalse(configured.gemini_key or configured.ors_key or configured.weather_enabled)

    def test_valid_and_invalid_login(self):
        self.register(1)
        login = {"email": " SYNTHETIC1@EXAMPLE.TEST ", "password": PASSWORD}
        valid = self.client.post("/api/auth/login", json=login)
        self.assertEqual(valid.status_code, 200)
        self.assertNotIn("password_hash", valid.json()["user"])
        login["password"] = "incorrect-test-password"
        invalid = self.client.post("/api/auth/login", json=login)
        self.assertEqual(invalid.status_code, 401)
        self.assertNotIn("access_token", invalid.json())

    def test_expired_malformed_and_incomplete_tokens(self):
        _, user_id = self.register(1)
        now = datetime.now(timezone.utc)
        claims = {"sub": str(user_id), "aud": "access", "iss": "veropay",
                  "iat": now - timedelta(minutes=2), "exp": now - timedelta(minutes=1)}
        expired = jwt.encode(claims, self.settings.jwt_secret, algorithm="HS256")
        claims.pop("exp")
        incomplete = jwt.encode(claims, self.settings.jwt_secret, algorithm="HS256")
        claims["exp"] = now + timedelta(minutes=1)
        wrong_algorithm = jwt.encode(claims, self.settings.jwt_secret, algorithm="HS384")
        for token in ("malformed.test.token", expired, incomplete, wrong_algorithm):
            response = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
            self.assertEqual(response.status_code, 401)

    def test_unauthorized_endpoints_do_not_invoke_providers(self):
        with patch("app.routes.ocr.extract_ride_values") as ride_ocr, patch(
            "app.routes.ocr.extract_vehicle_info"
        ) as vehicle_ocr, patch("app.routes.route_info.get_route_info") as routing:
            self.assertEqual(self.client.post("/api/rides/analyze", json=RIDE).status_code, 401)
            self.assertEqual(self.client.get("/api/rides").status_code, 401)
            self.assertEqual(self.client.get("/api/rides/1").status_code, 401)
            self.assertEqual(self.client.post("/api/chat", json=CHAT).status_code, 401)
            self.assertEqual(self.client.post("/api/route-info", json=ROUTE).status_code, 401)
            for path in ("/ocr/ride", "/ocr/vehicle"):
                self.assertEqual(self.client.post(path, files={"file": ("sample.png", png())}).status_code, 401)
            for adapter in (ride_ocr, vehicle_ocr, routing, self.gemini, self.network):
                adapter.assert_not_called()

    def test_ride_owner_assignment_lists_and_cross_account_access(self):
        first, user_id = self.register(1)
        second, _ = self.register(2)
        created = self.client.post("/api/rides/analyze", headers=first, json={**RIDE, "user_id": 999})
        self.assertEqual(created.status_code, 201)
        own_id = created.json()["id"]
        self.assertNotIn("user_id", created.json())
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT user_id FROM rides").fetchone()[0], user_id)
        other = self.client.post("/api/rides/analyze", headers=second, json=RIDE)
        self.assertEqual(other.status_code, 201)
        self.assertEqual([row["id"] for row in self.client.get("/api/rides", headers=first).json()], [own_id])
        self.assertEqual([row["id"] for row in self.client.get("/api/rides", headers=second).json()],
                         [other.json()["id"]])
        self.assertEqual(self.client.get(f"/api/rides/{own_id}", headers=second).status_code, 404)
        self.assertEqual(self.client.get(f"/api/rides/{own_id}", headers=first).status_code, 200)

    def test_legacy_rows_and_other_accounts_are_excluded_from_private_chat(self):
        path = self.path.with_name("legacy.sqlite")
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE rides (id INTEGER PRIMARY KEY, platform TEXT, city TEXT, "
                       "offered_fare REAL, distance_km REAL, duration_minutes INTEGER, traffic_level TEXT, "
                       "weather TEXT, fuel_cost REAL, maintenance_cost REAL, time_cost REAL, expected_fare REAL, "
                       "net_profit REAL, fairness_score REAL, recommendation TEXT, ai_explanation TEXT, "
                       "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            db.execute("INSERT INTO rides (id, platform, offered_fare) VALUES (37, 'Synthetic legacy', 999)")
        configured = replace(self.settings, database_path=path, gemini_key="synthetic-placeholder")
        with TestClient(create_app(configured)) as client:
            first, _ = self.register(1, client)
            second, _ = self.register(2, client)
            self.assertEqual(client.get("/api/rides", headers=first).json(), [])
            self.assertEqual(client.get("/api/rides/37", headers=first).status_code, 404)
            self.assertEqual(client.post("/api/rides/analyze", headers=first, json=RIDE).status_code, 201)
            self.assertEqual(client.post("/api/rides/analyze", headers=second,
                                         json={**RIDE, "offered_fare": 246}).status_code, 201)
            self.assertEqual(client.post("/api/chat", headers=first,
                                         json={**CHAT, "use_web_search": True}).status_code, 422)
            self.gemini.assert_not_called()
            for identity, own_offer in ((first, 135), (second, 246)):
                self.assertEqual(client.post("/api/chat", headers=identity, json=CHAT).status_code, 200)
                context = self.gemini.call_args.args[0].split("(JSON data): ", 1)[1]
                self.assertEqual([item["offered_fare"] for item in json.loads(context)], [own_offer])
            self.network.assert_not_called()

    def test_chat_limits_and_sanitized_errors(self):
        configured = replace(self.settings, gemini_key="synthetic-placeholder")
        with TestClient(create_app(configured)) as client:
            headers, _ = self.register(1, client)
            for messages in ([CHAT["messages"][0]] * 13, [{"role": "user", "content": "x" * 4001}]):
                self.assertEqual(client.post("/api/chat", headers=headers,
                                             json={"messages": messages}).status_code, 422)
            self.gemini.assert_not_called()
            self.gemini.side_effect = RuntimeError("synthetic upstream detail")
            failure = client.post("/api/chat", headers=headers, json=CHAT)
            self.assertEqual(failure.status_code, 502)
            self.assertNotIn("synthetic upstream detail", failure.text)

    def test_oversized_invalid_and_unsupported_uploads(self):
        onboarding = self.client.post("/api/auth/onboarding").json()
        headers = {"Authorization": "Bearer " + onboarding["access_token"]}
        self.assertEqual(self.client.get("/api/auth/me", headers=headers).status_code, 401)
        for name, content, expected in (
            ("bulk.png", b"x" * 2048, 413),
            ("big-request.png", b"x" * (128 * 1024), 413),
            ("wrong.png", b"not an image", 415),
            ("wrong.png", b"%PDF-1.4", 415),
            ("wide.png", png(65, 8), 413),
        ):
            with self.subTest(name=name), patch("app.routes.ocr.extract_vehicle_info") as adapter:
                result = self.client.post("/ocr/vehicle", headers=headers,
                                          files={"file": (name, content, "image/png")})
                self.assertEqual(result.status_code, expected)
                adapter.assert_not_called()

    def test_manual_registration_and_provider_disabled_workflows(self):
        headers, _ = self.register(1)
        self.assertEqual(self.client.post("/api/rides/analyze", headers=headers, json=RIDE).status_code, 201)
        self.assertEqual(self.client.post("/api/chat", headers=headers, json=CHAT).status_code, 503)
        self.assertEqual(self.client.post("/api/route-info", headers=headers, json=ROUTE).status_code, 503)
        image = {"file": ("sample.png", png())}
        self.assertEqual(self.client.post("/ocr/ride", headers=headers, files=image).status_code, 503)
        self.assertEqual(self.client.post("/ocr/vehicle", headers=headers, files=image).status_code, 401)
        onboarding = self.client.post("/api/auth/onboarding").json()
        prefill = {"Authorization": "Bearer " + onboarding["access_token"]}
        self.assertEqual(self.client.post("/ocr/vehicle", headers=prefill, files=image).status_code, 503)
        self.network.assert_not_called()
        self.gemini.assert_not_called()

    def test_missing_weather_keeps_route_and_uses_approximate_coordinates(self):
        configured = replace(self.settings, ors_key="synthetic-placeholder", weather_enabled=True)
        geocode = Mock(status_code=200)
        geocode.json.return_value = {"features": [{"geometry": {"coordinates": [77.1234, 12.9876]}}]}
        directions = Mock(status_code=200)
        directions.json.return_value = {"routes": [{"summary": {"distance": 6000, "duration": 1200}}]}
        with TestClient(create_app(configured)) as client:
            headers, _ = self.register(1, client)
            with patch("app.services.location_service.requests.get", side_effect=[
                geocode, geocode, Mock(status_code=503),
            ]) as get, patch("app.services.location_service.requests.post", return_value=directions):
                result = client.post("/api/route-info", headers=headers, json=ROUTE)
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json(), {"distance_km": 6, "duration_minutes": 20, "weather": None})
                self.assertEqual(get.call_args.kwargs["params"]["latitude"], 12.99)
                self.assertEqual(get.call_args.kwargs["params"]["longitude"], 77.12)
        self.network.assert_not_called()

    def test_rate_limited_login(self):
        for _ in range(12):
            result = self.client.post("/api/auth/login", json={
                "email": "missing@example.test", "password": PASSWORD,
            })
            self.assertEqual(result.status_code, 401)
        result = self.client.post("/api/auth/login", json={
            "email": "missing@example.test", "password": PASSWORD,
        })
        self.assertEqual(result.status_code, 429)
        self.assertIn("Retry-After", result.headers)


    def test_completed_analysis_workflow_over_api(self):
        first, _ = self.register(1)
        second, _ = self.register(2)
        response = self.client.post("/api/rides/analyze", headers=first, json=RIDE)
        self.assertEqual(response.status_code, 201)
        ride = response.json()
        self.assertIsNotNone(ride["v2"])
        sale = {"ride_date": date.today().isoformat(), "actual_payout": 115}
        path = f"/jobs/from-analysis/{ride['id']}"
        self.assertEqual(self.client.post(path, headers=second, json=sale).status_code, 404)
        first_save = self.client.post(path, headers=first, json=sale)
        self.assertEqual(first_save.status_code, 200)
        job = first_save.json()
        self.assertEqual(self.client.post(path, headers=first, json=sale).json()["id"], job["id"])
        self.assertEqual(self.client.get("/jobs", headers=first).json()[0]["id"], job["id"])
        self.assertEqual(self.client.get("/api/dashboard", headers=first).json()["gross_earnings"], 115)
        self.assertEqual(self.client.get("/api/dashboard", headers=second).json()["completed_count"], 0)
        self.assertEqual(self.client.patch(f"/jobs/{job['id']}/payout", headers=second,
                                           json={"actual_payout": 200}).status_code, 404)


    def test_academic_endpoints_are_authenticated_and_owner_scoped(self):
        owner, _ = self.register(1)
        stranger, _ = self.register(2)
        created = self.client.post("/api/rides/analyze", headers=owner, json=RIDE).json()
        route = f"/api/rides/{created['id']}/decision"
        self.assertEqual(self.client.post(route, json={}).status_code, 401)
        self.assertEqual(self.client.post(route, headers=stranger, json={}).status_code, 404)
        self.assertIsNotNone(self.client.post(route, headers=owner, json={}).json()["score"])
        self.assertEqual(self.client.get("/api/intelligence/lab").status_code, 401)
        self.assertEqual(self.client.get("/api/intelligence/lab", headers=owner).json()["evaluation_count"], 500)

        shift = {"start": "09:00", "end": "20:00", "platform": "Uber", "max_work_minutes": 180,
                 "break_minutes": 45, "fuel_type": "Petrol", "energy_price": 105, "efficiency": 45,
                 "maintenance_per_km": 1.2, "distance_per_slot": 8}
        self.assertEqual(self.client.post("/api/intelligence/shift", json=shift).status_code, 401)
        self.assertEqual(self.client.post("/api/intelligence/shift", headers=owner, json=shift).status_code, 422)
        shift["break_minutes"] = 30
        self.assertEqual(self.client.post("/api/intelligence/shift", headers=owner, json=shift).status_code, 200)

        self.client.post(f"/jobs/from-analysis/{created['id']}", headers=owner,
                         json={"ride_date": date.today().isoformat(), "actual_payout": 125})
        self.assertEqual(self.client.get("/api/dashboard", headers=owner).json()["earnings_health"]["paid_count"], 1)
        empty_health = self.client.get("/api/dashboard", headers=stranger).json()["earnings_health"]
        self.assertEqual(empty_health["job_count"], 0)
        self.assertIsNone(empty_health["score"])
        self.network.assert_not_called()
        self.gemini.assert_not_called()
