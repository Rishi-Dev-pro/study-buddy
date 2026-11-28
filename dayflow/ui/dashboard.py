from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout

from dayflow.timer import format_duration
from dayflow.ui.clock import AnalogClock
from dayflow.ui.components import button, card, empty, label, page, rule
from dayflow.ui.focus import FocusPanel
from dayflow.ui.tasks import task_row


def today_page(window):
    now = datetime.now()
    today = now.date()
    tasks = window.tasks.list()
    priorities = [task for task in tasks if window.tasks.is_today(task, today)]
    completed = sum(bool(task["completed_at"] and task["completed_at"][:10] == today.isoformat()) for task in tasks)
    focus = format_duration(window.db.focus_seconds(today, today))
    done, total = window.routines.progress(today)
    greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"

    widget, layout = page(None, None)
    hero, hero_body = card("hero", margin=17 if window.compact else 23)
    heading = QHBoxLayout()
    heading.setSpacing(14)
    text = QVBoxLayout()
    text.setSpacing(5)
    text.addStretch()
    text.addWidget(label(f"{now:%A, %B} {now.day}", "eyebrow"))
    text.addWidget(label(greeting, "title", True))
    if priorities:
        detail = f"{completed} complete · {len(priorities)} {'task' if len(priorities) == 1 else 'tasks'} left today"
    elif completed:
        detail = f"{completed} {'task' if completed == 1 else 'tasks'} complete today"
    else:
        detail = "Your day is open. What would you like to work on?"
    text.addWidget(label(detail, "meta", True))
    text.addStretch()
    heading.addLayout(text, 1)
    heading.addWidget(AnalogClock(), alignment=Qt.AlignVCenter)
    hero_body.addLayout(heading)
    layout.addWidget(hero)

    overview = QHBoxLayout()
    overview.setContentsMargins(5, 2, 5, 2)
    overview.setSpacing(16)
    entries = (("Completed", str(completed)), ("Remaining", str(len(priorities))),
               ("Focus today", focus), ("Daily routine", f"{done} / {total}" if total else "0 / 0"))
    for caption, value in entries:
        column = QVBoxLayout()
        column.setSpacing(1)
        column.addWidget(label(caption, "meta"))
        number = label(value, "number")
        column.addWidget(number)
        overview.addLayout(column, 1)
        if caption == "Focus today":
            window.focus_total = number
    layout.addLayout(overview)
    layout.addWidget(rule())

    columns = QVBoxLayout() if window.compact else QHBoxLayout()
    columns.setSpacing(22)
    priorities_panel, body = card("plain", margin=0)
    body.setSpacing(6)
    header = QHBoxLayout()
    header.addWidget(label("Today’s priorities", "heading"), 1)
    header.addWidget(button("Add task", window.edit_task, "primary"))
    body.addLayout(header)
    if priorities:
        for task in priorities[:5]:
            body.addWidget(task_row(window, task, compact=True))
        if len(priorities) > 5:
            body.addWidget(button("See all today’s tasks", window.open_today_tasks, "quiet"), alignment=Qt.AlignLeft)
    else:
        body.addWidget(rule())
        body.addSpacing(12)
        empty(body, "A clear slate", "Add the first thing you want to work on today.")
    panel = FocusPanel(window)
    if window.compact:
        columns.addWidget(panel)
        columns.addWidget(priorities_panel)
    else:
        columns.addWidget(priorities_panel, 3, alignment=Qt.AlignTop)
        columns.addWidget(panel, 2, alignment=Qt.AlignTop)
    layout.addLayout(columns)
    layout.addStretch()
    return widget
