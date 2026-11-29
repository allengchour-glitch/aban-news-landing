"""Papierworker-Lebenszyklus; künstliche Fehler und Loopback, keine Börsenabfragen."""
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from types import SimpleNamespace
import threading
import unittest
from unittest.mock import Mock,patch

import daytrading_autobot as A
import daytrading_start as S


class FakeServer:
    def __init__(self):
        self.server_port=8781
        self.closed=False
        self.served=False
        self.service_actions=lambda:None
        self.shutdown=Mock()
        self.before_poll=lambda:None

    def __enter__(self):return self

    def __exit__(self,*args):self.closed=True

    def serve_forever(self):
        self.served=True
        self.before_poll()
        self.service_actions()


class WorkerCheckTests(unittest.TestCase):
    def start_worker(self, cycle, fault):
        # Echter Schleifencode ohne Konstruktor: keine Datenbank, Node- oder Netzverbindung.
        service = A.PaperService.__new__(A.PaperService)
        service.quit = threading.Event()
        service.error = ''
        service.cycle = cycle
        service._fault = fault
        watchdog = patch.object(A.SystemdWatchdog, 'from_environment', return_value=None)
        watchdog.start()
        self.addCleanup(watchdog.stop)
        service.start_thread()
        self.addCleanup(service.thread.join, 2)
        self.addCleanup(service.quit.set)
        return service

    def test_explicit_read_only_view_without_service_is_allowed(self):
        self.assertIsNone(S.check_paper_worker(None))

    def test_missing_or_dead_worker_fails_with_fixed_message(self):
        messages=[]
        for thread in (None,Mock(is_alive=Mock(return_value=False))):
            service=SimpleNamespace(thread=thread,error='synthetischer-geheimer-Rohfehler')
            with self.subTest(thread=thread),self.assertRaises(RuntimeError) as error:
                S.check_paper_worker(service)
            messages.append(str(error.exception))
            self.assertNotIn(service.error,str(error.exception))
        self.assertEqual(messages[0],messages[1])
        self.assertTrue(messages[0])

    def test_live_worker_with_pause_stop_wait_or_old_signal_is_not_restarted(self):
        for state in (
            {'desiredRunning':False,'running':False},
            {'desiredRunning':False,'running':False,'pendingClosures':2},
            {'desiredRunning':True,'running':False,'retryUntil':9999999999999},
            {'desiredRunning':True,'running':True,'lastTick':1,'analysisFresh':False},
        ):
            service=SimpleNamespace(thread=Mock(is_alive=Mock(return_value=True)),
                                    status=Mock(return_value=state),command=Mock(),start_thread=Mock(),close=Mock())
            with self.subTest(state=state):self.assertIsNone(S.check_paper_worker(service))
            service.status.assert_not_called();service.command.assert_not_called()
            service.start_thread.assert_not_called();service.close.assert_not_called()

    def test_real_worker_stops_after_cycle_and_fault_storage_both_fail(self):
        service = self.start_worker(Mock(side_effect=OSError('synthetic-cycle-failure')),
                                    Mock(side_effect=OSError('synthetic-storage-failure')))
        service.thread.join(timeout=2)
        self.assertFalse(service.thread.is_alive())
        self.assertTrue(service.quit.is_set())
        service.cycle.assert_called_once();service._fault.assert_called_once()
        self.assertNotIn('synthetic-cycle-failure',service.error)
        self.assertNotIn('synthetic-storage-failure',service.error)
        with self.assertRaises(RuntimeError):S.check_paper_worker(service)

    def test_recoverable_cycle_failure_keeps_worker_and_supervisor_alive(self):
        fault_saved=threading.Event()
        service = self.start_worker(Mock(side_effect=OSError('synthetic-provider-outage')),
                                    Mock(side_effect=lambda _:fault_saved.set()))
        try:
            self.assertTrue(fault_saved.wait(2))
            self.assertFalse(service.quit.is_set())
            self.assertTrue(service.thread.is_alive())
            self.assertIsNone(S.check_paper_worker(service))
        finally:
            service.quit.set();service.thread.join(timeout=2)

    def test_real_http_loop_exits_on_dead_worker_without_shutdown_deadlock(self):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args):pass
        service=SimpleNamespace(thread=Mock(is_alive=Mock(return_value=True)))
        failures=[];first_check=threading.Event()
        with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
            def actions():
                first_check.set()
                S.check_paper_worker(service)
            server.service_actions=actions
            def serve():
                try:server.serve_forever(poll_interval=.01)
                except RuntimeError as error:failures.append(error)
            runner=threading.Thread(target=serve,daemon=True)
            runner.start()
            try:
                self.assertTrue(first_check.wait(2))
                self.assertTrue(runner.is_alive())
                service.thread.is_alive.return_value=False
                runner.join(timeout=2)
                self.assertFalse(runner.is_alive(),'HTTP-Schleife hängt nach Worker-Ende.')
                self.assertEqual(len(failures),1)
            finally:
                # Nur der Test ruft von außen shutdown, falls eine Regression den Thread hängen lässt.
                if runner.is_alive():server.shutdown();runner.join(timeout=2)


class MainLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.stack=ExitStack();self.addCleanup(self.stack.close)
        for name in ('autobot','autobot_error','market_scan_error','binance_read','context_sources','observation_sources'):
            self.stack.enter_context(patch.object(S.Seite,name,getattr(S.Seite,name,None),create=True))
        self.server=FakeServer()
        self.stack.enter_context(patch.object(S,'ThreadingHTTPServer',return_value=self.server))
        self.stack.enter_context(patch.object(S,'BinanceRead'))
        self.stack.enter_context(patch.object(S,'ContextSources'))
        self.stack.enter_context(patch.object(S,'ObservationSources'))
        self.printed=self.stack.enter_context(patch('builtins.print'))
        self.browser=self.stack.enter_context(patch.object(S.webbrowser,'open'))
        self.service=SimpleNamespace(thread=Mock(is_alive=Mock(return_value=True)),
                                     start_thread=Mock(),close=Mock(),command=Mock())
        self.constructor=self.stack.enter_context(patch.object(S,'PaperService',return_value=self.service))

    def run_main(self,*args):
        with patch('sys.argv',['daytrading_start.py','--ohne-umfeldquellen',*args]):return S.main()

    def test_dead_worker_error_propagates_and_main_closes_once(self):
        self.server.before_poll=lambda:setattr(self.service.thread.is_alive,'return_value',False)
        with self.assertRaises(RuntimeError):self.run_main('--kein-browser')
        self.assertTrue(self.server.served);self.assertTrue(self.server.closed)
        self.service.start_thread.assert_called_once();self.service.close.assert_called_once()
        self.server.shutdown.assert_not_called();self.browser.assert_not_called()

    def test_live_worker_monitor_does_not_issue_start_commands(self):
        self.run_main('--kein-browser')
        self.assertTrue(self.server.served);self.assertTrue(self.server.closed)
        self.service.thread.is_alive.assert_called()
        self.service.command.assert_not_called();self.service.start_thread.assert_called_once()
        self.service.close.assert_called_once();self.server.shutdown.assert_not_called()

    def test_headless_constructor_failure_is_fatal_without_serving_read_only(self):
        self.constructor.side_effect=RuntimeError('synthetischer-privater-Initialisierungsfehler')
        with self.assertRaises(RuntimeError) as error:self.run_main('--kein-browser')
        self.assertNotIn('synthetischer-privater',str(error.exception))
        self.assertFalse(self.server.served);self.assertTrue(self.server.closed)
        self.service.close.assert_not_called();self.assertIsNone(S.Seite.autobot)

    def test_headless_thread_start_failure_closes_constructed_service(self):
        self.service.start_thread.side_effect=OSError('synthetic-thread-start')
        with self.assertRaises(RuntimeError) as error:self.run_main('--kein-browser')
        self.assertNotIn('synthetic-thread-start',str(error.exception))
        self.service.close.assert_called_once();self.assertFalse(self.server.served)
        self.assertTrue(self.server.closed);self.assertIsNone(S.Seite.autobot)

    def test_explicit_headless_read_only_view_remains_available(self):
        self.run_main('--kein-browser','--ohne-autobot')
        self.constructor.assert_not_called();self.assertTrue(self.server.served)
        self.assertTrue(self.server.closed);self.browser.assert_not_called()
        self.service.close.assert_not_called();self.server.shutdown.assert_not_called()

    def test_interactive_initialization_failure_keeps_existing_read_only_fallback(self):
        self.constructor.side_effect=RuntimeError('synthetische Initialisierung nicht verfügbar')
        self.run_main()
        self.assertTrue(self.server.served);self.assertTrue(self.server.closed)
        self.assertIsNone(S.Seite.autobot);self.browser.assert_called_once()
        self.service.close.assert_not_called()


if __name__=='__main__':unittest.main()
