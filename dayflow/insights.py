from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class DaySummary:
    day: date
    focus_seconds: int
    completed: int
    routines_done: int
    routines_total: int


def recent_history(db, routines, today):
    first = today - timedelta(days=6)
    focus = dict(db.rows("SELECT day, SUM(duration) FROM focus_sessions WHERE day BETWEEN ? AND ? GROUP BY day",
                         (first.isoformat(), today.isoformat())))
    completed = dict(db.rows("""SELECT substr(completed_at,1,10), COUNT(*) FROM tasks
        WHERE completed_at >= ? AND completed_at < ? GROUP BY 1""",
                             (first.isoformat(), (today + timedelta(days=1)).isoformat())))
    summaries = []
    for offset in range(7):
        day = first + timedelta(days=offset)
        key = day.isoformat()
        summaries.append(DaySummary(day, focus.get(key, 0), completed.get(key, 0), *routines.progress(day)))
    return summaries
