import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException

from app.config import Settings
from app.database import get_db
from app.init_db import init_db
from app.limits import RateLimits

TEST_DIR = Path(__file__).resolve().parent


class FoundationTests(unittest.TestCase):
    def test_database_has_no_implicit_path(self):
        with self.assertRaises(LookupError):
            get_db()

    def test_missing_signing_configuration(self):
        with self.assertRaisesRegex(RuntimeError, "VEROPAY_JWT_SECRET"):
            Settings.from_env({}).validate()

    def test_fresh_schema_is_workspace_local(self):
        with TemporaryDirectory(dir=TEST_DIR, prefix="veropay-test-") as directory:
            path = Path(directory) / "synthetic.sqlite"
            init_db(path)
            with sqlite3.connect(path) as db:
                self.assertIn("user_id", {row[1] for row in db.execute("PRAGMA table_info(rides)")})
                self.assertEqual(db.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0], 6)
            db.close()

    def test_legacy_migration_is_additive_and_repeatable(self):
        with TemporaryDirectory(dir=TEST_DIR, prefix="veropay-test-") as directory:
            path = Path(directory) / "legacy.sqlite"
            db = sqlite3.connect(path)
            with db:
                db.execute("CREATE TABLE rides (id INTEGER PRIMARY KEY, created_at TEXT, platform TEXT)")
                db.execute("INSERT INTO rides VALUES (1, '2026-01-01', 'Synthetic')")
            db.close()
            init_db(path)
            init_db(path)
            db = get_db(path)
            try:
                row = db.execute("SELECT platform, user_id FROM rides").fetchone()
                self.assertEqual((row["platform"], row["user_id"]), ("Synthetic", None))
                self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute("INSERT INTO rides (id, user_id) VALUES (2, 999)")
            finally:
                db.close()

    def test_rate_limit_expires_and_isolated_by_subject(self):
        limiter = RateLimits()
        with patch("app.limits.monotonic", return_value=10):
            limiter.check("test", "first", 1, 30)
            limiter.check("test", "second", 1, 30)
            with self.assertRaises(HTTPException) as caught:
                limiter.check("test", "first", 1, 30)
            self.assertEqual(caught.exception.status_code, 429)
            self.assertGreater(int(caught.exception.headers["Retry-After"]), 0)
        with patch("app.limits.monotonic", return_value=41):
            limiter.check("test", "first", 1, 30)
