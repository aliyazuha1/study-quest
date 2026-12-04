import unittest
from datetime import datetime

from base import DbTestCase, db, logic


class QuestTests(DbTestCase):
    def test_xp_rewards(self):
        for diff, xp in (("Easy", 10), ("Medium", 25), ("Hard", 50)):
            self.assertEqual(self.add("t", diff)["xp_reward"], xp)

    def test_new_quest_has_all_fields(self):
        q = self.add("Joins", "Medium", "SQL", now=datetime(2026, 1, 2, 9, 30, 0))
        self.assertEqual(q["title"], "Joins")
        self.assertEqual(q["category"], "SQL")
        self.assertEqual(q["difficulty"], "Medium")
        self.assertEqual(q["status"], "Pending")
        self.assertEqual(q["xp_earned"], 0)
        self.assertEqual(q["created_at"], "2026-01-02 09:30:00")
        self.assertIsNone(q["completed_at"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.add("   ")
        with self.assertRaises(ValueError):
            self.add("x", "Insane")
        with self.assertRaises(ValueError):
            self.add("x", "Easy", "Cooking")
        self.assertEqual(logic.get_stats(self.conn)["total"], 0)

    def test_title_is_trimmed(self):
        self.assertEqual(self.add("  padded  ")["title"], "padded")

    def test_complete_records_xp_and_date(self):
        q = self.add("a", "Hard")
        result = logic.complete_quest(self.conn, q["id"], now=datetime(2026, 3, 4, 10, 0, 0))
        self.assertEqual(result["xp_gained"], 50)
        saved = db.get_quest(self.conn, q["id"])
        self.assertEqual(saved["status"], "Completed")
        self.assertEqual(saved["xp_earned"], 50)
        self.assertEqual(saved["completed_at"], "2026-03-04 10:00:00")

    def test_complete_missing_quest(self):
        self.assertIsNone(logic.complete_quest(self.conn, 999))

    def test_completion_percentage(self):
        self.assertEqual(logic.get_stats(self.conn)["completion_pct"], 0.0)
        a = self.add("a")
        self.add("b")
        logic.complete_quest(self.conn, a["id"])
        stats = logic.get_stats(self.conn)
        self.assertEqual(stats["completion_pct"], 50.0)
        self.assertEqual((stats["completed"], stats["pending"]), (1, 1))


class LevelTests(DbTestCase):
    def test_level_up_every_100_xp(self):
        self.assertEqual(logic.get_stats(self.conn)["level"], 1)
        ids = [self.add(f"q{i}", "Hard")["id"] for i in range(2)]
        r1 = logic.complete_quest(self.conn, ids[0])
        self.assertFalse(r1["leveled_up"])
        self.assertAlmostEqual(logic.get_stats(self.conn)["level_progress"], 0.5)
        r2 = logic.complete_quest(self.conn, ids[1])
        self.assertTrue(r2["leveled_up"])
        self.assertEqual(r2["new_level"], 2)
        stats = logic.get_stats(self.conn)
        self.assertEqual((stats["level"], stats["xp_into_level"]), (2, 0))

    def test_level_is_derived_from_total_xp(self):
        for xp, level in ((0, 1), (99, 1), (100, 2), (399, 4), (400, 5), (1000, 11)):
            self.assertEqual(logic.level_for_xp(xp), level)


class IntegrityTests(DbTestCase):
    def test_xp_cannot_be_awarded_twice(self):
        q = self.add("a", "Hard")
        self.assertIsNotNone(logic.complete_quest(self.conn, q["id"]))
        for _ in range(3):  # repeated clicks / reruns / stale pages
            self.assertIsNone(logic.complete_quest(self.conn, q["id"]))
        self.assertEqual(db.total_xp(self.conn), 50)

    def test_db_layer_is_idempotent_too(self):
        q = self.add("a", "Easy")
        self.assertTrue(db.mark_completed(self.conn, q["id"], "2026-01-01 00:00:00"))
        self.assertFalse(db.mark_completed(self.conn, q["id"], "2026-01-02 00:00:00"))
        self.assertEqual(db.get_quest(self.conn, q["id"])["completed_at"], "2026-01-01 00:00:00")

    def test_xp_not_reawarded_on_new_connection(self):
        """Simulates a browser refresh / app restart."""
        q = self.add("a", "Hard")
        logic.complete_quest(self.conn, q["id"])
        conn2 = db.connect(self.path)
        try:
            self.assertIsNone(logic.complete_quest(conn2, q["id"]))
            self.assertEqual(logic.get_stats(conn2)["total_xp"], 50)
        finally:
            conn2.close()

    def test_data_persists_across_connections(self):
        self.finish("Persist me", "Medium", "Statistics")
        self.conn.close()
        self.conn = db.connect(self.path)  # "restart"
        rows = logic.completed_quests(self.conn)
        self.assertEqual(
            [(r["title"], r["category"], r["xp_earned"]) for r in rows],
            [("Persist me", "Statistics", 25)],
        )

    def test_delete_pending_keeps_xp(self):
        self.finish("done", "Easy")
        pending = self.add("pending", "Hard")
        self.assertTrue(logic.delete_quest(self.conn, pending["id"]))
        self.assertFalse(logic.delete_quest(self.conn, pending["id"]))
        self.assertEqual(db.total_xp(self.conn), 10)
        self.assertEqual(logic.get_stats(self.conn)["pending"], 0)

    def test_delete_completed_removes_its_xp_and_record(self):
        a = self.finish("a", "Hard")
        self.finish("b", "Easy")
        self.assertEqual(db.total_xp(self.conn), 60)
        self.assertTrue(logic.delete_quest(self.conn, a))
        self.assertEqual(db.total_xp(self.conn), 10)
        self.assertEqual([q["title"] for q in logic.search_completed(self.conn)], ["b"])

    def test_database_rejects_inconsistent_rows(self):
        """The schema itself blocks XP on a pending quest."""
        q = self.add("a")
        with self.assertRaises(Exception):
            self.conn.execute("UPDATE quests SET xp_earned = 10 WHERE id = ?", (q["id"],))


if __name__ == "__main__":
    unittest.main()
