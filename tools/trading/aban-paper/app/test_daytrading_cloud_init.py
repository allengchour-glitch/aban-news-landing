"""Initialisierung mit künstlichem Markt und ohne fremde Dienste testen."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock
from daytrading_cloud_init import initialize

class CloudInitTests(unittest.TestCase):
    def test_existing_database_never_resumes_or_changes_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'paper.sqlite3';path.write_bytes(b'existing')
            discover=Mock();service=Mock()
            initialize(path,discover,service)
            discover.assert_not_called();service.assert_not_called()
            self.assertEqual(path.read_bytes(),b'existing')

    def test_new_database_arms_maximum_only_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            service=Mock();constructor=Mock(return_value=service)
            initialize(Path(tmp)/'new.sqlite3',Mock(return_value=('BTCUSDT','ETHUSDT')),constructor)
            service.command.assert_called_once_with('full-paper');service.close.assert_called_once()

    def test_scan_failure_preserves_provider_wait_and_pauses(self):
        with tempfile.TemporaryDirectory() as tmp:
            error=RuntimeError('throttled');error.retry_until=999999
            service=Mock();service.market_data.retry_until=100
            initialize(Path(tmp)/'new.sqlite3',Mock(side_effect=error),Mock(return_value=service))
            service.command.assert_called_once_with('pause')
            self.assertEqual(service.market_data.retry_until,999999);service.close.assert_called_once()
