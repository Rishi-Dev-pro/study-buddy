import sqlite3
from datetime import date, datetime

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QScrollArea, QStackedWidget, QVBoxLayout, QWidget,
)

from dayflow.ui.components import NAV, button, card, empty, icon, label, logo_pixmap, page, rule
from dayflow.timer import Timer, format_duration
from dayflow.tasks import Tasks
from dayflow.routines import Routines
from dayflow.ui.focus import FocusPanel
from dayflow.ui.planner import planner_page
from dayflow.ui.routines import routine_page
from dayflow.ui.tasks import TaskDialog, task_row, tasks_page
from dayflow.ui.theme import apply_theme


class MainWindow(QMainWindow):
    timer_changed = Signal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.tasks = Tasks(db)
        self.routines = Routines(db)
        self.task_search = ""
        self.task_filter = "All"
        self.category_filter = None
        self.timer = Timer()
        self.ticker = QTimer(self, interval=200)
        self.ticker.timeout.connect(self.timer_tick)
        self.display_day = date.today()
        self.calendar_ticker = QTimer(self, interval=30_000)
        self.calendar_ticker.timeout.connect(self.check_day)
        self.calendar_ticker.start()
        self.setWindowTitle("DayFlow")
        self.resize(1160, 755)
        self.setMinimumSize(800, 570)
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(16, 28, 16, 19)
        side.setSpacing(5)
        brand = QHBoxLayout()
        brand.setSpacing(9)
        mark = QLabel()
        mark.setPixmap(logo_pixmap(34))
        brand.addWidget(mark)
        brand.addWidget(label("DayFlow", "brand"), 1)
        side.addLayout(brand)
        side.addSpacing(29)
        self.stack = QStackedWidget()
        self.nav = QButtonGroup(self)
        self.pages = {}
        for index, (name, glyph) in enumerate(NAV.items()):
            item = button(name, kind="nav")
            item.setIcon(icon(glyph))
            item.setIconSize(QSize(19, 19))
            item.setCheckable(True)
            item.setToolTip(f"{name} (Ctrl+{index + 1})")
            self.nav.addButton(item, index)
            if name == "Settings":
                side.addStretch(1)
                side.addWidget(rule())
                side.addSpacing(7)
            side.addWidget(item)
            scroller = QScrollArea()
            scroller.setWidgetResizable(True)
            scroller.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            self.pages[name] = scroller
            self.stack.addWidget(scroller)
            shortcut = QShortcut(QKeySequence(f"Ctrl+{index + 1}"), self)
            shortcut.activated.connect(lambda page_name=name: self.navigate(page_name))
        layout.addWidget(sidebar)
        layout.addWidget(self.stack, 1)
        shortcut = QShortcut(QKeySequence("Ctrl+N"), self)
        shortcut.activated.connect(self.edit_task)
        self.setCentralWidget(root)
        apply_theme(QApplication.instance(), self.db.setting("theme", "Light"))
        self.navigate("Today")

    def navigate(self, name):
        index = list(self.pages).index(name)
        self.nav.button(index).setChecked(True)
        self.current_page = name
        self.stack.setCurrentIndex(index)
        self.refresh()

    def refresh(self):
        name = self.current_page
        factory = {"Today": self.today, "My Tasks": lambda: tasks_page(self),
                   "Daily Routine": lambda: routine_page(self), "Tomorrow": lambda: planner_page(self),
                   "Settings": self.settings}.get(name)
        try:
            widget = factory() if factory else page(name, "")[0]
        except sqlite3.Error as error:
            widget, layout = page(name, "DayFlow couldn’t read your local data.")
            layout.addWidget(label(str(error), "meta", True))
            layout.addWidget(button("Retry", self.refresh), alignment=Qt.AlignLeft)
            layout.addStretch()
        canvas = QWidget()
        canvas.setObjectName("canvas")
        outer = QHBoxLayout(canvas)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        outer.addWidget(widget, 1)
        self.pages[name].setWidget(canvas)

    def check_day(self):
        today = date.today()
        if today != self.display_day:
            self.display_day = today
            self.refresh()

    def today(self):
        now = datetime.now()
        tasks = self.tasks.list()
        priorities = [task for task in tasks if self.tasks.is_today(task, now.date())]
        completed = sum(bool(task["completed_at"] and task["completed_at"][:10] == now.date().isoformat()) for task in tasks)
        greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"
        detail = f"You’ve completed {completed} {'task' if completed == 1 else 'tasks'} today." if completed else "Here’s how your day is shaping up."
        widget, layout = page(greeting, detail, now.strftime("%A, %B %d").upper())
        metrics = QGridLayout()
        metrics.setSpacing(12)
        focus = format_duration(self.db.focus_seconds(now.date(), now.date()))
        done, total = self.routines.progress(now.date())
        for index, (caption, value) in enumerate((('Completed', str(completed)), ('Remaining', str(len(priorities))), ('Focus today', focus), ('Daily routine', f'{done} / {total}'))):
            panel, body = card(margin=15)
            body.setSpacing(2)
            body.addWidget(label(caption, "meta"))
            number = label(value, "number")
            body.addWidget(number)
            if caption == "Focus today":
                self.focus_total = number
            metrics.addWidget(panel, 0, index)
            metrics.setColumnStretch(index, 1)
        layout.addLayout(metrics)
        columns = QHBoxLayout()
        columns.setSpacing(16)
        left, body = card()
        header = QHBoxLayout()
        header.addWidget(label("Today’s priorities", "heading"), 1)
        header.addWidget(button("Add task", self.edit_task, "primary"))
        body.addLayout(header)
        if priorities:
            for task in priorities[:5]:
                body.addWidget(rule())
                body.addLayout(task_row(self, task, compact=True))
            if len(priorities) > 5:
                body.addWidget(button("See all today’s tasks", self.open_today_tasks), alignment=Qt.AlignLeft)
        else:
            body.addWidget(rule())
            body.addSpacing(18)
            empty(body, "A clear slate", "Add something you want to work on today.")
        body.addStretch(1)
        columns.addWidget(left, 3)
        columns.addWidget(self.focus_panel(), 2)
        layout.addLayout(columns)
        layout.addStretch()
        return widget

    def open_today_tasks(self):
        self.task_filter = "Today"
        self.task_search = ""
        self.category_filter = None
        self.navigate("My Tasks")

    def edit_task(self, task_id=None, scheduled=None):
        task = self.tasks.get(task_id) if task_id is not None else None
        dialog = TaskDialog(self, task, scheduled)
        if dialog.exec():
            self.refresh()
        dialog.deleteLater()

    def save_task(self, task, task_id, scheduled):
        self.tasks.save(task, task_id, scheduled)

    def toggle_task(self, task_id, value, checkbox):
        if not self.perform(lambda: self.tasks.complete(task_id, value), refresh=True):
            checkbox.blockSignals(True)
            checkbox.setChecked(not value)
            checkbox.blockSignals(False)

    def delete_task(self, task):
        choice = QMessageBox.question(self, "Delete task?", f"Delete “{task['title']}” permanently?",
                                      QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        if choice == QMessageBox.Yes:
            self.perform(lambda: self.tasks.delete(task["id"]), refresh=True)

    def focus_panel(self):
        return FocusPanel(self)

    def timer_primary(self):
        if self.timer.pending:
            self.save_session()
        elif self.timer.state == "running":
            self.timer.pause()
            self.ticker.stop()
            if self.timer.pending:
                self.save_session()
        else:
            self.timer.start()
            self.ticker.start()
        self.timer_changed.emit()

    def timer_tick(self):
        if self.timer.poll():
            self.save_session()
        self.timer_changed.emit()

    def timer_record(self):
        if self.timer.stop():
            self.save_session()
            self.timer_changed.emit()

    def timer_reset(self):
        self.ticker.stop()
        self.timer.reset()
        self.timer_changed.emit()

    def save_session(self):
        session = self.timer.pending
        self.ticker.stop()
        if self.perform(lambda: self.db.record_session(session)):
            self.timer.saved()
            if self.current_page == "Today":
                today = datetime.now().date()
                self.focus_total.setText(format_duration(self.db.focus_seconds(today, today)))
            if session.mode == "focus" and self.db.setting("notifications", "on") == "on":
                QApplication.alert(self, 5000)
                QApplication.beep()
                self.statusBar().showMessage("Focus session saved. Take a short break if you’d like.", 9000)

    def settings(self):
        widget, layout = page("Settings", "Make DayFlow feel at home on your desktop.")
        panel, body = card()
        body.addWidget(label("Appearance", "heading"))
        row = QHBoxLayout()
        theme_label = label("Theme")
        row.addWidget(theme_label, 1)
        options = QComboBox()
        options.addItems(["Light", "Dark"])
        options.setCurrentText(self.db.setting("theme", "Light"))
        options.setMinimumWidth(135)
        theme_label.setBuddy(options)
        options.currentTextChanged.connect(lambda name: self.save_theme(name, options))
        row.addWidget(options)
        body.addLayout(row)
        layout.addWidget(panel)
        layout.addStretch()
        return widget

    def save_theme(self, name, options):
        if self.perform(lambda: self.db.set_setting("theme", name)):
            apply_theme(QApplication.instance(), name)
        else:
            options.blockSignals(True)
            options.setCurrentText(self.db.setting("theme", "Light"))
            options.blockSignals(False)

    def perform(self, action, refresh=False, parent=None):
        try:
            action()
        except (sqlite3.Error, OSError, ValueError) as error:
            QMessageBox.warning(parent or self, "DayFlow", f"The change couldn’t be saved.\n\n{error}")
            return False
        if refresh:
            QTimer.singleShot(0, self.refresh)
        return True
