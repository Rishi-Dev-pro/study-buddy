import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QComboBox, QLineEdit

from dayflow.database import Database
from dayflow.tasks import TaskInput
from dayflow.ui.tasks import TaskDialog
from dayflow.ui.theme import DARK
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
    window.navigate("Settings")
    now = 60
    window.navigate("Today")
    assert window.timer.display() == "24:00"
    assert window.ticker.isActive()
    window.timer_reset()
    window.close()
    db.close()


def test_theme_and_start_page_persist(app, tmp_path):
    path = tmp_path / "app.sqlite3"
    db = Database(path)
    window = MainWindow(db)
    window.navigate("Settings")
    theme, startup = window.pages["Settings"].findChildren(QComboBox)
    theme.setCurrentText("Dark")
    assert app.palette().window().color().name() == DARK["bg"]
    startup.setCurrentText("Last page")
    window.navigate("Insights")
    window.close()
    db.close()
    db = Database(path)
    reopened = MainWindow(db)
    assert reopened.current_page == "Insights"
    assert db.setting("theme", "Light") == "Dark"
    assert app.palette().window().color().name() == DARK["bg"]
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
