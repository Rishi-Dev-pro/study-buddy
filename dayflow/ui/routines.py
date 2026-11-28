from datetime import date, timedelta

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QInputDialog, QMessageBox, QVBoxLayout

from dayflow.ui.checklist import ChecklistBox
from dayflow.ui.components import button, card, empty, label, page, rule
from dayflow.ui.dial import ProgressDial


def routine_page(window):
    today = date.today()
    routines = window.routines.for_day(today)
    widget, layout = page("Daily Routine", f"{today:%A, %B} {today.day}",
                          action=button("Add routine", lambda: edit(window), "primary"))
    columns = QVBoxLayout() if window.compact else QHBoxLayout()
    columns.setSpacing(22)
    checklist, body = card("plain", margin=0)
    body.setSpacing(5)
    body.addWidget(label("Today’s checklist", "heading"))
    if not routines:
        body.addWidget(rule())
        body.addSpacing(8)
        empty(body, "Start with one routine", "Add something you’d like to make time for every day.")

    checkboxes = []

    def fraction():
        return sum(check.isChecked() for check in checkboxes) / len(checkboxes) if checkboxes else 0

    def update(routine, check, checked):
        if not window.perform(lambda: window.routines.complete(routine["id"], today, checked)):
            check.blockSignals(True)
            check.setChecked(not checked)
            check.blockSignals(False)
            check.animate(not checked)
        count = sum(item.isChecked() for item in checkboxes)
        dial.value.setText(f"{round(fraction() * 100)}%")
        summary.setText(f"{count} of {len(routines)} complete")
        dial.update()

    for routine in routines:
        body.addWidget(rule())
        item = QFrame()
        item.setProperty("row", "true")
        row = QHBoxLayout(item)
        row.setContentsMargins(6, 4, 6, 4)
        check = ChecklistBox(bool(routine["done"]))
        check.setAccessibleName(f"Complete {routine['title']}")
        check.toggled.connect(lambda checked, activity=routine, box=check: update(activity, box, checked))
        checkboxes.append(check)
        row.addWidget(check)
        row.addWidget(label(routine["title"], wrap=True), 1)
        row.addWidget(button("Edit", lambda activity=routine: edit(window, activity), "quiet"))
        row.addWidget(button("Remove", lambda activity=routine: remove(window, activity), "quiet"))
        body.addWidget(item)
    columns.addWidget(checklist, 3, alignment=Qt.AlignTop)

    progress, body = card()
    ring = QHBoxLayout()
    dial = ProgressDial(f"{round(fraction() * 100)}%", "", fraction, 82, "heading")
    dial.caption.hide()
    ring.addWidget(dial)
    text = QVBoxLayout()
    text.setSpacing(4)
    text.addWidget(label("Today’s progress", "heading"))
    done = sum(check.isChecked() for check in checkboxes)
    summary = label(f"{done} of {len(routines)} complete", "meta")
    text.addWidget(summary)
    ring.addLayout(text, 1)
    body.addLayout(ring)
    body.addWidget(rule())
    body.addWidget(label("Completion history", "heading"))
    history = QComboBox()
    history.setAccessibleName("Routine history date")
    for offset in range(1, 8):
        day = today - timedelta(days=offset)
        history.addItem(f"{day:%a, %b} {day.day}", day)
    body.addWidget(history)
    report = label("", "meta", True)
    body.addWidget(report)
    entries = label("", wrap=True)
    body.addWidget(entries)

    def show_history():
        past = window.routines.for_day(history.currentData())
        completed = [item["title"] for item in past if item["done"]]
        report.setText(f"{len(completed)} of {len(past)} complete" if past else "No routines recorded for this day")
        entries.setText("\n".join(f"✓  {title}" for title in completed))
        entries.setVisible(bool(completed))

    history.currentIndexChanged.connect(lambda: window.perform(show_history, parent=widget))
    show_history()
    columns.addWidget(progress, 2, alignment=Qt.AlignTop)
    layout.addLayout(columns)
    layout.addStretch()
    return widget


def edit(window, routine=None):
    dialog = QInputDialog(window)
    dialog.setWindowTitle("Edit routine" if routine else "Add routine")
    dialog.setLabelText("Routine name")
    dialog.setTextValue(routine["title"] if routine else "")
    dialog.setMinimumWidth(390)
    if dialog.exec():
        window.perform(lambda: window.routines.save(dialog.textValue(), date.today(), routine["id"] if routine else None),
                       refresh=True)
    dialog.deleteLater()


def remove(window, routine):
    choice = QMessageBox.question(window, "Remove routine?", f"Remove “{routine['title']}” from your daily checklist?",
                                  QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
    if choice == QMessageBox.Yes:
        window.perform(lambda: window.routines.remove(routine["id"], date.today()), refresh=True)
