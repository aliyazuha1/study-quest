"""End-to-end tests: core flow, persistence across refresh, and XP integrity."""

import unittest

from apphelpers import PAGES, AppTestCase, add_quest, click, db_rows, go, launch, total_xp


class FlowTests(AppTestCase):
    def test_all_pages_render_when_empty(self):
        for page in PAGES:
            go(self.at, page)

    def test_empty_title_shows_error(self):
        add_quest(self.at, "   ", "Easy (+10 XP)")
        self.assertTrue(self.at.error)
        self.assertEqual(db_rows(self.db_path), [])

    def test_full_flow_with_level_up(self):
        at = self.at
        add_quest(at, "Hard one", "Hard (+50 XP)", "SQL")
        add_quest(at, "Hard two", "Hard (+50 XP)", "Python")
        add_quest(at, "Throwaway", "Easy (+10 XP)")
        self.assertEqual(len(db_rows(self.db_path)), 3)

        go(at, "📜 Quest Board")
        click(at, "done_1")
        self.assertEqual(total_xp(self.db_path), 50)
        self.assertFalse(any("LEVEL UP" in s.value for s in at.success))
        self.assertTrue(any("First Blood" in s.value for s in at.success))

        click(at, "done_2")
        self.assertEqual(total_xp(self.db_path), 100)
        self.assertTrue(any("LEVEL UP" in s.value for s in at.success))

        click(at, "del_3")
        rows = db_rows(self.db_path)
        self.assertEqual([r["id"] for r in rows], [1, 2])
        self.assertEqual(total_xp(self.db_path), 100)
        for page in PAGES:
            go(at, page)


class PersistenceTests(AppTestCase):
    def test_records_survive_refresh_and_restart(self):
        add_quest(self.at, "Persistent topic", "Medium (+25 XP)", "Statistics")
        go(self.at, "📜 Quest Board")
        click(self.at, "done_1")

        refreshed = launch()  # brand-new session, same database file
        go(refreshed, "🏰 Dashboard")
        self.assertIn("Persistent topic", self.page_text(refreshed))
        go(refreshed, "🏛️ Quest History")
        self.assertEqual(list(refreshed.dataframe[0].value["Topic"]), ["Persistent topic"])
        self.assertEqual(list(refreshed.dataframe[0].value["XP Earned"]), [25])

    def test_pending_quest_survives_refresh(self):
        add_quest(self.at, "Still to do", "Easy (+10 XP)")
        refreshed = launch()
        go(refreshed, "📜 Quest Board")
        self.assertIn("done_1", [b.key for b in refreshed.button])


class XpIntegrityTests(AppTestCase):
    def test_refresh_does_not_award_xp_again(self):
        add_quest(self.at, "Once only", "Hard (+50 XP)")
        go(self.at, "📜 Quest Board")
        click(self.at, "done_1")
        for _ in range(3):
            launch()
        self.assertEqual([r["xp_earned"] for r in db_rows(self.db_path)], [50])

    def test_stale_page_double_complete_gives_no_extra_xp(self):
        add_quest(self.at, "Race", "Hard (+50 XP)")
        tab_a, tab_b = launch(), launch()
        for tab in (tab_a, tab_b):
            go(tab, "📜 Quest Board")
        click(tab_a, "done_1")
        # Tab B still holds the old Complete button. The app re-reads the database
        # on every run, so the button is gone and the stale click is ignored.
        click(tab_b, "done_1")
        self.assertEqual(total_xp(self.db_path), 50)
        self.assertEqual([r["status"] for r in db_rows(self.db_path)], ["Completed"])

    def test_deleting_pending_quest_keeps_xp(self):
        add_quest(self.at, "Done", "Hard (+50 XP)")
        add_quest(self.at, "Dropped", "Easy (+10 XP)")
        go(self.at, "📜 Quest Board")
        click(self.at, "done_1")
        click(self.at, "del_2")
        self.assertEqual([r["title"] for r in db_rows(self.db_path)], ["Done"])
        self.assertEqual(total_xp(self.db_path), 50)


if __name__ == "__main__":
    unittest.main()
