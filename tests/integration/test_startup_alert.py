import ctypes
import unittest
from email import message_from_string
from unittest.mock import patch

from log_and_alert import email_alert


class TestStartupAlert(unittest.TestCase):
    @patch.object(email_alert.smtplib, 'SMTP')
    @patch.object(email_alert, 'get_email_cfg_dict')
    @patch.object(ctypes, 'WinDLL', create=True)
    def test_startup_email_preserves_subject_and_context(self, win_dll, get_cfg, smtp):
        get_cfg.return_value = {'email_settings': {
            'recipient_list': 'operator@example.test',
            'sender_name': 'popup@example.test',
            'smtp_server': 'smtp.example.test',
        }}
        subject = 'Mahlo Popup on lam2 is starting up since no other instance is running.'
        context = 'Exception context:\n        system_boot_time=2026-01-01T08:00:00'
        sendmail = smtp.return_value.sendmail
        for result, expected in ((12_345, '0:00:12'), (OSError(), 'unavailable')):
            with self.subTest(uptime=expected):
                win_dll.return_value.GetTickCount64.side_effect = [result]
                sendmail.reset_mock()

                email_alert.send_startup_alert(2, context)

                sendmail.assert_called_once()
                message = message_from_string(sendmail.call_args.args[2])
                self.assertEqual(message['Subject'], subject)
                self.assertEqual(message['To'], 'operator@example.test')
                self.assertEqual(message.get_payload(), f'System uptime: {expected}\n\n{context}')
