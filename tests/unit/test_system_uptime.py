import ctypes
import unittest
from unittest.mock import patch

from log_and_alert import email_alert


class TestSystemUptime(unittest.TestCase):
    @patch.object(ctypes, 'WinDLL', create=True)
    def test_elapsed_time(self, win_dll):
        ticks = win_dll.return_value.GetTickCount64
        for milliseconds, expected in (
            (0, '0:00:00'),
            (59_999, '0:00:59'),
            (60_000, '0:01:00'),
            (4_323_723_000, '50 days, 1:02:03'),  # Beyond the 32-bit millisecond limit.
        ):
            with self.subTest(milliseconds=milliseconds):
                ticks.return_value = milliseconds
                self.assertEqual(email_alert._get_system_uptime(), expected)
        self.assertIs(ticks.restype, ctypes.c_ulonglong)

    @patch.object(ctypes, 'WinDLL', create=True, side_effect=AttributeError)
    def test_api_unavailable(self, win_dll):
        self.assertEqual(email_alert._get_system_uptime(), 'unavailable')
