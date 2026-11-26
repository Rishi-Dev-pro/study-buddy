from datetime import date

from PySide6.QtWidgets import QCheckBox, QHBoxLayout, QInputDialog, QMessageBox, QProgressBar

from dayflow.ui.components import button, card, empty, label, page, rule


def routine_page(window):
    today = date.today()
    routines = window.routines.for_day(today)
    done = sum(routine["done"] for routine in routines)
    percent = round(100 * done / len(routines)) if routines else 0
    widget, layout = page("Daily Routine", "Give the things you do every day a place to land.", today.strftime("%A, %B %d").upper())
    progress, body = card("timer")
    summary = QHBoxLayout()
    summary.addWidget(label("Today’s progress", "heading"), 1)
    summary.addWidget(label(f"{percent}%", "number"))
    body.addLayout(summary)
    bar = QProgressBar()
    bar.setTextVisible(False)
    bar.setAccessibleName("Daily routine completion")
    bar.setValue(percent)
    body.addWidget(bar)
    body.addWidget(label(f"{done} of {len(routines)} complete", "meta"))
    layout.addWidget(progress)
    panel, body = card()
    header = QHBoxLayout()
    header.addWidget(label("Your checklist", "heading"), 1)
    header.addWidget(button("Add routine", lambda: edit(window), "primary"))
    body.addLayout(header)
    if not routines:
        body.addWidget(rule())
        empty(body, "Start with one routine", "Add a recurring activity such as reading or reviewing assignments.")
    for routine in routines:
        body.addWidget(rule())
        row = QHBoxLayout()
        check = QCheckBox()
        check.setAccessibleName(f"Complete {routine['title']}")
        check.setChecked(bool(routine["done"]))
        check.toggled.connect(lambda value, item=routine, box=check: complete(window, item, today, value, box))
        row.addWidget(check)
        row.addWidget(label(routine["title"], wrap=True), 1)
        row.addWidget(button("Edit", lambda item=routine: edit(window, item)))
        row.addWidget(button("Remove", lambda item=routine: remove(window, item)))
        body.addLayout(row)
    layout.addWidget(panel)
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


def complete(window, routine, day, value, check):
    if not window.perform(lambda: window.routines.complete(routine["id"], day, value), refresh=True):
        check.blockSignals(True)
        check.setChecked(not value)
        check.blockSignals(False)


def remove(window, routine):
    choice = QMessageBox.question(window, "Remove routine?", f"Remove “{routine['title']}” from your daily checklist?",
                                  QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
    if choice == QMessageBox.Yes:
        window.perform(lambda: window.routines.remove(routine["id"], date.today()), refresh=True)
