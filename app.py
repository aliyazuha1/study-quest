"""STUDY QUEST - a gamified study tracker. Run with: streamlit run app.py"""

import streamlit as st

import db
import logic
import styles
import views

st.set_page_config(page_title="STUDY QUEST", page_icon="⚔️", layout="wide")

PAGES = {
    "🏰 Dashboard": views.render_dashboard,
    "📜 Quest Board": views.render_board,
    "➕ New Quest": views.render_create,
    "🏛️ Quest History": views.render_history,
    "📈 Progress": views.render_progress,
}


def show_notice() -> None:
    """Show one-off feedback (set before a rerun) and clear it."""
    notice = st.session_state.get("notice")
    if not notice:
        return
    st.session_state["notice"] = None

    if notice.get("already_done"):
        st.warning("That quest was already completed or no longer exists. No XP was awarded.")
    elif "deleted" in notice:
        if notice["deleted"]:
            st.toast("Quest deleted.", icon="🗑️")
        else:
            st.warning("That quest no longer exists.")
    else:
        st.toast(f"Quest complete! +{notice['xp']} XP", icon="✅")
        if notice["leveled_up"]:
            st.balloons()
            st.success(f"🎉 LEVEL UP! You reached Level {notice['level']}! Congratulations, adventurer!")
        else:
            st.success(f"✅ \"{notice['title']}\" completed! +{notice['xp']} XP")
        for name in notice.get("achievements", []):
            st.success(f"🏅 Achievement unlocked: **{name}**")


def main() -> None:
    if "notice" not in st.session_state:
        st.session_state["notice"] = None
    styles.inject_css()

    # One short-lived connection per script run; the data lives in the SQLite file,
    # so it survives browser refreshes and application restarts.
    conn = db.connect()
    try:
        stats = logic.get_stats(conn)
        with st.sidebar:
            st.markdown("## ⚔️ STUDY QUEST")
            st.caption(
                f"Level {stats['level']} · {stats['rank']} · {stats['total_xp']} XP · "
                f"🔥 {stats['streak']}"
            )
            page = st.radio("Navigate", list(PAGES), label_visibility="collapsed")

        show_notice()
        PAGES[page](conn)
    finally:
        conn.close()


main()
