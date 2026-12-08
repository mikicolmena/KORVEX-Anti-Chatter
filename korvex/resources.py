"""Localización del logo (código fuente, PyInstaller y paquete .deb)."""

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))

_CANDIDATES = (
    # PyInstaller: assets están en sys._MEIPASS
    os.path.join(getattr(sys, "_MEIPASS", _HERE), "assets", "korvex-antichatter.png"),
    # Código fuente / instalación editable
    os.path.join(_HERE, "assets", "korvex-antichatter.png"),
    # Paquete .deb instalado
    "/usr/share/icons/hicolor/256x256/apps/korvex-antichatter.png",
)


def logo_path():
    for candidate in _CANDIDATES:
        if os.path.exists(candidate):
            return candidate
    return None
