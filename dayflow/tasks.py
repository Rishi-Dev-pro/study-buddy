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

    def save(self, task, task_id=None):
        title = task.title.strip()
        if not 1 <= len(title) <= 160:
            raise ValueError("Enter a title between 1 and 160 characters.")
        if task.due is not None and type(task.due) is not date:
            raise ValueError("Choose a valid due date.")
        priority = task.priority or suggested_priority(task.urgency, task.importance, task.due, date.today())
        values = (title, task.description.strip(), task.category.strip(), task.urgency, task.importance,
                  priority, task.estimate, task.due.isoformat() if task.due else None)
        if task_id is None:
            return self.db.write("""INSERT INTO tasks
                (title,description,category,urgency,importance,priority,estimate,due,created_at)
                VALUES (?,?,?,?,?,?,?,?,?)""", (*values, datetime.now().isoformat()))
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
        rows = self.db.rows("SELECT * FROM tasks WHERE id = ?", (task_id,))
        return rows[0] if rows else None

    def list(self):
        return self.db.rows("""SELECT * FROM tasks ORDER BY completed_at IS NOT NULL,
            CASE priority WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END,
            due IS NULL, due, created_at DESC""")

    def categories(self):
        return [row[0] for row in self.db.rows("SELECT DISTINCT category FROM tasks WHERE category <> '' ORDER BY category COLLATE NOCASE")]

    @staticmethod
    def is_today(task, today):
        return not task["completed_at"] and (not task["due"] or task["due"] <= today.isoformat())

    @staticmethod
    def is_upcoming(task, today):
        return not task["completed_at"] and task["due"] and task["due"] > today.isoformat()
