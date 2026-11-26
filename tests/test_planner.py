from datetime import date, timedelta

from dayflow.database import Database
from dayflow.planner import workload
from dayflow.tasks import TaskInput, Tasks


def test_create_move_unschedule_and_workload(tmp_path):
    db = Database(tmp_path / "planner.sqlite3")
    tasks = Tasks(db)
    today = date.today()
    tomorrow = today + timedelta(days=1)
    planned = tasks.save(TaskInput("Read", estimate=80), scheduled=tomorrow)
    move = tasks.save(TaskInput("Write", estimate=40, due=today))
    keep = tasks.save(TaskInput("Exercise"))
    done = tasks.save(TaskInput("Revise", estimate=100))
    tasks.complete(done, True)
    tasks.schedule([move, done], tomorrow)
    rows = [row for row in tasks.list() if row["scheduled"] == tomorrow.isoformat()]
    assert workload(rows).minutes == 120
    assert workload(rows).label == "Balanced day"
    assert tasks.get(move)["due"] == today.isoformat()
    assert tasks.is_today(tasks.get(keep), today)
    assert tasks.get(done)["scheduled"] is None
    tasks.schedule([planned], tomorrow + timedelta(days=1))
    assert tasks.get(planned)["scheduled"] != tomorrow.isoformat()
    tasks.unschedule(move)
    assert tasks.is_today(tasks.get(move), today)
    tasks.delete(planned)
    assert not db.rows("SELECT * FROM schedule")
    db.close()
