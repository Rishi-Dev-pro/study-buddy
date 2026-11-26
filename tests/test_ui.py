import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from dayflow.database import Database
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
