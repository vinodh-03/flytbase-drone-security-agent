import json
import sqlite3
from pathlib import Path


class DroneDatabase:
    def __init__(self, database_path: str | Path = "data/drone_security.db"):
        self.database_path = str(database_path)

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS frames (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    frame_number INTEGER NOT NULL,
                    description TEXT NOT NULL,
                    telemetry_json TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                )
            """)
            connection.execute("CREATE INDEX IF NOT EXISTS idx_frames_timestamp ON frames(timestamp)")
            # Remove exact duplicate frames left by repeated sample-scenario clicks.
            connection.execute("""
                DELETE FROM frames
                WHERE id NOT IN (
                    SELECT MIN(id) FROM frames
                    GROUP BY timestamp, frame_number, description, telemetry_json
                )
            """)
            connection.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_frames_unique
                ON frames(timestamp, frame_number, description, telemetry_json)
            """)
            # Keep one copy of any identical legacy alerts before enforcing uniqueness.
            connection.execute("""
                DELETE FROM alerts
                WHERE id NOT IN (
                    SELECT MIN(id) FROM alerts
                    GROUP BY severity, message, timestamp
                )
            """)
            connection.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_alerts_unique
                ON alerts(severity, message, timestamp)
            """)

    def add_frame(self, timestamp: str, frame_number: int, description: str, telemetry: dict):
        with self._connect() as connection:
            connection.execute(
                """INSERT OR IGNORE INTO frames
                   (timestamp, frame_number, description, telemetry_json)
                   VALUES (?, ?, ?, ?)""",
                (timestamp, frame_number, description, json.dumps(telemetry)),
            )

    def get_recent_frames(self, limit: int = 50) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM frames ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [self._frame_dict(row) for row in rows][::-1]

    def search_frames(self, query: str, limit: int = 100) -> list[dict]:
        pattern = f"%{query.strip()}%"
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT * FROM frames
                   WHERE description LIKE ? OR telemetry_json LIKE ? OR timestamp LIKE ?
                   ORDER BY timestamp DESC LIMIT ?""",
                (pattern, pattern, pattern, limit),
            ).fetchall()
        return [self._frame_dict(row) for row in rows]

    def add_alert(self, severity: str, message: str, timestamp: str):
        with self._connect() as connection:
            connection.execute(
                """INSERT OR IGNORE INTO alerts(severity, message, timestamp)
                   VALUES (?, ?, ?)""",
                (severity, message, timestamp),
            )

    def get_alerts(self, limit: int = 50) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def _frame_dict(row):
        result = dict(row)
        result["telemetry"] = json.loads(result.pop("telemetry_json"))
        return result
