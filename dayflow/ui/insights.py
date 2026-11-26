from datetime import date, timedelta

from PySide6.QtCore import Qt
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QWidget

from dayflow.insights import recent_history
from dayflow.timer import format_duration
from dayflow.ui.components import card, label, page, rule


def insights_page(window):
    today = date.today()
    history = recent_history(window.db, window.routines, today)
    current = history[-1]
    monday = today - timedelta(days=today.weekday())
    weekly = window.db.focus_seconds(monday, today)
    completed = window.db.rows("SELECT COUNT(*) FROM tasks WHERE completed_at IS NOT NULL")[0][0]
    widget, layout = page("Insights", "See where your time and effort went.")
    metrics = QGridLayout()
    metrics.setSpacing(12)
    for index, (caption, value) in enumerate((
        ("Tasks completed", str(completed)), ("Focus today", format_duration(current.focus_seconds)),
        ("Focus this week", format_duration(weekly)), ("Routine today", f"{current.routines_done} / {current.routines_total}"),
    )):
        panel, body = card(margin=15)
        body.setSpacing(2)
        body.addWidget(label(caption, "meta"))
        body.addWidget(label(value, "number"))
        metrics.addWidget(panel, 0, index)
        metrics.setColumnStretch(index, 1)
    layout.addLayout(metrics)
    panel, body = card()
    header = QHBoxLayout()
    header.addWidget(label("Focus time", "heading"), 1)
    header.addWidget(label("Last 7 days", "meta"))
    body.addLayout(header)
    chart = QGridLayout()
    chart.setHorizontalSpacing(8)
    chart.setVerticalSpacing(5)
    maximum = max(item.focus_seconds for item in history)
    for index, item in enumerate(history):
        chart.setColumnStretch(index, 1)
        value = label(format_duration(item.focus_seconds) if item.focus_seconds else "·", "meta")
        value.setAlignment(Qt.AlignCenter)
        chart.addWidget(value, 0, index)
        bar = QWidget()
        bar.setFixedSize(28, max(2, round(58 * item.focus_seconds / maximum)) if maximum else 2)
        bar.setAutoFillBackground(True)
        palette = bar.palette()
        role = QPalette.Highlight if item.focus_seconds else QPalette.Mid
        palette.setColor(QPalette.Window, palette.color(role))
        bar.setPalette(palette)
        bar.setToolTip(f"{item.day:%A, %B %d}: {format_duration(item.focus_seconds)}")
        chart.addWidget(bar, 1, index, Qt.AlignBottom | Qt.AlignHCenter)
        day = label("Today" if item.day == today else item.day.strftime("%a"), "eyebrow" if item.day == today else "meta")
        day.setAlignment(Qt.AlignCenter)
        chart.addWidget(day, 2, index)
    chart.setRowMinimumHeight(1, 58)
    body.addLayout(chart)
    if not maximum:
        body.addWidget(label("Saved focus sessions will appear here.", "meta"))
    layout.addWidget(panel)
    panel, body = card()
    body.addWidget(label("Recent activity", "heading"))
    history = [item for item in reversed(history) if item.completed or item.focus_seconds or item.routines_done]
    if not history:
        body.addWidget(label("Completed tasks, routines, and focus sessions will appear here.", "meta", True))
    for item in history:
        body.addWidget(rule())
        row = QHBoxLayout()
        row.addWidget(label(f"{item.day:%a, %b} {item.day.day}"), 1)
        row.addWidget(label(f"{item.completed} {'task' if item.completed == 1 else 'tasks'} · "
                            f"{format_duration(item.focus_seconds)} focus · "
                            f"{item.routines_done}/{item.routines_total} routines", "meta"))
        body.addLayout(row)
    layout.addWidget(panel)
    layout.addStretch()
    return widget
