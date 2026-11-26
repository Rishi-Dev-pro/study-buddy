import ctypes
import os
import sqlite3
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from dayflow.config import database_path
from dayflow.database import Database
from dayflow.ui.components import logo_pixmap
from dayflow.ui.window import MainWindow


def main():
    if os.name == "nt":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("DayFlow.Desktop")
    app = QApplication(sys.argv)
    app.setApplicationName("DayFlow")
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon(logo_pixmap()))
    try:
        db = Database(database_path())
    except (OSError, sqlite3.Error) as error:
        QMessageBox.critical(None, "DayFlow couldn’t open", f"Database: {database_path()}\n\n{error}")
        return 1
    try:
        window = MainWindow(db)
        window.show()
        return app.exec()
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
