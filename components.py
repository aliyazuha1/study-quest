"""Small reusable HTML building blocks."""

import html

import streamlit as st


def _md(markup: str) -> None:
    # Collapse whitespace so Markdown never treats indented lines as code.
    st.markdown(" ".join(markup.split()), unsafe_allow_html=True)


def stat_card(icon: str, label: str, value, sub: str = "") -> None:
    _md(
        f'<div class="sq-card">'
        f'<div class="sq-stat-icon">{icon}</div>'
        f'<div class="sq-stat-label">{html.escape(label)}</div>'
        f'<div class="sq-stat-value">{html.escape(str(value))}</div>'
        f'<div class="sq-stat-sub">{html.escape(sub)}</div>'
        f"</div>"
    )


def progress_bar_html(fraction: float, left: str, right: str) -> str:
    pct = max(0.0, min(1.0, fraction)) * 100
    return (
        f'<div class="sq-bar-head"><span>{html.escape(left)}</span>'
        f"<span>{html.escape(right)}</span></div>"
        f'<div class="sq-bar"><div class="sq-bar-fill" style="width:{pct:.1f}%"></div></div>'
    )


def progress_card(fraction: float, left: str, right: str) -> None:
    """XP / completion bar wrapped in a card (single HTML block)."""
    _md(f'<div class="sq-card">{progress_bar_html(fraction, left, right)}</div>')


def difficulty_badge(difficulty: str) -> str:
    return (
        f'<span class="sq-badge sq-{difficulty.lower()}">'
        f"{html.escape(difficulty.upper())}</span>"
    )


def quest_info(quest: dict) -> None:
    """One quest row. ``quest`` is a database row dict (see ``db.py``)."""
    completed = quest["status"] == "Completed"
    done_cls = " sq-done" if completed else ""
    xp = quest["xp_earned"] if completed else quest["xp_reward"]
    _md(
        f'<div class="sq-quest-title{done_cls}">📜 {html.escape(quest["title"])}</div>'
        f'<div class="sq-quest-meta">{difficulty_badge(quest["difficulty"])}'
        f'<span class="sq-badge sq-cat">{html.escape(quest["category"])}</span>'
        f"⭐ {xp} XP</div>"
    )


def achievement_grid(items: list) -> None:
    """Unlocked badges glow purple; locked ones are greyed out."""
    cells = "".join(
        f'<div class="sq-ach {"sq-ach-on" if a["unlocked"] else "sq-ach-off"}">'
        f'<div class="sq-ach-icon">{a["icon"] if a["unlocked"] else "🔒"}</div>'
        f'<div class="sq-ach-name">{html.escape(a["name"])}</div>'
        f'<div class="sq-ach-desc">{html.escape(a["description"])}</div>'
        f'<div class="sq-ach-state">{"UNLOCKED" if a["unlocked"] else "LOCKED"}</div>'
        f"</div>"
        for a in items
    )
    _md(f'<div class="sq-ach-grid">{cells}</div>')


def activity_list(quests: list) -> None:
    """Latest completed quests as compact rows."""
    rows = "".join(
        f'<div class="sq-activity">'
        f'<div><div class="sq-quest-title">✅ {html.escape(q["title"])}</div>'
        f'<div class="sq-quest-meta">{difficulty_badge(q["difficulty"])}'
        f'<span class="sq-badge sq-cat">{html.escape(q["category"])}</span>'
        f'{html.escape((q["completed_at"] or "")[:16])}</div></div>'
        f'<div class="sq-activity-xp">+{q["xp_earned"]} XP</div>'
        f"</div>"
        for q in quests
    )
    _md(f'<div class="sq-card">{rows}</div>')


def hero(title: str, subtitle: str) -> None:
    _md(
        f'<div class="sq-hero"><h1>{html.escape(title)}</h1>'
        f"<p>{html.escape(subtitle)}</p></div>"
    )
