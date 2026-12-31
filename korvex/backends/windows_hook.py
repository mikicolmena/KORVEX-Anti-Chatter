"""Backend Windows: hook de teclado de bajo nivel (WH_KEYBOARD_LL) con ctypes.

Las pulsaciones rebotadas se bloquean (no llegan a ninguna aplicación). Las
liberaciones de las teclas filtradas se retienen en el hook y, si no hay rebote,
se reinyectan con SendInput al vencer el umbral (hilo "korvex-release"). Las
pulsaciones inyectadas por software (autoescritura de gestores de contraseñas,
macros, AutoHotkey… y las nuestras) se dejan pasar siempre sin filtrar.

Código de tecla = scan code | 0x100 si es tecla extendida, el mismo formato
que QKeyEvent.nativeScanCode() en Windows.
"""

import ctypes
import threading
import time
from ctypes import wintypes

from ..core import DOWN, UP
from ..i18n import tr

WH_KEYBOARD_LL = 13
HC_ACTION = 0
WM_KEYDOWN, WM_KEYUP, WM_SYSKEYDOWN, WM_SYSKEYUP = 0x0100, 0x0101, 0x0104, 0x0105
WM_QUIT = 0x0012
LLKHF_EXTENDED = 0x01
LLKHF_LOWER_IL_INJECTED = 0x02
LLKHF_INJECTED = 0x10
INPUT_KEYBOARD = 1
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_SCANCODE = 0x0008
_KORVEX_TAG = 0x4B525658          # dwExtraInfo de nuestras inyecciones ("KRVX")

LRESULT = ctypes.c_ssize_t
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", wintypes.DWORD),
        ("scanCode", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _INPUTUNION(ctypes.Union):
    # MOUSEINPUT es el miembro más grande: fija el tamaño correcto de INPUT.
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUTUNION)]


_user32 = ctypes.WinDLL("user32", use_last_error=True)
_kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

_user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]
_user32.SetWindowsHookExW.restype = wintypes.HHOOK
_user32.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
_user32.CallNextHookEx.restype = LRESULT
_user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
_user32.UnhookWindowsHookEx.restype = wintypes.BOOL
_user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
_user32.GetMessageW.restype = wintypes.BOOL
_user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
_user32.PostThreadMessageW.restype = wintypes.BOOL
_user32.GetKeyNameTextW.argtypes = [wintypes.LONG, wintypes.LPWSTR, ctypes.c_int]
_user32.GetKeyNameTextW.restype = ctypes.c_int
_user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
_user32.SendInput.restype = wintypes.UINT
_kernel32.GetCurrentThreadId.restype = wintypes.DWORD
_kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
_kernel32.GetModuleHandleW.restype = wintypes.HMODULE

_DOWN_MSGS = (WM_KEYDOWN, WM_SYSKEYDOWN)
_UP_MSGS = (WM_KEYUP, WM_SYSKEYUP)


try:
    _winmm = ctypes.WinDLL("winmm")
except OSError:
    _winmm = None


def _normalize(code):
    """Windows marca el Shift derecho como tecla extendida en el hook (0x136), pero su
    código real es 0x36. Sin corregirlo no se reconoce como modificador y su liberación
    se reinyecta con un código que Windows ignora: Shift se queda pulsado."""
    return 0x36 if code == 0x136 else code


def _send_keys(*keys):
    """Inyecta (código, soltar) por scan code, como un teclado físico (los juegos
    que leen Raw Input/DirectInput también lo ven)."""
    arr = (INPUT * len(keys))()
    for i, (code, up) in enumerate(keys):
        flags = KEYEVENTF_SCANCODE
        if code & 0x100:
            flags |= KEYEVENTF_EXTENDEDKEY
        if up:
            flags |= KEYEVENTF_KEYUP
        arr[i].type = INPUT_KEYBOARD
        arr[i].ki = KEYBDINPUT(0, code & 0xFF, flags, 0, _KORVEX_TAG)
    return _user32.SendInput(len(keys), arr, ctypes.sizeof(INPUT))


def _get_module_handle():
    """
    Obtiene un handle de módulo válido para SetWindowsHookEx.
    - En PyInstaller (frozen): sys.executable funciona.
    - En desarrollo: GetModuleHandleW(None) devuelve el handle del proceso actual
      (python.exe), que es válido para WH_KEYBOARD_LL en Windows 7+.
    - Fallback: 0 (NULL), que Windows 7+ acepta para hooks de bajo nivel.
    """
    # 1. Intentar handle del ejecutable actual (funciona en frozen y en python.exe)
    handle = _kernel32.GetModuleHandleW(None)
    if handle:
        return handle
    # 2. Fallback: NULL (Windows 7+ lo permite para WH_KEYBOARD_LL)
    return 0


class WindowsBackend:
    # Ctrl, Shift, Alt, Win (izquierda y derecha)
    MODIFIER_CODES = frozenset({0x1D, 0x11D, 0x2A, 0x36, 0x38, 0x138, 0x15B, 0x15C})
    SPACE_CODE = 0x39

    def __init__(self, key_filter, on_bounce, on_error):
        self.filter = key_filter
        self.on_bounce = on_bounce
        self.on_error = on_error
        self._thread = None
        self._thread_id = None
        self._ready = threading.Event()
        self._start_error = None
        self._proc = HOOKPROC(self._callback)   # referencia viva mientras exista el hook
        self._release_thread = None
        self._release_wake = threading.Event()
        self._running = False

    @staticmethod
    def code_from_qt(native_scan_code):
        code = _normalize(native_scan_code & 0x1FF)
        return code or None

    @staticmethod
    def key_name(code):
        lparam = ((code & 0xFF) << 16) | ((1 << 24) if code & 0x100 else 0)
        buf = ctypes.create_unicode_buffer(64)
        if _user32.GetKeyNameTextW(lparam, buf, len(buf)) > 0:
            return buf.value
        return f"0x{code:X}"

    def start(self):
        from . import BackendError
        self._ready.clear()
        self._start_error = None
        self._thread = threading.Thread(target=self._run, name="korvex-hook", daemon=True)
        self._thread.start()
        self._ready.wait(5)
        if self._start_error is not None:
            self._thread.join(1)
            self._thread = None
            raise BackendError(tr("err_hook", code=self._start_error))
        if _winmm is not None:
            _winmm.timeBeginPeriod(1)       # temporizador de 1 ms para emitir las liberaciones a tiempo
        self._running = True
        self._release_wake.clear()
        self._release_thread = threading.Thread(target=self._release_loop, name="korvex-release",
                                                daemon=True)
        self._release_thread.start()

    def stop(self):
        if self._thread and self._thread_id:
            _user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
            self._thread.join(2)
        self._thread = None
        self._thread_id = None
        if self._release_thread is not None:
            self._running = False
            self._release_wake.set()
            self._release_thread.join(2)
            self._release_thread = None
            if _winmm is not None:
                _winmm.timeEndPeriod(1)
        # Soltar lo que quedara retenido: ninguna tecla se queda pulsada al pausar.
        pending = self.filter.flush()
        if pending:
            _send_keys(*[(code, True) for code in pending])

    def _release_loop(self):
        while self._running:
            deadline = self.filter.next_deadline()
            timeout = 0.5 if deadline is None else max(0.0, deadline - time.perf_counter())
            if timeout > 0:
                self._release_wake.wait(timeout)
                self._release_wake.clear()
            due = self.filter.pop_due(time.perf_counter())
            if due:
                try:
                    _send_keys(*[(code, True) for code in due])
                except Exception:
                    pass

    def _run(self):
        self._thread_id = _kernel32.GetCurrentThreadId()
        hmod = _get_module_handle()
        hook = _user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._proc, hmod, 0)
        if not hook:
            self._start_error = ctypes.get_last_error()
            self._ready.set()
            return
        self._ready.set()
        msg = wintypes.MSG()
        try:
            # Los hooks de bajo nivel necesitan un bucle de mensajes en su hilo.
            while _user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                pass
        finally:
            _user32.UnhookWindowsHookEx(hook)

    def _callback(self, n_code, w_param, l_param):
        try:
            if n_code == HC_ACTION and (w_param in _DOWN_MSGS or w_param in _UP_MSGS):
                kb = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                if not kb.flags & (LLKHF_INJECTED | LLKHF_LOWER_IL_INJECTED):
                    code = _normalize((kb.scanCode & 0xFF) | (0x100 if kb.flags & LLKHF_EXTENDED else 0))
                    if code & 0xFF:
                        kind = DOWN if w_param in _DOWN_MSGS else UP
                        d = self.filter.process(code, kind, time.perf_counter())
                        if d.bounced:
                            self.on_bounce(code)
                        if d.release_first:
                            # El plazo venció pero el hilo aún no había soltado la tecla:
                            # se inyectan liberación y pulsación en orden y se bloquea la original.
                            _send_keys((code, True), (code, False))
                            return 1
                        if not d.allow:
                            if kind == UP:
                                self._release_wake.set()    # hay una liberación nueva que programar
                            return 1
        except Exception:
            pass    # ante cualquier error, dejar pasar la tecla
        return _user32.CallNextHookEx(None, n_code, w_param, l_param)
