"""Game rules for STUDY QUEST.

All state lives in SQLite (see ``db.py``). Every function takes an open
``sqlite3`` connection, so this module has no Streamlit dependency and is easy
to test. Level, achievements and streak are always derived from the stored
quest records, never kept as separate counters.
"""

from datetime import date, datetime, timedelta
from typing import Iterable, Optional

import achievements
import db

DIFFICULTY_XP = {"Easy": 10, "Medium": 25, "Hard": 50}
CATEGORIES = ["Python", "SQL", "Statistics", "Machine Learning", "Other"]
ALL_CATEGORIES = "All"
XP_PER_LEVEL = 100
RECENT_LIMIT = 5

RANKS = [
    "Novice Scholar",
    "Apprentice",
    "Adept",
    "Sage",
    "Archmage",
    "Grand Archmage",
]


def _timestamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M:%S")


# ----------------------------------------------------------------- quests ----
def add_quest(
    conn,
    title: str,
    difficulty: str,
    category: str = "Other",
    now: Optional[datetime] = None,
) -> dict:
    """Add a pending quest. Raises ValueError on invalid input."""
    title = (title or "").strip()
    if not title:
        raise ValueError("Quest title cannot be empty.")
    if difficulty not in DIFFICULTY_XP:
        raise ValueError(f"Unknown difficulty: {difficulty}")
    if category not in CATEGORIES:
        raise ValueError(f"Unknown category: {category}")

    quest_id = db.insert_quest(
        conn,
        title,
        category,
        difficulty,
        DIFFICULTY_XP[difficulty],
        _timestamp(now or datetime.now()),
    )
    return db.get_quest(conn, quest_id)


def complete_quest(conn, quest_id: int, now: Optional[datetime] = None) -> Optional[dict]:
    """Complete a pending quest and award its XP exactly once.

    Returns ``None`` if the quest is missing or was already completed (no XP is
    awarded), otherwise a dict with ``quest``, ``xp_gained``, ``leveled_up``,
    ``new_level`` and ``new_achievements`` (names unlocked by this completion).
    """
    now = now or datetime.now()
    quest = db.get_quest(conn, quest_id)
    if quest is None or quest["status"] != "Pending":
        return None

    before = get_stats(conn, now.date())
    if not db.mark_completed(conn, quest_id, _timestamp(now)):
        return None  # lost a race with another session: nothing awarded
    after = get_stats(conn, now.date())

    already = achievements.unlocked_keys(before)
    new_achievements = [
        a["name"] for a in achievements.get_achievements(after)
        if a["unlocked"] and a["key"] not in already
    ]
    completed = db.get_quest(conn, quest_id)
    return {
        "quest": completed,
        "xp_gained": completed["xp_earned"],
        "leveled_up": after["level"] > before["level"],
        "new_level": after["level"],
        "new_achievements": new_achievements,
    }


def delete_quest(conn, quest_id: int) -> bool:
    """Delete a quest record. Returns True if a row was removed.

    Total XP is derived from the stored records, so deleting a completed quest
    also removes the XP it earned; deleting a pending quest changes nothing.
    """
    return db.delete_quest(conn, quest_id)


def pending_quests(conn) -> list:
    return db.list_quests(conn, "Pending")


def completed_quests(conn) -> list:
    return db.list_quests(conn, "Completed")


def recent_completed(conn, limit: int = RECENT_LIMIT) -> list:
    return db.list_quests(conn, "Completed")[:limit]


# ----------------------------------------------------------------- search ----
def search_completed(conn, query: str = "", category: Optional[str] = None) -> list:
    """Completed quests filtered by text and/or category (newest first).

    ``query`` is matched case-insensitively against topic name and category.
    ``category`` of ``None`` or ``"All"`` means no category filter.
    """
    rows = db.list_quests(conn, "Completed")
    if category and category != ALL_CATEGORIES:
        rows = [r for r in rows if r["category"] == category]
    needle = (query or "").strip().casefold()
    if needle:
        rows = [
            r for r in rows
            if needle in r["title"].casefold() or needle in r["category"].casefold()
        ]
    return rows


# ------------------------------------------------------------ progression ----
def level_for_xp(total_xp: int) -> int:
    """Level 1 at 0 XP, +1 level for every 100 XP earned."""
    return total_xp // XP_PER_LEVEL + 1


def xp_into_level(total_xp: int) -> int:
    return total_xp % XP_PER_LEVEL


def level_progress(total_xp: int) -> float:
    """Progress towards the next level, from 0.0 to 1.0."""
    return xp_into_level(total_xp) / XP_PER_LEVEL


def rank_for_level(level: int) -> str:
    return RANKS[min(max(level, 1) - 1, len(RANKS) - 1)]


def calculate_streak(days: Iterable[date], today: date) -> int:
    """Consecutive days with a completed quest, ending today.

    If nothing was completed today yet, a streak ending yesterday is still
    alive (the player has until the end of today to extend it).
    """
    day_set = set(days)
    if today in day_set:
        cursor = today
    elif today - timedelta(days=1) in day_set:
        cursor = today - timedelta(days=1)
    else:
        return 0
    streak = 0
    while cursor in day_set:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def _completion_day(completed_at: Optional[str]) -> Optional[date]:
    try:
        return date.fromisoformat(completed_at[:10])
    except (TypeError, ValueError):
        return None


def get_stats(conn, today: Optional[date] = None) -> dict:
    """Everything the UI needs, computed from the database in one place."""
    today = today or date.today()
    quests = db.list_quests(conn)
    completed = [q for q in quests if q["status"] == "Completed"]
    total_xp = db.total_xp(conn)
    level = level_for_xp(total_xp)
    days = {d for d in (_completion_day(q["completed_at"]) for q in completed) if d}
    total = len(quests)

    return {
        "total_xp": total_xp,
        "level": level,
        "rank": rank_for_level(level),
        "xp_into_level": xp_into_level(total_xp),
        "xp_to_next": XP_PER_LEVEL - xp_into_level(total_xp),
        "level_progress": level_progress(total_xp),
        "completed": len(completed),
        "pending": total - len(completed),
        "total": total,
        "completion_pct": (len(completed) / total * 100) if total else 0.0,
        "streak": calculate_streak(days, today),
        "studied_today": today in days,
    }


def difficulty_breakdown(conn) -> dict:
    """Return {difficulty: (completed, total)} for each difficulty."""
    quests = db.list_quests(conn)
    result = {}
    for difficulty in DIFFICULTY_XP:
        of_kind = [q for q in quests if q["difficulty"] == difficulty]
        done = sum(1 for q in of_kind if q["status"] == "Completed")
        result[difficulty] = (done, len(of_kind))
    return result
