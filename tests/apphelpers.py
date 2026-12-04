"""Helpers for end-to-end tests: Streamlit's headless AppTest + a temp SQLite file."""

import os
import sqlite3
import sys
import tempfile
import unittest

from streamlit.testing.v1 import AppTest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "app.py")
sys.path.insert(0, ROOT)

PAGES = ("🏰 Dashboard", "📜 Quest Board", "➕ New Quest", "🏛️ Quest History", "📈 Progress")


def launch():
    """A fresh browser session (like a refresh) against the current DB file."""
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception, at.exception
    return at


def go(at, page):
    at.sidebar.radio[0].set_value(page).run()
    assert not at.exception, at.exception


def add_quest(at, title, difficulty, category="Python"):
    go(at, "➕ New Quest")
    at.text_input[0].set_value(title)
    at.selectbox[0].set_value(category)
    at.main.radio[0].set_value(difficulty)  # main-area radio, not sidebar nav
    at.button[0].click().run()
    assert not at.exception, at.exception


def click(at, key):
    next(b for b in at.button if b.key == key).click().run()
    assert not at.exception, at.exception


def db_rows(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in conn.execute("SELECT * FROM quests ORDER BY id")]
    finally:
        conn.close()


def total_xp(path):
    return sum(r["xp_earned"] for r in db_rows(path))


class AppTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "e2e.db")
        os.environ["STUDY_QUEST_DB"] = self.db_path
        self.at = launch()

    def tearDown(self):
        os.environ.pop("STUDY_QUEST_DB", None)
        self._tmp.cleanup()

    @staticmethod
    def page_text(at):
        parts = [m.value for m in at.markdown] + [s.value for s in at.success]
        parts += [i.value for i in at.info] + [w.value for w in at.warning]
        parts += [c.value for c in at.caption]
        return "\n".join(parts)
