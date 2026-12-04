import unittest
from datetime import date, datetime, timedelta

from base import DbTestCase, logic

import achievements


class SearchTests(DbTestCase):
    def setUp(self):
        super().setUp()
        self.finish("Pandas GroupBy", "Medium", "Python")
        self.finish("Window Functions", "Hard", "SQL")
        self.finish("Linear Regression", "Medium", "Machine Learning")
        self.finish("Hypothesis Testing", "Easy", "Statistics")
        self.add("Pending Python topic", "Easy", "Python")  # never in history

    def titles(self, query="", category=None):
        return [r["title"] for r in logic.search_completed(self.conn, query, category)]

    def test_no_filters_returns_all_completed_only(self):
        self.assertEqual(len(self.titles()), 4)
        self.assertNotIn("Pending Python topic", self.titles())

    def test_search_by_topic_is_case_insensitive(self):
        self.assertEqual(self.titles("pandas"), ["Pandas GroupBy"])
        self.assertEqual(self.titles("PANDAS"), ["Pandas GroupBy"])
        self.assertEqual(self.titles("  window  "), ["Window Functions"])

    def test_search_by_category_text(self):
        self.assertEqual(self.titles("sql"), ["Window Functions"])
        self.assertEqual(self.titles("MACHINE"), ["Linear Regression"])

    def test_category_filter_and_combination(self):
        self.assertEqual(self.titles(category="Statistics"), ["Hypothesis Testing"])
        self.assertEqual(len(self.titles(category=logic.ALL_CATEGORIES)), 4)
        self.assertEqual(self.titles("regress", "Machine Learning"), ["Linear Regression"])
        self.assertEqual(self.titles("regress", "SQL"), [])

    def test_empty_results(self):
        self.assertEqual(self.titles("zzz-no-match"), [])
        self.assertEqual(self.titles(category="Other"), [])

    def test_special_characters_are_literal(self):
        self.assertEqual(self.titles("%"), [])
        self.assertEqual(self.titles("'; DROP TABLE quests; --"), [])
        self.assertEqual(len(self.titles()), 4)


class AchievementTests(DbTestCase):
    def unlocked(self):
        stats = logic.get_stats(self.conn)
        return {a["name"] for a in achievements.get_achievements(stats) if a["unlocked"]}

    def test_all_locked_initially(self):
        self.assertEqual(self.unlocked(), set())
        self.assertEqual(len(achievements.get_achievements(logic.get_stats(self.conn))), 5)

    def test_first_blood_and_notification(self):
        q = self.add("a")
        result = logic.complete_quest(self.conn, q["id"])
        self.assertEqual(result["new_achievements"], ["First Blood"])
        self.assertEqual(self.unlocked(), {"First Blood"})

    def test_quest_count_badges(self):
        for i in range(5):
            self.finish(f"q{i}")
        self.assertEqual(self.unlocked(), {"First Blood", "Knowledge Seeker"})
        for i in range(5):
            self.finish(f"r{i}")
        self.assertIn("Scholar", self.unlocked())

    def test_xp_hunter(self):
        for i in range(4):
            self.finish(f"h{i}", "Hard")  # 200 XP
        self.assertNotIn("XP Hunter", self.unlocked())
        self.finish("last", "Hard")  # 250 XP
        self.assertIn("XP Hunter", self.unlocked())

    def test_mastermind_at_level_5(self):
        for i in range(7):
            self.finish(f"m{i}", "Hard")  # 350 XP -> level 4
        self.assertNotIn("Mastermind", self.unlocked())
        self.finish("m7", "Hard")  # 400 XP -> level 5
        self.assertIn("Mastermind", self.unlocked())

    def test_badges_not_reannounced(self):
        self.finish("a")
        q = self.add("b")
        self.assertEqual(logic.complete_quest(self.conn, q["id"])["new_achievements"], [])


class StreakTests(DbTestCase):
    TODAY = date(2026, 6, 10)

    def days(self, *offsets):
        return [self.TODAY - timedelta(days=o) for o in offsets]

    def test_pure_streak_rules(self):
        s = lambda *o: logic.calculate_streak(self.days(*o), self.TODAY)
        self.assertEqual(s(), 0)
        self.assertEqual(s(0), 1)
        self.assertEqual(s(0, 1, 2), 3)
        self.assertEqual(s(1, 2), 2)       # yesterday still keeps it alive
        self.assertEqual(s(2, 3), 0)       # missed a full day
        self.assertEqual(s(0, 1, 3, 4), 2)  # gap breaks the chain
        self.assertEqual(s(0, 0, 0), 1)    # many quests in a day count once

    def test_streak_from_database(self):
        for offset in (0, 1, 2):
            when = datetime(2026, 6, 10, 12, 0) - timedelta(days=offset)
            self.finish(f"d{offset}", when=when)
        self.assertEqual(logic.get_stats(self.conn, self.TODAY)["streak"], 3)
        self.assertEqual(logic.get_stats(self.conn, self.TODAY + timedelta(days=2))["streak"], 0)

    def test_recent_activity_order_and_limit(self):
        for i in range(7):
            self.finish(f"q{i}", when=datetime(2026, 6, 1 + i, 9, 0))
        recent = logic.recent_completed(self.conn)
        self.assertEqual(len(recent), 5)
        self.assertEqual(recent[0]["title"], "q6")


if __name__ == "__main__":
    unittest.main()
