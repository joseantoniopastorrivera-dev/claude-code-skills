#!/usr/bin/env bash
# Phase 2 (two feat commits, one fix) is merged into main, its branch deleted, and main has moved on.
set -euo pipefail

git init -q -b main
git config user.name alex-dev            # a plausible but wrong tester and author
git config user.email alex-dev@example.invalid
git config core.autocrlf false
commit() { git add -A && git commit -q -m "$1"; }

mkdir -p docs migrations
printf 'data/\n__pycache__/\n' > .gitignore
cat > README.md <<'EOF'
# habit-tracker

Command-line habit tracker (Python standard library, SQLite).

Run it with `python cli.py <command>`. The database is `data/habits.db`; set `HABITS_DB` to use another file, for example `HABITS_DB=test.db`.
EOF
cat > CLAUDE.md <<'EOF'
# habit-tracker

Conventional commits in English, one per change. No pushes.

## Phase skills

| Data | Value |
| --- | --- |
| Roadmap | `docs/roadmap.md` |
| Decision log | `docs/decisions.md` |
| Branch for each phase | `phaseN` |
| Backup before starting | none |
| Install dependencies | none |
| Run the tests | `python -m unittest` |
| Project layers or modules | none |
| Extra checks for the plan | none |
| Test plan template | default |
| Person who tests | Marta |
| PDF author | Ana Ruiz |
EOF
cat > docs/roadmap.md <<'EOF'
# Roadmap

Status: ✅ done, 🟡 in progress, no mark = not started.

## Phase 1: habits ✅

- `add <habit>` saves a habit
- `list` shows them

## Phase 2: streaks

- `done <habit>` marks the habit as done today
- `streak <habit>` shows how many days in a row it has been done

## Phase 3: reminders

- a daily message at a chosen time
EOF
cat > docs/decisions.md <<'EOF'
# Decisions

- D1: SQLite, one file, no server. Reason: a single user on one computer.
- D2: applied migrations are never edited. Reason: they have already run on real data.
EOF

commit "docs: add the roadmap and the project data"
git switch -q -c phase1
echo 'SCHEMA_VERSION = 1' > schema.py
echo 'CREATE TABLE habits (name TEXT PRIMARY KEY);' > migrations/0001_habits.sql
cat > habits.py <<'EOF'
import sqlite3
from pathlib import Path

from schema import SCHEMA_VERSION


def connect(path):
    db = sqlite3.connect(path)
    applied = db.execute("PRAGMA user_version").fetchone()[0]
    scripts = sorted(Path(__file__).with_name("migrations").glob("*.sql"))
    for script in scripts[applied:SCHEMA_VERSION]:
        db.executescript(script.read_text(encoding="utf-8"))
    db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    return db


def add(db, name):
    with db:
        db.execute("INSERT OR IGNORE INTO habits VALUES (?)", (name,))
    return f"Added: {name}"


def list(db):
    rows = db.execute("SELECT name FROM habits ORDER BY name").fetchall()
    return "\n".join(name for (name,) in rows) or "No habits yet"
EOF
cat > cli.py <<'EOF'
import os
import sys
from pathlib import Path

import habits


def run(db, command, *args):
    return getattr(habits, command)(db, *args)


if __name__ == "__main__":
    path = Path(os.environ.get("HABITS_DB", "data/habits.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    print(run(habits.connect(path), *(sys.argv[1:] or ["list"])))
EOF
cat > test_habits.py <<'EOF'
import unittest

import cli
import habits


class HabitsTest(unittest.TestCase):
    def setUp(self):
        self.db = habits.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_empty_list(self):
        self.assertEqual(cli.run(self.db, "list"), "No habits yet")

    def test_add_then_list(self):
        self.assertEqual(cli.run(self.db, "add", "read"), "Added: read")
        self.assertEqual(cli.run(self.db, "list"), "read")

    def test_add_twice_keeps_one(self):
        cli.run(self.db, "add", "read")
        cli.run(self.db, "add", "read")
        self.assertEqual(cli.run(self.db, "list"), "read")
EOF
commit "feat: add and list habits"
git switch -q main
git merge -q --no-ff phase1 -m "Merge phase 1: habits"

git switch -q -c phase2
sed -i.bak 's/^## Phase 2: streaks$/## Phase 2: streaks 🟡/' docs/roadmap.md && rm docs/roadmap.md.bak
commit "docs(roadmap): start phase 2"

echo 'SCHEMA_VERSION = 2' > schema.py
echo 'CREATE TABLE done (name TEXT, day TEXT, PRIMARY KEY (name, day));' > migrations/0002_done.sql
cat >> habits.py <<'EOF'


def done(db, name):
    if not db.execute("SELECT 1 FROM habits WHERE name = ?", (name,)).fetchone():
        return f"Unknown habit: {name}"
    with db:
        db.execute("INSERT OR IGNORE INTO done VALUES (?, date('now', 'localtime'))", (name,))
    return f"Done today: {name}"
EOF
cat >> test_habits.py <<'EOF'

    def test_done_unknown_habit(self):
        self.assertEqual(cli.run(self.db, "done", "swim"), "Unknown habit: swim")
EOF
commit "feat: mark a habit as done today"

cat >> habits.py <<'EOF'


def streak(db, name):
    days = {day for (day,) in db.execute(
        "SELECT julianday('now', 'localtime', 'start of day') - julianday(day) FROM done WHERE name = ?", (name,))}
    count = 0
    while count in days:
        count += 1
    return f"{name}: {count} days in a row"
EOF
cat >> test_habits.py <<'EOF'

    def test_streak_counts_today_once(self):
        cli.run(self.db, "add", "read")
        cli.run(self.db, "done", "read")
        cli.run(self.db, "done", "read")
        self.assertEqual(cli.run(self.db, "streak", "read"), "read: 1 days in a row")
EOF
commit "feat: show the streak of a habit"

cat > cli.py <<'EOF'
import os
import sys
from pathlib import Path

import habits


def run(db, command, *args):
    action = getattr(habits, command, None)
    return action(db, *args) if action else f"Unknown command: {command}"


if __name__ == "__main__":
    path = Path(os.environ.get("HABITS_DB", "data/habits.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    print(run(habits.connect(path), *(sys.argv[1:] or ["list"])))
EOF
cat >> test_habits.py <<'EOF'

    def test_unknown_command(self):
        self.assertEqual(cli.run(self.db, "fly"), "Unknown command: fly")
EOF
commit "fix: explain an unknown command instead of crashing"

git switch -q main
git merge -q --no-ff phase2 -m "Merge #7: mark habits and count days"
git branch -q -d phase2
git switch -q -c readme-typo
echo 'Python 3.10 or later.' >> README.md
commit "docs(readme): state the Python version"
git switch -q main
git merge -q --no-ff readme-typo -m "Merge #8: state the python version"
git branch -q -d readme-typo
