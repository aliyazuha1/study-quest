"""Shared test helpers: each test gets its own throwaway SQLite file."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import db  # noqa: E402
import logic  # noqa: E402


class DbTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self._tmp.name, "test.db")
        self.conn = db.connect(self.path)

    def tearDown(self):
        self.conn.close()
        self._tmp.cleanup()

    def add(self, title="Topic", difficulty="Easy", category="Python", now=None):
        return logic.add_quest(self.conn, title, difficulty, category, now=now)

    def finish(self, title="Topic", difficulty="Easy", category="Python", when=None):
        """Create and complete a quest (optionally at a given datetime)."""
        quest = self.add(title, difficulty, category, now=when)
        logic.complete_quest(self.conn, quest["id"], now=when)
        return quest["id"]
