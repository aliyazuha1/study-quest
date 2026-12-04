"""End-to-end tests for the Quest History page and its search / filters."""

import unittest

from apphelpers import AppTestCase, add_quest, click, go


class HistoryTests(AppTestCase):
    def setUp(self):
        super().setUp()
        for title, diff, cat in (
            ("Pandas GroupBy", "Medium (+25 XP)", "Python"),
            ("Window Functions", "Hard (+50 XP)", "SQL"),
            ("Linear Regression", "Medium (+25 XP)", "Machine Learning"),
        ):
            add_quest(self.at, title, diff, cat)
        go(self.at, "📜 Quest Board")
        for qid in (1, 2, 3):
            click(self.at, f"done_{qid}")
        add_quest(self.at, "Still pending", "Easy (+10 XP)", "Python")
        go(self.at, "🏛️ Quest History")

    def topics(self):
        return list(self.at.dataframe[0].value["Topic"]) if self.at.dataframe else []

    def search(self, query, category="All"):
        self.at.text_input(key="history_query").set_value(query).run()
        self.at.selectbox(key="history_category").set_value(category).run()
        assert not self.at.exception, self.at.exception

    def test_lists_only_completed_with_totals(self):
        self.assertEqual(
            sorted(self.topics()),
            ["Linear Regression", "Pandas GroupBy", "Window Functions"],
        )
        text = self.page_text(self.at)
        self.assertIn(">3<", text)    # total completed quests
        self.assertIn(">100<", text)  # total XP: 25 + 50 + 25

    def test_table_has_required_columns(self):
        columns = list(self.at.dataframe[0].value.columns)
        self.assertEqual(
            columns, ["Topic", "Category", "Difficulty", "XP Earned", "Completed On"]
        )

    def test_search_is_case_insensitive_and_dynamic(self):
        self.search("PANDAS")
        self.assertEqual(self.topics(), ["Pandas GroupBy"])
        self.search("machine")  # matches the category column
        self.assertEqual(self.topics(), ["Linear Regression"])

    def test_category_filter_and_show_all(self):
        self.search("", "SQL")
        self.assertEqual(self.topics(), ["Window Functions"])
        self.search("", "All")
        self.assertEqual(len(self.topics()), 3)

    def test_empty_result_shows_message(self):
        self.search("nothing-matches-this")
        self.assertEqual(self.topics(), [])
        self.assertTrue(any("No completed quests match" in w.value for w in self.at.warning))

    def test_empty_history_message(self):
        import sqlite3

        conn = sqlite3.connect(self.db_path)
        conn.execute("DELETE FROM quests")
        conn.commit()
        conn.close()
        self.at.run()
        self.assertTrue(any("No completed quests yet" in i.value for i in self.at.info))
        self.assertEqual(self.topics(), [])


if __name__ == "__main__":
    unittest.main()
