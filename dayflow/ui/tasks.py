from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDateEdit, QDialog, QFormLayout, QFrame, QHBoxLayout, QLineEdit,
    QMenu, QPlainTextEdit, QSizePolicy, QSpinBox, QVBoxLayout, QWidget,
)

from dayflow.tasks import PRIORITIES, TaskInput, suggested_priority
from dayflow.timer import format_duration
from dayflow.ui.checklist import ChecklistBox
from dayflow.ui.components import button, empty, label, page, rule, segments


def date_text(value):
    day = date.fromisoformat(value) if isinstance(value, str) else value
    return f"{day:%b} {day.day}, {day.year}" if day.year != date.today().year else f"{day:%b} {day.day}"


class TaskDialog(QDialog):
    def __init__(self, window, task=None, scheduled=None):
        super().__init__(window)
        self.window = window
        self.task = task
        self.scheduled = scheduled
        title = "Edit task" if task else "New task"
        self.setWindowTitle(title)
        self.setMinimumWidth(460)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 21, 24, 22)
        layout.setSpacing(13)
        layout.addWidget(label(title, "title"))
        if scheduled:
            layout.addWidget(label(f"Scheduled for {date_text(scheduled)}", "meta"))
        self.title = QLineEdit(task["title"] if task else "")
        self.title.setMaxLength(160)
        self.title.setPlaceholderText("What do you need to do?")
        title_label = label("Task title", "meta")
        title_label.setBuddy(self.title)
        self.title.setAccessibleName("Task title")
        layout.addWidget(title_label)
        layout.addWidget(self.title)
        details_toggle = button("Hide details" if task else "Add details", kind="quiet")
        details_toggle.setCheckable(True)
        details_toggle.setChecked(bool(task))
        layout.addWidget(details_toggle, alignment=Qt.AlignLeft)
        details_panel = QWidget()
        form = QFormLayout(details_panel)
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(16)
        form.setVerticalSpacing(7)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
        self.description = QPlainTextEdit(task["description"] if task else "")
        self.description.setPlaceholderText("Optional notes")
        self.description.setFixedHeight(66)
        self.description.setTabChangesFocus(True)
        form.addRow("&Notes", self.description)
        self.category = QComboBox()
        self.category.setEditable(True)
        self.category.setInsertPolicy(QComboBox.NoInsert)
        self.category.lineEdit().setMaxLength(50)
        self.category.lineEdit().setPlaceholderText("Optional category")
        self.category.addItems(["", *window.tasks.categories()])
        self.category.setCurrentText(task["category"] if task else "")
        form.addRow("&Category", self.category)
        self.urgency = QComboBox()
        self.importance = QComboBox()
        for key, field in (("urgency", self.urgency), ("importance", self.importance)):
            field.addItems(["Low", "Medium", "High"])
            field.setCurrentIndex(task[key] - 1 if task else 1)
            form.addRow(key.capitalize(), field)
            field.currentIndexChanged.connect(self.update_suggestion)
        self.estimate = QSpinBox()
        self.estimate.setRange(0, 1440)
        self.estimate.setSuffix(" min")
        self.estimate.setSpecialValueText("No estimate")
        self.estimate.setValue((task["estimate"] or 0) if task else 0)
        form.addRow("Estimated effort", self.estimate)
        due_row = QHBoxLayout()
        self.has_due = QCheckBox("Set deadline")
        self.has_due.setChecked(bool(task and task["due"]))
        self.due = QDateEdit(QDate.fromString(task["due"], Qt.ISODate) if task and task["due"] else QDate.currentDate())
        self.due.setAccessibleName("Deadline date")
        self.due.setCalendarPopup(True)
        self.due.setDisplayFormat("MMM d, yyyy")
        self.due.setEnabled(self.has_due.isChecked())
        due_row.addWidget(self.has_due)
        due_row.addWidget(self.due, 1)
        form.addRow("Deadline", due_row)
        self.priority = QComboBox()
        self.priority.addItems(["Suggested", *PRIORITIES])
        self.priority.setCurrentText(task["priority"] if task else "Suggested")
        form.addRow("&Priority", self.priority)
        layout.addWidget(details_panel)
        details_panel.setVisible(bool(task))

        def toggle_details(visible):
            details_panel.setVisible(visible)
            details_toggle.setText("Hide details" if visible else "Add details")
            self.adjustSize()

        details_toggle.toggled.connect(toggle_details)
        self.has_due.toggled.connect(self.due.setEnabled)
        self.has_due.toggled.connect(self.update_suggestion)
        self.due.dateChanged.connect(self.update_suggestion)
        self.update_suggestion()
        actions = QHBoxLayout()
        actions.addStretch()
        actions.addWidget(button("Cancel", self.reject))
        save = button("Save task" if task else "Add task", self.save, "primary")
        save.setDefault(True)
        save.setEnabled(bool(self.title.text().strip()))
        self.title.textChanged.connect(lambda value: save.setEnabled(bool(value.strip())))
        actions.addWidget(save)
        layout.addLayout(actions)
        self.title.setFocus()

    def deadline(self):
        return self.due.date().toPython() if self.has_due.isChecked() else None

    def update_suggestion(self):
        level = suggested_priority(self.urgency.currentIndex() + 1, self.importance.currentIndex() + 1,
                                   self.deadline(), date.today())
        self.priority.setItemText(0, f"Suggested · {level}")
        self.priority.setToolTip("A deadline by tomorrow raises urgency. High urgency and medium or high importance suggest High. Low importance with lower urgency suggests Low.")

    def save(self):
        task = TaskInput(self.title.text(), self.description.toPlainText(), self.category.currentText(),
                         self.urgency.currentIndex() + 1, self.importance.currentIndex() + 1,
                         self.priority.currentText() if self.priority.currentIndex() else None,
                         self.estimate.value() or None, self.deadline())
        if self.window.perform(lambda: self.window.save_task(task, self.task["id"] if self.task else None, self.scheduled), parent=self):
            self.accept()


def task_row(window, task, compact=False, extra=None):
    widget = QFrame()
    widget.setProperty("row", "true")
    row = QHBoxLayout(widget)
    row.setContentsMargins(8, 6, 6, 6)
    row.setSpacing(10)
    checked = ChecklistBox(bool(task["completed_at"]))
    checked.setAccessibleName(f"Complete {task['title']}")
    checked.toggled.connect(lambda value: window.toggle_task(task["id"], value, checked))
    row.addWidget(checked, alignment=Qt.AlignTop)
    text = QVBoxLayout()
    text.setSpacing(2)
    title = label(task["title"], wrap=True)
    title.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
    text.addWidget(title)
    def update_title(value):
        font = title.font()
        font.setStrikeOut(value)
        title.setFont(font)

    update_title(checked.isChecked())
    checked.toggled.connect(update_title)
    priority = label(task["priority"], "priority")
    priority.setProperty("tone", task["priority"])
    details = [task["category"]] if task["category"] else []
    if task["due"]:
        details.append(f"Due {date_text(task['due'])}")
    if task["scheduled"] and not compact:
        details.append(f"Planned {date_text(task['scheduled'])}")
    if task["estimate"]:
        details.append(format_duration(task["estimate"] * 60))
    if details:
        text.addWidget(label(" · ".join(details), "meta", True))
    row.addLayout(text, 1)
    row.addWidget(priority)
    edit = button("Edit", lambda: window.edit_task(task["id"]), "quiet")
    edit.setAccessibleName(f"Edit {task['title']}")
    row.addWidget(edit)
    if extra:
        row.addWidget(extra)
    return widget


def tasks_page(window):
    widget, layout = page("My Tasks", "Find, sort, and update your tasks.",
                          action=button("Add task", window.edit_task, "primary"))
    controls = QHBoxLayout()
    states = dict.fromkeys(("All", "Today", "Upcoming", "Completed"))
    layout.addWidget(segments({name: name for name in states}, window.task_filter, lambda value: render(value), "Task filter"),
                     alignment=Qt.AlignLeft)
    search = QLineEdit(window.task_search)
    search.setAccessibleName("Search tasks")
    search.setPlaceholderText("Search tasks")
    controls.addWidget(search, 1)
    category = QComboBox()
    category.setAccessibleName("Task category filter")
    category.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    category.setMinimumContentsLength(12)
    category.setMaximumWidth(175)
    category.addItem("All categories", None)
    for name in window.tasks.categories():
        category.addItem(name, name)
    category.setCurrentIndex(max(0, category.findData(window.category_filter)))
    controls.addWidget(category)
    layout.addLayout(controls)
    results = QWidget()
    rows = QVBoxLayout(results)
    rows.setContentsMargins(0, 0, 0, 0)
    layout.addWidget(results)
    layout.addStretch()
    tasks = window.tasks.list()

    def render(state=None):
        window.task_search = search.text()
        if state is not None:
            window.task_filter = state
        window.category_filter = category.currentData()
        query = window.task_search.strip().casefold()
        today = date.today()
        while rows.count():
            old = rows.takeAt(0).widget()
            old.hide()
            old.deleteLater()
        visible = []
        for task in tasks:
            matches = {"Today": window.tasks.is_today(task, today), "Upcoming": window.tasks.is_upcoming(task, today),
                       "Completed": bool(task["completed_at"]), "All": True}
            if not matches[window.task_filter] or (window.category_filter and task["category"] != window.category_filter):
                continue
            if query and not any(query in task[key].casefold() for key in ("title", "description", "category")):
                continue
            visible.append(task)
        panel = QWidget()
        body = QVBoxLayout(panel)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(3)
        rows.addWidget(panel)
        if not visible:
            if tasks:
                empty(body, "No matching tasks", "Try a different search or filter.")
            else:
                empty(body, "Make room for your first task", "A title is enough to get started.")
            return
        body.addWidget(label(f"{len(visible)} {'task' if len(visible) == 1 else 'tasks'}", "meta"))
        previous = None
        for task in visible:
            heading = "Completed" if task["completed_at"] else "Open"
            if previous != heading and window.task_filter == "All":
                body.addWidget(label(heading, "heading"))
            previous = heading
            body.addWidget(rule())
            more = button("More", kind="quiet")
            more.setAccessibleName(f"More actions for {task['title']}")
            menu = QMenu(more)
            menu.addAction("Delete task…", lambda _checked=False, item=task: window.delete_task(item))
            more.setMenu(menu)
            body.addWidget(task_row(window, task, extra=more))

    search.textChanged.connect(lambda: render())
    category.currentIndexChanged.connect(lambda: render())
    render()
    return widget
