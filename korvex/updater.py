"""Actualizaciones desde GitHub Releases: consulta, descarga y verificación
del .deb e instalación con pkexec."""

import json
import os
import re
import shutil
import subprocess
import sys

from PyQt6.QtCore import QObject, QUrl, pyqtSignal

from korvex.i18n import tr
from korvex.meta import APP_REPO_URL, APP_VERSION


_TAG_VERSION_RE = re.compile(r"\d+(?:\.\d+)*(?:[-+~][0-9A-Za-z.+~]+)?")


def version_from_tag(tag: str) -> str:
    """Misma conversión que packaging/set_version.py: "Version1.2" -> "1.2",
    "v1.3.0-beta1" -> "1.3.0~beta1" (así coincide con la versión del .deb)."""
    m = _TAG_VERSION_RE.search(tag or "")
    return m.group(0).replace("-", "~") if m else ""


def version_tuple(v: str) -> tuple:
    nums = re.findall(r"\d+", re.split(r"[-~]", v or "")[0])
    return tuple(int(n) for n in nums[:4]) or (0,)


def is_installed_package() -> bool:
    """True si corre desde el .deb instalado (solo entonces se puede
    actualizar desde la app; desde el código fuente se abre la web)."""
    return os.path.abspath(sys.argv[0]).startswith("/usr/share/korvex-antichatter/") \
        and os.path.isfile("/usr/bin/korvex-antichatter")


class UpdateChecker(QObject):
    """Consulta la última release en GitHub y descarga/instala su .deb.
    Todo asíncrono (QNetworkAccessManager / QProcess): la interfaz no se
    bloquea y el filtro sigue funcionando mientras tanto."""
    checked = pyqtSignal(dict)        # {} = al día; {"error": …}; {"preparing": versión}; o datos de la versión nueva
    progress = pyqtSignal(str)        # texto de estado durante la descarga/instalación
    install_finished = pyqtSignal(bool, str)

    API_URL = "https://api.github.com/repos/mikicolmena/KORVEX-Anti-Chatter/releases/latest"
    PKG = "korvex-antichatter"

    def __init__(self, parent=None):
        super().__init__(parent)
        from PyQt6.QtNetwork import QNetworkAccessManager
        self._nam = QNetworkAccessManager(self)
        # Búsqueda y descarga van por separado: antes compartían variable y, si
        # coincidían, la búsqueda procesaba la descarga a medias
        self._check_reply = None
        self._dl_reply = None
        self._proc = None
        self._install_requested = False   # instalar en cuanto llegue la consulta nueva
        self.latest: dict = {}

    def busy(self) -> bool:
        """Descargando o instalando."""
        return self._dl_reply is not None or self._proc is not None

    def _request(self, url: str):
        from PyQt6.QtNetwork import QNetworkRequest
        req = QNetworkRequest(QUrl(url))
        req.setRawHeader(b"User-Agent", f"KORVEX-Anti-Chatter/{APP_VERSION}".encode())
        req.setRawHeader(b"Accept", b"application/vnd.github+json")
        req.setTransferTimeout(20000)
        return req

    def check(self):
        if self._check_reply is not None:
            return
        self._check_reply = self._nam.get(self._request(self.API_URL))
        self._check_reply.finished.connect(self._on_checked)

    def _on_checked(self):
        reply, self._check_reply = self._check_reply, None
        if reply is None:
            return
        reply.deleteLater()
        from PyQt6.QtNetwork import QNetworkReply
        if reply.error() != QNetworkReply.NetworkError.NoError:
            self._emit_checked({"error": reply.errorString()})
            return
        try:
            data = json.loads(bytes(reply.readAll()).decode("utf-8"))
            tag = str(data.get("tag_name", ""))
            deb = next((a for a in data.get("assets", [])
                        if str(a.get("name", "")).endswith("_all.deb")
                        and str(a.get("name", "")).startswith(self.PKG + "_")), None)
            info = {"version": version_from_tag(tag), "page": data.get("html_url", APP_REPO_URL),
                    "notes": str(data.get("body") or ""), "title": str(data.get("name") or tag)}
            if deb:
                info["deb_url"] = deb.get("browser_download_url", "")
                info["deb_name"] = deb.get("name", "")
                dg = str(deb.get("digest") or "")
                info["sha256"] = dg.split(":", 1)[1].lower() if dg.startswith("sha256:") else ""
            newer = version_tuple(info["version"]) > version_tuple(APP_VERSION)
            if newer and is_installed_package() and not deb:
                # Release recién creada: GitHub aún está compilando y subiendo el .deb.
                # No se ofrece hasta que esté (antes se quedaba guardada sin paquete
                # y el botón «Actualizar» no hacía nada).
                if not self.busy():
                    self.latest = {}
                self._emit_checked({"preparing": info["version"]})
            elif newer:
                if not self.busy():
                    self.latest = info   # no cambiar lo que se instala
                self._emit_checked(info)
            else:
                if not self.busy():
                    self.latest = {}
                self._emit_checked({})
        except Exception as e:
            self._emit_checked({"error": tr("respuesta no válida: {error}", error=e)})

    def _emit_checked(self, info: dict):
        self.checked.emit(info)
        if self._install_requested:
            self._install_requested = False
            if info.get("error"):
                self.install_finished.emit(False, tr("No se pudo comprobar: {error}", error=info["error"]))
            elif info.get("preparing"):
                self.install_finished.emit(False, tr("update_preparing", version=info["preparing"]))
            elif not info.get("version"):
                self.install_finished.emit(False, tr("update_latest_short"))
            else:
                self._start_download()

    # ---------------- Descarga + instalación ----------------
    def install(self):
        """Vuelve a consultar GitHub (los datos guardados pueden ser de hace horas o
        de antes de que se subiera el .deb) y, si todo cuadra, descarga e instala."""
        if self.busy() or self._install_requested:
            return
        self._install_requested = True
        self.progress.emit(tr("Comprobando la versión…"))
        self.check()

    def _start_download(self):
        if self.busy():
            return
        info = self.latest
        if not info.get("deb_url"):
            self.install_finished.emit(False, tr("Esta versión no tiene paquete .deb"))
            return
        if not re.fullmatch(r"[\w.+-]+\.deb", info.get("deb_name", "")):
            self.install_finished.emit(False, tr("Nombre de paquete no válido"))
            return
        self.progress.emit(tr("Descargando…"))
        self._dl_reply = self._nam.get(self._request(info["deb_url"]))
        self._dl_reply.downloadProgress.connect(self._on_dl_progress)
        self._dl_reply.finished.connect(self._on_downloaded)

    def _on_dl_progress(self, got, total):
        if total > 0:
            self.progress.emit(tr("Descargando… {pct} %", pct=int(got * 100 / total)))

    def _on_downloaded(self):
        reply, self._dl_reply = self._dl_reply, None
        if reply is None:
            return
        reply.deleteLater()
        from PyQt6.QtNetwork import QNetworkReply
        if reply.error() != QNetworkReply.NetworkError.NoError:
            self.install_finished.emit(False, tr("No se pudo descargar: {error}",
                                                 error=reply.errorString()))
            return
        data = bytes(reply.readAll())
        info = self.latest
        import hashlib
        digest = hashlib.sha256(data).hexdigest()
        if info.get("sha256") and digest != info["sha256"]:
            self.install_finished.emit(False, tr("El archivo descargado no coincide con el "
                                              "publicado (suma SHA-256). No se instala."))
            return
        folder = os.path.expanduser("~/.cache/korvex-antichatter/updates")
        path = os.path.join(folder, info["deb_name"])
        try:
            os.makedirs(folder, exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
        except OSError as e:
            self.install_finished.emit(False, tr("No se pudo guardar: {error}", error=e))
            return
        # Que sea de verdad nuestro paquete y la versión anunciada
        try:
            out = subprocess.run(["dpkg-deb", "-f", path, "Package", "Version"],
                                 capture_output=True, text=True, timeout=10).stdout
            fields = dict(l.split(": ", 1) for l in out.splitlines() if ": " in l)
        except Exception:
            fields = {}
        if fields.get("Package") != self.PKG or fields.get("Version") != info["version"]:
            self.install_finished.emit(False, tr("El paquete descargado no es válido."))
            return
        self._install_deb(path)

    def _install_deb(self, path: str):
        from PyQt6.QtCore import QProcess
        if not shutil.which("pkexec"):
            self.install_finished.emit(False, tr("Falta pkexec (polkit) para pedir permisos."))
            return
        self.progress.emit(tr("Instalando… (introduce tu contraseña)"))
        self._proc = QProcess(self)
        self._proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self._proc.finished.connect(self._on_installed)
        # apt resuelve las dependencias nuevas
        self._proc.start("pkexec", ["apt-get", "install", "-y", path])

    def _on_installed(self, code, _status):
        out = bytes(self._proc.readAll()).decode(errors="replace") if self._proc else ""
        self._proc = None
        if code == 0:
            self.install_finished.emit(True, tr("Actualización instalada"))
        elif code in (126, 127):
            self.install_finished.emit(False, tr("Instalación cancelada (no se dio permiso)."))
        else:
            last = "\n".join(out.strip().splitlines()[-4:])
            self.install_finished.emit(False, tr("apt terminó con error {code}.", code=code)
                                       + "\n" + last)