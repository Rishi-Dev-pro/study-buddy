from datetime import date, timedelta

from dayflow.database import Database
from dayflow.routines import Routines


def test_routine_history_persists_across_days_and_removal(tmp_path):
    path = tmp_path / "routines.sqlite3"
    today = date.today()
    tomorrow = today + timedelta(days=1)
    db = Database(path)
    routines = Routines(db)
    routine = routines.save("Revise notes", today)
    routines.complete(routine, today, True)
    routines.complete(routine, today, True)
    assert routines.progress(today) == (1, 1)
    assert routines.progress(tomorrow) == (0, 1)
    db.close()
    db = Database(path)
    routines = Routines(db)
    assert routines.progress(today) == (1, 1)
    routines.save("Revise lecture notes", tomorrow, routine)
    assert routines.for_day(tomorrow)[0]["title"] == "Revise lecture notes"
    routines.complete(routine, tomorrow, True)
    routines.complete(routine, tomorrow, False)
    assert routines.progress(tomorrow) == (0, 1)
    routines.remove(routine, tomorrow)
    assert routines.progress(tomorrow) == (0, 0)
    assert routines.progress(today) == (1, 1)
    db.close()
