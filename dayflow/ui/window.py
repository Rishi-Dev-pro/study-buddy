import sqlite3
from datetime import datetime

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QScrollArea, QStackedWidget, QVBoxLayout, QWidget,
)

from dayflow.ui.components import NAV, button, card, empty, icon, label, logo_pixmap, page, rule
from dayflow.ui.theme import apply_theme


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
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
        factory = {"Today": self.today, "Settings": self.settings}.get(name)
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

    def today(self):
        now = datetime.now()
        greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"
        widget, layout = page(greeting, "Here’s how your day is shaping up.", now.strftime("%A, %B %d").upper())
        metrics = QGridLayout()
        metrics.setSpacing(12)
        for index, (caption, value) in enumerate((('Completed', '0'), ('Remaining', '0'), ('Focus today', '0 min'), ('Daily routine', '0 / 0'))):
            panel, body = card(margin=15)
            body.setSpacing(2)
            body.addWidget(label(caption, "meta"))
            body.addWidget(label(value, "number"))
            metrics.addWidget(panel, 0, index)
            metrics.setColumnStretch(index, 1)
        layout.addLayout(metrics)
        columns = QHBoxLayout()
        columns.setSpacing(16)
        left, body = card()
        body.addWidget(label("Today’s priorities", "heading"))
        body.addWidget(rule())
        body.addSpacing(18)
        empty(body, "A clear slate", "Your tasks for today will appear here.")
        body.addStretch(1)
        columns.addWidget(left, 3)
        columns.addWidget(self.focus_panel(), 2)
        layout.addLayout(columns)
        layout.addStretch()
        return widget

    def focus_panel(self):
        widget, layout = card("timer")
        layout.addWidget(label("Focus timer", "heading"))
        clock = label("25:00", "clock")
        clock.setAlignment(Qt.AlignCenter)
        layout.addWidget(clock)
        return widget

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

    def perform(self, action, refresh=False):
        try:
            action()
        except (sqlite3.Error, OSError, ValueError) as error:
            QMessageBox.warning(self, "DayFlow", f"The change couldn’t be saved.\n\n{error}")
            return False
        if refresh:
            QTimer.singleShot(0, self.refresh)
        return True
