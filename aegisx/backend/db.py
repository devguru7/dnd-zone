"""Database helpers for AegisX.

Uses SQLite for MVP storage of events and alerts.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

DB_PATH = Path(__file__).resolve().parent / "aegisx.db"


def _connect() -> sqlite3.Connection:
    """Create a SQLite connection with row access by name."""
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Initialize the database schema if it does not exist."""
    with _connect() as connection:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                actor TEXT NOT NULL,
                payload TEXT NOT NULL,
                timestamp TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                threat_type TEXT NOT NULL,
                time TEXT NOT NULL,
                reason TEXT NOT NULL,
                confidence TEXT NOT NULL
            )
            """
        )
        connection.commit()


def add_event(event_type: str, actor: str, payload: Dict[str, Any], timestamp: str) -> None:
    """Insert a new event record."""
    with _connect() as connection:
        connection.execute(
            "INSERT INTO events (type, actor, payload, timestamp) VALUES (?, ?, ?, ?)",
            (event_type, actor, json.dumps(payload), timestamp),
        )
        connection.commit()


def list_events(limit: int = 100) -> List[Dict[str, Any]]:
    """Return recent events, newest first."""
    with _connect() as connection:
        rows = connection.execute(
            "SELECT type, actor, payload, timestamp FROM events ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {
            "type": row["type"],
            "actor": row["actor"],
            "payload": json.loads(row["payload"]),
            "timestamp": row["timestamp"],
        }
        for row in rows
    ]


def add_alert(threat_type: str, time: str, reason: str, confidence: str) -> None:
    """Insert a new alert record."""
    with _connect() as connection:
        connection.execute(
            "INSERT INTO alerts (threat_type, time, reason, confidence) VALUES (?, ?, ?, ?)",
            (threat_type, time, reason, confidence),
        )
        connection.commit()


def list_alerts(limit: int = 50) -> List[Dict[str, Any]]:
    """Return recent alerts, newest first."""
    with _connect() as connection:
        rows = connection.execute(
            "SELECT threat_type, time, reason, confidence FROM alerts ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [
        {
            "threat_type": row["threat_type"],
            "time": row["time"],
            "reason": row["reason"],
            "confidence": row["confidence"],
        }
        for row in rows
    ]
