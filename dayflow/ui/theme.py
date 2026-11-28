from dataclasses import dataclass

from PySide6.QtGui import QColor, QPalette


@dataclass(frozen=True)
class PaletteFamily:
    name: str
    start: str
    end: str
    light_accent: str
    dark_accent: str


FAMILIES = {
    "rose": PaletteFamily("Rose / Coral", "#f9ced9", "#f87d6d", "#9c3650", "#ffacb7"),
    "sky": PaletteFamily("Sky Blue", "#d8ecff", "#80bbef", "#24618e", "#9bcfff"),
    "sunshine": PaletteFamily("Sunshine", "#fff3c7", "#efc068", "#79520d", "#f6d188"),
    "lavender": PaletteFamily("Lavender", "#ede0ff", "#ae9be4", "#624891", "#d2bcff"),
    "mint": PaletteFamily("Mint", "#dff4e9", "#8ccfb5", "#25664f", "#a0e0c5"),
    "peach": PaletteFamily("Peach", "#ffe6d5", "#eda476", "#934b23", "#ffc099"),
}

LIGHT = {
    "background": "#faf7f4", "surface": "#fffdfb", "surface_secondary": "#f5efeb",
    "sidebar": "#fdfaf7", "text_primary": "#2d2527", "text_secondary": "#66575b",
    "border": "#e5d9d5", "control_border": "#a39190", "success": "#28674b",
    "warning": "#79521c", "danger": "#9c3345",
}
DARK = {
    "background": "#211c20", "surface": "#2b2429", "surface_secondary": "#342b31",
    "sidebar": "#251f24", "text_primary": "#f8eff1", "text_secondary": "#c9b9bd",
    "border": "#483b42", "control_border": "#9e8a94", "success": "#a0d9b7",
    "warning": "#f3cd8f", "danger": "#ffafbc",
}


def mix(base, overlay, fraction):
    base = QColor(base).getRgb()[:3]
    overlay = QColor(overlay).getRgb()[:3]
    return QColor(*(round(a + (b - a) * fraction) for a, b in zip(base, overlay))).name()


def design_tokens(mode, family_id):
    family = FAMILIES.get(family_id, FAMILIES["rose"])
    dark = mode == "Dark"
    neutral = DARK if dark else LIGHT
    accent = family.dark_accent if dark else family.light_accent
    surface = neutral["surface"]
    return {
        **neutral, "accent": accent, "on_accent": "#322028" if dark else "#ffffff",
        "accent_gradient_start": mix(surface, family.start, 0.17) if dark else family.start,
        "accent_gradient_end": mix(surface, family.end, 0.31) if dark else family.end,
        "accent_soft": mix(surface, accent, 0.15 if dark else 0.075),
        "hover": mix(surface, accent, 0.11 if dark else 0.06),
        "selected": mix(surface, accent, 0.20 if dark else 0.12),
        "primary_hover": mix(accent, "#ffffff" if dark else "#000000", 0.11),
        "primary_pressed": mix(accent, "#000000", 0.12),
        "hero_text": "#fff4f6" if dark else "#3c252a",
        "hero_secondary": "#f1dfe3" if dark else "#4d3035",
    }


def apply_theme(app, name, family_id="rose"):
    c = design_tokens(name, family_id)
    palette = QPalette()
    for role, key in (
        (QPalette.Window, "background"), (QPalette.Base, "surface"), (QPalette.AlternateBase, "surface_secondary"),
        (QPalette.WindowText, "text_primary"), (QPalette.Text, "text_primary"), (QPalette.ButtonText, "text_primary"),
        (QPalette.Button, "surface"), (QPalette.Highlight, "accent"), (QPalette.HighlightedText, "on_accent"),
        (QPalette.Mid, "border"), (QPalette.Midlight, "accent_soft"), (QPalette.Link, "accent"),
        (QPalette.ToolTipBase, "surface"), (QPalette.ToolTipText, "text_primary"), (QPalette.PlaceholderText, "text_secondary"),
    ):
        palette.setColor(role, QColor(c[key]))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(c["text_secondary"]))
    app.setPalette(palette)
    app.setStyleSheet(stylesheet(c))


def stylesheet(c):
    return f"""
        QWidget {{ color: {c['text_primary']}; font-family: 'Segoe UI'; font-size: 14px; }}
        QMainWindow, QDialog, QMessageBox, QScrollArea, #canvas {{ background: {c['background']}; }}
        QScrollArea {{ border: 0; }}
        QScrollBar:vertical {{ background: {c['background']}; width: 11px; margin: 1px; }}
        QScrollBar::handle:vertical {{ background: {c['control_border']}; min-height: 24px; border: 2px solid {c['background']}; border-radius: 5px; }}
        QScrollBar::handle:vertical:hover {{ background: {c['accent']}; }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
        #sidebar {{ background: {c['sidebar']}; border-right: 1px solid {c['border']}; }}
        QLabel[role='brand'] {{ font-size: 22px; font-weight: 750; }}
        QLabel[role='title'] {{ font-family: Georgia; font-size: 34px; font-weight: 500; }}
        QLabel[role='heading'] {{ font-size: 19px; font-weight: 650; }}
        QLabel[role='number'] {{ font-size: 30px; font-weight: 650; }}
        QLabel[role='meta'] {{ color: {c['text_secondary']}; font-size: 13px; }}
        QLabel[role='eyebrow'] {{ color: {c['accent']}; font-weight: 650; font-size: 13px; }}
        QLabel[role='clock'] {{ font-size: 37px; font-weight: 650; }}
        QLabel[tone='High'] {{ color: {c['danger']}; }}
        QLabel[tone='Medium'] {{ color: {c['warning']}; }}
        QLabel[tone='Low'] {{ color: {c['success']}; }}
        QLabel[role='priority'] {{ font-size: 12px; font-weight: 650; }}
        QFrame[card='true'], QPushButton[kind='swatch'] {{
            background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 12px; }}
        QFrame[card='timer'] {{ background: {c['accent_soft']}; border: 1px solid {c['border']}; border-radius: 14px; }}
        QFrame[card='hero'] {{ background: qlineargradient(x1:0,y1:0,x2:0.25,y2:1,
            stop:0 {c['accent_gradient_start']}, stop:1 {c['accent_gradient_end']}); border-radius: 16px; }}
        QFrame[card='hero'] QLabel {{ color: {c['hero_text']}; }}
        QFrame[card='hero'] QLabel[role='meta'], QFrame[card='hero'] QLabel[role='eyebrow'] {{ color: {c['hero_secondary']}; }}
        QFrame[row='true'] {{ border: 1px solid transparent; border-radius: 7px; }}
        QFrame[row='true']:hover {{ background: {c['hover']}; }}
        QFrame[rule='true'] {{ background: {c['border']}; max-height: 1px; min-height: 1px; }}
        QPushButton {{ background: {c['surface']}; border: 1px solid {c['border']}; border-radius: 8px;
                       padding: 6px 12px; min-height: 23px; font-weight: 600; }}
        QPushButton:hover, QComboBox:hover {{ background: {c['hover']}; }}
        QPushButton:pressed {{ background: {c['selected']}; }}
        QPushButton:focus, QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QDateEdit:focus,
        QComboBox:focus, QCheckBox:focus {{ border: 1px solid {c['accent']}; }}
        QCheckBox {{ border: 1px solid transparent; padding: 2px; }}
        QCheckBox::indicator:unchecked {{ width: 14px; height: 14px; border: 1px solid {c['control_border']};
                                          border-radius: 4px; background: {c['surface']}; }}
        QCheckBox::indicator:unchecked:hover {{ border-color: {c['accent']}; background: {c['accent_soft']}; }}
        QPushButton:disabled, QComboBox:disabled, QDateEdit:disabled {{
            color: {c['text_secondary']}; background: {c['surface_secondary']}; }}
        QPushButton[kind='primary'] {{ background: {c['accent']}; color: {c['on_accent']}; border-color: {c['accent']}; }}
        QPushButton[kind='primary']:hover {{ background: {c['primary_hover']}; }}
        QPushButton[kind='primary']:pressed {{ background: {c['primary_pressed']}; }}
        QPushButton[kind='primary']:focus {{ border: 2px solid {c['text_primary']}; padding: 5px 11px; }}
        QPushButton[kind='primary']:disabled {{ color: {c['text_secondary']}; background: {c['surface_secondary']}; border-color: {c['border']}; }}
        QPushButton[kind='nav'], QPushButton[kind='quiet'], QPushButton[kind='tab'] {{ background: transparent; border-color: transparent; }}
        QPushButton[kind='nav'] {{ text-align: left; padding: 9px 12px; font-weight: 500; }}
        QPushButton[kind='nav']:hover, QPushButton[kind='quiet']:hover, QPushButton[kind='tab']:hover {{ background: {c['hover']}; }}
        QPushButton[kind='nav']:checked, QPushButton[kind='tab']:checked {{
            background: {c['selected']}; color: {c['accent']}; font-weight: 700; }}
        QPushButton[kind='nav']:checked {{ border-left: 3px solid {c['accent']}; padding-left: 10px; }}
        QPushButton[kind='tab']:disabled {{ color: {c['text_secondary']}; }}
        QPushButton[kind='nav']:focus, QPushButton[kind='quiet']:focus, QPushButton[kind='tab']:focus,
        QPushButton[kind='swatch']:checked, QPushButton[kind='swatch']:focus {{ border-color: {c['accent']}; }}
        QPushButton[kind='swatch']:checked {{ background: {c['accent_soft']}; }}
        QPushButton[kind='swatch'] {{ min-height: 84px; padding: 0; }}
        QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QDateEdit {{ background: {c['surface']};
             border: 1px solid {c['border']}; border-radius: 7px; min-height: 24px; padding: 5px 8px; }}
        QComboBox QAbstractItemView, QMenu {{ background: {c['surface']}; color: {c['text_primary']};
            selection-background-color: {c['selected']}; selection-color: {c['text_primary']}; }}
        QProgressBar {{ background: {c['border']}; border: 0; border-radius: 4px; max-height: 8px; }}
        QProgressBar::chunk {{ background: {c['accent']}; border-radius: 4px; }}
        QToolTip {{ border: 1px solid {c['border']}; padding: 4px; }}
    """
