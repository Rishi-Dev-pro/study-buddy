from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QPainter, QColor, QPen, QPixmap
from PySide6.QtWidgets import QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


NAV = {"Today": "\ue80f", "My Tasks": "\ue73a", "Daily Routine": "\ue8fd",
       "Tomorrow": "\ue787", "Insights": "\ue9d9", "Settings": "\ue713"}


def icon(glyph, color="#7669bf"):
    from PySide6.QtGui import QFont

    pixmap = QPixmap(40, 40)
    pixmap.fill(Qt.transparent)
    with QPainter(pixmap) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QColor(color))
        painter.setFont(QFont("Segoe MDL2 Assets", 20))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, glyph)
    return QIcon(pixmap)


def logo_pixmap(size=128):
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    with QPainter(pixmap) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.scale(size / 64, size / 64)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#5346ac"))
        painter.drawRoundedRect(1, 1, 62, 62, 15, 15)
        painter.setPen(QPen(QColor("#faf8ff"), 4, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(16, 23, 32, 24, 0, 180 * 16)
        painter.drawLine(16, 38, 48, 38)
        painter.drawLine(23, 46, 41, 46)
        painter.drawLine(32, 14, 32, 17)
    return pixmap


def label(text, role="", wrap=False):
    widget = QLabel(text)
    widget.setTextFormat(Qt.PlainText)
    widget.setProperty("role", role)
    widget.setWordWrap(wrap)
    return widget


def button(text, action=None, kind=""):
    widget = QPushButton(text)
    widget.setProperty("kind", kind)
    widget.setCursor(Qt.PointingHandCursor)
    if action:
        widget.clicked.connect(lambda: action())
    return widget


def segments(items, selected, change, accessible_name):
    widget = QWidget()
    widget.setAccessibleName(accessible_name)
    row = QHBoxLayout(widget)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(3)
    group = QButtonGroup(widget)
    values = tuple(items)
    for index, (value, title) in enumerate(items.items()):
        item = button(title, kind="tab")
        item.setObjectName(f"{accessible_name}-{value}")
        item.setCheckable(True)
        item.setChecked(value == selected)
        group.addButton(item, index)
        row.addWidget(item)
    group.idClicked.connect(lambda index: change(values[index]))
    return widget


def card(kind="true", margin=20):
    widget = QFrame()
    widget.setProperty("card", kind)
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(12)
    return widget, layout


def rule():
    widget = QFrame()
    widget.setProperty("rule", "true")
    return widget


def page(title, detail, eyebrow=None):
    widget = QWidget()
    widget.setMaximumWidth(1260)
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(34, 30, 34, 28)
    layout.setSpacing(18)
    if title is not None:
        header = QVBoxLayout()
        header.setSpacing(4)
        if eyebrow:
            header.addWidget(label(eyebrow, "eyebrow"))
        header.addWidget(label(title, "title"))
        header.addWidget(label(detail, "meta", True))
        layout.addLayout(header)
    return widget, layout


def empty(layout, title, detail, action=None):
    layout.addWidget(label(title, "heading"))
    layout.addWidget(label(detail, "meta", True))
    if action:
        layout.addWidget(action, alignment=Qt.AlignLeft)


def metric_grid(items, compact=False):
    grid = QGridLayout()
    grid.setSpacing(12)
    numbers = {}
    columns = 2 if compact else 4
    for index, (caption, value) in enumerate(items):
        panel, body = card(margin=15)
        body.setSpacing(2)
        body.addWidget(label(caption, "meta", True))
        number = label(value, "number")
        numbers[caption] = number
        body.addWidget(number)
        row, column = divmod(index, columns)
        grid.addWidget(panel, row, column)
        grid.setColumnStretch(column, 1)
    return grid, numbers
