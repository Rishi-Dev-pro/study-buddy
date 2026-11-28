import os

import pytest

if os.name != "nt":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QLineEdit, QPushButton

from dayflow.database import Database
from dayflow.tasks import TaskInput
from dayflow.ui.tasks import TaskDialog
from dayflow.ui.theme import DARK, FAMILIES
from dayflow.ui.window import MainWindow


@pytest.fixture(scope="session")
def app():
    application = QApplication.instance() or QApplication([])
    application.setStyle("Fusion")
    return application


def test_navigation_preserves_running_timer(app, tmp_path):
    db = Database(tmp_path / "app.sqlite3")
    window = MainWindow(db)
    now = 0
    window.timer.clock = lambda: now
    window.timer_primary()
    QTest.mouseClick(window.nav.button(5), Qt.LeftButton)
    assert window.current_page == "Settings"
    now = 60
    QTest.mouseClick(window.nav.button(0), Qt.LeftButton)
    assert window.current_page == "Today"
    assert window.timer.display() == "24:00"
    assert window.ticker.isActive()
    window.timer_reset()
    window.close()
    db.close()


def test_each_sidebar_button_opens_its_page(app, tmp_path):
    db = Database(tmp_path / "app.sqlite3")
    window = MainWindow(db)
    window.setAttribute(Qt.WA_DontShowOnScreen)
    window.show()
    app.processEvents()
    for index in (1, 2, 3, 4, 5, 0):
        item = window.nav.button(index)
        QTest.mouseClick(item, Qt.LeftButton)
        assert window.current_page == item.text()
        assert window.stack.currentWidget() is window.pages[item.text()]
        assert item.isChecked()
    window.close()
    db.close()


def test_theme_and_start_page_persist(app, tmp_path):
    path = tmp_path / "app.sqlite3"
    db = Database(path)
    window = MainWindow(db)
    window.navigate("Settings")
    settings = window.pages["Settings"]
    settings.findChild(QPushButton, "Appearance-Dark").click()
    assert app.palette().window().color().name() == DARK["background"]
    settings.findChild(QPushButton, "palette-mint").click()
    assert app.palette().highlight().color().name() == FAMILIES["mint"].dark_accent
    startup = settings.findChild(QComboBox, "startup-page")
    startup.setCurrentText("Last page")
    window.navigate("Insights")
    window.close()
    db.close()
    db = Database(path)
    reopened = MainWindow(db)
    assert reopened.current_page == "Insights"
    assert db.setting("theme", "Light") == "Dark"
    assert db.setting("accent", "rose") == "mint"
    assert app.palette().window().color().name() == DARK["background"]
    assert app.palette().highlight().color().name() == FAMILIES["mint"].dark_accent
    reopened.close()
    db.close()


def test_task_dialog_search_and_focus_link(app, tmp_path):
    db = Database(tmp_path / "app.sqlite3")
    window = MainWindow(db)
    dialog = TaskDialog(window)
    dialog.title.setText("Read chapter 4")
    dialog.save()
    assert dialog.result() == TaskDialog.Accepted
    window.tasks.save(TaskInput("Practice guitar"))
    window.navigate("My Tasks")
    search = window.pages["My Tasks"].findChild(QLineEdit)
    search.setText("chapter")
    assert window.task_search == "chapter"
    window.navigate("Today")
    from dayflow.ui.focus import FocusPanel
    panel = window.pages["Today"].findChild(FocusPanel)
    panel.task.setCurrentIndex(panel.task.findText("Read chapter 4"))
    assert window.tasks.get(window.timer.task_id)["title"] == "Read chapter 4"
    window.close()
    db.close()


def test_tomorrow_review_at_minimum_window_size(app, tmp_path):
    db = Database(tmp_path / "app.sqlite3")
    window = MainWindow(db)
    task_id = window.tasks.save(TaskInput("Read the assigned chapter", estimate=30))
    stay = window.tasks.save(TaskInput("Keep on today’s list"))
    window.resize(800, 570)
    window.setAttribute(Qt.WA_DontShowOnScreen)
    window.show()
    for name, scroller in window.pages.items():
        window.navigate(name)
        app.processEvents()
        if os.name == "nt" and app.platformName() == "windows":
            assert scroller.horizontalScrollBar().maximum() == 0, name
    window.navigate("Tomorrow")
    scroller = window.pages["Tomorrow"]
    check = next(box for box in scroller.findChildren(QCheckBox) if box.accessibleName().startswith("Move Read"))
    move = next(item for item in scroller.findChildren(QPushButton) if item.text() == "Move selected to tomorrow")
    assert not move.isEnabled()
    check.click()
    assert move.isEnabled()
    move.click()
    app.processEvents()
    assert window.tasks.get(task_id)["scheduled"] is not None
    assert window.tasks.get(stay)["scheduled"] is None
    schedule = next(item for item in scroller.findChildren(QPushButton) if item.menu())
    schedule.menu().actions()[-1].trigger()
    app.processEvents()
    assert window.tasks.get(task_id)["scheduled"] is None
    window.close()
    db.close()
