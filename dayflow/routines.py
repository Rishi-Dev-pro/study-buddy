class Routines:
    def __init__(self, db):
        self.db = db

    def save(self, title, day, routine_id=None):
        title = title.strip()
        if not 1 <= len(title) <= 100:
            raise ValueError("Enter a routine name between 1 and 100 characters.")
        if routine_id is None:
            return self.db.write("INSERT INTO routines(title, created_on) VALUES (?, ?)", (title, day.isoformat()))
        self.db.write("UPDATE routines SET title = ? WHERE id = ? AND removed_on IS NULL", (title, routine_id))
        return routine_id

    def remove(self, routine_id, day):
        self.db.write("UPDATE routines SET removed_on = ? WHERE id = ? AND removed_on IS NULL", (day.isoformat(), routine_id))

    def complete(self, routine_id, day, checked):
        day = day.isoformat()
        if checked:
            self.db.write("""INSERT INTO routine_completions SELECT id, ? FROM routines
                WHERE id = ? AND created_on <= ? AND (removed_on IS NULL OR removed_on > ?)
                ON CONFLICT(routine_id, day) DO NOTHING""", (day, routine_id, day, day))
        else:
            self.db.write("DELETE FROM routine_completions WHERE routine_id = ? AND day = ?", (routine_id, day))

    def for_day(self, day):
        day = day.isoformat()
        return self.db.rows("""SELECT routines.*, completions.day IS NOT NULL AS done FROM routines
            LEFT JOIN routine_completions AS completions ON completions.routine_id = routines.id AND completions.day = ?
            WHERE created_on <= ? AND (removed_on IS NULL OR removed_on > ?) ORDER BY routines.id""", (day, day, day))

    def progress(self, day):
        routines = self.for_day(day)
        return sum(row["done"] for row in routines), len(routines)
