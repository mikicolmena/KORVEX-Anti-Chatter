"""Pruebas del actualizador sin red: respuestas de GitHub simuladas."""

import json
import os
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PyQt6.QtCore import QCoreApplication
    from PyQt6.QtNetwork import QNetworkReply
    from korvex import updater as U
except ImportError:
    U = None


class FakeReply:
    def __init__(self, data):
        self._data = json.dumps(data).encode()

    def error(self):
        return QNetworkReply.NetworkError.NoError

    def readAll(self):
        return self._data

    def deleteLater(self):
        pass


def release(version, with_deb=True):
    assets = [{"name": f"korvex-antichatter_{version}_all.deb",
               "browser_download_url": f"https://example.invalid/{version}.deb",
               "digest": "sha256:" + "0" * 64}] if with_deb else []
    return {"tag_name": f"v{version}", "assets": assets, "html_url": "https://example.invalid"}


@unittest.skipIf(U is None, "requiere PyQt6")
class UpdaterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        self.u = U.UpdateChecker()
        self.u.check = mock.Mock()                 # sin red
        self.u._start_download = mock.Mock()
        self.results, self.finished = [], []
        self.u.checked.connect(self.results.append)
        self.u.install_finished.connect(lambda ok, msg: self.finished.append(ok))
        p = mock.patch.object(U, "is_installed_package", return_value=True)
        p.start()
        self.addCleanup(p.stop)

    def answer(self, data):
        self.u._check_reply = FakeReply(data)
        self.u._on_checked()

    def test_release_without_deb_is_not_offered_yet(self):
        self.answer(release("99.0", with_deb=False))
        self.assertEqual(self.results[-1], {"preparing": "99.0"})
        self.assertEqual(self.u.latest, {})

    def test_install_rechecks_before_downloading(self):
        self.answer(release("99.0", with_deb=False))      # consulta vieja, sin .deb
        self.u.install()
        self.u.check.assert_called_once()
        self.u._start_download.assert_not_called()
        self.answer(release("99.0"))                      # consulta nueva, ya con .deb
        self.u._start_download.assert_called_once()
        self.assertEqual(self.u.latest["deb_name"], "korvex-antichatter_99.0_all.deb")

    def test_install_reports_when_already_latest(self):
        self.u.install()
        self.answer(release("0.0.1"))
        self.assertEqual(self.finished, [False])
        self.u._start_download.assert_not_called()


if __name__ == "__main__":
    unittest.main()
