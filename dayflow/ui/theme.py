from PySide6.QtGui import QColor, QPalette


LIGHT = dict(bg="#f6f5f2", surface="#ffffff", rail="#eeede9", ink="#262637", muted="#605e70",
             line="#dedde4", accent="#5144ae", hover="#43378f", pressed="#352b76", tint="#eae6fa",
             timer="#f1eef9", green="#2a6a4b", amber="#815416", red="#a83f52")
DARK = dict(bg="#20202a", surface="#292935", rail="#191923", ink="#eeedf6", muted="#b4b1c6",
            line="#424153", accent="#bbadff", hover="#cec4ff", pressed="#a292f2", tint="#383052",
            timer="#312b46", green="#97d6af", amber="#edc180", red="#f4a2b0")


def apply_theme(app, name):
    c = DARK if name == "Dark" else LIGHT
    on_accent = "#211a39" if name == "Dark" else "#ffffff"
    palette = QPalette()
    for role, key in ((QPalette.Window, "bg"), (QPalette.Base, "surface"), (QPalette.WindowText, "ink"),
                      (QPalette.Text, "ink"), (QPalette.ButtonText, "ink"), (QPalette.Button, "surface"),
                      (QPalette.Highlight, "accent"), (QPalette.ToolTipBase, "surface"),
                      (QPalette.ToolTipText, "ink")):
        palette.setColor(role, QColor(c[key]))
    palette.setColor(QPalette.HighlightedText, QColor(on_accent))
    app.setPalette(palette)
    app.setStyleSheet(f"""
        QWidget {{ color: {c['ink']}; font-family: 'Segoe UI'; font-size: 14px; }}
        QMainWindow, QDialog, QMessageBox, QScrollArea, #canvas {{ background: {c['bg']}; }}
        QScrollArea {{ border: 0; }}
        #sidebar {{ background: {c['rail']}; border-right: 1px solid {c['line']}; }}
        QLabel[role='brand'] {{ font-size: 23px; font-weight: 700; }}
        QLabel[role='title'] {{ font-size: 35px; font-weight: 700; }}
        QLabel[role='heading'] {{ font-size: 19px; font-weight: 650; }}
        QLabel[role='number'] {{ font-size: 29px; font-weight: 650; }}
        QLabel[role='meta'] {{ color: {c['muted']}; font-size: 13px; }}
        QLabel[role='eyebrow'] {{ color: {c['accent']}; font-weight: 650; font-size: 12px; }}
        QLabel[role='clock'] {{ font-size: 57px; font-weight: 650; color: {c['ink']}; }}
        QLabel[tone='High'] {{ color: {c['red']}; }}
        QLabel[tone='Medium'] {{ color: {c['amber']}; }}
        QLabel[tone='Low'] {{ color: {c['green']}; }}
        QFrame[card='true'] {{ background: {c['surface']}; border: 1px solid {c['line']}; border-radius: 12px; }}
        QFrame[card='timer'] {{ background: {c['timer']}; border: 1px solid {c['line']}; border-radius: 12px; }}
        QFrame[rule='true'] {{ background: {c['line']}; max-height: 1px; min-height: 1px; }}
        QPushButton {{ background: {c['surface']}; border: 1px solid {c['line']}; border-radius: 7px;
                      padding: 6px 12px; min-height: 23px; font-weight: 600; }}
        QPushButton:hover {{ background: {c['tint']}; }}
        QPushButton:pressed {{ border-color: {c['pressed']}; }}
        QPushButton:focus, QLineEdit:focus, QPlainTextEdit:focus, QSpinBox:focus, QDateEdit:focus,
        QComboBox:focus, QCheckBox:focus {{ border: 1px solid {c['accent']}; }}
        QCheckBox {{ border: 1px solid transparent; padding: 2px; }}
        QCheckBox::indicator:unchecked {{ width: 13px; height: 13px; border: 1px solid {c['muted']};
                                          border-radius: 3px; background: {c['surface']}; }}
        QCheckBox::indicator:unchecked:hover {{ border-color: {c['accent']}; background: {c['tint']}; }}
        QPushButton:disabled, QComboBox:disabled {{ color: {c['muted']}; background: {c['rail']}; }}
        QPushButton[kind='primary'] {{ background: {c['accent']}; color: {on_accent}; border-color: {c['accent']}; }}
        QPushButton[kind='primary']:hover {{ background: {c['hover']}; }}
        QPushButton[kind='primary']:pressed {{ background: {c['pressed']}; }}
        QPushButton[kind='primary']:focus {{ border: 2px solid {c['ink']}; padding: 5px 11px; }}
        QPushButton[kind='primary']:disabled {{ color: {c['muted']}; background: {c['rail']}; border-color: {c['line']}; }}
        QPushButton[kind='nav'] {{ background: transparent; text-align: left; border: 1px solid transparent;
                                  padding: 9px 12px; font-weight: 500; }}
        QPushButton[kind='nav']:hover, QPushButton[kind='nav']:checked {{ background: {c['tint']}; }}
        QPushButton[kind='nav']:checked {{ color: {c['accent']}; font-weight: 700; }}
        QPushButton[kind='nav']:focus {{ border-color: {c['accent']}; }}
        QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QDateEdit {{ background: {c['surface']};
             border: 1px solid {c['line']}; border-radius: 6px; min-height: 24px; padding: 5px 8px; }}
        QComboBox QAbstractItemView {{ background: {c['surface']}; color: {c['ink']}; selection-background-color: {c['tint']}; selection-color: {c['ink']}; }}
        QProgressBar {{ background: {c['line']}; border: 0; border-radius: 3px; max-height: 6px; }}
        QProgressBar::chunk {{ background: {c['accent']}; border-radius: 3px; }}
        QToolTip {{ border: 1px solid {c['line']}; padding: 4px; }}
    """)
