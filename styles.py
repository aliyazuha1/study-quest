"""Dark + purple RPG theme for STUDY QUEST."""

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@600;800&family=Inter:wght@400;500;600&display=swap');

:root {
    --sq-bg: #0e0b1a;
    --sq-card: #1a1530;
    --sq-card-2: #231c42;
    --sq-border: #2f2656;
    --sq-purple: #8b5cf6;
    --sq-purple-light: #c4b5fd;
    --sq-text: #ede9fe;
    --sq-muted: #a79fcb;
}

html, body, .stApp {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: radial-gradient(circle at top right, #1d1440 0%, var(--sq-bg) 45%);
    color: var(--sq-text);
}
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 2rem; max-width: 1100px; }

h1, h2, h3, .sq-title {
    font-family: 'Cinzel', serif !important;
    letter-spacing: 0.04em;
    color: var(--sq-text);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #120e24;
    border-right: 1px solid var(--sq-border);
}

/* Cards */
.sq-card {
    background: linear-gradient(145deg, var(--sq-card) 0%, var(--sq-card-2) 100%);
    border: 1px solid var(--sq-border);
    border-radius: 16px;
    padding: 1.1rem 1.25rem;
    box-shadow: 0 4px 24px rgba(139, 92, 246, 0.10);
    margin-bottom: 1rem;
    transition: transform .15s ease, box-shadow .15s ease;
}
.sq-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 28px rgba(139, 92, 246, 0.25);
}
.sq-stat-icon { font-size: 1.6rem; }
.sq-stat-label {
    color: var(--sq-muted);
    font-size: .75rem;
    text-transform: uppercase;
    letter-spacing: .12em;
    margin-top: .25rem;
}
.sq-stat-value {
    font-family: 'Cinzel', serif;
    font-size: 2rem;
    font-weight: 800;
    color: var(--sq-purple-light);
    line-height: 1.2;
}
.sq-stat-sub { color: var(--sq-muted); font-size: .8rem; }

/* Hero */
.sq-hero {
    background: linear-gradient(120deg, #4c1d95 0%, #7c3aed 55%, #a78bfa 100%);
    border-radius: 20px;
    padding: 1.5rem 1.75rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 8px 32px rgba(124, 58, 237, 0.35);
}
.sq-hero h1 { margin: 0; font-size: 2.1rem; color: #fff; }
.sq-hero p { margin: .25rem 0 0; color: #ede9fe; }

/* XP bar */
.sq-bar-head {
    display: flex; justify-content: space-between;
    color: var(--sq-muted); font-size: .85rem; margin-bottom: .4rem;
}
.sq-bar {
    width: 100%; height: 16px; background: #0e0b1a;
    border: 1px solid var(--sq-border); border-radius: 999px; overflow: hidden;
}
.sq-bar-fill {
    height: 100%;
    background: linear-gradient(90deg, #6d28d9, #a78bfa);
    border-radius: 999px;
    box-shadow: 0 0 12px rgba(167, 139, 250, .7);
}

/* Quest rows + badges */
.sq-quest-title { font-weight: 600; font-size: 1.05rem; color: var(--sq-text); }
.sq-quest-meta { color: var(--sq-muted); font-size: .85rem; margin-top: .2rem; }
.sq-badge {
    display: inline-block; padding: .1rem .6rem; border-radius: 999px;
    font-size: .72rem; font-weight: 600; letter-spacing: .05em; margin-right: .4rem;
}
.sq-easy   { background: rgba(52, 211, 153, .15); color: #6ee7b7; border: 1px solid #34d399; }
.sq-medium { background: rgba(251, 191, 36, .15); color: #fcd34d; border: 1px solid #fbbf24; }
.sq-hard   { background: rgba(248, 113, 113, .15); color: #fca5a5; border: 1px solid #f87171; }
.sq-done { text-decoration: line-through; opacity: .7; }

.sq-cat { background: rgba(139, 92, 246, .15); color: var(--sq-purple-light); border: 1px solid var(--sq-purple); }

/* Achievements */
.sq-ach-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: .8rem; margin-bottom: 1rem;
}
.sq-ach {
    border-radius: 14px; padding: .9rem .8rem; text-align: center;
    border: 1px solid var(--sq-border);
}
.sq-ach-on {
    background: linear-gradient(145deg, #3b1f7a 0%, #5b32b4 100%);
    border-color: var(--sq-purple);
    box-shadow: 0 0 18px rgba(139, 92, 246, .45);
}
.sq-ach-off { background: var(--sq-card); opacity: .55; filter: grayscale(.8); }
.sq-ach-icon { font-size: 1.8rem; }
.sq-ach-name { font-family: 'Cinzel', serif; font-weight: 800; color: var(--sq-text); margin-top: .2rem; }
.sq-ach-desc { color: var(--sq-muted); font-size: .78rem; margin-top: .15rem; }
.sq-ach-state { font-size: .65rem; letter-spacing: .12em; margin-top: .4rem; color: var(--sq-purple-light); }

/* Recent activity */
.sq-activity {
    display: flex; justify-content: space-between; align-items: center; gap: 1rem;
    padding: .6rem 0; border-bottom: 1px solid var(--sq-border);
}
.sq-activity:last-child { border-bottom: none; }
.sq-activity-xp { font-family: 'Cinzel', serif; font-weight: 800; color: var(--sq-purple-light); white-space: nowrap; }

/* Bordered Streamlit containers (quest rows) */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
}

/* Buttons */
.stButton > button, .stFormSubmitButton > button {
    border-radius: 10px;
    border: 1px solid var(--sq-purple);
    background: transparent;
    color: var(--sq-purple-light);
    font-weight: 600;
    width: 100%;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: var(--sq-purple);
    color: #fff;
    border-color: var(--sq-purple);
}

/* Responsive */
@media (max-width: 768px) {
    .block-container { padding: 1rem .75rem; }
    .sq-hero h1 { font-size: 1.5rem; }
    .sq-stat-value { font-size: 1.5rem; }
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
