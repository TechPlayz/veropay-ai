import sqlite3
from pathlib import Path

from app.config import request_settings


def get_db(path: Path | None = None):
    conn = sqlite3.connect(path if path is not None else request_settings.get().database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
