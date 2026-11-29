"""Dauerstarter ohne Prozesse, Netzwerk oder Energieänderung testen."""
import subprocess
import unittest
import urllib.error
from unittest.mock import Mock,patch
import daytrading_dauerstart as D

class DauerTests(unittest.TestCase):
    def test_one_start_clean_exit(self):
        spawn=Mock(return_value=Mock(wait=Mock(return_value=0)))
        self.assertEqual(D.supervise(spawn=spawn,probe=Mock(),clock=lambda:0,saved_account=lambda:False),0)
        cmd=spawn.call_args.args[0]
        self.assertIn('--papier-maximum',cmd);self.assertIn('--breiter-markt',cmd)
        self.assertEqual(spawn.call_count,1)

    def test_restart_respects_persisted_pause_and_avoids_new_scan(self):
        spawn=Mock(side_effect=[Mock(wait=Mock(return_value=1)),Mock(wait=Mock(return_value=0))]);wait=Mock()
        D.supervise(spawn=spawn,probe=Mock(),wait=wait,clock=lambda:0,saved_account=lambda:False)
        second=spawn.call_args_list[1].args[0]
        self.assertNotIn('--papier-maximum',second);self.assertNotIn('--autobot-starten',second)
        self.assertNotIn('--breiter-markt',second);self.assertIn('--kein-browser',second)
        wait.assert_called_once_with(15)

    def test_fast_crashes_stop_after_five(self):
        spawn=Mock(return_value=Mock(wait=Mock(return_value=1)));wait=Mock()
        with self.assertRaisesRegex(RuntimeError,'Fünf'):D.supervise(spawn=spawn,probe=Mock(),wait=wait,clock=lambda:0,saved_account=lambda:False)
        self.assertEqual(spawn.call_count,5);self.assertEqual([c.args[0] for c in wait.call_args_list],[15,30,45,60])

    def test_ctrl_c_never_restarts(self):
        child=Mock();child.wait.side_effect=[KeyboardInterrupt(),0];spawn=Mock(return_value=child)
        self.assertEqual(D.supervise(spawn=spawn,probe=Mock(),clock=lambda:0,saved_account=lambda:False),0)
        self.assertEqual(spawn.call_count,1)

    def test_existing_or_unclear_service_never_spawns(self):
        with patch.object(D,'request',return_value={}):
            with self.assertRaises(RuntimeError):D.ensure_free()
        with patch.object(D,'request',side_effect=urllib.error.URLError(TimeoutError())):
            with self.assertRaises(RuntimeError):D.ensure_free()
        with patch.object(D,'request',side_effect=urllib.error.URLError(ConnectionRefusedError())):D.ensure_free()

    def test_new_launcher_preserves_existing_account_settings(self):
        spawn=Mock(return_value=Mock(wait=Mock(return_value=0)))
        self.assertEqual(D.supervise(spawn=spawn,probe=Mock(),clock=lambda:0,saved_account=lambda:True),0)
        cmd=spawn.call_args.args[0]
        self.assertNotIn('--papier-maximum',cmd)
        self.assertNotIn('--autobot-starten',cmd)
        self.assertNotIn('--breiter-markt',cmd)
        self.assertNotIn('--kein-browser',cmd)

    def test_account_presence_includes_pending_wal(self):
        from pathlib import Path
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'papier.sqlite3'
            with patch.object(D,'DEFAULT_DB',path):
                self.assertFalse(D.saved_account_exists())
                profile=path.with_name(D.PROFILE+'.sqlite3')
                profile.with_name(profile.name+'-wal').touch()
                self.assertTrue(D.saved_account_exists())
