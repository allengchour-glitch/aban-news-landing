"""Dienstprüfungen mit echten JS-Regeln/SQLite und künstlichen Kursen, ohne Börsenzugriff."""
import io
import json
import sqlite3
import tempfile
import threading
import time
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from email.message import Message
import daytrading_autobot as A
import daytrading_start as S

T = 1800000000000


class SystemdWatchdogTests(unittest.TestCase):
    def test_only_valid_watchdog_environment_enables_notifications(self):
        valid = {'NOTIFY_SOCKET': '/run/paper-watchdog.sock', 'WATCHDOG_USEC': '180000000'}
        with patch.dict(A.os.environ, valid, clear=True):
            self.assertIsNotNone(A.SystemdWatchdog.from_environment())
        for invalid in ({}, {'WATCHDOG_USEC': '0'}, {'WATCHDOG_USEC': '-1'},
                        {'WATCHDOG_USEC': '18446744073709551616'}, {'WATCHDOG_USEC': 'abc'},
                        {'WATCHDOG_PID': 'invalid'}, {'WATCHDOG_PID': str(A.os.getpid() + 1)},
                        {'NOTIFY_SOCKET': 'relative.sock'}, {'NOTIFY_SOCKET': '@'}):
            with self.subTest(invalid=invalid):
                environment = {**valid, **invalid} if invalid else {}
                with patch.dict(A.os.environ, environment, clear=True):
                    self.assertIsNone(A.SystemdWatchdog.from_environment())

    def test_nonblocking_watchdog_uses_abstract_socket_and_monotonic_interval(self):
        environment = {'NOTIFY_SOCKET': '@paper-watchdog', 'WATCHDOG_USEC': '180000000',
                       'WATCHDOG_PID': str(A.os.getpid())}
        with patch.dict(A.os.environ, environment, clear=True):
            watchdog = A.SystemdWatchdog.from_environment()
        with patch.object(A.socket, 'socket') as socket_factory, patch.object(A.time, 'monotonic', side_effect=[0, 89, 90]):
            sender = socket_factory.return_value.__enter__.return_value
            for _ in range(3):
                watchdog.checkpoint()
        self.assertEqual(socket_factory.call_count, 2)
        socket_factory.assert_called_with(A.socket.AF_UNIX, A.socket.SOCK_DGRAM)
        sender.setblocking.assert_called_with(False)
        sender.sendto.assert_called_with(b'WATCHDOG=1', '\0paper-watchdog')

    def test_failed_datagram_allows_next_worker_checkpoint_to_retry(self):
        watchdog = A.SystemdWatchdog('/run/paper-watchdog.sock', 90)
        with patch.object(A.socket, 'socket') as socket_factory, patch.object(A.time, 'monotonic', side_effect=[0, 1]):
            sender = socket_factory.return_value.__enter__.return_value
            sender.sendto.side_effect = [BlockingIOError(), 10]
            watchdog.checkpoint()
            watchdog.checkpoint()
        self.assertEqual(sender.sendto.call_count, 2)


class Fixture:
    def __init__(self):
        self.now = T
        self.cross = False
        self.price = 100
        self.fail = set()
        self.calls = []

    def fetch(self, symbol, kind):
        self.calls.append((symbol, kind))
        if (symbol, kind) in self.fail:
            raise RuntimeError('Künstlicher Ausfall')
        if kind == 'quote':
            return dict(bid=self.price, ask=self.price + .01, time=self.now, bookRequestedAt=self.now)
        values = [100] * 22
        if self.cross:
            values[-1] = 102
        return [[self.now - (22-i)*60000, c, c, c, c, 1, self.now - (22-i)*60000 + 59999] for i, c in enumerate(values)]


class ServiceFixture(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'paper.sqlite3'
        self.f = Fixture()
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now)

    def tearDown(self):
        self.service.close()
        self.tmp.cleanup()

    def trade(self):
        self.service.command('start'); self.service.cycle()
        for _ in range(3):
            self.f.now += 15000; self.service.cycle()
        self.f.now += 15000; self.f.cross = True; self.f.price = 102
        self.service.cycle()


class ServiceTests(ServiceFixture):
    def test_stalled_worker_does_not_feed_watchdog_while_status_is_available(self):
        self.service.command('start')
        first_fetch_started = threading.Event()
        release_fetch = threading.Event()
        analysis_seen = threading.Event()
        watchdog = MagicMock(spec=A.SystemdWatchdog)

        def fetch(symbol, kind):
            if not first_fetch_started.is_set():
                first_fetch_started.set()
                if not release_fetch.wait(3):
                    raise RuntimeError('Künstliche Abfrage blockiert.')
            return self.f.fetch(symbol, kind)

        def record_progress():
            if self.service.analysis_live:
                analysis_seen.set()

        watchdog.checkpoint.side_effect = record_progress
        self.service.fetch = fetch
        with patch.object(A.SystemdWatchdog, 'from_environment', return_value=watchdog):
            self.service.start_thread()
            try:
                self.assertTrue(first_fetch_started.wait(3))
                self.assertTrue(self.service.status()['available'])
                self.service._worker_checkpoint()  # Anfragen aus dem HTTP-Thread dürfen nicht melden.
                watchdog.checkpoint.assert_called_once_with()
                release_fetch.set()
                self.assertTrue(analysis_seen.wait(3))
                self.assertGreater(watchdog.checkpoint.call_count, 1)
            finally:
                release_fetch.set()
                self.service.quit.set()
                self.service.thread.join(5)

    def test_disabled_by_default_and_no_network_while_idle(self):
        self.service.cycle()
        self.assertEqual(self.f.calls, [])
        self.assertFalse(self.service.status()['desiredRunning'])
        self.assertEqual(self.service.status()['closedTrades'], 0)

    def test_wallet_waits_for_open_strategies_and_keeps_same_balance_after_restart(self):
        self.trade()
        before = self.service.status()
        self.assertGreater(before['parallel']['amount'], 0)
        waiting = self.service.command('paper-wallet')
        self.assertEqual(waiting['wallet']['state'], 'waiting')
        self.assertIsNone(waiting['dailyRisk'])
        self.assertEqual(waiting['wallet']['committed'], before['parallel']['amount'])
        self.assertEqual(waiting['books'], before['books'])
        self.assertEqual(self.service.command('paper-wallet')['journalCount'], waiting['journalCount'])
        self.f.now += 5000
        self.f.price = 95
        self.service.cycle()
        active = self.service.status()
        self.assertEqual(active['wallet']['state'], 'active')
        self.assertEqual(active['wallet']['balance'], 1000)
        self.assertEqual(active['wallet']['available'], 1000)
        self.assertEqual(active['settings']['execution']['sharedPaperWalletInitial'], 1000)
        self.assertEqual(active['settings']['risk']['sharedDailyLossFraction'], .02)
        risk = active['dailyRisk']
        self.assertEqual(risk['limit'], 20)
        self.assertGreater(risk['realizedLosses'], 0)
        self.assertEqual(risk['openStopRisk'], 0)
        self.assertAlmostEqual(risk['available'], max(0, 20 - risk['realizedLosses']))
        self.assertGreater(active['closedTrades'], before['closedTrades'])
        self.service.close()
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now)
        self.assertEqual(self.service.status()['wallet'], active['wallet'])
        self.assertEqual(self.service.status()['dailyRisk'], risk)
        self.assertEqual(self.service.status()['closedTrades'], active['closedTrades'])
        self.assertEqual(len([e for e in self.service.journal_page()['events'] if e['type']=='wallet-activated']),1)

    def test_profile_isolation_survives_restart(self):
        path = Path(self.tmp.name) / 'scalping.sqlite3'
        other = A.PaperService(path, fetch=self.f.fetch, clock=lambda: self.f.now, profile='scalping-v1')
        try:
            self.assertEqual(other.status()['profile'], 'scalping-v1')
            other.command('start')
        finally:
            other.close()
        with self.assertRaisesRegex(RuntimeError, 'anderen Profil'):
            A.PaperService(path)
        other = A.PaperService(path, fetch=self.f.fetch, clock=lambda: self.f.now, profile='scalping-v1')
        try:
            self.assertTrue(other.desired)
            self.assertFalse(other.arena['running'])
        finally:
            other.close()
        legacy = Path(self.tmp.name) / 'legacy.sqlite3'
        db = sqlite3.connect(legacy)
        db.execute('CREATE TABLE state (id INTEGER PRIMARY KEY,payload TEXT,desired INTEGER)')
        db.execute('INSERT INTO state VALUES(1,?,0)', (json.dumps(self.service.arena),))
        db.commit(); db.close()
        with self.assertRaisesRegex(RuntimeError, 'anderen Profil'):
            A.PaperService(legacy, profile='scalping-v1')

    def test_scalping_service_executes_filtered_profile(self):
        def fetch(symbol, kind):
            if kind == 'quote':
                return self.f.fetch(symbol, kind)
            rows = []
            for i in range(25):
                c = 102 if self.f.cross and i == 24 else 100
                t = self.f.now - (25-i)*60000
                rows.append([t,c,c+.3,c-.3,c,2 if i == 24 else 1,t+59999])
            return rows
        other = A.PaperService(Path(self.tmp.name)/'profile.sqlite3', fetch=fetch, clock=lambda:self.f.now, profile='scalping-v1')
        try:
            other.command('start'); other.cycle()
            for _ in range(3):
                self.f.now += 15000; other.cycle()
            self.f.now += 15000; self.f.cross = True; self.f.price = 102
            other.cycle()
            positions = [b['position'] for b in other.status()['books'] if b['position']]
            self.assertEqual(len(positions),6)
            self.assertTrue(all(p['maxMinutes']==5 and p['scalping']['profile']=='scalping-v1' for p in positions))
            entries = [e for e in other.journal_page()['events'] if e['type']=='entry']
            self.assertEqual(len(entries),6)
            self.assertTrue(all(e['data']['selection']['policy']=='fewest-closed-trades-per-market-v1' for e in entries))
            self.assertTrue(all(e['data']['position']['scalping']['checks'] for e in entries))
        finally:
            other.close()

    def test_aggressive_profile_executes_and_stays_separate(self):
        def fetch(symbol,kind):
            if kind=='quote': return self.f.fetch(symbol,kind)
            result=[]
            for i in range(25):
                c=102 if self.f.cross and i==24 else 100
                t=self.f.now-(25-i)*60000
                result.append([t,c,c+.3,c-.3,c,.85 if i==24 else 1,t+59999])
            return result
        path=Path(self.tmp.name)/'aggressive.sqlite3'
        other=A.PaperService(path,fetch=fetch,clock=lambda:self.f.now,profile='scalping-aggressiv-v1')
        try:
            other.command('start');other.cycle()
            for _ in range(3): self.f.now+=15000;other.cycle()
            self.f.now+=15000;self.f.cross=True;self.f.price=102;other.cycle()
            positions=[b['position'] for b in other.status()['books'] if b['position']]
            self.assertEqual(len(positions),6)
            self.assertTrue(all(p['maxMinutes']==3 and p['scalping']['profile']=='scalping-aggressiv-v1' for p in positions))
            self.assertEqual(other.status()['parallel']['amount'],600)
        finally: other.close()
        with self.assertRaisesRegex(RuntimeError,'anderen Profil'):
            A.PaperService(path,profile='scalping-v1')

    def test_health_reports_freshness_and_all_filtered_events(self):
        self.service.command('start'); self.service.cycle()
        health = self.service.status()['health']
        self.assertEqual(health['state'], 'recent')
        self.assertEqual(health['markets']['BTCUSDT']['bookRequestedAt'], self.f.now)
        self.assertEqual(health['markets']['BTCUSDT']['signalCandle'], self.f.now-1)
        with self.service.db:
            self.service.db.executemany('INSERT INTO journal(time,type,payload) VALUES(?,?,?)', [(T,'filter','{}')]*300)
        self.f.now += 21000
        health = self.service.status()['health']
        self.assertEqual(health['state'], 'delayed')
        self.assertEqual(health['filteredSignals'], 300)
        self.assertLess(health['markets']['BTCUSDT']['bookRequestedAt'], self.f.now-10000)

    def test_parallelism_persists_and_does_not_close_existing_positions(self):
        self.service.set_parallelism(2)
        self.trade()
        self.assertEqual(self.service.status()['parallel']['openPositions'],2)
        self.service.set_parallelism(1)
        self.assertEqual(self.service.status()['parallel']['openPositions'],2)
        self.assertEqual(self.service.status()['parallel']['freeSlots'],0)
        self.service.close()
        self.service=A.PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now)
        self.assertEqual(self.service.max_positions,1)
        self.assertEqual(self.service.status()['parallel']['openPositions'],2)
        self.f.price=99; self.f.now+=1000; self.service.cycle()
        self.assertEqual(self.service.status()['parallel']['openPositions'],0)
        self.assertEqual(self.service.status()['closedTrades'],2)

    def test_full_paper_start_is_atomic_persistent_and_does_not_fetch(self):
        self.service.set_parallelism(1)
        calls=len(self.f.calls)
        state=self.service.command('full-paper')
        self.assertTrue(state['desiredRunning']);self.assertTrue(state['continuousAnalysis'])
        self.assertFalse(state['running']);self.assertEqual(state['parallel']['maxPositions'],8)
        self.assertTrue(state['settings']['continuousAnalysis'])
        self.assertEqual(len(self.f.calls),calls)
        self.service.close()
        self.service=A.PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now)
        self.assertTrue(self.service.desired);self.assertTrue(self.service.continuous)
        self.assertEqual(self.service.max_positions,8)
        self.assertFalse(self.service.status()['running'])

    def test_full_paper_failure_rolls_back_all_settings(self):
        self.service.set_parallelism(2)
        self.service.last_bars=12345
        before=self.service.status();bars=self.service.last_bars
        self.service.db.execute("CREATE TRIGGER fail_full BEFORE INSERT ON journal BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.service.command('full-paper')
        after=self.service.status()
        for key in ('desiredRunning','continuousAnalysis','settingsHash','settings','parallel'):
            self.assertEqual(after[key],before[key])
        self.assertEqual(self.service.last_bars,bars)
        self.assertEqual(self.service.db.execute('SELECT enabled FROM analysis_settings').fetchone()[0],0)
        self.assertEqual(self.service.db.execute('SELECT max_positions FROM execution_settings').fetchone()[0],2)

    def test_full_paper_preserves_open_positions_and_entry_references(self):
        self.trade()
        positions=[b['position'] for b in self.service.status()['books']]
        self.service.command('full-paper')
        self.assertEqual([b['position'] for b in self.service.status()['books']],positions)
        self.assertTrue(self.service.continuous)

    def test_full_paper_repeated_request_does_not_pause_or_rebase(self):
        self.service.command('full-paper');self.service.cycle()
        before=self.service.status();bars=self.service.last_bars;calls=len(self.f.calls)
        after=self.service.command('full-paper')
        self.assertEqual(after['running'],before['running'])
        self.assertEqual(after['journalCount'],before['journalCount'])
        self.assertEqual(self.service.last_bars,bars);self.assertEqual(len(self.f.calls),calls)

    def test_repeated_start_preserves_running_books_and_processed_candles(self):
        self.trade()
        before=self.service.status();arena=json.dumps(self.service.arena,sort_keys=True)
        bars=self.service.last_bars;calls=list(self.f.calls)
        self.assertTrue(before['running'])
        self.assertGreater(before['parallel']['openPositions'],0)
        for _ in range(3):
            after=self.service.command('start')
            self.assertTrue(after['running'])
            self.assertEqual(after['journalCount'],before['journalCount'])
            self.assertEqual(after['books'],before['books'])
            self.assertEqual(json.dumps(self.service.arena,sort_keys=True),arena)
            self.assertEqual(self.service.last_bars,bars)
            self.assertEqual(self.f.calls,calls)

    def test_repeated_start_keeps_pending_start_and_stop_closures(self):
        self.service.command('start')
        before=self.service.status()
        self.assertFalse(before['running'])
        self.assertEqual(self.service.command('start')['journalCount'],before['journalCount'])
        self.trade()
        self.service.command('stop')
        stopped=self.service.status()
        self.assertGreater(stopped['pendingClosures'],0)
        self.service.command('start')
        pending=self.service.status();arena=json.dumps(self.service.arena,sort_keys=True)
        again=self.service.command('start')
        self.assertEqual(again['journalCount'],pending['journalCount'])
        self.assertEqual(again['pendingClosures'],stopped['pendingClosures'])
        self.assertEqual(json.dumps(self.service.arena,sort_keys=True),arena)
        self.f.now+=1000;self.service.cycle()
        self.assertEqual(self.service.status()['pendingClosures'],0)
        self.assertEqual(self.service.status()['closedTrades'],stopped['pendingClosures'])

    def test_repeated_start_does_not_clear_incident_or_provider_wait(self):
        self.service.command('start');self.service.cycle()
        self.f.fail={('BTCUSDT','quote')};self.f.now+=1000;self.service.cycle()
        self.service.market_data.retry_until=self.f.now+300000
        before=self.service.status();arena=json.dumps(self.service.arena,sort_keys=True)
        self.assertTrue(before['incident']['active'])
        self.assertFalse(before['running'])
        after=self.service.command('start')
        for key in ('journalCount','incident','error','retryUntil','books','running'):
            self.assertEqual(after[key],before[key])
        self.assertEqual(json.dumps(self.service.arena,sort_keys=True),arena)

    def test_start_after_explicit_pause_keeps_accounts_and_resumes(self):
        self.trade();self.service.command('pause')
        accounts=[json.dumps(b['account'],sort_keys=True) for b in self.service.arena['books']]
        before=self.service.status()
        self.assertFalse(before['desiredRunning'])
        resumed=self.service.command('start')
        self.assertTrue(resumed['desiredRunning'])
        self.assertFalse(resumed['running'])
        self.assertGreater(resumed['journalCount'],before['journalCount'])
        self.assertEqual([json.dumps(b['account'],sort_keys=True) for b in self.service.arena['books']],accounts)
        self.f.now+=1000;self.service.cycle()
        self.assertTrue(self.service.status()['running'])
        self.assertEqual([json.dumps(b['account'],sort_keys=True) for b in self.service.arena['books']],accounts)

    def test_full_paper_keeps_risk_profile_amount_and_effective_capacity(self):
        other=A.PaperService(Path(self.tmp.name)/'max-risk.sqlite3',fetch=self.f.fetch,clock=lambda:self.f.now,profile='scalping-risiko-v1')
        try:
            state=other.command('full-paper')
            self.assertEqual(state['profile'],'scalping-risiko-v1')
            self.assertEqual(state['settings']['amount'],300)
            self.assertEqual(state['settings']['limits']['maxPositionsByAmount'],2)
            self.assertFalse(state['settings']['execution']['privateOrders'])
        finally:other.close()

    def test_parallelism_rollback_and_invalid_values(self):
        for value in [0,9,1.5,True,'4']:
            with self.assertRaises(ValueError): self.service.set_parallelism(value)
        self.service.db.execute("CREATE TRIGGER fail_limit BEFORE INSERT ON journal BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.service.set_parallelism(2)
        self.assertEqual(self.service.max_positions,8)
        self.assertEqual(self.service.db.execute('SELECT max_positions FROM execution_settings').fetchone()[0],8)

    def test_continuous_analysis_runs_while_entries_are_off_and_reuses_bars(self):
        other=A.PaperService(Path(self.tmp.name)/'continuous.sqlite3',fetch=self.f.fetch,clock=lambda:self.f.now,continuous=True)
        try:
            other.cycle()
            status=other.status()
            self.assertFalse(status['desiredRunning'])
            self.assertTrue(status['continuousAnalysis'])
            self.assertTrue(status['analysisFresh'])
            self.assertEqual(status['analysisCycles'],1)
            self.assertEqual(len(status['analysis']['books']),8)
            for book in status['books']:
                gate=next(g for g in status['analysis']['books'] if (g['symbol'],g['strategy'])==(book['symbol'],book['strategy']))
                self.assertEqual(gate['seen'],book['seen']);self.assertEqual(gate['trades'],book['trades'])
                self.assertEqual(gate['gate'],'')
            self.assertTrue(all(r['status']=='observed' for r in status['analysis']['reports'].values()))
            calls=len(self.f.calls)
            self.f.now+=5000;other.cycle()
            self.assertEqual(len(self.f.calls)-calls,2)
            self.assertEqual(other.status()['analysisCycles'],2)
            self.assertTrue(all(b['position'] is None for b in other.status()['books']))
            other.command('stop');self.f.now+=1000;other.cycle()
            self.assertFalse(other.desired)
            self.assertGreater(other.status()['analysisCycles'],2)
        finally: other.close()

    def test_continuous_mode_and_analysis_survive_restart_without_fake_freshness(self):
        path=Path(self.tmp.name)/'restart-analysis.sqlite3'
        other=A.PaperService(path,fetch=self.f.fetch,clock=lambda:self.f.now,continuous=True)
        other.cycle();other.close()
        other=A.PaperService(path,fetch=self.f.fetch,clock=lambda:self.f.now)
        try:
            self.assertTrue(other.continuous)
            self.assertEqual(other.status()['analysisCycles'],1)
            self.assertFalse(other.status()['analysisFresh'])
            self.assertFalse(other.desired)
            other.cycle();self.assertTrue(other.status()['analysisFresh'])
            self.f.fail={('BTCUSDT','quote')}
            other.cycle();self.assertFalse(other.status()['analysisFresh'])
        finally:other.close()
        other=A.PaperService(path,fetch=self.f.fetch,clock=lambda:self.f.now,continuous=False)
        try:
            self.assertFalse(other.continuous)
            self.f.fail=set();other.cycle()
            self.assertFalse(other.status()['analysisFresh'])
        finally:other.close()

    def test_analysis_rollback_keeps_counter_and_snapshot(self):
        other=A.PaperService(Path(self.tmp.name)/'analysis-rollback.sqlite3',fetch=self.f.fetch,clock=lambda:self.f.now,continuous=True)
        try:
            other.cycle()
            previous=json.dumps(other.analysis,sort_keys=True)
            other.db.execute("CREATE TRIGGER fail_analysis BEFORE INSERT ON analysis_state BEGIN SELECT RAISE(ABORT,'test'); END")
            with self.assertRaises(sqlite3.IntegrityError):
                other._save(other._engine('scan'))
            self.assertEqual(other.analysis_cycles,1)
            self.assertEqual(json.dumps(other.analysis,sort_keys=True),previous)
            self.assertEqual(other.db.execute('SELECT cycles FROM analysis_state').fetchone()[0],1)
        finally:other.close()

    def test_larger_paper_profile_stays_within_existing_exposure_limits(self):
        def fetch(symbol,kind):
            if kind=='quote':return self.f.fetch(symbol,kind)
            result=[]
            for i in range(25):
                c=102 if self.f.cross and i==24 else 100
                t=self.f.now-(25-i)*60000
                result.append([t,c,c+.3,c-.3,c,.85 if i==24 else 1,t+59999])
            return result
        path=Path(self.tmp.name)/'sizing.sqlite3'
        other=A.PaperService(path,fetch=fetch,clock=lambda:self.f.now,profile='scalping-risiko-v1')
        try:
            other.command('start');other.cycle()
            for _ in range(3):self.f.now+=15000;other.cycle()
            self.f.now+=15000;self.f.cross=True;self.f.price=102;other.cycle()
            status=other.status()
            self.assertEqual(status['parallel']['openPositions'],2)
            self.assertEqual(status['parallel']['amount'],600)
            self.assertEqual(status['parallel']['entryAmount'],300)
            self.assertEqual(status['parallel']['freeEntrySlots'],0)
            self.assertTrue(all(b['position']['amount']==300 for b in status['books'] if b['position']))
        finally:other.close()
        with self.assertRaisesRegex(RuntimeError,'anderen Profil'):
            A.PaperService(path,profile='scalping-aggressiv-v1')

    def test_outage_is_recorded_once_and_recovery_is_durable(self):
        self.service.command('start');self.service.cycle()
        self.f.fail={('BTCUSDT','quote')}
        self.service.cycle();self.service.cycle()
        faults=[e for e in self.service.journal_page()['events'] if e['type']=='fault']
        self.assertEqual(len(faults),1)
        self.assertIn('BTCUSDT',faults[0]['data']['message'])
        self.assertTrue(self.service.status()['incident']['active'])
        self.f.fail=set();self.f.now+=5000;self.service.cycle();self.service.cycle()
        self.assertFalse(self.service.status()['incident']['active'])
        recovered=[e for e in self.service.journal_page()['events'] if e['type']=='recovered']
        self.assertEqual(len(recovered),1)
        self.assertEqual(self.service.status()['error'],'')

    def test_outage_survives_restart_without_duplicate_alarm(self):
        self.service.command('start');self.service.cycle()
        self.f.fail={('BTCUSDT','quote')};self.service.cycle();self.service.close()
        self.service=A.PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now)
        self.assertTrue(self.service.status()['incident']['active'])
        self.assertIn('BTCUSDT',self.service.status()['error'])
        self.service.cycle()
        self.assertEqual(len([e for e in self.service.journal_page()['events'] if e['type']=='fault']),1)

    def test_incident_rollback_does_not_change_memory_or_account(self):
        self.service.command('start');self.service.cycle()
        previous=json.dumps(self.service.arena,sort_keys=True)
        self.service.db.execute("CREATE TRIGGER fail_incident BEFORE INSERT ON journal BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.service._fault('Künstliche Störung')
        self.assertIsNone(self.service.incident)
        self.assertEqual(self.service.error,'')
        self.assertEqual(json.dumps(self.service.arena,sort_keys=True),previous)
        self.assertEqual(self.service.db.execute('SELECT COUNT(*) FROM service_incident').fetchone()[0],0)

    def test_incident_is_not_cleared_by_unknown_analysis(self):
        self.service.command('start');self.service.cycle()
        self.f.fail={('BTCUSDT','quote')};self.service.cycle()
        self.f.fail=set();self.service.command('pause')
        self.service.markets['ETHUSDT']['rows']=[[0]]
        self.service.cycle()
        self.assertTrue(self.service.status()['incident']['active'])
        self.assertFalse(self.service.status()['analysisFresh'])
        self.assertNotEqual(self.service.error,'')
        self.assertFalse(any(e['type']=='recovered' for e in self.service.journal_page()['events']))

    def test_automatic_entries_wait_for_complete_incident_recovery(self):
        self.service.command('start');self.service.cycle()
        self.f.fail={('BTCUSDT','quote')};self.service.cycle();self.f.fail=set()
        original=self.service._engine
        def engine(action,*args,**kwargs):
            result=original(action,*args,**kwargs)
            if action=='scan':result['analysis']['reports']['ETHUSDT']['status']='unknown'
            return result
        self.service._engine=engine
        self.f.now+=5000;self.service.cycle()
        self.assertTrue(self.service.desired)
        self.assertFalse(self.service.arena['running'])
        self.assertTrue(self.service.status()['incident']['active'])
        self.assertTrue(all(b['position'] is None for b in self.service.status()['books']))

    def test_minute_boundary_during_download_does_not_skip_next_refresh(self):
        advanced=False
        def fetch(symbol,kind):
            nonlocal advanced
            if kind=='quote':return self.f.fetch(symbol,kind)
            self.f.calls.append((symbol,kind))
            end=self.f.now//60000*60000
            rows=[[end-(22-i)*60000,100,100,100,100,1,end-(22-i)*60000+59999] for i in range(22)]
            if symbol=='BTCUSDT' and not advanced:
                advanced=True;self.f.now+=200
            return rows
        self.service.fetch=fetch;self.f.now=T+59900
        self.service.command('start');self.service.cycle()
        self.f.now+=5000;self.service.cycle()
        self.assertEqual(self.f.calls.count(('BTCUSDT','bars')),2)
        self.assertEqual(self.service.markets['BTCUSDT']['rows'][-1][6],T+59999)
        self.assertEqual(self.service.status()['closedTrades'],0)

    def test_clock_rollback_cannot_close_positions_before_entry(self):
        self.trade();self.f.now-=1000;self.f.price=99
        self.service.cycle()
        self.assertEqual(self.service.status()['closedTrades'],0)
        self.assertFalse(self.service.arena['running'])
        self.assertIn('Systemuhr',self.service.error)
        self.f.now+=2000;self.service.cycle()
        self.assertEqual(self.service.status()['closedTrades'],6)
        self.assertTrue(all(t['closed']>=t['time'] for b in self.service.arena['books'] for t in b['account']['trades']))

    def test_late_exchange_candle_is_retried_before_next_minute(self):
        first=True
        def fetch(symbol,kind):
            nonlocal first
            if kind=='quote':return self.f.fetch(symbol,kind)
            self.f.calls.append((symbol,kind))
            end=self.f.now//60000*60000
            if symbol=='BTCUSDT' and first:end-=60000;first=False
            return [[end-(22-i)*60000,100,100,100,100,1,end-(22-i)*60000+59999] for i in range(22)]
        self.service.fetch=fetch;self.f.now=T+60010
        self.service.command('start');self.service.cycle()
        self.f.now+=5000;self.service.cycle()
        self.assertEqual(self.f.calls.count(('BTCUSDT','bars')),2)
        self.assertEqual(self.service.markets['BTCUSDT']['rows'][-1][6],T+59999)

    def test_configuration_fingerprint_is_stable_and_trade_entry_is_preserved(self):
        initial=self.service.status()['settingsHash']
        self.trade()
        position=self.service.arena['books'][0]['account']['position']
        self.assertEqual(position['entrySettingsHash'],initial)
        self.service.set_parallelism(1)
        current=self.service.status()['settingsHash']
        self.assertNotEqual(current,initial)
        self.assertEqual(self.service.configuration(initial)['settings']['limits']['maxPositions'],8)
        self.assertEqual(self.service.configuration(current)['settings']['limits']['maxPositions'],1)
        self.f.price=99;self.f.now+=1000;self.service.cycle()
        exits=[e for e in self.service.journal_page()['events'] if e['type']=='exit']
        self.assertTrue(exits)
        self.assertTrue(all(e['data']['entrySettingsHash']==initial and e['data']['settingsHash']==current for e in exits))
        self.service.close();self.service=A.PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now)
        self.assertEqual(self.service.status()['settingsHash'],current)

    def test_configuration_rollback_does_not_archive_uncommitted_settings(self):
        previous=self.service.status()['settingsHash']
        count=self.service.db.execute('SELECT COUNT(*) FROM configurations').fetchone()[0]
        self.service.db.execute("CREATE TRIGGER fail_configuration BEFORE INSERT ON journal BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.service.set_parallelism(2)
        self.assertEqual(self.service.status()['settingsHash'],previous)
        self.assertEqual(self.service.db.execute('SELECT COUNT(*) FROM configurations').fetchone()[0],count)

    def test_legacy_position_is_not_given_an_invented_entry_configuration(self):
        self.trade()
        for book in self.service.arena['books']:
            if book['account']['position']:book['account']['position'].pop('entrySettingsHash',None)
        self.service.command('stop');self.service.cycle()
        exits=[e for e in self.service.journal_page()['events'] if e['type']=='exit']
        self.assertTrue(all(e['data']['entrySettingsHash'] is None for e in exits))

    def test_corrupt_configuration_is_not_silently_served_or_overwritten(self):
        fingerprint=self.service.status()['settingsHash']
        with self.service.db:self.service.db.execute("UPDATE configurations SET payload='{}' WHERE hash=?",(fingerprint,))
        with self.assertRaises(RuntimeError):self.service.configuration(fingerprint)
        with self.assertRaises(RuntimeError):self.service.command('start')
        self.assertFalse(self.service.desired)
        self.assertEqual(self.service.db.execute('SELECT payload FROM configurations WHERE hash=?',(fingerprint,)).fetchone()[0],'{}')

    def test_performance_snapshot_does_not_block_new_exits_or_mix_them_in(self):
        self.trade()
        original=A.performance_report
        def during_read(events,expected,*args):
            failures=[]
            def close_positions():
                try:self.service.command('stop');self.service.cycle()
                except Exception as error:failures.append(error)
            worker=threading.Thread(target=close_positions,daemon=True);worker.start();worker.join(timeout=8)
            self.assertFalse(worker.is_alive(),'Bericht darf Positionsschutz nicht sperren')
            self.assertEqual(failures,[])
            return original(events,expected,*args)
        with patch.object(A,'performance_report',side_effect=during_read):report=self.service.performance()
        self.assertTrue(report['complete'])
        self.assertEqual(report['summary']['count'],0)
        self.assertEqual(self.service.status()['closedTrades'],6)
        fresh=self.service.performance()
        self.assertTrue(fresh['complete']);self.assertEqual(fresh['summary']['count'],6)
        self.assertLess(fresh['summary']['closedNet'],0)

    def test_performance_detects_missing_journal_exit(self):
        self.trade();self.service.command('stop');self.service.cycle()
        with self.service.db:self.service.db.execute("DELETE FROM journal WHERE id=(SELECT MIN(id) FROM journal WHERE type='exit')")
        report=self.service.performance()
        self.assertFalse(report['complete']);self.assertIsNone(report['summary']['closedNet'])

    def test_performance_flags_cash_that_disagrees_with_journal(self):
        self.trade();self.service.command('stop');self.service.cycle()
        row=self.service.db.execute('SELECT payload FROM state').fetchone()[0]
        state=json.loads(row);state['books'][0]['account']['cash']+=10
        with self.service.db:self.service.db.execute('UPDATE state SET payload=?',(json.dumps(state),))
        report=self.service.performance()
        self.assertFalse(report['complete']);self.assertIsNone(report['summary']['closedNet'])
        self.assertFalse(report['limits']['stateCashReconciled'])

    def test_single_owner(self):
        with self.assertRaisesRegex(RuntimeError, 'bereits'):
            A.PaperService(self.path)

    def test_new_candle_entries_and_no_duplicates(self):
        self.trade()
        self.assertEqual(sum(bool(b['position']) for b in self.service.status()['books']), 6)
        self.service.cycle()
        self.assertEqual(self.service.db.execute("SELECT COUNT(*) FROM journal WHERE type='entry'").fetchone()[0], 6)
        rows = self.service.journal_page()['events']
        self.assertTrue(all(e['data']['position']['quantity'] > 0 for e in rows if e['type'] == 'entry'))

    def test_pause_protects_even_if_other_market_and_candles_fail(self):
        self.trade(); self.service.command('pause')
        self.f.fail = {('ETHUSDT', 'quote'), ('BTCUSDT', 'bars')}
        self.f.price = 99; self.f.now += 5000
        self.service.cycle()
        btc = [b for b in self.service.status()['books'] if b['symbol'] == 'BTCUSDT']
        self.assertTrue(all(b['position'] is None for b in btc))
        self.assertEqual(sum(b['trades'] for b in btc), 3)
        exits = [e for e in self.service.journal_page()['events'] if e['type'] == 'exit']
        self.assertEqual(len(exits), 3)
        self.assertTrue(all(e['data']['trade']['fees'] > 0 for e in exits))

    def test_stop_survives_restart_and_waits_for_fresh_quote(self):
        self.trade(); self.service.command('stop'); self.service.close()
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now)
        self.assertFalse(self.service.status()['desiredRunning'])
        self.assertEqual(sum(bool(b['position']) for b in self.service.status()['books']), 6)
        self.service.cycle()
        self.assertTrue(all(b['position'] is None for b in self.service.status()['books']))
        self.assertEqual(self.service.status()['closedTrades'], 6)

    def test_restart_resumes_intent_but_does_not_backfill_signal(self):
        self.service.command('start'); self.service.cycle(); self.service.close()
        self.f.now += 60000; self.f.cross = True
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now)
        self.assertTrue(self.service.status()['desiredRunning'])
        self.assertFalse(self.service.status()['running'])
        self.service.cycle()
        self.assertTrue(self.service.status()['running'])
        self.assertTrue(all(b['position'] is None for b in self.service.status()['books']))

    def test_sleep_gap_skips_new_signal(self):
        self.service.command('start'); self.service.cycle()
        self.f.now += 60000; self.f.cross = True
        self.service.cycle()
        self.assertTrue(all(b['position'] is None for b in self.service.status()['books']))

    def test_open_trade_net_is_separate_from_account_history(self):
        self.trade()
        status = self.service.status()
        for book in status['books']:
            self.assertAlmostEqual(book['net'], book['closedNet'] + book['openNet'])
            if book['position']:
                self.assertIsNotNone(book['quote'])
                self.assertLess(book['openNet'], 0)
                self.assertAlmostEqual(book['closedNet'], 0)
        # Frühere Abschlüsse dürfen nicht zum aktuellen Positionsgewinn werden.
        with self.service.lock:
            book = self.service.arena['books'][0]
            book['account']['cash'] += 12
        updated = self.service.status()['books'][0]
        self.assertAlmostEqual(updated['closedNet'], 12)
        self.assertAlmostEqual(updated['net'], updated['openNet'] + 12)
        self.f.now += 11000
        stale = self.service.status()['books'][0]
        self.assertIsNone(stale['quote'])
        self.assertIsNone(stale['openNet'])
        self.assertAlmostEqual(stale['closedNet'], 12)

    def test_stale_valuation_is_unknown(self):
        self.trade(); self.f.now += 11000
        self.assertIsNone(self.service.status()['net'])
        self.assertTrue(any(b['net'] is None for b in self.service.status()['books']))

    def test_background_thread_protects_without_browser(self):
        self.trade(); self.service.command('pause')
        self.f.price = 99; self.f.now += 1000
        self.service.start_thread()
        deadline = time.monotonic() + 4
        while time.monotonic() < deadline:
            if self.service.status()['closedTrades'] == 6:
                break
            time.sleep(.02)
        self.assertEqual(self.service.status()['closedTrades'], 6)
        self.assertTrue(all(b['position'] is None for b in self.service.status()['books']))

    def test_stale_quote_never_closes_or_opens(self):
        self.trade(); self.service.command('stop')
        self.f.now += 11000
        original = self.service.fetch
        self.service.fetch = lambda s, k: {**original(s, k), 'bookRequestedAt': self.f.now - 11000} if k == 'quote' else original(s, k)
        self.service.cycle()
        self.assertEqual(self.service.status()['closedTrades'], 0)
        self.assertEqual(sum(bool(b['position']) for b in self.service.status()['books']), 6)
        self.assertIsNone(self.service.status()['net'])

    def test_invalid_bars_cannot_enter(self):
        self.service.command('start'); self.service.cycle()
        self.f.now += 5000
        self.service.last_bars = None
        original = self.service.fetch
        self.service.fetch = lambda s, k: [[0]] if k == 'bars' else original(s, k)
        with self.assertRaises(RuntimeError):
            self.service.cycle()
        self.assertTrue(all(b['position'] is None for b in self.service.status()['books']))

    def test_atomic_rollback_on_failed_journal_write(self):
        before = json.dumps(self.service.arena, sort_keys=True)
        self.service.db.execute("CREATE TRIGGER fail_journal BEFORE INSERT ON journal BEGIN SELECT RAISE(ABORT,'test'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.service.command('start')
        self.assertFalse(self.service.desired)
        self.assertEqual(before, json.dumps(self.service.arena, sort_keys=True))
        self.assertEqual(self.service.db.execute('SELECT desired FROM state').fetchone()[0], 0)

    def test_complete_journal_pagination(self):
        with self.service.db:
            self.service.db.executemany('INSERT INTO journal(time,type,payload) VALUES(?,?,?)', [(T, 'test', '{}')]*600)
        first = self.service.journal_page()
        second = self.service.journal_page(first['nextAfter'])
        self.assertEqual(len(first['events']), 500)
        self.assertEqual(len(first['events']) + len(second['events']), 601)
        self.assertLess(first['events'][-1]['id'], second['events'][0]['id'])

    def test_retry_deadline_survives_restart(self):
        self.service.market_data.retry_until = self.f.now + 300000
        self.service.command('pause'); self.service.close()
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now)
        self.assertEqual(self.service.market_data.retry_until, self.f.now + 300000)

    def test_corrupt_state_is_not_reset(self):
        self.service.close()
        db = sqlite3.connect(self.path); db.execute("UPDATE state SET payload='{}'"); db.commit(); db.close()
        with self.assertRaises(RuntimeError):
            A.PaperService(self.path)
        # Wiederherstellung nur für tearDown; kein stiller produktiver Reset.
        db = sqlite3.connect(self.path); db.execute('DELETE FROM state'); db.commit(); db.close()
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now)


class HoldServiceTests(ServiceFixture):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'paper.sqlite3'
        self.f = Fixture()
        self.reopen()

    def reopen(self):
        self.service = A.PaperService(self.path, fetch=self.f.fetch, clock=lambda: self.f.now,
                                      profile='scalping-aggressiv-v1')

    def test_enabled_position_opens_with_fresh_quote_and_survives_pause_and_restart(self):
        self.service.command('hold-enable')
        self.service.cycle()
        self.assertEqual(self.f.calls, [])
        self.assertEqual(self.service.status()['dauerposition']['state'], 'waiting')
        self.service.command('start')
        self.service.cycle()
        status = self.service.status()
        first = status['dauerposition']
        self.assertEqual(first['state'], 'open')
        self.assertEqual(first['amount'], 100)
        self.assertLess(first['openNet'], 0)
        self.assertEqual(status['parallel']['openPositions'], 0)
        self.assertEqual(status['closedTrades'], 0)
        self.service.command('pause')
        self.service.close()
        self.reopen()
        self.assertFalse(self.service.status()['desiredRunning'])
        self.assertIsNone(self.service.status()['dauerposition']['openNet'])
        self.f.now += 5000
        self.f.price = 102
        self.service.cycle()
        resumed = self.service.status()['dauerposition']
        self.assertEqual(resumed['entryAt'], first['entryAt'])
        self.assertEqual(resumed['state'], 'open')
        self.assertGreater(resumed['openNet'], 0)

    def test_global_stop_queues_hold_exit_until_next_good_quote_without_reopening(self):
        self.service.command('hold-enable')
        self.service.command('start')
        self.service.cycle()
        pending = self.service.command('stop')
        self.assertEqual(pending['dauerposition']['state'], 'closing')
        self.assertFalse(pending['dauerposition']['enabled'])
        self.f.fail.add(('BTCUSDT', 'quote'))
        self.f.now += 5000
        self.service.cycle()
        self.assertEqual(self.service.status()['dauerposition']['state'], 'closing')
        self.f.fail.clear()
        self.f.now += 5000
        self.service.cycle()
        hold = self.service.status()['dauerposition']
        self.assertEqual(hold['state'], 'off')
        self.assertEqual(hold['closedTrades'], 1)
        self.service.command('start')
        self.f.now += 5000
        self.service.cycle()
        self.assertEqual(self.service.status()['dauerposition']['state'], 'off')


    def test_take_profit_waits_during_pause_then_closes_and_reenters_at_new_quote(self):
        self.service.command('hold-enable')
        self.service.command('start')
        self.service.cycle()
        before = self.service.status()['dauerposition']
        self.assertTrue(before['hasPosition'])
        self.assertTrue(self.service.command('hold-profit-on')['dauerposition']['takeProfitEnabled'])
        self.service.command('pause')
        self.f.price = 101
        self.f.now += 5000
        self.service.cycle()
        self.assertEqual(self.service.status()['dauerposition']['closedTrades'], 0)
        self.service.command('start')
        self.f.now += 5000
        self.service.cycle()
        booked = self.service.status()['dauerposition']
        self.assertFalse(booked['hasPosition'])
        self.assertGreaterEqual(booked['closedNet'], 0.25)
        self.assertEqual(booked['lastExitReason'], 'take-profit')
        self.f.now += 5000
        self.service.cycle()
        reopened = self.service.status()['dauerposition']
        self.assertTrue(reopened['hasPosition'])
        self.assertEqual(reopened['amount'], 100)
        self.assertGreater(reopened['entryAt'], before['entryAt'])
        self.assertEqual(reopened['closedNet'], booked['closedNet'])


class HttpTests(ServiceFixture):
    def request(self, method, route, body=None, extra=None):
        headers = {'Origin': self.origin, 'X-Autobot-Token': S.Seite.control_token, 'Content-Type': 'application/json'}
        headers.update(extra or {})
        conn = HTTPConnection('127.0.0.1', self.http.server_port, timeout=3)
        conn.request(method, route, body, headers)
        response = conn.getresponse(); data = response.read(); code = response.status; conn.close()
        return code, data

    def setUp(self):
        super().setUp()
        self.old = S.Seite.autobot
        S.Seite.autobot = self.service
        self.http = ThreadingHTTPServer(('127.0.0.1', 0), S.Seite)
        self.origin = 'http://127.0.0.1:' + str(self.http.server_port)
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True); self.thread.start()

    def tearDown(self):
        self.http.shutdown(); self.http.server_close(); self.thread.join()
        S.Seite.autobot = self.old
        super().tearDown()

    def test_binance_read_local_only_and_no_order_route(self):
        code,data=self.request('GET','/api/binance/account')
        self.assertEqual(code,200)
        self.assertFalse(json.loads(data)['available'])
        self.assertFalse(json.loads(data)['ordersEnabled'])
        for headers in ({'Origin':'https://other.invalid'},{'Sec-Fetch-Site':'cross-site'},{'Host':'other.invalid'}):
            self.assertEqual(self.request('GET','/api/binance/account',extra=headers)[0],403)
        self.assertEqual(self.request('POST','/api/binance/order','{}')[0],404)
        conn=HTTPConnection('127.0.0.1',self.http.server_port)
        conn.request('GET','/api/binance/account')
        response=conn.getresponse();response.read()
        self.assertEqual(response.getheader('Cache-Control'),'no-store');conn.close()

    def test_t4_setup_is_local_and_never_connected(self):
        code,data=self.request('GET','/api/plus500/setup')
        self.assertEqual(code,200);state=json.loads(data)
        self.assertFalse(state['connected']);self.assertFalse(state['ordersEnabled'])
        self.assertIsInstance(state['schemaReady'],bool);self.assertEqual(state['environment'],'simulator')
        self.assertFalse(state['certified'])
        self.assertIsInstance(state['offlineReaderReady'],bool)
        reader=next(check for check in state['checks'] if check['id']=='reader')
        self.assertEqual(reader['state'],'ok' if state['offlineReaderReady'] else 'missing')
        self.assertEqual(self.request('GET','/api/plus500/setup',extra={'Origin':'https://other.invalid'})[0],403)
        self.assertEqual(self.request('GET','/api/plus500/setup',extra={'Sec-Fetch-Site':'cross-site'})[0],403)
        self.assertEqual(self.request('POST','/api/plus500/order','{}')[0],404)

    def test_http_full_paper_start_and_payload_validation(self):
        self.service.set_parallelism(1)
        code,raw=self.request('POST','/api/autobot/control','{"action":"full-paper"}')
        state=json.loads(raw);self.assertEqual(code,200)
        self.assertTrue(state['desiredRunning']);self.assertTrue(state['continuousAnalysis'])
        self.assertEqual(state['parallel']['maxPositions'],8);self.assertTrue(state['paperOnly'])
        self.assertEqual(self.request('POST','/api/autobot/control','{"action":"full-paper","amount":9999}')[0],400)

    def test_http_hold_control_uses_existing_local_token_and_requires_paper_profile(self):
        path = Path(self.tmp.name) / 'hold.sqlite3'
        self.assertEqual(self.request('POST', '/api/autobot/control', '{"action":"hold-enable"}')[0], 503)
        hold_service = A.PaperService(path, fetch=self.f.fetch, clock=lambda: self.f.now,
                                      profile='scalping-aggressiv-v1')
        self.addCleanup(hold_service.close)
        S.Seite.autobot = hold_service
        request = '{"action":"hold-enable"}'
        self.assertEqual(self.request('POST', '/api/autobot/control', request, extra={'X-Autobot-Token':'bad'})[0],403)
        code, raw = self.request('POST', '/api/autobot/control', request)
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(raw)['dauerposition']['state'], 'waiting')

    def test_http_control_and_journal(self):
        self.assertEqual(self.request('POST', '/api/autobot/control', '{"action":"start"}')[0], 200)
        self.assertTrue(self.service.desired)
        code, data = self.request('GET', '/api/autobot')
        self.assertEqual(code, 200); self.assertTrue(json.loads(data)['paperOnly'])
        self.assertEqual(self.request('GET', '/api/autobot/journal?after=0')[0], 200)
        self.assertEqual(self.request('GET', '/api/autobot/journal?after=-1')[0], 400)

    def test_http_parallelism_validation_and_persistence(self):
        self.assertEqual(self.request('POST','/api/autobot/control','{"action":"parallel","maxPositions":4}')[0],200)
        self.assertEqual(self.service.max_positions,4)
        self.assertFalse(self.service.desired)
        for value in [0,9,True,'4',1.5]:
            self.assertEqual(self.request('POST','/api/autobot/control',json.dumps({'action':'parallel','maxPositions':value}))[0],400)

    def test_market_catalog_is_local_and_never_enables_real_orders(self):
        code,data=self.request('GET','/api/markets/catalog')
        self.assertEqual(code,200);catalog=json.loads(data)
        self.assertEqual(len(catalog['items']),31)
        self.assertTrue(all(not i['ordersEnabled'] for i in catalog['items']))
        self.assertEqual(self.request('GET','/api/markets/catalog',extra={'Origin':'https://other.invalid'})[0],403)

    def test_http_trade_pages_and_invalid_queries(self):
        code,data=self.request('GET','/api/autobot/trades')
        self.assertEqual(code,200);self.assertEqual(json.loads(data)['items'],[])
        for query in ('?before=-1','?through=99999999','?before=','?before=1&before=2','?extra=1'):
            self.assertEqual(self.request('GET','/api/autobot/trades'+query)[0],400)
        self.assertEqual(self.request('GET','/api/autobot/trades',extra={'Origin':'https://other.invalid'})[0],403)

    def test_http_performance_snapshot(self):
        code,data=self.request('GET','/api/autobot/performance')
        self.assertEqual(code,200);self.assertTrue(json.loads(data)['complete'])
        self.assertEqual(self.request('GET','/api/autobot/performance?limit=1')[0],404)
        self.assertEqual(self.request('GET','/api/autobot/performance',extra={'Origin':'https://other.example'})[0],403)

    def test_http_configuration_lookup(self):
        fingerprint=self.service.status()['settingsHash']
        code,raw=self.request('GET','/api/autobot/configuration?hash='+fingerprint)
        self.assertEqual(code,200)
        self.assertEqual(json.loads(raw)['settingsHash'],fingerprint)
        self.assertEqual(self.request('GET','/api/autobot/configuration?hash=bad')[0],400)
        self.assertEqual(self.request('GET','/api/autobot/configuration?hash='+'f'*64)[0],404)
        self.assertEqual(self.request('GET','/api/autobot/configuration?hash='+fingerprint,extra={'Origin':'https://other.example'})[0],403)
        with self.service.db:self.service.db.execute("UPDATE configurations SET payload='{}' WHERE hash=?",(fingerprint,))
        self.assertEqual(self.request('GET','/api/autobot/configuration?hash='+fingerprint)[0],503)

    def test_http_cross_site_host_token_and_payload_rejected(self):
        for headers in [{'Origin': 'https://other.example'}, {'Host': 'attacker.example'}, {'X-Autobot-Token': 'wrong'}, {'Sec-Fetch-Site': 'cross-site'}]:
            self.assertEqual(self.request('POST', '/api/autobot/control', '{"action":"start"}', headers)[0], 403)
        self.assertEqual(self.request('GET', '/api/autobot', extra={'Origin': 'https://other.example'})[0], 403)
        self.assertEqual(self.request('POST', '/api/autobot/control', '{"action":"live"}')[0], 400)
        self.assertFalse(self.service.desired)


class MarketTests(unittest.TestCase):
    def test_missing_node_is_explained_without_creating_database(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(A.shutil, 'which', return_value=None):
            path = Path(folder) / 'new.sqlite3'
            with self.assertRaisesRegex(RuntimeError, 'Node.js'):
                A.PaperService(path)
            self.assertFalse(path.exists())

    def test_invalid_retry_after_uses_five_minute_fallback(self):
        for value in ['-1','NaN','-Infinity','Infinity','1e99','ungültig']:
            headers=Message();headers['Retry-After']=value
            error=urllib.error.HTTPError('https://data-api.binance.vision',429,'',headers,io.BytesIO())
            data=A.MarketData()
            with patch.object(A,'ms',return_value=T),patch.object(A.urllib.request,'urlopen',side_effect=error):
                with self.assertRaises(RuntimeError):data.get('BTCUSDT','quote')
            self.assertEqual(data.retry_until,T+300000,msg=value)

    def test_rate_limit_respected_without_second_network_call(self):
        headers = Message(); headers['Retry-After'] = '120'
        error = urllib.error.HTTPError('https://data-api.binance.vision', 429, '', headers, io.BytesIO())
        data = A.MarketData()
        with patch.object(A.urllib.request, 'urlopen', side_effect=error) as request:
            with self.assertRaises(RuntimeError): data.get('BTCUSDT', 'quote')
            with self.assertRaises(RuntimeError): data.get('ETHUSDT', 'quote')
            self.assertEqual(request.call_count, 1)
        self.assertGreater(data.retry_until, A.ms() + 100000)


if __name__ == '__main__':
    unittest.main()
