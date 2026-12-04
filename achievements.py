"""Achievement badges. Pure functions of the stats dict from ``logic.get_stats``."""

ACHIEVEMENTS = [
    {
        "key": "first_blood",
        "name": "First Blood",
        "icon": "🩸",
        "description": "Complete 1 quest",
        "check": lambda s: s["completed"] >= 1,
    },
    {
        "key": "knowledge_seeker",
        "name": "Knowledge Seeker",
        "icon": "📚",
        "description": "Complete 5 quests",
        "check": lambda s: s["completed"] >= 5,
    },
    {
        "key": "scholar",
        "name": "Scholar",
        "icon": "🎓",
        "description": "Complete 10 quests",
        "check": lambda s: s["completed"] >= 10,
    },
    {
        "key": "xp_hunter",
        "name": "XP Hunter",
        "icon": "🏹",
        "description": "Earn 250 XP",
        "check": lambda s: s["total_xp"] >= 250,
    },
    {
        "key": "mastermind",
        "name": "Mastermind",
        "icon": "🧠",
        "description": "Reach Level 5",
        "check": lambda s: s["level"] >= 5,
    },
]


def get_achievements(stats: dict) -> list:
    """All achievements with an ``unlocked`` flag (no callables in the result)."""
    return [
        {
            "key": a["key"],
            "name": a["name"],
            "icon": a["icon"],
            "description": a["description"],
            "unlocked": bool(a["check"](stats)),
        }
        for a in ACHIEVEMENTS
    ]


def unlocked_keys(stats: dict) -> set:
    return {a["key"] for a in get_achievements(stats) if a["unlocked"]}
