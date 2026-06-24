"""
database.py - SQLite-backed search history.

Public functions
----------------
init_db()                          -> None
save_search(city, temp_c, condition) -> None
get_history(limit)                 -> list[tuple]
clear_history()                    -> None
"""

from __future__ import annotations

import sqlite3
from datetime import datetime

import config


# ── internal ──────────────────────────────────────────────────────────────────

def _connect() -> sqlite3.Connection:
    return sqlite3.connect(config.DB_PATH)


# ── public API ────────────────────────────────────────────────────────────────

def init_db() -> None:
    """Create the searches table if it does not already exist."""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS searches (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                city      TEXT    NOT NULL,
                temp_c    REAL    NOT NULL,
                condition TEXT    NOT NULL,
                searched_at TEXT  NOT NULL
            )
            """
        )
        conn.commit()


def save_search(city: str, temp_c: float, condition: str) -> None:
    """Insert one row into the searches table."""
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO searches (city, temp_c, condition, searched_at)
            VALUES (?, ?, ?, ?)
            """,
            (city, temp_c, condition, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()


def get_history(limit: int = 50) -> list[tuple]:
    """
    Return the most recent *limit* searches as tuples:
    (id, city, temp_c, condition, searched_at)
    """
    with _connect() as conn:
        cursor = conn.execute(
            """
            SELECT id, city, temp_c, condition, searched_at
            FROM searches
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return cursor.fetchall()


def clear_history() -> None:
    """Delete all rows from the searches table."""
    with _connect() as conn:
        conn.execute("DELETE FROM searches")
        conn.commit()
