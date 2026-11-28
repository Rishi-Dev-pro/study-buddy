import sqlite3
from datetime import date, datetime

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QColor, QDesktopServices, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QScrollArea, QStackedWidget, QVBoxLayout, QWidget,
)

from dayflow.ui.branding import NAV, logo_pixmap, nav_icon
from dayflow.ui.components import button, label, page, rule
from dayflow.ui.dashboard import today_page
from dayflow.timer import Timer, format_duration
from dayflow.tasks import Tasks
from dayflow.routines import Routines
from dayflow.ui.insights import insights_page
from dayflow.ui.planner import planner_page
from dayflow.ui.routines import routine_page
from dayflow.ui.settings import settings_page
from dayflow.ui.tasks import TaskDialog, tasks_page
from dayflow.ui.theme import apply_theme, design_tokens


class MainWindow(QMainWindow):
    timer_changed = Signal()

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.compact = False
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
        sidebar.setFixedWidth(182)
        side = QVBoxLayout(sidebar)
        side.setContentsMargins(14, 25, 14, 17)
        side.setSpacing(5)
        brand = QHBoxLayout()
        brand.setSpacing(9)
        mark = QLabel()
        mark.setPixmap(logo_pixmap(36))
        brand.addWidget(mark)
        brand.addWidget(label("DayFlow", "brand"), 1)
        side.addLayout(brand)
        side.addSpacing(29)
        self.stack = QStackedWidget()
        self.nav = QButtonGroup(self)
        self.pages = {}
        for index, name in enumerate(NAV):
            item = button(name, lambda page_name=name: self.navigate(page_name), "nav")
            item.setIconSize(QSize(19, 19))
            item.setCheckable(True)
            item.setToolTip(f"{name} (Ctrl+{index + 1})")
            self.nav.addButton(item, index)
            if name == "Settings":
                side.addStretch(1)
                self.timer_link = button("", lambda: self.navigate("Today"), "nav")
                self.timer_link.setAccessibleName("Return to the running timer")
                self.timer_link.hide()
                side.addWidget(self.timer_link)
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
        self.apply_appearance()
        self.timer_changed.connect(self.update_timer_link)
        start = self.db.setting("last_page", "Today") if self.db.setting("startup", "Today") == "Last page" else "Today"
        self.navigate(start if start in self.pages else "Today")

    def navigate(self, name):
        index = list(self.pages).index(name)
        changed = getattr(self, "current_page", None) != name
        item = self.nav.button(index)
        item.setChecked(True)
        if self.focusWidget() in self.nav.buttons():
            item.setFocus(Qt.OtherFocusReason)
        self.current_page = name
        self.stack.setCurrentIndex(index)
        self.refresh()
        self.update_timer_link()
        if changed and self.isVisible() and QApplication.isEffectEnabled(Qt.UI_General):
            self.fade_page(self.pages[name].widget())

    def fade_page(self, canvas):
        effect = QGraphicsOpacityEffect(canvas)
        canvas.setGraphicsEffect(effect)
        animation = QPropertyAnimation(effect, b"opacity", canvas)
        animation.setDuration(115)
        animation.setStartValue(0.82)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.finished.connect(lambda: canvas.setGraphicsEffect(None))
        animation.start(QPropertyAnimation.DeleteWhenStopped)

    def refresh(self):
        name = self.current_page
        if name == "Today":
            self.focus_total = None
        factory = {"Today": lambda: today_page(self), "My Tasks": lambda: tasks_page(self),
                   "Daily Routine": lambda: routine_page(self), "Tomorrow": lambda: planner_page(self),
                   "Insights": lambda: insights_page(self), "Settings": lambda: settings_page(self)}.get(name)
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

    def resizeEvent(self, event):
        super().resizeEvent(event)
        compact = event.size().width() < 1090
        if self.compact != compact:
            self.compact = compact
            if getattr(self, "current_page", None) in ("Today", "Daily Routine", "Tomorrow", "Insights", "Settings"):
                self.refresh()

    def check_day(self):
        today = date.today()
        if today != self.display_day:
            self.display_day = today
            self.refresh()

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
        if self.perform(lambda: self.tasks.complete(task_id, value)):
            previous_page = self.current_page
            delay = 145 if QApplication.isEffectEnabled(Qt.UI_General) else 0
            QTimer.singleShot(delay, self, lambda: self.refresh() if previous_page == self.current_page else None)
        else:
            checkbox.blockSignals(True)
            checkbox.setChecked(not value)
            checkbox.blockSignals(False)
            checkbox.animate(not value)

    def delete_task(self, task):
        choice = QMessageBox.question(self, "Delete task?", f"Delete “{task['title']}” permanently?",
                                      QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
        if choice == QMessageBox.Yes:
            self.perform(lambda: self.tasks.delete(task["id"]), refresh=True)

    def update_timer_link(self):
        state = self.timer.state
        active = state in ("running", "paused", "pending") and self.current_page != "Today"
        self.timer_link.setVisible(active)
        if active:
            suffix = {"running": "Focus" if self.timer.mode == "focus" else "Stopwatch", "paused": "Paused",
                      "pending": "Save session"}[state]
            self.timer_link.setText(f"{self.timer.display()}  ·  {suffix}")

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
            if self.current_page == "Today" and self.focus_total is not None:
                today = datetime.now().date()
                self.focus_total.setText(format_duration(self.db.focus_seconds(today, today)))
            if session.mode == "focus" and self.db.setting("notifications", "on") == "on":
                QApplication.alert(self, 5000)
                QApplication.beep()
                self.statusBar().showMessage("Focus session saved. Take a short break if you’d like.", 9000)

    def open_database_folder(self):
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.db.path.parent))):
            QMessageBox.warning(self, "DayFlow", "The database folder couldn’t be opened.")

    def save_preference(self, key, value):
        if not self.perform(lambda: self.db.set_setting(key, value)):
            QTimer.singleShot(0, self.refresh)

    def closeEvent(self, event):
        if self.timer.poll():
            self.save_session()
        if self.isVisible() and self.timer.state in ("running", "paused", "pending"):
            choice = QMessageBox.question(self, "Close DayFlow?", "Close DayFlow and give up this unsaved session?",
                                          QMessageBox.Yes | QMessageBox.Cancel, QMessageBox.Cancel)
            if choice != QMessageBox.Yes:
                event.ignore()
                return
        if not self.perform(lambda: self.db.set_setting("last_page", self.current_page)):
            event.ignore()
            return
        self.ticker.stop()
        self.calendar_ticker.stop()
        super().closeEvent(event)

    def apply_appearance(self):
        mode = self.db.setting("theme", "Light")
        family = self.db.setting("accent", "rose")
        apply_theme(QApplication.instance(), mode, family)
        tokens = design_tokens(mode, family)
        normal, selected = QColor(tokens["text_secondary"]), QColor(tokens["accent"])
        for index, glyph in enumerate(NAV.values()):
            self.nav.button(index).setIcon(nav_icon(glyph, normal, selected))

    def save_appearance(self, key, value):
        if self.perform(lambda: self.db.set_setting(key, value)):
            self.apply_appearance()
            return True
        QTimer.singleShot(0, self.refresh)
        return False

    def perform(self, action, refresh=False, parent=None):
        try:
            action()
        except (sqlite3.Error, OSError, ValueError) as error:
            QMessageBox.warning(parent or self, "DayFlow", f"The change couldn’t be saved.\n\n{error}")
            return False
        if refresh:
            QTimer.singleShot(0, self.refresh)
        return True
