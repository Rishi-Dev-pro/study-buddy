from dataclasses import dataclass
from datetime import date, datetime, timedelta


PRIORITIES = ("High", "Medium", "Low")


@dataclass(frozen=True)
class TaskInput:
    title: str
    description: str = ""
    category: str = ""
    urgency: int = 2
    importance: int = 2
    priority: str | None = None
    estimate: int | None = None
    due: date | None = None


def suggested_priority(urgency, importance, due, today):
    if due is not None and due <= today + timedelta(days=1):
        urgency = 3
    if urgency == 3 and importance >= 2:
        return "High"
    if importance == 1 and urgency < 3:
        return "Low"
    return "Medium"


class Tasks:
    def __init__(self, db):
        self.db = db

    def save(self, task, task_id=None, scheduled=None):
        title = task.title.strip()
        if not 1 <= len(title) <= 160:
            raise ValueError("Enter a title between 1 and 160 characters.")
        if task.due is not None and type(task.due) is not date:
            raise ValueError("Choose a valid due date.")
        priority = task.priority or suggested_priority(task.urgency, task.importance, task.due, date.today())
        values = (title, task.description.strip(), task.category.strip(), task.urgency, task.importance,
                  priority, task.estimate, task.due.isoformat() if task.due else None)
        if task_id is None:
            with self.db.connection as connection:
                task_id = connection.execute("""INSERT INTO tasks
                    (title,description,category,urgency,importance,priority,estimate,due,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?)""", (*values, datetime.now().isoformat())).lastrowid
                if scheduled is not None:
                    connection.execute("INSERT INTO schedule VALUES (?, ?)", (task_id, scheduled.isoformat()))
            return task_id
        self.db.write("""UPDATE tasks SET title=?, description=?, category=?, urgency=?, importance=?,
                      priority=?, estimate=?, due=? WHERE id=?""", (*values, task_id))
        return task_id

    def complete(self, task_id, checked):
        if checked:
            self.db.write("UPDATE tasks SET completed_at = ? WHERE id = ? AND completed_at IS NULL",
                          (datetime.now().isoformat(), task_id))
        else:
            self.db.write("UPDATE tasks SET completed_at = NULL WHERE id = ?", (task_id,))

    def delete(self, task_id):
        self.db.write("DELETE FROM tasks WHERE id = ?", (task_id,))

    def get(self, task_id):
        rows = self.db.rows("""SELECT tasks.*, schedule.day AS scheduled FROM tasks
            LEFT JOIN schedule ON schedule.task_id = tasks.id WHERE tasks.id = ?""", (task_id,))
        return rows[0] if rows else None

    def list(self):
        return self.db.rows("""SELECT tasks.*, schedule.day AS scheduled FROM tasks
            LEFT JOIN schedule ON schedule.task_id = tasks.id ORDER BY completed_at IS NOT NULL,
            CASE priority WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END,
            due IS NULL, due, created_at DESC""")

    def categories(self):
        return [row[0] for row in self.db.rows("SELECT DISTINCT category FROM tasks WHERE category <> '' ORDER BY category COLLATE NOCASE")]

    @staticmethod
    def is_today(task, today):
        day = task["scheduled"] or task["due"]
        return not task["completed_at"] and (not day or day <= today.isoformat())

    @staticmethod
    def is_upcoming(task, today):
        day = task["scheduled"] or task["due"]
        return not task["completed_at"] and bool(day and day > today.isoformat())

    def schedule(self, task_ids, day):
        with self.db.connection as connection:
            connection.executemany("""INSERT INTO schedule SELECT id, ? FROM tasks
                WHERE id = ? AND completed_at IS NULL ON CONFLICT(task_id) DO UPDATE SET day = excluded.day""",
                [(day.isoformat(), task_id) for task_id in task_ids])

    def unschedule(self, task_id):
        self.db.write("DELETE FROM schedule WHERE task_id = ?", (task_id,))
