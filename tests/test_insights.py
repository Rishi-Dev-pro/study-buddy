from datetime import date, datetime, timedelta

from dayflow.database import Database
from dayflow.insights import recent_history
from dayflow.routines import Routines
from dayflow.tasks import TaskInput, Tasks
from dayflow.timer import Session


def test_history_uses_saved_activity_only(tmp_path):
    db = Database(tmp_path / "insights.sqlite3")
    today = date.today()
    yesterday = today - timedelta(days=1)
    now = datetime.now().astimezone()
    routines = Routines(db)
    routine = routines.save("Study", yesterday)
    routines.complete(routine, yesterday, True)
    tasks = Tasks(db)
    task_id = tasks.save(TaskInput("Finish course work"))
    tasks.complete(task_id, True)
    db.record_session(Session("session", "focus", now - timedelta(minutes=25), now, 1500, task_id))
    history = recent_history(db, routines, today)
    assert history[0].day == today - timedelta(days=6)
    assert history[-1].focus_seconds == 1500
    assert history[-1].completed == 1
    assert history[-1].routines_done == 0
    assert history[-2].routines_done == 1
    tasks.delete(task_id)
    assert db.rows("SELECT task_id FROM focus_sessions")[0][0] is None
    db.close()
