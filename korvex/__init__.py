"""KORVEX Anti-Chatter: filtro de rebotes (chatter) para teclados mecánicos."""

from .meta import APP_NAME, APP_VERSION, APP_AUTHOR, APP_REPO_URL, APP_COPYRIGHT, LICENSE_TEXT

__all__ = [
    "APP_NAME", "APP_VERSION", "APP_AUTHOR", "APP_REPO_URL", "APP_COPYRIGHT", "LICENSE_TEXT",
    "APP_ID", "ORG_NAME", "SETTINGS_APP", "INSTANCE_SERVER", "__version__",
]

__version__ = APP_VERSION

APP_ID = "KorvexAntiChatter"          # nombre de autoarranque / registro
ORG_NAME = "Korvex"
SETTINGS_APP = "AntiChatter"
INSTANCE_SERVER = "KorvexAntiChatterServer"
