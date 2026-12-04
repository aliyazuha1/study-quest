"""SQLite storage layer for STUDY QUEST (standard-library ``sqlite3`` only).

The database file lives next to the app (``study_quest.db``). Set the
``STUDY_QUEST_DB`` environment variable to use a different file (the tests do).

Integrity rules enforced here:
* ``mark_completed`` only changes a row that is still ``Pending`` and reports
  whether it did, so XP can be awarded exactly once.
* Total XP is always ``SUM(xp_earned)`` over completed rows, so it can never
  drift from the stored quest records.
"""

import os
import sqlite3
from typing import Optional

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "study_quest.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS quests (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT    NOT NULL,
    category     TEXT    NOT NULL DEFAULT 'Other',
    difficulty   TEXT    NOT NULL CHECK (difficulty IN ('Easy', 'Medium', 'Hard')),
    xp_reward    INTEGER NOT NULL CHECK (xp_reward >= 0),
    xp_earned    INTEGER NOT NULL DEFAULT 0 CHECK (xp_earned >= 0),
    status       TEXT    NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Completed')),
    created_at   TEXT    NOT NULL,
    completed_at TEXT,
    CHECK (
        (status = 'Pending'   AND xp_earned = 0 AND completed_at IS NULL) OR
        (status = 'Completed' AND completed_at IS NOT NULL)
    )
);
CREATE INDEX IF NOT EXISTS idx_quests_status ON quests (status);
"""


def get_db_path() -> str:
    return os.environ.get("STUDY_QUEST_DB") or DEFAULT_DB_PATH


def connect(path: Optional[str] = None) -> sqlite3.Connection:
    """Open a connection (creating the file and table if needed)."""
    conn = sqlite3.connect(path or get_db_path(), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def insert_quest(
    conn: sqlite3.Connection,
    title: str,
    category: str,
    difficulty: str,
    xp_reward: int,
    created_at: str,
) -> int:
    with conn:
        cur = conn.execute(
            "INSERT INTO quests (title, category, difficulty, xp_reward, status, created_at) "
            "VALUES (?, ?, ?, ?, 'Pending', ?)",
            (title, category, difficulty, xp_reward, created_at),
        )
    return cur.lastrowid


def get_quest(conn: sqlite3.Connection, quest_id: int) -> Optional[dict]:
    row = conn.execute("SELECT * FROM quests WHERE id = ?", (quest_id,)).fetchone()
    return dict(row) if row else None


def list_quests(conn: sqlite3.Connection, status: Optional[str] = None) -> list:
    """All quests, or only 'Pending' / 'Completed'.

    Pending: oldest first. Completed: most recently completed first.
    """
    if status == "Completed":
        sql = "SELECT * FROM quests WHERE status = 'Completed' ORDER BY completed_at DESC, id DESC"
        params = ()
    elif status == "Pending":
        sql = "SELECT * FROM quests WHERE status = 'Pending' ORDER BY id ASC"
        params = ()
    elif status is None:
        sql = "SELECT * FROM quests ORDER BY id ASC"
        params = ()
    else:
        raise ValueError(f"Unknown status: {status}")
    return [dict(row) for row in conn.execute(sql, params)]


def mark_completed(conn: sqlite3.Connection, quest_id: int, completed_at: str) -> bool:
    """Complete a quest and record its XP in one atomic UPDATE.

    The ``status = 'Pending'`` guard makes this idempotent: a second call (double
    click, stale page, two browser tabs) changes nothing and returns False.
    """
    with conn:
        cur = conn.execute(
            "UPDATE quests SET status = 'Completed', xp_earned = xp_reward, completed_at = ? "
            "WHERE id = ? AND status = 'Pending'",
            (completed_at, quest_id),
        )
    return cur.rowcount == 1


def delete_quest(conn: sqlite3.Connection, quest_id: int) -> bool:
    with conn:
        cur = conn.execute("DELETE FROM quests WHERE id = ?", (quest_id,))
    return cur.rowcount == 1


def total_xp(conn: sqlite3.Connection) -> int:
    row = conn.execute(
        "SELECT COALESCE(SUM(xp_earned), 0) FROM quests WHERE status = 'Completed'"
    ).fetchone()
    return int(row[0])
