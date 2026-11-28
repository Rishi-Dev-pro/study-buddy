from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QPainter, QPalette, QPen
from PySide6.QtWidgets import QVBoxLayout, QWidget

from dayflow.ui.components import label


class ProgressDial(QWidget):
    def __init__(self, text, caption, fraction, size=138, role="clock"):
        super().__init__()
        self.fraction = fraction
        self.setFixedSize(size, size)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(0)
        layout.addStretch()
        self.value = label(text, role)
        self.value.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.value)
        self.caption = label(caption, "meta")
        self.caption.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.caption)
        layout.addStretch()

    def paintEvent(self, event):
        bounds = QRectF(self.rect()).adjusted(5, 5, -5, -5)
        palette = self.palette()
        track = palette.color(QPalette.PlaceholderText)
        track.setAlphaF(0.34)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(track, 5))
            painter.drawEllipse(bounds)
            progress = min(1, max(0, self.fraction()))
            if progress:
                painter.setPen(QPen(palette.color(QPalette.Highlight), 5, Qt.SolidLine, Qt.RoundCap))
                painter.drawArc(bounds, 90 * 16, -round(progress * 360 * 16))
