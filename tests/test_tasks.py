import sqlite3
from datetime import date, timedelta

import pytest

from dayflow.database import Database
from dayflow.tasks import TaskInput, Tasks, suggested_priority


def test_task_lifecycle(tmp_path):
    path = tmp_path / "tasks.sqlite3"
    today = date.today()
    db = Database(path)
    tasks = Tasks(db)
    task_id = tasks.save(TaskInput("  Read chapter 4  ", category="College", estimate=40, due=today))
    row = tasks.get(task_id)
    assert row["title"] == "Read chapter 4"
    assert row["priority"] == "High"
    assert row["estimate"] == 40
    assert tasks.is_today(row, today)
    tasks.save(TaskInput("Read chapter 5", priority="Low", due=today + timedelta(days=1)), task_id)
    row = tasks.get(task_id)
    assert row["priority"] == "Low"
    assert tasks.is_upcoming(row, today)
    tasks.complete(task_id, True)
    timestamp = tasks.get(task_id)["completed_at"]
    tasks.complete(task_id, True)
    assert tasks.get(task_id)["completed_at"] == timestamp
    db.close()
    db = Database(path)
    tasks = Tasks(db)
    assert tasks.get(task_id)["title"] == "Read chapter 5"
    tasks.complete(task_id, False)
    assert tasks.get(task_id)["completed_at"] is None
    tasks.delete(task_id)
    assert tasks.list() == []
    db.close()


def test_priority_and_invalid_data(tmp_path):
    today = date.today()
    assert suggested_priority(1, 1, None, today) == "Low"
    assert suggested_priority(3, 3, None, today) == "High"
    assert suggested_priority(1, 2, today + timedelta(days=1), today) == "High"
    assert suggested_priority(1, 2, today + timedelta(days=2), today) == "Medium"
    db = Database(tmp_path / "tasks.sqlite3")
    tasks = Tasks(db)
    with pytest.raises(ValueError):
        tasks.save(TaskInput(" "))
    with pytest.raises(ValueError):
        tasks.save(TaskInput("Study", due="invalid"))
    with pytest.raises(sqlite3.IntegrityError):
        tasks.save(TaskInput("Study", estimate=-1))
    assert tasks.list() == []
    assert tasks.save(TaskInput("Study"))
    db.close()
