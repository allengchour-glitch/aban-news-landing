"""Lokale Dateien und künstliches Papier-API, keine echten Konten/Drivezugriffe."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock,patch
from daytrading_drive_control import DriveControl,atomic_json,command_value

T=1800000000000

class DriveTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'drive'/'ABAN-STEUERUNG.json'
        self.local=Path(self.tmp.name)/'local'/'state.json'
        self.status=dict(controlToken='NEVER-SYNC-THIS',desiredRunning=False,lastTick=T,net=1,closedTrades=2,parallel={'openPositions':1,'maxPositions':8},continuousAnalysis=True)
        self.api=Mock(return_value=self.status)
        self.agent=DriveControl(self.path,self.local,api=self.api,clock=lambda:T)

    def command(self,action='pause',seq=1,**changes):
        value=dict(deviceId=self.agent.state['deviceId'],sequence=seq,issuedAt=T-1000,expiresAt=T+10000,action=action)
        value.update(changes);atomic_json(self.path,dict(format='aban-paper-control',version=1,command=value))
        return value

    def test_pause_only_once_and_no_secret_in_synced_status(self):
        self.command();self.agent.poll();self.agent.poll()
        self.assertEqual(self.api.call_count,3)
        self.assertEqual(self.api.call_args_list[1].args,({'action':'pause'},'NEVER-SYNC-THIS'))
        raw=self.path.with_name('ABAN-STATUS.json').read_text()
        self.assertNotIn('NEVER-SYNC-THIS',raw);self.assertNotIn('controlToken',raw)
        self.assertEqual(json.loads(raw)['acceptedSequence'],1)

    def test_wrong_device_expired_future_unsupported_or_extra_fields_never_post(self):
        cases=[dict(deviceId='other'),dict(expiresAt=T),dict(issuedAt=T+1),dict(action='shell'),dict(sequence=True),dict(expiresAt=T+999999),dict(extra='bad')]
        for change in cases:
            self.command(**change);self.api.reset_mock();self.agent.poll()
            self.assertEqual(self.api.call_count,1)
        self.assertEqual(self.agent.state['sequence'],0)

    def test_failure_after_send_is_unknown_and_never_replayed_after_restart(self):
        self.command();self.api.side_effect=[self.status,RuntimeError('failed')]
        self.agent.poll();self.assertEqual(self.agent.state['sequence'],1)
        agent=DriveControl(self.path,self.local,api=Mock(return_value=self.status),clock=lambda:T)
        agent.poll();self.assertEqual(agent.api.call_count,1)
        self.assertIn('unbekannt',agent.state['result'])

    def test_local_disable_keeps_api_read_but_prevents_actions(self):
        self.command();(self.local.parent/'DRIVE-STEUERUNG-AUS.txt').touch()
        self.agent.poll();self.assertEqual(self.api.call_count,1)
        self.assertEqual(self.agent.state['sequence'],0)

    def test_local_save_failure_prevents_sending(self):
        self.command()
        with patch('daytrading_drive_control.atomic_json',side_effect=OSError('disk')):
            with self.assertRaises(OSError):self.agent.poll()
        self.assertEqual(self.api.call_count,1)
        self.assertEqual(self.agent.state['sequence'],0)

    def test_maximum_must_be_confirmed(self):
        self.command('full-paper');self.agent.poll()
        self.assertIn('unbekannt',self.agent.state['result'])
        self.status['desiredRunning']=True
        self.command('full-paper',seq=2);self.agent.poll()
        self.assertIn('Angenommen',self.agent.state['result'])

    def test_unreachable_service_does_not_consume_command(self):
        self.command();self.api.side_effect=RuntimeError('offline')
        self.agent.poll();self.assertEqual(self.agent.state['sequence'],0)
        report=json.loads(self.path.with_name('ABAN-STATUS.json').read_text())
        self.assertFalse(report['serviceResponded']);self.assertFalse(report['fresh']);self.assertIsNone(report['paperNet'])

    def test_stopped_service_with_recent_tick_is_not_fresh_profit(self):
        atomic_json(self.path,dict(format='aban-paper-control',version=1,command=None))
        self.status['health']={'state':'stopped'}
        self.agent.poll()
        report=json.loads(self.path.with_name('ABAN-STATUS.json').read_text())
        self.assertFalse(report['fresh']);self.assertIsNone(report['paperNet'])
        self.assertEqual(report['diagnostics']['mode'],'unconfirmed')

    def test_stale_price_not_reported_as_live_profit(self):
        atomic_json(self.path,dict(format='aban-paper-control',version=1,command=None))
        self.status['lastTick']=T-20001;self.agent.poll()
        report=json.loads(self.path.with_name('ABAN-STATUS.json').read_text())
        self.assertFalse(report['fresh']);self.assertIsNone(report['paperNet'])

    def test_invalid_service_shape_still_publishes_unconfirmed_status(self):
        self.command()
        for value in ([], 'PRIVATE', {'settings': [], 'health': [], 'parallel': [], 'desiredRunning': {'secret': 'PRIVATE'}}):
            with self.subTest(value=value):
                self.api.return_value=value;self.agent.last_publish=0
                self.agent.poll()
                raw=self.path.with_name('ABAN-STATUS.json').read_text()
                report=json.loads(raw)
                self.assertFalse(report['fresh'])
                self.assertIsNone(report['desiredRunning'])
                self.assertNotIn('PRIVATE',raw)

class LocalHttpTests(unittest.TestCase):
    def test_real_local_paper_api_accepts_max_and_pause(self):
        import threading
        from http.server import ThreadingHTTPServer
        import daytrading_start as S
        import daytrading_mehr_trades as M
        from daytrading_autobot import PaperService
        with tempfile.TemporaryDirectory() as tmp:
            service=PaperService(Path(tmp)/'paper.sqlite3',clock=lambda:T,profile='scalping-aggressiv-v1')
            old=S.Seite.autobot;S.Seite.autobot=service
            server=ThreadingHTTPServer(('127.0.0.1',0),S.Seite)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                with patch.object(M,'BASE','http://127.0.0.1:'+str(server.server_port)):
                    path=Path(tmp)/'drive'/'ABAN-STEUERUNG.json'
                    agent=DriveControl(path,Path(tmp)/'local'/'state.json',clock=lambda:T)
                    for seq,action in enumerate(('full-paper','pause'),1):
                        atomic_json(path,dict(format='aban-paper-control',version=1,command=dict(deviceId=agent.state['deviceId'],sequence=seq,issuedAt=T-1,expiresAt=T+1000,action=action)))
                        agent.poll();self.assertIn('Angenommen',agent.state['result'])
                    self.assertFalse(service.status()['desiredRunning'])
                    self.assertTrue(service.status()['continuousAnalysis'])
            finally:
                server.shutdown();server.server_close();thread.join();S.Seite.autobot=old;service.close()
