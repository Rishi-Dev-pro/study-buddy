from datetime import date, timedelta

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import QDateEdit, QDialog, QHBoxLayout, QMenu, QProgressBar, QVBoxLayout

from dayflow.planner import workload
from dayflow.timer import format_duration
from dayflow.ui.checklist import ChecklistBox
from dayflow.ui.components import button, card, empty, label, page, rule
from dayflow.ui.tasks import task_row


def planner_page(window):
    today = date.today()
    tomorrow = today + timedelta(days=1)
    tasks = window.tasks.list()
    planned = [task for task in tasks if task["scheduled"] == tomorrow.isoformat()]
    unfinished = [task for task in tasks if window.tasks.is_today(task, today)]
    total = workload(planned)
    widget, layout = page("Tomorrow", f"{tomorrow:%A, %B} {tomorrow.day}",
                          action=button("Add for tomorrow", lambda: window.edit_task(scheduled=tomorrow), "primary"))
    panel, body = card("timer", margin=15)
    summary = QHBoxLayout()
    estimate = QVBoxLayout()
    estimate.setSpacing(2)
    estimate.addWidget(label("Estimated workload", "meta"))
    estimate.addWidget(label(format_duration(total.minutes * 60), "number"))
    summary.addLayout(estimate, 1)
    load = QVBoxLayout()
    load.setSpacing(6)
    days = total.label if planned else "Nothing scheduled"
    if total.unestimated and total.minutes:
        days += f" · {total.unestimated} without an estimate"
    load.addWidget(label(days, "eyebrow", True))
    bar = QProgressBar()
    bar.setAccessibleName("Estimated workload relative to four hours")
    bar.setTextVisible(False)
    bar.setRange(0, 240)
    bar.setValue(min(240, total.minutes))
    load.addWidget(bar)
    bar.setToolTip("Light under 2 hours · Balanced 2–4 hours · Heavy over 4 hours")
    summary.addLayout(load, 2)
    body.addLayout(summary)
    layout.addWidget(panel)
    columns = QVBoxLayout() if window.compact else QHBoxLayout()
    columns.setSpacing(22)
    panel, body = card("plain", margin=0)
    body.setSpacing(5)
    body.addWidget(label("Scheduled tasks", "heading"))
    if not planned:
        body.addWidget(rule())
        empty(body, "Nothing planned yet", "Add a task or bring one over from today’s review.")
    for task in planned:
        body.addWidget(rule())
        edit_plan = button("Schedule", kind="quiet")
        edit_plan.setAccessibleName(f"Schedule options for {task['title']}")
        menu = QMenu(edit_plan)
        reschedule = menu.addAction("Change scheduled date…", lambda checked=False, item=task: change_date(window, item, tomorrow))
        reschedule.setEnabled(not task["completed_at"])
        menu.addAction("Remove from schedule", lambda checked=False, item=task: window.perform(lambda: window.tasks.unschedule(item["id"]), refresh=True))
        edit_plan.setMenu(menu)
        body.addWidget(task_row(window, task, compact=True, extra=edit_plan))
    columns.addWidget(panel, 3, alignment=Qt.AlignTop)
    review, body = card()
    body.addWidget(label("End-of-day review", "heading"))
    if not unfinished:
        body.addWidget(label("There are no unfinished tasks for today.", "meta"))
    else:
        body.addWidget(label("Choose what to carry forward from today.", "meta", True))
        choices = []
        move = button("Move selected to tomorrow", lambda: window.perform(
            lambda: window.tasks.schedule([task_id for task_id, check in choices if check.isChecked()], tomorrow),
            refresh=True), "primary")
        move.setEnabled(False)
        for task in unfinished:
            row = QHBoxLayout()
            check = ChecklistBox()
            check.setAccessibleName(f"Move {task['title']} to tomorrow")
            row.addWidget(check)
            row.addWidget(label(task["title"], wrap=True), 1)
            body.addLayout(row)
            choices.append((task["id"], check))
            check.toggled.connect(lambda: move.setEnabled(any(box.isChecked() for _, box in choices)))
        body.addWidget(move, alignment=Qt.AlignLeft)
    columns.addWidget(review, 2, alignment=Qt.AlignTop)
    layout.addLayout(columns)
    layout.addStretch()
    return widget


def change_date(window, task, day):
    dialog = QDialog(window)
    dialog.setWindowTitle("Change scheduled date")
    dialog.setMinimumWidth(320)
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.addWidget(label(task["title"], "heading", True))
    field = QDateEdit(QDate(day.year, day.month, day.day))
    field.setAccessibleName("Scheduled date")
    field.setCalendarPopup(True)
    field.setDisplayFormat("MMM d, yyyy")
    layout.addWidget(field)
    controls = QHBoxLayout()
    controls.addStretch()
    controls.addWidget(button("Cancel", dialog.reject))
    controls.addWidget(button("Save date", dialog.accept, "primary"))
    layout.addLayout(controls)
    if dialog.exec():
        window.perform(lambda: window.tasks.schedule([task["id"]], field.date().toPython()), refresh=True)
    dialog.deleteLater()
