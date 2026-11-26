import sqlite3
from pathlib import Path


class Database:
    migrations = (
        ("CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)",),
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
