"""Prueba de humo de la interfaz en modo offscreen, con la configuración en una carpeta temporal."""

import os
import shutil
import tempfile
import unittest
from unittest import mock

_TMP = tempfile.mkdtemp(prefix="korvex-test-")
os.environ["HOME"] = _TMP
os.environ["XDG_CONFIG_HOME"] = os.path.join(_TMP, ".config")
os.environ["XDG_STATE_HOME"] = os.path.join(_TMP, ".state")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtCore import QEvent, QSettings, Qt
    from PyQt6.QtGui import QCloseEvent, QKeyEvent
    from PyQt6.QtWidgets import QApplication
except ImportError:
    QApplication = None


def tearDownModule():
    shutil.rmtree(_TMP, ignore_errors=True)


@unittest.skipIf(QApplication is None, "requiere PyQt6")
class GuiSmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        from korvex import gui
        cls.gui = gui

    def setUp(self):
        # En Windows, QSettings y el autoarranque usan el registro, no HOME: sin esto
        # los tests leerían y cambiarían la configuración real del usuario.
        ini = os.path.join(_TMP, f"{self._testMethodName}.ini")
        for patcher in (
            mock.patch.object(self.gui, "QSettings",
                              lambda *_: QSettings(ini, QSettings.Format.IniFormat)),
            mock.patch.object(self.gui, "autostart", mock.Mock(is_enabled=lambda: False)),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.w = self.gui.MainWindow()
        self.addCleanup(self.w.shutdown)

    def test_bounce_updates_stats(self):
        self.w.on_bounce(30)
        self.w.on_bounce(30)
        self.assertEqual(self.w.controller.counts.get(30), 2)
        self.assertIn("2", self.w.lbl_stats.text())

    def test_keys_dialog_and_capture(self):
        dlg = self.gui.KeysDialog(self.w.controller, self.w)
        cap = self.gui.KeyCaptureDialog(self.w.controller, dlg)
        if self.w.controller.backend_cls is None:
            self.skipTest("sin backend en esta plataforma")
        # Usar una tecla normal (A) en lugar de hardcodear Ñ
        native = 30 + 8 if os.name != "nt" else 0x1E  # KEY_A = 30 (evdev) / 0x1E (Windows scan)
        cap.event(QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_A,
                            Qt.KeyboardModifier.NoModifier, native, 0, 0, "a"))
        self.assertEqual(cap.result_key[1], "A")

    def test_update_button_only_offers_real_updates(self):
        from korvex.meta import APP_VERSION
        btn = self.w.btn_update
        self.assertFalse(btn.isEnabled())                       # sin comprobar todavía
        self.w._on_update_checked({})                           # al día
        self.assertFalse(btn.isEnabled())
        self.assertNotIn("Actualizar", btn.text())
        self.assertIn(APP_VERSION, self.w.lbl_update.text())
        self.w._on_update_checked({"version": "99.0"})          # hay versión nueva
        self.assertTrue(btn.isEnabled())
        self.assertIn("99.0", btn.text())
        self.w._on_update_checked({"error": "sin red"})         # error: no ofrecer nada
        self.assertFalse(btn.isEnabled())

    def test_session_end_closes_without_asking(self):
        self.w.settings.setValue("close_action", "ask")
        self.w.prepare_session_end()
        event = QCloseEvent()
        self.w.closeEvent(event)       # si preguntara, el diálogo modal bloquearía el test
        self.assertTrue(event.isAccepted())


if __name__ == "__main__":
    unittest.main()
