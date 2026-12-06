"""
Lightweight, session-scoped SQLite storage for audio analysis metadata.

Only stores non-sensitive prediction metadata (no audio bytes or file paths).
Using a per-session SQLite file prevents sharing one user's private analysis
history with another user on multi-tenant Streamlit Community Cloud instances.
"""
from __future__ import annotations

import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


MAX_HISTORY_ENTRIES = 50


def get_session_db_path(session_id: str) -> Path:
    """Return a private temp SQLite path scoped to the current user session."""
    safe_id = "".join(ch for ch in session_id if ch.isalnum() or ch in ("-", "_"))[:48] or "default"
    return Path(tempfile.gettempdir()) / f"dfvd_history_{safe_id}.db"


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path), timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                file_size_kb REAL NOT NULL,
                duration_sec REAL NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL NOT NULL,
                real_probability REAL NOT NULL,
                fake_probability REAL NOT NULL,
                inference_ms REAL NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def add_entry(
    db_path: Path,
    *,
    filename: str,
    file_size_kb: float,
    duration_sec: float,
    prediction: str,
    confidence: float,
    real_probability: float,
    fake_probability: float,
    inference_ms: float,
) -> int:
    init_db(db_path)
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    with _connect(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO analyses (
                filename, file_size_kb, duration_sec, prediction,
                confidence, real_probability, fake_probability,
                inference_ms, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                filename,
                round(file_size_kb, 1),
                round(duration_sec, 2),
                prediction,
                float(confidence),
                float(real_probability),
                float(fake_probability),
                round(inference_ms, 1),
                created_at,
            ),
        )
        conn.execute(
            f"DELETE FROM analyses WHERE id NOT IN (SELECT id FROM analyses ORDER BY id DESC LIMIT {MAX_HISTORY_ENTRIES})"
        )
        return int(cur.lastrowid)


def list_entries(db_path: Path) -> List[Dict]:
    if not db_path.exists():
        return []
    init_db(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM analyses ORDER BY id DESC LIMIT ?", (MAX_HISTORY_ENTRIES,)
        ).fetchall()
    return [dict(r) for r in rows]


def delete_entry(db_path: Path, entry_id: int) -> None:
    if not db_path.exists():
        return
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM analyses WHERE id = ?", (entry_id,))


def clear_entries(db_path: Path) -> None:
    if not db_path.exists():
        return
    with _connect(db_path) as conn:
        connection = conn
        connection.execute("DELETE FROM analyses")


def get_summary_stats(db_path: Path) -> Dict:
    """Return aggregate session counts, average confidence, and total duration."""
    entries = list_entries(db_path)
    total = len(entries)
    if total == 0:
        return {
            "total": 0,
            "real_count": 0,
            "fake_count": 0,
            "avg_confidence": 0.0,
            "total_duration_sec": 0.0,
        }
    real_count = sum(1 for e in entries if e["prediction"] == "REAL")
    return {
        "total": total,
        "real_count": real_count,
        "fake_count": total - real_count,
        "avg_confidence": sum(float(e["confidence"]) for e in entries) / total,
        "total_duration_sec": sum(float(e["duration_sec"]) for e in entries),
    }
