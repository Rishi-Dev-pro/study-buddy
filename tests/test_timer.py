from datetime import datetime, timezone

from dayflow.database import Database
from dayflow.timer import Timer


def test_focus_pause_resume_complete_and_persist(tmp_path):
    now = 0
    wall = datetime(2026, 3, 1, 12, tzinfo=timezone.utc)
    timer = Timer(clock=lambda: now, wall_clock=lambda: wall, duration=25)
    assert timer.display() == "00:25"
    timer.start()
    now = 10
    timer.pause()
    now = 50
    assert timer.display() == "00:15"
    assert timer.poll() is None
    timer.start()
    now = 75
    session = timer.poll()
    assert session.duration == 25
    assert session.started == wall
    assert timer.state == "pending"
    path = tmp_path / "dayflow.sqlite3"
    db = Database(path)
    db.record_session(session)
    db.record_session(session)
    timer.saved()
    assert timer.poll() is None
    db.close()
    db = Database(path)
    assert db.focus_seconds(wall.date(), wall.date()) == 25
    db.close()


def test_stopwatch_and_reset():
    now = 10
    timer = Timer(clock=lambda: now)
    timer.mode = "stopwatch"
    assert timer.display() == "00:00"
    timer.start()
    assert timer.stop() is None
    now = 87.5
    assert timer.display() == "01:17"
    timer.pause()
    now = 95
    session = timer.stop()
    assert session.duration == 77
    timer.saved()
    timer.reset()
    assert timer.display() == "00:00"
    assert timer.state == "idle"
