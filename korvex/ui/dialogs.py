"""Diálogos de la interfaz: actualización."""

import html
from typing import Optional

from PyQt6.QtCore import QTimer, QUrl, Qt, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QTextBrowser,
)

from korvex.i18n import tr
from korvex.meta import APP_NAME, APP_REPO_URL, APP_VERSION
from korvex.updater import UpdateChecker, is_installed_package
from korvex.ui.style import ACCENT, STYLE


class UpdateDialog(QDialog):
    """Diálogo que muestra la versión nueva y permite instalarla."""
    def __init__(self, updater: "UpdateChecker", parent=None):
        super().__init__(parent)
        self.updater = updater
        info = updater.latest
        self.setWindowTitle(tr("Actualización disponible"))
        self.resize(620, 520)
        self.setStyleSheet(STYLE)

        l = QVBoxLayout(self)
        l.setContentsMargins(24, 24, 24, 24)
        l.setSpacing(14)

        title = QLabel(f"{APP_NAME} {info.get('version', '')}")
        title.setStyleSheet(f"color: {ACCENT}; font-size: 16pt; font-weight: bold;")
        title.setTextFormat(Qt.TextFormat.PlainText)
        l.addWidget(title)

        sub = QLabel(tr("Tienes la {version}. Tus ajustes y estadísticas se mantienen.",
                        version=APP_VERSION))
        sub.setStyleSheet("color: #aaa;")
        sub.setWordWrap(True)
        l.addWidget(sub)

        notes = QTextBrowser()
        notes.setOpenExternalLinks(True)
        notes.setStyleSheet(
            "background-color: #2d2d30; border: 1px solid #3e3e42; "
            "border-radius: 8px; padding: 10px; color: white;")
        notes.setMarkdown(info.get("notes") or tr("Sin notas."))
        l.addWidget(notes, 1)

        self.lbl_status = QLabel("")
        self.lbl_status.setStyleSheet("color: #aaa;")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setTextFormat(Qt.TextFormat.PlainText)
        l.addWidget(self.lbl_status)

        row = QHBoxLayout()
        row.addStretch()
        self.btn_later = QPushButton(tr("Más tarde"))
        self.btn_later.clicked.connect(self.reject)
        self.can_install = is_installed_package() and bool(info.get("deb_url"))
        self.btn_go = QPushButton(tr("Actualizar ahora") if self.can_install else tr("Abrir descarga"))
        self.btn_go.setObjectName("PrimaryBtn")
        self.btn_go.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_go.clicked.connect(self._go)
        row.addWidget(self.btn_later)
        row.addWidget(self.btn_go)
        l.addLayout(row)

        updater.progress.connect(self.lbl_status.setText)
        updater.install_finished.connect(self._on_finished)

    def _go(self):
        if not self.can_install:
            QDesktopServices.openUrl(QUrl(self.updater.latest.get("page") or APP_REPO_URL))
            self.accept()
            return
        self.btn_go.setEnabled(False)
        self.btn_later.setEnabled(False)
        self._installing = True
        self.updater.install()

    def reject(self):
        # Mientras descarga/instala no se cierra (Esc o la X)
        if getattr(self, "_installing", False):
            return
        super().reject()

    def closeEvent(self, event):
        if getattr(self, "_installing", False):
            event.ignore()
            return
        super().closeEvent(event)

    def _on_finished(self, ok: bool, msg: str):
        self._installing = False
        if ok:
            # El reinicio lo lanza MainWindow
            self.lbl_status.setText(tr("Instalada. KORVEX se reinicia…"))
            QTimer.singleShot(800, self.accept)
        else:
            self.lbl_status.setText(msg)
            self.btn_go.setEnabled(True)
            self.btn_later.setEnabled(True)