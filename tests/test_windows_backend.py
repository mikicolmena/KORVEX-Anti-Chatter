import ctypes
import sys
import unittest
from unittest import mock

from korvex.core import DebounceFilter

if sys.platform == "win32":
    from korvex.backends import windows_hook as wh

PASSED, BLOCKED = 0, 1


@unittest.skipUnless(sys.platform == "win32", "solo Windows")
class WindowsHookTest(unittest.TestCase):
    def setUp(self):
        self.filter = DebounceFilter(wh.WindowsBackend.MODIFIER_CODES, wh.WindowsBackend.SPACE_CODE)
        self.backend = wh.WindowsBackend(self.filter, lambda code: None, lambda msg: None)
        patcher = mock.patch.object(wh._user32, "CallNextHookEx", return_value=PASSED)
        patcher.start()
        self.addCleanup(patcher.stop)

    def event(self, msg, vk, scan, flags):
        kb = wh.KBDLLHOOKSTRUCT(vk, scan, flags, 0, 0)
        return self.backend._callback(wh.HC_ACTION, msg, ctypes.addressof(kb))

    def test_right_shift_release_is_not_held(self):
        """Windows entrega el Shift derecho con la marca de tecla extendida."""
        self.assertEqual(self.event(wh.WM_KEYDOWN, 0xA1, 0x36, wh.LLKHF_EXTENDED), PASSED)
        self.assertEqual(self.event(wh.WM_KEYUP, 0xA1, 0x36, wh.LLKHF_EXTENDED | 0x80), PASSED)
        self.assertIsNone(self.filter.next_deadline())

    def test_all_modifiers_pass(self):
        for vk, scan, flags in ((0xA0, 0x2A, 0), (0xA2, 0x1D, 0), (0xA3, 0x1D, 1), (0xA4, 0x38, 0),
                                (0xA5, 0x38, 1), (0x5B, 0x5B, 1), (0x5C, 0x5C, 1)):
            with self.subTest(vk=hex(vk)):
                self.assertEqual(self.event(wh.WM_KEYDOWN, vk, scan, flags), PASSED)
                self.assertEqual(self.event(wh.WM_KEYUP, vk, scan, flags | 0x80), PASSED)

    def test_normal_key_release_is_held(self):
        self.assertEqual(self.event(wh.WM_KEYDOWN, 0x41, 0x1E, 0), PASSED)
        self.assertEqual(self.event(wh.WM_KEYUP, 0x41, 0x1E, 0x80), BLOCKED)
        self.assertEqual(self.filter.flush(), [0x1E])

    def test_right_shift_code_from_qt(self):
        self.assertEqual(wh.WindowsBackend.code_from_qt(0x136), 0x36)
        self.assertEqual(wh.WindowsBackend.code_from_qt(0x36), 0x36)


if __name__ == "__main__":
    unittest.main()
