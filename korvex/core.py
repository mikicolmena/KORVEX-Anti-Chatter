"""Lógica del filtro anti-rebote, independiente de la plataforma.

Cada backend traduce los eventos del sistema a (código, tipo, instante) y
pregunta a DebounceFilter qué hacer con ellos.

Lógica de "liberación diferida" (eager press / deferred release):

* La pulsación (DOWN) pasa al instante: no se añade latencia al pulsar.
* La liberación (UP) de una tecla filtrada se RETIENE durante `threshold`.
  - Si en ese tiempo la tecla vuelve a pulsarse, era un rebote: se descartan
    la liberación retenida y la nueva pulsación. Para el sistema la tecla
    nunca se soltó (no hay letra doble y, en juegos, el personaje no se para).
  - Si no vuelve a pulsarse, el backend emite la liberación al vencer el plazo
    (ver `pop_due` / `next_deadline`).

La versión anterior dejaba pasar la liberación al momento y bloqueaba la
pulsación siguiente. Con un interruptor que "parpadea" mientras se mantiene
pulsado (muy típico al mantener W en un juego) el sistema recibía la
liberación falsa y nunca la nueva pulsación: la tecla se quedaba "soltada"
aunque el dedo siguiera encima.
"""

import threading
from typing import Dict, FrozenSet, List, NamedTuple, Optional, Set

DOWN, UP, REPEAT = "down", "up", "repeat"


class Decision(NamedTuple):
    allow: bool                 # dejar pasar el evento original
    bounced: bool               # se ha detectado (y absorbido) un rebote
    release_first: bool = False  # emitir antes la liberación retenida de esta tecla


class DebounceFilter:
    def __init__(self, modifier_codes=(), space_code=None):
        self.modifier_codes: FrozenSet[int] = frozenset(modifier_codes)
        self.space_code: Optional[int] = space_code
        self.threshold = 0.050
        self.threshold_space = 0.120
        self.filter_all = True             # False -> solo `selected`
        self.selected: FrozenSet[int] = frozenset()
        self._lock = threading.RLock()
        self._down: Set[int] = set()            # teclas que el sistema ve pulsadas
        self._pending: Dict[int, float] = {}    # código -> instante en que vence su liberación

    # --- configuración (llamada desde el hilo de la interfaz) ---
    def set_threshold_ms(self, ms: int) -> None:
        self.threshold = max(0, ms) / 1000.0

    def set_threshold_space_ms(self, ms: int) -> None:
        self.threshold_space = max(0, ms) / 1000.0

    def set_selection(self, filter_all: bool, codes) -> None:
        self.filter_all = bool(filter_all)
        self.selected = frozenset(int(c) for c in codes)

    def reset(self) -> None:
        """Vacía el estado. Ojo: las liberaciones retenidas se pierden; si el
        backend está activo debe usar `flush()` y emitirlas antes."""
        with self._lock:
            self._down.clear()
            self._pending.clear()

    def applies_to(self, code: int) -> bool:
        if self.filter_all:
            return code not in self.modifier_codes
        return code in self.selected

    def _limit(self, code: int) -> float:
        return self.threshold_space if code == self.space_code else self.threshold

    # --- decisión (llamada desde el hilo del backend) ---
    def process(self, code: int, kind: str, timestamp: float) -> Decision:
        with self._lock:
            if kind == UP:
                if code in self._pending:
                    return Decision(False, False)          # liberación duplicada: ya hay una retenida
                if code not in self._down:
                    return Decision(True, False)           # pulsada antes de arrancar el filtro
                limit = self._limit(code)
                if limit > 0 and self.applies_to(code):
                    self._pending[code] = timestamp + limit
                    return Decision(False, False)          # retener; la emitirá pop_due()
                self._down.discard(code)
                return Decision(True, False)

            # DOWN o REPEAT
            deadline = self._pending.pop(code, None)
            if deadline is not None:
                if timestamp < deadline:
                    # Rebote: la tecla nunca llegó a soltarse para el sistema.
                    return Decision(False, kind == DOWN)
                # El plazo ya venció pero aún no se había emitido la liberación:
                # es una pulsación nueva legítima; primero hay que soltar.
                return Decision(True, False, True)
            self._down.add(code)       # nueva pulsación o autorepetición (Windows repite con DOWN)
            return Decision(True, False)

    # --- liberaciones retenidas ---
    def next_deadline(self) -> Optional[float]:
        with self._lock:
            return min(self._pending.values()) if self._pending else None

    def pop_due(self, now: float) -> List[int]:
        """Liberaciones cuyo plazo ha vencido, en orden; el backend debe emitirlas."""
        with self._lock:
            due = sorted((t, c) for c, t in self._pending.items() if t <= now)
            for _, code in due:
                del self._pending[code]
                self._down.discard(code)
            return [code for _, code in due]

    def flush(self, codes=None) -> List[int]:
        """Saca ya todas las liberaciones retenidas (o las de `codes`) para emitirlas
        al detener el filtro o al desconectar un teclado: ninguna tecla se queda pulsada."""
        with self._lock:
            out = [c for c in self._pending if codes is None or c in codes]
            for code in out:
                del self._pending[code]
                self._down.discard(code)
            return out

    def forget(self, codes) -> None:
        """Olvida teclas cuyo dispositivo ha desaparecido."""
        with self._lock:
            for code in codes:
                self._down.discard(code)
                self._pending.pop(code, None)
