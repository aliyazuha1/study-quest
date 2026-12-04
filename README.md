# ⚔️ STUDY QUEST

A gamified study tracker built with Python and Streamlit. Turn study topics into
quests, earn XP, level up and unlock achievements. Data is stored permanently in
a local **SQLite** database (Python's built-in `sqlite3`, with no extra dependencies).

## Run it

```powershell
cd study_quest
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Then open http://localhost:8501. On macOS/Linux, use `python3` instead of `py`.

The database file `study_quest.db` is created automatically next to `app.py`.
Your quests survive browser refreshes and application restarts. To start fresh,
stop the app and delete that file. To use another location, set the
`STUDY_QUEST_DB` environment variable to a file path.

## Features

- **Dashboard**: level, XP and a progress bar, daily streak, completed and pending quests, completion %, achievement badges (unlocked and locked) and recent activity.
- **New Quest**: topic, category (Python, SQL, Statistics, Machine Learning, Other) and difficulty (Easy 10 XP, Medium 25 XP, Hard 50 XP).
- **Quest Board**: pending quests with Complete and Delete buttons.
- **Quest History**: table of completed quests (topic, category, difficulty, XP, completion date) with total completed and total XP. Includes a case-insensitive search by topic or category, a category filter, and "All completed topics".
- **Progress**: completed vs pending, completion percentage, per-difficulty breakdown.
- **Gamification**: +1 level per 100 XP, with a congratulations message and balloons on level up.
  Achievements: First Blood (1 quest), Knowledge Seeker (5), Scholar (10), XP Hunter (250 XP) and Mastermind (Level 5).
  The daily streak counts consecutive days with at least one completed quest. A streak ending yesterday stays alive until the end of today.

## Data integrity

- XP is awarded once. Completing a quest is a single guarded SQL update (`WHERE status = 'Pending'`), so refreshes, double clicks and stale tabs cannot award XP twice.
- Total XP, level, achievements and streak are always **derived from the stored quest records**, never kept as separate counters, so they cannot drift out of sync.
- Deleting a **pending** quest does not change XP. Deleting a **completed** quest removes its record and, because XP is derived from the records, the XP it earned.
- A schema `CHECK` constraint makes it impossible to store XP on a pending quest or a completed quest without a date.

## Database schema (`quests` table)

`id`, `title`, `category`, `difficulty`, `xp_reward` (what the quest is worth), `xp_earned` (0 until completed), `status` (Pending/Completed), `created_at`, `completed_at`.

## Project layout

| File | Purpose |
| --- | --- |
| `app.py` | Entry point: page config, navigation, notifications, one DB connection per run |
| `db.py` | SQLite layer: schema, queries, atomic complete/delete |
| `logic.py` | Game rules: quests, XP, levels, streak, stats, search |
| `achievements.py` | Achievement definitions and unlock checks |
| `views.py` | The five pages |
| `components.py` | Reusable HTML cards, badges, achievement grid and activity list |
| `styles.py` | Dark and purple CSS, with responsive rules |
| `.streamlit/config.toml` | Dark theme with a purple primary colour |
| `tests/` | Unit tests (database, logic, search, achievements, streak) and end-to-end tests that drive the real app |

## Tests

```powershell
py -m unittest discover -s tests -v
```

Tests use temporary database files and never touch your `study_quest.db`.
