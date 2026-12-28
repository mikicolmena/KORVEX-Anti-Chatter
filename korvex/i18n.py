"""Traducciones sencillas (español / inglés) según el idioma del sistema."""

import locale
import os

_STRINGS = {
    "es": {
        "threshold_letters": "Umbral teclas:",
        "threshold_space": "Umbral espacio:",
        "filter_mode": "Teclas a filtrar:",
        "mode_all": "Todas (sin modificadores)",
        "mode_selected": "Solo las seleccionadas",
        "configure_keys": "Elegir teclas…",
        "close_action": "Al cerrar la ventana:",
        "close_ask": "Preguntar",
        "close_minimize": "Minimizar a la bandeja",
        "close_exit": "Salir del programa",
        "autostart": "Iniciar automáticamente con el sistema",
        "start_minimized": "Arrancar escondido en la bandeja",
        "btn_active": "FILTRO ACTIVO (PAUSAR)",
        "btn_paused": "FILTRO PAUSADO (INICIAR)",
        "stats": "Rebotes evitados: {total}",
        "stats_last": "Último bloqueo: '{key}' | Rebotes evitados: {total}",
        "reset_stats": "Reiniciar contador",
        "tray_show": "Mostrar interfaz",
        "tray_pause": "Pausar filtro",
        "tray_resume": "Reanudar filtro",
        "tray_quit": "Cerrar del todo",
        "tray_bg_title": "Sigue funcionando",
        "tray_bg_msg": "El filtro sigue activo en segundo plano. Haz clic en el icono para abrir la ventana.",
        "close_q_title": "¿Qué deseas hacer?",
        "close_q_desc": "La protección del teclado se detendrá si cierras el programa.",
        "close_q_remember": "Recordar mi elección y no volver a preguntar",
        "cancel": "Cancelar",
        "keys_title": "Teclas a filtrar",
        "keys_help": "Marca las teclas que rebotan. Solo se usan con el modo «Solo las seleccionadas».\nEl número indica cuántos rebotes se han detectado en cada tecla.",
        "keys_add": "Añadir tecla…",
        "keys_remove": "Quitar",
        "keys_bounces": "{name}  —  rebotes: {count}",
        "capture_title": "Añadir tecla",
        "capture_msg": "Pulsa la tecla que quieres añadir…",
        "ok": "Aceptar",
        "err_title": "No se pudo iniciar el filtro",
        "no_tray": "No hay bandeja del sistema disponible; la ventana permanecerá abierta.",
        "err_linux_perm": (
            "No hay permiso para acceder al teclado ({detail}).\n\n"
            "Si has instalado el paquete .deb, cierra sesión y vuelve a entrar.\n"
            "Si sigue fallando (o lo ejecutas desde el código fuente), añade tu usuario al grupo 'input' "
            "y permite el acceso a /dev/uinput:\n\n"
            "  sudo usermod -aG input $USER\n"
            "  echo 'KERNEL==\"uinput\", GROUP=\"input\", MODE=\"0660\"' | sudo tee /etc/udev/rules.d/70-korvex-uinput.rules\n"
            "  sudo modprobe uinput && sudo udevadm trigger\n\n"
            "y después cierra sesión y vuelve a entrar."
        ),
        "err_no_uinput": "No existe /dev/uinput. Carga el módulo con: sudo modprobe uinput",
        "err_no_keyboard": "No se ha encontrado ningún teclado.",
        "err_missing_evdev": "Falta la librería python3-evdev. Instálala con: sudo apt install python3-evdev",
        "err_unsupported": "Este sistema operativo no está soportado.",
        "err_hook": "No se pudo instalar el hook de teclado (código {code}).",
        "log_hint": "Más detalles en el registro:\n{path}",
        "tip_threshold": (
            "Si una tecla se vuelve a pulsar antes de este tiempo desde que se soltó, se considera un rebote.\n"
            "Súbelo si aún se cuelan letras dobles; bájalo si desaparecen letras dobles legítimas (ll, rr, cc).\n"
            "Lo habitual: 30–60 ms. La liberación de la tecla se retrasa este tiempo (no la pulsación)."),
        "tip_threshold_space": (
            "Lo mismo para la barra espaciadora, que por su tamaño suele rebotar más.\nLo habitual: 80–150 ms."),
        "tip_mode": (
            "«Todas»: filtra todas las teclas excepto Shift, Ctrl, Alt y Win/Super.\n"
            "«Solo las seleccionadas»: filtra únicamente las teclas que elijas (las que fallan)."),
        "tip_keys": "Elige qué teclas filtrar y mira cuántos rebotes ha tenido cada una.",
        # --- Actualizaciones ---
        "check_updates": "Buscar actualizaciones automáticamente (al iniciar y cada 6 horas)",
        "updates_title": "Actualizaciones",
        "installed_version": "Versión instalada: v{version}",
        "update_never_checked": "Sin comprobar. Pulsa «Buscar ahora» para ver si hay una versión nueva.",
        "check_now": "Buscar ahora",
        "checking": "Buscando…",
        "btn_update": "⬆  Actualizar",
        "btn_up_to_date": "✓  Estás en la última versión",
        "btn_update_preparing": "⏳  Preparando {version}…",
        "update_preparing": "La versión {version} se está publicando ahora mismo. Se vuelve a mirar en unos minutos.",
        "update_latest_short": "Ya tienes la última versión.",
        "btn_update_to": "⬆  Actualizar a {version}",
        "update_available": "Hay una versión nueva: {version}",
        "update_error": "No se pudo comprobar: {error}",
        "update_latest": "Tienes la última versión ({version}). Comprobado a las {time}.",
        "update_available": "Hay una versión nueva: {version}",
        "update_uptodate": "Tienes la última versión ({version}).",
        "update_checking": "Buscando…",
        "update_error": "No se pudo comprobar: {error}",
        "update_btn": "⬆  Actualizar a {version}",
        "update_dialog_title": "Actualización disponible",
        "update_dialog_msg": "Tienes la {version}. Tus ajustes y estadísticas se mantienen.",
        "update_later": "Más tarde",
        "update_now": "Actualizar ahora",
        "update_open": "Abrir descarga",
        "update_downloading": "Descargando… {pct} %",
        "update_installing": "Instalando… (introduce tu contraseña)",
        "update_installed": "Actualización instalada",
        "update_cancelled": "Instalación cancelada (no se dio permiso).",
        "update_failed": "apt terminó con error {code}.\n{last}",
        "update_no_deb": "Esta versión no tiene paquete .deb",
        "update_invalid_pkg": "El paquete descargado no es válido.",
        "update_sha256_fail": "El archivo descargado no coincide con el publicado (suma SHA-256). No se instala.",
        "update_no_pkexec": "Falta pkexec (polkit) para pedir permisos.",
        "update_restarting": "Instalada. KORVEX se reinicia…",
    },
    "en": {
        "threshold_letters": "Key threshold:",
        "threshold_space": "Space threshold:",
        "filter_mode": "Keys to filter:",
        "mode_all": "All (except modifiers)",
        "mode_selected": "Selected only",
        "configure_keys": "Choose keys…",
        "close_action": "When closing the window:",
        "close_ask": "Ask",
        "close_minimize": "Minimize to tray",
        "close_exit": "Quit the program",
        "autostart": "Start automatically with the system",
        "start_minimized": "Start hidden in the tray",
        "btn_active": "FILTER ON (PAUSE)",
        "btn_paused": "FILTER PAUSED (START)",
        "stats": "Bounces blocked: {total}",
        "stats_last": "Last blocked: '{key}' | Bounces blocked: {total}",
        "reset_stats": "Reset counter",
        "tray_show": "Show window",
        "tray_pause": "Pause filter",
        "tray_resume": "Resume filter",
        "tray_quit": "Quit",
        "tray_bg_title": "Still running",
        "tray_bg_msg": "The filter keeps running in the background. Click the icon to open the window.",
        "close_q_title": "What do you want to do?",
        "close_q_desc": "Keyboard protection will stop if you quit the program.",
        "close_q_remember": "Remember my choice and don't ask again",
        "cancel": "Cancel",
        "keys_title": "Keys to filter",
        "keys_help": "Tick the keys that chatter. Only used in \"Selected only\" mode.\nThe number shows how many bounces were detected on each key.",
        "keys_add": "Add key…",
        "keys_remove": "Remove",
        "keys_bounces": "{name}  —  bounces: {count}",
        "capture_title": "Add key",
        "capture_msg": "Press the key you want to add…",
        "ok": "OK",
        "err_title": "Could not start the filter",
        "no_tray": "No system tray available; the window will stay open.",
        "err_linux_perm": (
            "No permission to access the keyboard ({detail}).\n\n"
            "If you installed the .deb package, log out and log back in.\n"
            "If it still fails (or you run it from source), add your user to the 'input' group "
            "and allow access to /dev/uinput:\n\n"
            "  sudo usermod -aG input $USER\n"
            "  echo 'KERNEL==\"uinput\", GROUP=\"input\", MODE=\"0660\"' | sudo tee /etc/udev/rules.d/70-korvex-uinput.rules\n"
            "  sudo modprobe uinput && sudo udevadm trigger\n\n"
            "then log out and log back in."
        ),
        "err_no_uinput": "/dev/uinput does not exist. Load the module with: sudo modprobe uinput",
        "err_no_keyboard": "No keyboard was found.",
        "err_missing_evdev": "The python3-evdev library is missing. Install it with: sudo apt install python3-evdev",
        "err_unsupported": "This operating system is not supported.",
        "err_hook": "Could not install the keyboard hook (code {code}).",
        "log_hint": "More details in the log:\n{path}",
        "tip_threshold": (
            "If a key is pressed again sooner than this after being released, it is treated as a bounce.\n"
            "Raise it if double letters still slip through; lower it if legitimate double letters disappear.\n"
            "Typical: 30–60 ms. Key releases are delayed by this amount (presses are not)."),
        "tip_threshold_space": (
            "Same for the space bar, which tends to bounce more because of its size.\nTypical: 80–150 ms."),
        "tip_mode": (
            "\"All\": filters every key except Shift, Ctrl, Alt and Win/Super.\n"
            "\"Selected only\": filters only the keys you choose (the faulty ones)."),
        "tip_keys": "Choose which keys to filter and see how many bounces each one had.",
        # --- Updates ---
        "check_updates": "Check for updates automatically (at startup and every 6 hours)",
        "updates_title": "Updates",
        "installed_version": "Installed version: v{version}",
        "update_never_checked": "Not checked yet. Press “Check now” to see if there is a new version.",
        "check_now": "Check now",
        "checking": "Checking…",
        "btn_update": "⬆  Update",
        "btn_up_to_date": "✓  You're on the latest version",
        "btn_update_preparing": "⏳  Preparing {version}…",
        "update_preparing": "Version {version} is being published right now. Checking again in a few minutes.",
        "update_latest_short": "You already have the latest version.",
        "btn_update_to": "⬆  Update to {version}",
        "update_available": "A new version is available: {version}",
        "update_error": "Could not check: {error}",
        "update_latest": "You have the latest version ({version}). Checked at {time}.",
        "update_available": "A new version is available: {version}",
        "update_uptodate": "You have the latest version ({version}).",
        "update_checking": "Checking…",
        "update_error": "Could not check: {error}",
        "update_btn": "⬆  Update to {version}",
        "update_dialog_title": "Update available",
        "update_dialog_msg": "You have {version}. Your settings and stats will be kept.",
        "update_later": "Later",
        "update_now": "Update now",
        "update_open": "Open download",
        "update_downloading": "Downloading… {pct} %",
        "update_installing": "Installing… (enter your password)",
        "update_installed": "Update installed",
        "update_cancelled": "Installation cancelled (permission not granted).",
        "update_failed": "apt exited with error {code}.\n{last}",
        "update_no_deb": "This version has no .deb package",
        "update_invalid_pkg": "The downloaded package is not valid.",
        "update_sha256_fail": "The downloaded file does not match the published one (SHA-256 mismatch). Not installing.",
        "update_no_pkexec": "pkexec (polkit) is missing, needed for permissions.",
        "update_restarting": "Installed. KORVEX is restarting…",
    },
}


def _detect_language():
    forced = os.environ.get("KORVEX_LANG")
    if forced in _STRINGS:
        return forced
    candidates = [os.environ.get(v) for v in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE")]
    try:
        candidates.append(locale.getlocale()[0])
    except Exception:
        pass
    if os.name == "nt":
        try:
            import ctypes
            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
            # Primary language ID: bits 0-9 (0x3FF), sublanguage: bits 10-15
            # Spanish primary language = 0x0A. Cubre es-ES (0x0A), es-MX (0x0C), etc.
            primary_lang = lang_id & 0x3FF
            candidates.insert(0, "es" if primary_lang == 0x0A else "en")
        except Exception:
            pass
    for value in candidates:
        if value and value.lower().startswith("es"):
            return "es"
        if value and value not in ("C", "POSIX", "C.UTF-8"):
            return "en"
    return "es"


LANG = _detect_language()


def tr(msg_id, **kwargs):
    text = _STRINGS[LANG].get(msg_id) or _STRINGS["es"].get(msg_id, msg_id)
    return text.format(**kwargs) if kwargs else text
