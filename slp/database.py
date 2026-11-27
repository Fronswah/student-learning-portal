"""Task 7: PostgreSQL integration with psycopg2.

Connection settings come from environment variables (12-factor style) so no
credentials are stored in the source code (DPG: privacy & security).
"""
import os
from contextlib import contextmanager
from pathlib import Path

import psycopg2
import psycopg2.extras

ROOT = Path(__file__).resolve().parent.parent


def default_settings():
    return {
        "host": os.getenv("SLP_DB_HOST", "localhost"),
        "port": int(os.getenv("SLP_DB_PORT", "5432")),
        "dbname": os.getenv("SLP_DB_NAME", "student_portal"),
        "user": os.getenv("SLP_DB_USER", "slp"),
        "password": os.getenv("SLP_DB_PASSWORD", "slp_pass"),
    }


class Database:
    """Thin wrapper owning one connection and exposing safe, parameterised queries."""

    def __init__(self, **settings):
        self.settings = settings or default_settings()
        self._conn = None

    def connect(self):
        if self._conn is None or self._conn.closed:
            self._conn = psycopg2.connect(**self.settings)
        return self._conn

    def close(self):
        if self._conn and not self._conn.closed:
            self._conn.close()

    @contextmanager
    def cursor(self):
        """Transaction scope: commit on success, rollback on any error."""
        conn = self.connect()
        cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        try:
            yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cur.close()

    def query(self, sql, params=()):
        with self.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def execute(self, sql, params=()):
        with self.cursor() as cur:
            cur.execute(sql, params)
            return cur.rowcount

    def run_script(self, filename):
        sql = (ROOT / filename).read_text(encoding="utf-8")
        with self.cursor() as cur:
            cur.execute(sql)

    def has_schema(self):
        rows = self.query("SELECT to_regclass('public.students') AS t")
        return rows[0]["t"] is not None
