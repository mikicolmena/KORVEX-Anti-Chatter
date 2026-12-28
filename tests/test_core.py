import unittest

from korvex.core import DOWN, REPEAT, UP, DebounceFilter

A, B, SPACE, SHIFT = 30, 48, 57, 42

PASS = (True, False, False)
HOLD = (False, False, False)        # liberación retenida
BOUNCE = (False, True, False)


class DebounceFilterTest(unittest.TestCase):
    def setUp(self):
        self.f = DebounceFilter(modifier_codes={SHIFT}, space_code=SPACE)

    def p(self, code, kind, t):
        return tuple(self.f.process(code, kind, t))

    def test_normal_typing_press_passes_release_is_deferred(self):
        self.assertEqual(self.p(A, DOWN, 0.00), PASS)
        self.assertEqual(self.p(A, UP, 0.08), HOLD)
        self.assertEqual(self.f.next_deadline(), 0.08 + 0.05)
        self.assertEqual(self.f.pop_due(0.10), [])
        self.assertEqual(self.f.pop_due(0.13), [A])
        self.assertIsNone(self.f.next_deadline())
        self.assertEqual(self.p(A, DOWN, 0.20), PASS)

    def test_release_chatter_is_absorbed(self):
        self.p(A, DOWN, 0.00)
        self.p(A, UP, 0.08)
        self.assertEqual(self.p(A, DOWN, 0.09), BOUNCE)      # rebote: ni UP ni DOWN llegan
        self.assertEqual(self.p(A, UP, 0.095), HOLD)
        self.assertEqual(self.f.pop_due(0.2), [A])            # una única liberación

    def test_held_key_chatter_keeps_key_down(self):
        """Mantener W en un juego con un interruptor que parpadea: el sistema
        nunca debe ver la tecla soltada."""
        self.p(A, DOWN, 0.00)
        for t in (0.3, 0.6, 0.9):
            self.assertEqual(self.p(A, UP, t), HOLD)
            self.assertEqual(self.p(A, DOWN, t + 0.003), BOUNCE)
            self.assertEqual(self.f.pop_due(t + 0.1), [])
        self.assertEqual(self.p(A, REPEAT, 1.0), PASS)        # la autorepetición sigue pasando
        self.assertEqual(self.p(A, DOWN, 1.1), PASS)          # repetición estilo Windows

    def test_late_scheduler_releases_before_new_press(self):
        self.p(A, DOWN, 0.0)
        self.p(A, UP, 0.1)
        self.assertEqual(self.p(A, DOWN, 0.2), (True, False, True))   # soltar primero
        self.assertEqual(self.f.pop_due(1.0), [])

    def test_space_uses_its_own_threshold(self):
        self.p(SPACE, DOWN, 0.0)
        self.p(SPACE, UP, 0.05)
        self.assertEqual(self.p(SPACE, DOWN, 0.15), BOUNCE)  # 100 ms < 120 ms
        self.p(A, DOWN, 1.0)
        self.p(A, UP, 1.05)
        self.assertEqual(self.f.pop_due(1.11), [A])          # 60 ms > 50 ms
        self.assertEqual(self.p(A, DOWN, 1.15), PASS)

    def test_threshold_change(self):
        self.f.set_threshold_ms(20)
        self.p(A, DOWN, 0.0)
        self.p(A, UP, 0.05)
        self.assertEqual(self.f.pop_due(0.07), [A])

    def test_modifiers_not_filtered_in_all_mode(self):
        self.p(SHIFT, DOWN, 0.0)
        self.assertEqual(self.p(SHIFT, UP, 0.01), PASS)
        self.assertEqual(self.p(SHIFT, DOWN, 0.02), PASS)

    def test_selected_only_mode(self):
        self.f.set_selection(False, [A, SHIFT])
        self.p(B, DOWN, 0.0)
        self.assertEqual(self.p(B, UP, 0.01), PASS)
        self.p(A, DOWN, 0.0)
        self.assertEqual(self.p(A, UP, 0.01), HOLD)
        self.assertEqual(self.p(A, DOWN, 0.02), BOUNCE)
        self.p(SHIFT, DOWN, 0.0)                              # seleccionado explícitamente
        self.assertEqual(self.p(SHIFT, UP, 0.01), HOLD)

    def test_release_without_press_passes(self):
        self.assertEqual(self.p(A, UP, 1.0), PASS)

    def test_flush_and_reset(self):
        self.p(A, DOWN, 0.0)
        self.p(A, UP, 0.01)
        self.p(B, DOWN, 0.0)
        self.p(B, UP, 0.01)
        self.assertEqual(self.f.flush({B}), [B])
        self.assertEqual(self.f.flush(), [A])
        self.f.reset()
        self.assertEqual(self.p(A, DOWN, 0.02), PASS)


if __name__ == "__main__":
    unittest.main()
