"""Estilos compartidos para la interfaz."""

ACCENT = "#00aaff"

STYLE = f"""
    QMainWindow, QDialog {{ background-color: #1e1e1e; }}
    QLabel {{ color: white; }}
    QFrame#MainFrame {{ background-color: #252526; border-radius: 10px; border: 1px solid #3e3e42; }}
    QPushButton {{ background-color: #2d2d30; color: white; border: 1px solid #555; padding: 6px 10px; border-radius: 5px; }}
    QPushButton:hover {{ background-color: #3e3e42; border: 1px solid {ACCENT}; }}
    QPushButton#BtnToggle {{ border-radius: 5px; font-weight: bold; padding: 10px; }}
    QPushButton#LinkButton {{ background: transparent; border: none; color: #888; padding: 0; text-decoration: underline; }}
    QPushButton#LinkButton:hover {{ color: {ACCENT}; }}
    QFrame#Card {{ background-color: #1e1e1e; border: 1px solid #3e3e42; border-radius: 8px; }}
    QLabel#Hint {{ color: #999; font-size: 9pt; }}
    QPushButton#PrimaryBtn {{ background-color: {ACCENT}; color: #0b0b0b; border: 1px solid {ACCENT}; font-weight: bold; }}
    QPushButton#PrimaryBtn:hover {{ background-color: #33bbff; }}
    QPushButton:disabled {{ color: #777; border-color: #3e3e42; }}
    QPushButton#PrimaryBtn:disabled {{ background-color: #2d2d30; color: #8a8a8a; border: 1px solid #3e3e42; }}
    QToolTip {{ background-color: #2d2d30; color: white; border: 1px solid #555; padding: 4px; }}
    QSpinBox {{ background: #2d2d30; color: {ACCENT}; border: 1px solid #3e3e42; padding: 4px; border-radius: 5px; font-weight: bold; }}
    QComboBox {{ background: #2d2d30; border: 1px solid #3e3e42; padding: 4px 8px; color: white; border-radius: 5px; }}
    QComboBox QAbstractItemView {{ background-color: #2d2d30; color: white; selection-background-color: {ACCENT}; border: 1px solid #3e3e42; }}
    QCheckBox {{ color: white; }}
    QCheckBox::indicator, QListWidget::indicator {{ width: 14px; height: 14px; background: #2d2d30; border: 1px solid #777; }}
    QCheckBox::indicator:checked, QListWidget::indicator:checked {{ background: {ACCENT}; }}
    QListWidget {{ background: #2d2d30; color: white; border: 1px solid #3e3e42; border-radius: 5px; }}
    QListWidget::item:selected {{ background: #3e3e42; }}
    QMenu {{ background: #252526; color: white; border: 1px solid #555; }}
    QMenu::item:selected {{ background: {ACCENT}; }}
"""

_BTN_ON = "background-color: #27ae60; color: white; border: 1px solid #2ecc71;"
_BTN_OFF = "background-color: #c0392b; color: white; border: 1px solid #e74c3c;"
_STATS_IDLE = "color: #888;"
_STATS_FLASH = "color: #e74c3c; font-weight: bold;"