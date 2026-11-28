from datetime import date, timedelta

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainter, QPalette
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from dayflow.insights import recent_history
from dayflow.timer import format_duration
from dayflow.ui.components import card, label, page, rule


class FocusBar(QWidget):
    def __init__(self, fraction, current, detail):
        super().__init__()
        self.fraction = fraction
        self.current = current
        self.setFixedSize(30, 112)
        self.setToolTip(detail)
        self.setAccessibleName(detail)

    def paintEvent(self, event):
        height = max(3, self.height() * self.fraction)
        bounds = QRectF(0, self.height() - height, self.width(), height)
        palette = self.palette()
        color = palette.color(QPalette.Highlight if self.fraction else QPalette.Mid)
        if self.fraction and not self.current:
            color.setAlphaF(0.52)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen)
            painter.setBrush(color)
            painter.drawRoundedRect(bounds, 5, 5)


def insights_page(window):
    today = date.today()
    history = recent_history(window.db, window.routines, today)
    current = history[-1]
    monday = today - timedelta(days=today.weekday())
    weekly = window.db.focus_seconds(monday, today)
    completed = window.db.rows("SELECT COUNT(*) FROM tasks WHERE completed_at IS NOT NULL")[0][0]
    widget, layout = page("Insights", "Focus sessions, finished tasks, and routine activity.")
    columns = QVBoxLayout() if window.compact else QHBoxLayout()
    columns.setSpacing(16)
    panel, body = card()
    header = QHBoxLayout()
    header.addWidget(label("Focus activity", "heading"), 1)
    header.addWidget(label("Last 7 days", "meta"))
    body.addLayout(header)
    chart = QGridLayout()
    chart.setHorizontalSpacing(5)
    chart.setVerticalSpacing(5)
    maximum = max(item.focus_seconds for item in history)
    for index, item in enumerate(history):
        chart.setColumnStretch(index, 1)
        duration = format_duration(item.focus_seconds)
        value = label(duration if item.focus_seconds else "—", "meta")
        value.setAlignment(Qt.AlignCenter)
        chart.addWidget(value, 0, index)
        current_day = item.day == today
        detail = f"{item.day:%A, %B} {item.day.day} · {duration}"
        bar = FocusBar(item.focus_seconds / maximum if maximum else 0, current_day, detail)
        chart.addWidget(bar, 1, index, Qt.AlignBottom | Qt.AlignHCenter)
        day = label("Today" if current_day else item.day.strftime("%a"), "eyebrow" if current_day else "meta")
        day.setAlignment(Qt.AlignCenter)
        chart.addWidget(day, 2, index)
    body.addLayout(chart)
    if not maximum:
        body.addWidget(label("Recorded focus sessions will appear here.", "meta", True))
    columns.addWidget(panel, 3)

    summary, body = card("timer")
    body.addWidget(label("Focus this week", "heading"))
    body.addWidget(label(format_duration(weekly), "number"))
    body.addWidget(label(f"Since {monday:%A, %b} {monday.day}", "meta"))
    body.addWidget(rule())
    for caption, value in (
        ("Focus today", format_duration(current.focus_seconds)),
        ("Tasks completed", str(completed)),
        ("Routines today", f"{current.routines_done} / {current.routines_total}"),
    ):
        row = QHBoxLayout()
        row.addWidget(label(caption, "meta", True), 1)
        row.addWidget(label(value))
        body.addLayout(row)
    body.addStretch()
    columns.addWidget(summary, 2)
    layout.addLayout(columns)

    activity, body = card("plain", margin=0)
    body.addWidget(label("Recent activity", "heading"))
    days = [item for item in reversed(history) if item.completed or item.focus_seconds or item.routines_done]
    if not days:
        body.addWidget(label("Completed tasks, routines, and focus sessions will appear here.", "meta", True))
    else:
        table = QGridLayout()
        table.setHorizontalSpacing(14)
        table.setVerticalSpacing(9)
        table.setColumnStretch(0, 2)
        for column, title in enumerate(("Day", "Tasks", "Focus", "Routine")):
            table.addWidget(label(title, "meta"), 0, column)
            if column:
                table.setColumnStretch(column, 1)
        for position, item in enumerate(days, start=1):
            table.addWidget(rule(), position * 2 - 1, 0, 1, 4)
            for column, text in enumerate((
                f"{item.day:%a, %b} {item.day.day}", str(item.completed), format_duration(item.focus_seconds),
                f"{item.routines_done} / {item.routines_total}",
            )):
                table.addWidget(label(text), position * 2, column)
        body.addLayout(table)
    layout.addWidget(activity)
    layout.addStretch()
    return widget
