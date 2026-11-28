from datetime import datetime
from math import cos, radians, sin

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QFont, QPainter, QPalette, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QWidget


def hand_angles(now):
    seconds = now.second + now.microsecond / 1_000_000
    minutes = now.minute + seconds / 60
    return (now.hour % 12 + minutes / 60) * 30, minutes * 6, seconds * 6


def dial_point(angle, radius):
    angle = radians(angle)
    return QPointF(radius * sin(angle), -radius * cos(angle))


class AnalogClock(QWidget):
    def __init__(self, now=datetime.now):
        super().__init__()
        self.now = now
        self.setFixedSize(126, 126)
        self.setAccessibleName("Analog clock showing local time")
        self.setToolTip("Local time")
        self._face_key = None
        self._face = None
        self.ticker = QTimer(self)
        self.ticker.timeout.connect(self.update)

    def showEvent(self, event):
        super().showEvent(event)
        self.ticker.start(50 if QApplication.isEffectEnabled(Qt.UI_General) else 250)

    def hideEvent(self, event):
        self.ticker.stop()
        super().hideEvent(event)

    def draw_face(self, palette, ratio):
        size = round(126 * ratio)
        face = QPixmap(size, size)
        face.setDevicePixelRatio(ratio)
        face.fill(Qt.transparent)
        with QPainter(face) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.translate(63, 63)
            painter.setBrush(palette.base())
            painter.setPen(QPen(palette.mid().color(), 1))
            painter.drawEllipse(QPointF(), 60, 60)
            minute_tick = palette.color(QPalette.PlaceholderText)
            minute_tick.setAlphaF(0.53)
            for index in range(60):
                hour = index % 5 == 0
                painter.setPen(QPen(palette.text().color() if hour else minute_tick,
                                    1.35 if hour else 0.75, Qt.SolidLine, Qt.RoundCap))
                painter.drawLine(dial_point(index * 6, 52 if hour else 55), dial_point(index * 6, 56))
            font = QFont(self.font())
            font.setPixelSize(10)
            font.setWeight(QFont.DemiBold)
            painter.setFont(font)
            painter.setPen(palette.color(QPalette.Text))
            for numeral, angle in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
                point = dial_point(angle, 42)
                painter.drawText(QRectF(point.x() - 9, point.y() - 7, 18, 14), Qt.AlignCenter, numeral)
        return face

    def paintEvent(self, event):
        palette = self.palette()
        ratio = self.devicePixelRatioF()
        key = (palette.cacheKey(), ratio)
        if self._face_key != key:
            self._face = self.draw_face(palette, ratio)
            self._face_key = key
        hour, minute, second = hand_angles(self.now())
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.drawPixmap(0, 0, self._face)
            painter.translate(63, 63)
            ink = palette.color(QPalette.Text)
            accent = palette.color(QPalette.Highlight)
            for angle, radius, back, width, color in (
                (hour, 26, -3, 3.2, ink), (minute, 40, -4, 2.2, ink), (second, 46, -11, 1.15, accent),
            ):
                painter.setPen(QPen(color, width, Qt.SolidLine, Qt.RoundCap))
                painter.drawLine(dial_point(angle, back), dial_point(angle, radius))
            painter.setPen(Qt.NoPen)
            painter.setBrush(accent)
            painter.drawEllipse(QPointF(), 3.3, 3.3)
