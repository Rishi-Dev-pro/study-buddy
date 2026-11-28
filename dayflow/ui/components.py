from PySide6.QtCore import Qt
from PySide6.QtWidgets import QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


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


def page(title, detail, eyebrow=None, action=None):
    widget = QWidget()
    widget.setMaximumWidth(1260)
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(30, 25, 30, 25)
    layout.setSpacing(16)
    if title is not None:
        header = QVBoxLayout()
        header.setSpacing(4)
        if eyebrow:
            header.addWidget(label(eyebrow, "eyebrow"))
        header.addWidget(label(title, "title"))
        header.addWidget(label(detail, "meta", True))
        top = QHBoxLayout()
        top.addLayout(header, 1)
        if action:
            top.addWidget(action, alignment=Qt.AlignVCenter)
        layout.addLayout(top)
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
