from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap

from dayflow.ui.theme import FAMILIES


NAV = {
    "Today": "home", "My Tasks": "tasks", "Daily Routine": "routine",
    "Tomorrow": "calendar", "Insights": "chart", "Settings": "settings",
}


def line(painter, *points):
    path = QPainterPath(QPointF(*points[0]))
    for point in points[1:]:
        path.lineTo(QPointF(*point))
    painter.drawPath(path)


def nav_pixmap(glyph, color):
    pixmap = QPixmap(48, 48)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.transparent)
    with QPainter(pixmap) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(QPen(color, 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if glyph == "home":
            line(painter, (3, 10), (12, 3), (21, 10))
            line(painter, (5, 9), (5, 20), (10, 20), (10, 15), (14, 15), (14, 20), (19, 20), (19, 9))
        elif glyph == "tasks":
            painter.drawRoundedRect(QRectF(4, 4, 16, 16), 3, 3)
            line(painter, (8, 12), (11, 15), (16, 9))
        elif glyph == "routine":
            painter.drawArc(QRectF(4, 4, 16, 16), 30 * 16, 290 * 16)
            line(painter, (20, 4), (20, 8), (16, 8))
            line(painter, (8, 12), (11, 15), (16, 10))
        elif glyph == "calendar":
            painter.drawRoundedRect(QRectF(4, 6, 16, 14), 2, 2)
            for points in (((4, 10), (20, 10)), ((8, 4), (8, 7)), ((16, 4), (16, 7)),
                           ((10, 15), (15, 15)), ((13, 13), (15, 15), (13, 17))):
                line(painter, *points)
        elif glyph == "chart":
            line(painter, (4, 4), (4, 20), (21, 20))
            for x, top in ((8, 14), (13, 10), (18, 6)):
                line(painter, (x, 17), (x, top))
        elif glyph == "settings":
            for y, x in ((6, 9), (12, 15), (18, 10)):
                line(painter, (4, y), (x - 2, y))
                line(painter, (x + 2, y), (20, y))
                painter.drawEllipse(QPointF(x, y), 2, 2)
    return pixmap


def nav_icon(glyph, normal, selected):
    icon = QIcon(nav_pixmap(glyph, normal))
    icon.addPixmap(nav_pixmap(glyph, selected), QIcon.Normal, QIcon.On)
    return icon


def logo_pixmap(size=128):
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    rose = FAMILIES["rose"]
    with QPainter(pixmap) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.scale(size / 64, size / 64)
        painter.setPen(Qt.NoPen)
        tint = QLinearGradient(0, 2, 0, 62)
        tint.setColorAt(0, QColor(rose.start))
        tint.setColorAt(1, QColor(rose.end))
        painter.setBrush(tint)
        painter.drawRoundedRect(1, 1, 62, 62, 16, 16)
        ink = QColor(rose.light_accent).darker(170)
        painter.setBrush(ink)
        painter.drawEllipse(QPointF(43, 21), 4.5, 4.5)
        painter.setPen(QPen(ink, 3.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        contour = QPainterPath(QPointF(14, 38))
        contour.cubicTo(22, 38, 23, 24, 32, 28)
        contour.cubicTo(39, 31, 39, 38, 50, 38)
        painter.drawPath(contour)
        painter.drawLine(QPointF(14, 46), QPointF(50, 46))
    return pixmap
