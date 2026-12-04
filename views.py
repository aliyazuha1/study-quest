"""Page renderers for STUDY QUEST. Every page receives an open sqlite3 connection."""

import streamlit as st

import achievements
import components as ui
import logic


# ------------------------------------------------------------- dashboard ----
def render_dashboard(conn) -> None:
    stats = logic.get_stats(conn)
    ui.hero(
        "⚔️ STUDY QUEST",
        f"Welcome back, {stats['rank']}. Complete quests to gain XP and level up!",
    )

    streak = stats["streak"]
    streak_sub = "study today to keep it alive" if streak and not stats["studied_today"] else "days in a row"
    row1 = st.columns(3)
    with row1[0]:
        ui.stat_card("🛡️", "Level", stats["level"], stats["rank"])
    with row1[1]:
        ui.stat_card("✨", "Total XP", stats["total_xp"], "experience earned")
    with row1[2]:
        ui.stat_card("🔥", "Daily Streak", streak, streak_sub)

    row2 = st.columns(3)
    with row2[0]:
        ui.stat_card("🏆", "Completed Quests", stats["completed"], "victories")
    with row2[1]:
        ui.stat_card("📜", "Pending Quests", stats["pending"], "awaiting you")
    with row2[2]:
        ui.stat_card("🎯", "Completion", f"{stats['completion_pct']:.0f}%", "of all quests")

    ui.progress_card(
        stats["level_progress"],
        f"Progress to Level {stats['level'] + 1}",
        f"{stats['xp_into_level']} / {logic.XP_PER_LEVEL} XP  ·  {stats['xp_to_next']} XP to go",
    )

    st.subheader("🏅 Achievements")
    badges = achievements.get_achievements(stats)
    unlocked = sum(1 for a in badges if a["unlocked"])
    st.caption(f"{unlocked} of {len(badges)} unlocked")
    ui.achievement_grid(badges)

    st.subheader("🕒 Recent Activity")
    recent = logic.recent_completed(conn)
    if recent:
        ui.activity_list(recent)
    else:
        st.info("No completed quests yet. Complete a quest on the **📜 Quest Board** to see it here.")

    if not stats["total"]:
        st.info("No quests yet. Head to **➕ New Quest** to begin your adventure!")


# ----------------------------------------------------------- quest board ----
def render_board(conn) -> None:
    st.header("📜 Quest Board")

    pending = logic.pending_quests(conn)
    if not pending:
        st.info("The board is empty. Create a new quest to earn XP!")
        return

    for quest in pending:
        with st.container(border=True):
            info, done_col, del_col = st.columns([6, 1.6, 1.4], vertical_alignment="center")
            with info:
                ui.quest_info(quest)
            with done_col:
                if st.button("✅ Complete", key=f"done_{quest['id']}"):
                    _on_complete(conn, quest["id"])
            with del_col:
                if st.button("🗑️ Delete", key=f"del_{quest['id']}"):
                    _on_delete(conn, quest["id"])


def _on_complete(conn, quest_id: int) -> None:
    result = logic.complete_quest(conn, quest_id)
    if result is None:
        # Stale page / double click: the database refused, so no XP was given.
        st.session_state["notice"] = {"already_done": True}
    else:
        st.session_state["notice"] = {
            "xp": result["xp_gained"],
            "title": result["quest"]["title"],
            "leveled_up": result["leveled_up"],
            "level": result["new_level"],
            "achievements": result["new_achievements"],
        }
    st.rerun()


def _on_delete(conn, quest_id: int) -> None:
    removed = logic.delete_quest(conn, quest_id)
    st.session_state["notice"] = {"deleted": removed}
    st.rerun()


# ---------------------------------------------------------- quest create ----
def render_create(conn) -> None:
    st.header("➕ New Quest")

    with st.form("new_quest_form", clear_on_submit=True):
        title = st.text_input("Quest name", placeholder="e.g. Practice SQL joins")
        category = st.selectbox("Category", logic.CATEGORIES)
        label_to_difficulty = {
            f"{d} (+{xp} XP)": d for d, xp in logic.DIFFICULTY_XP.items()
        }
        choice = st.radio("Difficulty", list(label_to_difficulty), horizontal=True)
        submitted = st.form_submit_button("⚔️ Accept Quest")

    if submitted:
        try:
            quest = logic.add_quest(conn, title, label_to_difficulty[choice], category)
        except ValueError as err:
            st.error(str(err))
        else:
            st.success(
                f"Quest accepted: **{quest['title']}** "
                f"({quest['category']}, {quest['difficulty']}, +{quest['xp_reward']} XP)"
            )


# -------------------------------------------------------------- progress ----
def render_progress(conn) -> None:
    st.header("📈 Progress")
    stats = logic.get_stats(conn)
    done, pending = stats["completed"], stats["pending"]
    pct = stats["completion_pct"]

    cols = st.columns(3)
    with cols[0]:
        ui.stat_card("🏆", "Completed", done)
    with cols[1]:
        ui.stat_card("📜", "Pending", pending)
    with cols[2]:
        ui.stat_card("🎯", "Completion", f"{pct:.0f}%")

    ui.progress_card(pct / 100, "Completed vs pending", f"{done} of {done + pending} quests")

    st.subheader("By difficulty")
    cols = st.columns(3)
    for col, (difficulty, (d, total)) in zip(cols, logic.difficulty_breakdown(conn).items()):
        with col:
            ui.stat_card("⭐", difficulty, f"{d} / {total}", f"+{logic.DIFFICULTY_XP[difficulty]} XP each")


# ---------------------------------------------------------- quest history ----
def render_history(conn) -> None:
    st.header("🏛️ Quest History")
    stats = logic.get_stats(conn)

    cols = st.columns(2)
    with cols[0]:
        ui.stat_card("🏆", "Total Completed Quests", stats["completed"])
    with cols[1]:
        ui.stat_card("✨", "Total XP Earned", stats["total_xp"])

    if not stats["completed"]:
        st.info("No completed quests yet. Finish a quest on the **📜 Quest Board** to start your history.")
        return

    search_col, filter_col = st.columns([3, 2])
    with search_col:
        query = st.text_input(
            "🔍 Search topics",
            key="history_query",
            placeholder="Search by topic name or category (not case sensitive)",
        )
    with filter_col:
        category = st.selectbox(
            "Category filter",
            [logic.ALL_CATEGORIES] + logic.CATEGORIES,
            key="history_category",
            format_func=lambda c: "All completed topics" if c == logic.ALL_CATEGORIES else c,
        )

    results = logic.search_completed(conn, query, category)
    st.caption(f"Showing {len(results)} of {stats['completed']} completed quests")

    if not results:
        st.warning("No completed quests match your search. Try a different keyword or category filter.")
        return

    table = [
        {
            "Topic": r["title"],
            "Category": r["category"],
            "Difficulty": r["difficulty"],
            "XP Earned": r["xp_earned"],
            "Completed On": r["completed_at"],
        }
        for r in results
    ]
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.caption(f"XP in this view: {sum(r['xp_earned'] for r in results)}")
