from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class AuditStore:
    def __init__(self, database_path: Path):
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL,
                    occurred_at TEXT NOT NULL,
                    resource_id TEXT NOT NULL,
                    drift_type TEXT NOT NULL,
                    policy_id TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    decision TEXT NOT NULL,
                    status TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )

    def record(self, payload: dict[str, Any]) -> int:
        event = payload["event"]
        policy = payload["policy"]
        risk = payload["risk"]
        remediation = payload["remediation"]
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO audit_events (
                    event_id, occurred_at, resource_id, drift_type, policy_id,
                    severity, risk_score, decision, status, actor, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event["event_id"],
                    event["occurred_at"],
                    event["resource_id"],
                    event["drift_type"],
                    policy["policy_id"],
                    policy["severity"],
                    risk["score"],
                    remediation["decision"],
                    remediation["status"],
                    event["actor"],
                    json.dumps(payload, sort_keys=True),
                ),
            )
            return int(cursor.lastrowid)

    def list_events(self, limit: int = 100) -> list[dict[str, Any]]:
        safe_limit = max(1, min(limit, 1000))
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, event_id, occurred_at, resource_id, drift_type,
                       policy_id, severity, risk_score, decision, status, actor
                FROM audit_events
                ORDER BY id DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def metrics(self) -> dict[str, Any]:
        with self._connect() as connection:
            total = connection.execute(
                "SELECT COUNT(*) AS count FROM audit_events"
            ).fetchone()["count"]
            grouped = connection.execute(
                """
                SELECT decision, COUNT(*) AS count
                FROM audit_events
                GROUP BY decision
                """
            ).fetchall()
            average = connection.execute(
                "SELECT AVG(risk_score) AS value FROM audit_events"
            ).fetchone()["value"]
        return {
            "total_events": total,
            "average_risk_score": round(float(average or 0), 2),
            "by_decision": {row["decision"]: row["count"] for row in grouped},
        }
