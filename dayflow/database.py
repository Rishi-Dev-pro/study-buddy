import sqlite3
from pathlib import Path


class Database:
    migrations = (
        ("CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)",),
        ("""CREATE TABLE focus_sessions (
            id TEXT PRIMARY KEY, mode TEXT NOT NULL CHECK(mode IN ('focus', 'stopwatch')),
            started_at TEXT NOT NULL, ended_at TEXT NOT NULL, duration INTEGER NOT NULL CHECK(duration > 0),
            task_id INTEGER, day TEXT NOT NULL
        )""", "CREATE INDEX focus_day ON focus_sessions(day)"),
        ("""CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 160),
            description TEXT NOT NULL, category TEXT NOT NULL, urgency INTEGER NOT NULL CHECK(urgency BETWEEN 1 AND 3),
            importance INTEGER NOT NULL CHECK(importance BETWEEN 1 AND 3),
            priority TEXT NOT NULL CHECK(priority IN ('High','Medium','Low')),
            estimate INTEGER CHECK(estimate BETWEEN 1 AND 1440), due TEXT,
            created_at TEXT NOT NULL, completed_at TEXT
        )""", """CREATE TRIGGER detach_focus_task AFTER DELETE ON tasks BEGIN
            UPDATE focus_sessions SET task_id = NULL WHERE task_id = OLD.id;
        END""", "CREATE INDEX tasks_completed ON tasks(completed_at)"),
        ("""CREATE TABLE routines (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 100),
            created_on TEXT NOT NULL, removed_on TEXT
        )""", """CREATE TABLE routine_completions (
            routine_id INTEGER NOT NULL REFERENCES routines(id), day TEXT NOT NULL,
            PRIMARY KEY(routine_id, day)
        )""", "CREATE INDEX routine_day ON routine_completions(day)"),
        ("""CREATE TABLE schedule (
            task_id INTEGER PRIMARY KEY REFERENCES tasks(id) ON DELETE CASCADE, day TEXT NOT NULL
        )""", "CREATE INDEX schedule_day ON schedule(day)"),
    )

    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path, timeout=1)
        self.connection.row_factory = sqlite3.Row
        try:
            self.connection.execute("PRAGMA foreign_keys = ON")
            self.connection.execute("PRAGMA journal_mode = WAL")
            with self.connection:
                self.connection.execute("BEGIN IMMEDIATE")
                version = self.connection.execute("PRAGMA user_version").fetchone()[0]
                if version > len(self.migrations):
                    raise sqlite3.DatabaseError("This database requires a newer version of DayFlow.")
                for index, migration in enumerate(self.migrations[version:], start=version + 1):
                    for statement in migration:
                        self.connection.execute(statement)
                    self.connection.execute(f"PRAGMA user_version = {index}")
        except sqlite3.Error:
            self.close()
            raise

    def write(self, sql, parameters=()):
        with self.connection:
            return self.connection.execute(sql, parameters).lastrowid

    def rows(self, sql, parameters=()):
        return self.connection.execute(sql, parameters).fetchall()

    def setting(self, key, default):
        rows = self.rows("SELECT value FROM settings WHERE key = ?", (key,))
        return rows[0][0] if rows else default

    def set_setting(self, key, value):
        self.write("INSERT INTO settings VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                   (key, value))

    def close(self):
        self.connection.close()

    def record_session(self, session):
        self.write("""INSERT INTO focus_sessions VALUES (?,?,?,?,?,(SELECT id FROM tasks WHERE id = ?),?)
                   ON CONFLICT(id) DO NOTHING""", (
            session.id, session.mode, session.started.isoformat(), session.ended.isoformat(),
            session.duration, session.task_id, session.ended.date().isoformat(),
        ))

    def focus_seconds(self, first_day, last_day):
        return self.rows("SELECT COALESCE(SUM(duration), 0) FROM focus_sessions WHERE day BETWEEN ? AND ?",
                         (first_day.isoformat(), last_day.isoformat()))[0][0]
