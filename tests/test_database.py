import sqlite3

import pytest

from dayflow.database import Database


def test_migrates_existing_settings_and_checks_schema(tmp_path, monkeypatch):
    migrations = Database.migrations
    path = tmp_path / "older.sqlite3"
    monkeypatch.setattr(Database, "migrations", migrations[:1])
    db = Database(path)
    db.set_setting("theme", "Dark")
    db.close()
    monkeypatch.setattr(Database, "migrations", migrations)
    db = Database(path)
    assert db.setting("theme", "Light") == "Dark"
    assert db.rows("PRAGMA user_version")[0][0] == len(migrations)
    assert db.rows("PRAGMA integrity_check")[0][0] == "ok"
    with pytest.raises(sqlite3.IntegrityError):
        db.write("INSERT INTO schedule VALUES (123, '2026-11-27')")
    assert not db.rows("SELECT * FROM schedule")
    db.close()
    monkeypatch.setattr(Database, "migrations", migrations[:1])
    with pytest.raises(sqlite3.DatabaseError, match="newer version"):
        Database(path)
