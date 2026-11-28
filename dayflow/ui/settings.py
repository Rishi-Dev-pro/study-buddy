from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter
from PySide6.QtWidgets import QButtonGroup, QCheckBox, QComboBox, QGridLayout, QHBoxLayout, QVBoxLayout, QWidget

from dayflow import __version__
from dayflow.ui.components import button, card, label, page, rule, segments
from dayflow.ui.theme import FAMILIES, design_tokens


class PaletteSwatch(QWidget):
    def __init__(self, mode, family_id):
        super().__init__()
        self.family_id = family_id
        self.mode = mode
        self.setFixedHeight(48)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def paintEvent(self, event):
        theme = design_tokens(self.mode, self.family_id)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen)
            gradient = QLinearGradient(0, 0, 0, self.height())
            gradient.setColorAt(0, QColor(theme["accent_gradient_start"]))
            gradient.setColorAt(1, QColor(theme["accent_gradient_end"]))
            painter.setBrush(gradient)
            painter.drawRoundedRect(QRectF(self.rect()), 6, 6)
            for index, token in enumerate(("surface", "accent_soft", "accent")):
                painter.setBrush(QColor(theme[token]))
                painter.drawEllipse(QRectF(10 + 14 * index, self.height() - 18, 10, 10))


def settings_page(window):
    widget, layout = page("Settings", "Choose how DayFlow looks and what happens when you open it.")
    panel, body = card()
    header = QHBoxLayout()
    header.addWidget(label("Appearance", "heading"), 1)
    mode = window.db.setting("theme", "Light")
    family = window.db.setting("accent", "rose")
    swatches = []

    def change_mode(value):
        if window.save_appearance("theme", value):
            for swatch in swatches:
                swatch.mode = value
                swatch.update()

    header.addWidget(segments({"Light": "Light", "Dark": "Dark"}, mode, change_mode, "Appearance"))
    body.addLayout(header)
    body.addWidget(label("Color palette", "meta"))
    grid = QGridLayout()
    grid.setSpacing(9)
    group = QButtonGroup(panel)
    markers = []
    ids = tuple(FAMILIES)
    for index, (family_id, info) in enumerate(FAMILIES.items()):
        tile = button("", kind="swatch")
        tile.setAccessibleName(info.name)
        tile.setObjectName(f"palette-{family_id}")
        tile.setMinimumHeight(91)
        tile.setCheckable(True)
        tile.setChecked(family_id == family)
        group.addButton(tile, index)
        contents = QVBoxLayout(tile)
        contents.setContentsMargins(8, 8, 8, 8)
        contents.setSpacing(5)
        swatch = PaletteSwatch(mode, family_id)
        swatches.append(swatch)
        contents.addWidget(swatch)
        captions = QHBoxLayout()
        title = label(info.name)
        title.setAttribute(Qt.WA_TransparentForMouseEvents)
        captions.addWidget(title, 1)
        marker = label("✓", "eyebrow")
        marker.setAttribute(Qt.WA_TransparentForMouseEvents)
        marker.setVisible(tile.isChecked())
        markers.append(marker)
        captions.addWidget(marker)
        contents.addLayout(captions)
        row, column = divmod(index, 3)
        grid.addWidget(tile, row, column)
        grid.setColumnStretch(column, 1)

    def change_palette(index):
        if window.save_appearance("accent", ids[index]):
            for position, marker in enumerate(markers):
                marker.setVisible(position == index)

    group.idClicked.connect(change_palette)
    body.addLayout(grid)
    layout.addWidget(panel)

    lower = QVBoxLayout() if window.compact else QHBoxLayout()
    lower.setSpacing(14)
    panel, body = card()
    body.addWidget(label("Startup and notifications", "heading"))
    row = QHBoxLayout()
    startup_label = label("Open DayFlow on")
    row.addWidget(startup_label, 1)
    startup = QComboBox()
    startup.setObjectName("startup-page")
    startup.addItems(["Today", "Last page"])
    startup.setCurrentText(window.db.setting("startup", "Today"))
    startup_label.setBuddy(startup)
    startup.currentTextChanged.connect(lambda value: window.save_preference("startup", value))
    row.addWidget(startup)
    body.addLayout(row)
    notifications = QCheckBox("Sound and taskbar alert when focus ends")
    notifications.setChecked(window.db.setting("notifications", "on") == "on")
    notifications.toggled.connect(lambda checked: window.save_preference("notifications", "on" if checked else "off"))
    body.addWidget(notifications)
    body.addStretch()
    lower.addWidget(panel, 1)

    panel, body = card()
    row = QHBoxLayout()
    row.addWidget(label("Local data", "heading"), 1)
    row.addWidget(button("Open folder", window.open_database_folder, "quiet"))
    body.addLayout(row)
    path = label(str(window.db.path), "meta", True)
    path.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
    body.addWidget(path)
    body.addWidget(rule())
    body.addWidget(label(f"DayFlow {__version__}", "meta"))
    lower.addWidget(panel, 1)
    layout.addLayout(lower)
    layout.addStretch()
    return widget
