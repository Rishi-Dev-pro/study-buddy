from PySide6.QtCore import QPointF, QRectF, Qt, QVariantAnimation
from PySide6.QtGui import QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import QApplication, QCheckBox


class ChecklistBox(QCheckBox):
    def __init__(self, checked=False):
        super().__init__()
        self.setFixedSize(25, 25)
        self.setCursor(Qt.PointingHandCursor)
        self.setChecked(checked)
        self.amount = float(checked)
        self.animation = QVariantAnimation(self, duration=135)
        self.animation.valueChanged.connect(self.interpolate)
        self.toggled.connect(self.animate)

    def interpolate(self, amount):
        self.amount = amount
        self.update()

    def animate(self, checked):
        self.animation.stop()
        if not self.isVisible() or not QApplication.isEffectEnabled(Qt.UI_General):
            self.interpolate(float(checked))
            return
        self.animation.setStartValue(self.amount)
        self.animation.setEndValue(float(checked))
        self.animation.start()

    def paintEvent(self, event):
        palette = self.palette()
        accent = palette.color(QPalette.Highlight)
        active = self.amount > 0
        box = QRectF(4, 4, 17, 17)
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QPen(accent if active or self.underMouse() or self.hasFocus()
                                else palette.color(QPalette.PlaceholderText), 1))
            painter.setBrush(accent if active else palette.color(QPalette.Base))
            painter.drawRoundedRect(box, 5, 5)
            if active:
                painter.setOpacity(self.amount)
                painter.setPen(QPen(palette.color(QPalette.HighlightedText), 1.7, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
                check = QPainterPath(QPointF(8, 12.8))
                check.lineTo(11, 15.6)
                check.lineTo(17, 9.6)
                painter.drawPath(check)
                painter.setOpacity(1)
            if self.hasFocus():
                painter.setPen(QPen(accent, 1))
                painter.setBrush(Qt.NoBrush)
                painter.drawRoundedRect(box.adjusted(-2, -2, 2, 2), 6, 6)
