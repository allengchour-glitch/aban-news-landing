"""Offline-Prüfung des Mehrfach-Starters; keine Börsenanfragen."""
import copy
import io
import json
import unittest
import subprocess
import sys
from pathlib import Path
import urllib.error
from unittest.mock import Mock, patch

import daytrading_mehr_trades as starter


def status():
    return {'available': True, 'paperOnly': True, 'profile': starter.PROFILE,
            'controlToken': 'test-token', 'desiredRunning': True, 'continuousAnalysis':True,'parallel':{'maxPositions':8},
            'settings': {'format': 'aban-paper-settings', 'profile': starter.PROFILE,
                         'paperOnly': True, 'continuousAnalysis':True, 'amount': 100, 'execution': {'privateOrders': False},
                         'limits': {'maxPositions': 8}}}


class StarterTest(unittest.TestCase):
    def service_status(self, maximum=True):
        data = status()
        data.update(controlToken='x' * 43, running=maximum,
                    desiredRunning=maximum, continuousAnalysis=maximum)
        count = 8 if maximum else 3
        data['settings'].update(continuousAnalysis=maximum, markets=['BTCUSDT', 'ETHUSDT', 'SHIBUSDT'],
                                costs={'feePerSide': .0005}, risk={'dailyRealizedLossFraction': .02})
        data['settings']['limits'] = {'maxPositions': count, 'maxPositionsByAmount': count,
                                      'maxAmount': 800, 'maxStopRisk': 12}
        data['parallel'] = {'maxPositions': count, 'entryAmount': 100, 'maxAmount': 800, 'maxStopRisk': 12}
        return data

    def test_service_only_changes_once_then_reads_back_without_browser_or_process(self):
        initial, final = self.service_status(False), self.service_status()
        before = copy.deepcopy(initial)
        final['privateDiagnostic'] = 'PRIVATE_SECRET'
        with patch.object(starter, 'request', side_effect=[initial, final, final]) as request, \
                patch.object(starter.subprocess, 'run') as spawn, patch.object(starter.webbrowser, 'open') as browser, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--nur-dienst']), 0)
        self.assertEqual(request.call_count, 3)
        self.assertEqual(request.call_args_list[1].args[1], {'action': 'full-paper'})
        self.assertEqual(len(request.call_args_list[2].args), 1)
        result = json.loads(output.getvalue())
        self.assertTrue(result['changed']); self.assertTrue(result['desiredRunning'])
        self.assertEqual((result['amount'], result['maxPositions'], result['maxAmount'], result['maxStopRisk']),
                         (100, 8, 800, 12))
        self.assertEqual(result['markets'], initial['settings']['markets'])
        self.assertEqual(initial, before)
        self.assertNotIn('PRIVATE', output.getvalue()); self.assertNotIn('x' * 43, output.getvalue())
        self.assertLess(len(output.getvalue()), 1024)
        spawn.assert_not_called(); browser.assert_not_called()

    def test_wallet_accepts_waiting_then_active_and_reads_known_wallet_without_reset(self):
        initial = self.service_status()
        initial['wallet'] = None
        waiting = copy.deepcopy(initial)
        waiting['parallel']['amount'] = 100
        waiting['wallet'] = dict(state='waiting', initialCapital=1000, activatedAt=None,
                                 balance=None, committed=100, available=None, realizedNet=None)
        active = copy.deepcopy(initial)
        active['settings']['execution']['sharedPaperWalletInitial'] = 1000
        active['parallel']['amount'] = 100
        active['wallet'] = dict(state='active', initialCapital=1000, activatedAt=1800000000000,
                                balance=980, committed=100, available=879.95, realizedNet=-20)
        with patch.object(starter, 'request', side_effect=[initial, waiting, active]) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--papierkonto']), 0)
        self.assertEqual(request.call_args_list[1].args[1], {'action': 'paper-wallet'})
        self.assertEqual(json.loads(output.getvalue())['wallet'], active['wallet'])
        self.assertTrue(json.loads(output.getvalue())['changed'])
        with patch.object(starter, 'request', return_value=active) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--papierkonto']), 0)
        self.assertTrue(all(len(call.args) == 1 for call in request.call_args_list))
        self.assertFalse(json.loads(output.getvalue())['changed'])

    def test_wallet_refuses_unsupported_service_before_post(self):
        with patch.object(starter, 'request', return_value=self.service_status()) as request, \
                patch.object(starter.subprocess, 'run') as spawn, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--papierkonto']),1)
        request.assert_called_once()
        spawn.assert_not_called()
        self.assertEqual(json.loads(output.getvalue())['error'],'PAPIERKONTO_NICHT_BESTAETIGT')

    def test_service_only_already_maximum_never_posts_and_does_not_need_a_token(self):
        data = self.service_status(); data.pop('controlToken'); data['running'] = False
        with patch.object(starter, 'request', return_value=data) as request, \
                patch.object(starter.subprocess, 'run') as spawn, patch.object(starter.webbrowser, 'open') as browser, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.run(nur_dienst=True), 0)
        self.assertEqual(request.call_count, 2)
        self.assertTrue(all(len(call.args) == 1 for call in request.call_args_list))
        self.assertFalse(json.loads(output.getvalue())['changed'])
        self.assertFalse(json.loads(output.getvalue())['running'], 'Startwunsch ist kein behaupteter Ausführungslauf.')
        spawn.assert_not_called(); browser.assert_not_called()

    def test_service_only_rejects_wrong_limits_or_unconfirmed_state_before_post(self):
        paths = [(('available',), False), (('paperOnly',), False), (('profile',), 'standard'),
                 (('settings', 'amount'), 300), (('settings', 'execution', 'privateOrders'), True),
                 (('settings', 'limits', 'maxAmount'), 801), (('parallel', 'maxAmount'), 799),
                 (('settings', 'limits', 'maxStopRisk'), 13), (('parallel', 'maxStopRisk'), '12'),
                 (('settings', 'limits', 'maxPositions'), True), (('parallel', 'maxPositions'), 4),
                 (('parallel', 'entryAmount'), 300), (('settings', 'limits', 'maxPositionsByAmount'), 2),
                 (('desiredRunning',), 1), (('running',), None), (('continuousAnalysis',), 'false'),
                 (('settings', 'continuousAnalysis'), True), (('settings', 'markets'), ['BTCUSDT', 'BTCUSDT']),
                 (('settings', 'markets'), ['BTCUSDT', 'https://other.invalid']),
                 (('settings', 'markets'), ['BTCUSDT', 'SHIBUSDT']), (('controlToken',), 'bad\nheader')]
        for path, value in paths:
            data = self.service_status(False); target = data
            for key in path[:-1]: target = target[key]
            target[path[-1]] = value
            with self.subTest(path=path), patch.object(starter, 'request', return_value=data) as request, \
                    patch.object(starter.subprocess, 'run') as spawn, patch.object(starter.webbrowser, 'open') as browser:
                with self.assertRaises(ValueError): starter.run(nur_dienst=True)
                self.assertEqual(request.call_count, 1); spawn.assert_not_called(); browser.assert_not_called()

    def test_service_only_verifies_all_unchanged_settings_after_write_and_readback(self):
        changes = [(('settings', 'markets'), ['BTCUSDT', 'ETHUSDT']),
                   (('settings', 'costs', 'feePerSide'), .001),
                   (('settings', 'risk', 'dailyRealizedLossFraction'), .1),
                   (('settings', 'execution', 'privateOrders'), 0),
                   (('settings', 'continuousAnalysis'), False), (('desiredRunning',), False)]
        for path, value in changes:
            final = self.service_status(); target = final
            for key in path[:-1]: target = target[key]
            target[path[-1]] = value
            for responses in ([self.service_status(False), final],
                              [self.service_status(False), self.service_status(), final]):
                with self.subTest(path=path, replies=len(responses)), \
                        patch.object(starter, 'request', side_effect=responses) as request, \
                        patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertEqual(starter.main(['--nur-dienst']), 1)
                    self.assertEqual(request.call_count, len(responses))
                    self.assertEqual(json.loads(output.getvalue()),
                                     {'ok': False, 'paperOnly': True, 'error': 'PAPIER_MAXIMUM_NICHT_BESTAETIGT'})

    def test_service_only_does_not_retry_uncertain_write_or_spawn_on_any_unavailable_service(self):
        for reason in (ConnectionRefusedError(111, 'refused'), TimeoutError(), 'PRIVATE_SECRET'):
            with patch.object(starter, 'request', side_effect=urllib.error.URLError(reason)), \
                    patch.object(starter.subprocess, 'run') as spawn, patch.object(starter.webbrowser, 'open') as browser, \
                    patch('sys.stdout', new_callable=io.StringIO) as output:
                self.assertEqual(starter.main(['--nur-dienst']), 1)
                spawn.assert_not_called(); browser.assert_not_called()
                self.assertNotIn('PRIVATE', output.getvalue())
        with patch.object(starter, 'request', side_effect=[self.service_status(False), TimeoutError('PRIVATE')]) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--nur-dienst']), 1)
            self.assertEqual(request.call_count, 2); self.assertNotIn('PRIVATE', output.getvalue())

    def test_service_only_http_requests_are_loopback_get_post_get_with_fixed_action(self):
        opener = Mock()
        opener.open.side_effect = [io.BytesIO(json.dumps(d).encode()) for d in
                                  (self.service_status(False), self.service_status(), self.service_status())]
        with patch.object(starter.urllib.request, 'build_opener', return_value=opener), \
                patch('sys.stdout', new_callable=io.StringIO):
            self.assertEqual(starter.main(['--nur-dienst']), 0)
        requests = [call.args[0] for call in opener.open.call_args_list]
        self.assertEqual([r.get_method() for r in requests], ['GET', 'POST', 'GET'])
        self.assertEqual([r.full_url for r in requests], [starter.BASE + '/api/autobot',
                         starter.BASE + '/api/autobot/control', starter.BASE + '/api/autobot'])
        self.assertEqual(json.loads(requests[1].data), {'action': 'full-paper'})
        self.assertTrue(all(call.kwargs['timeout'] == 3 for call in opener.open.call_args_list))

    def test_service_only_is_exclusive_with_existing_hold_modes(self):
        for other in ('--dauerposition', '--gewinnmitnahme'):
            with patch.object(starter, 'request') as request, patch('sys.stderr', new_callable=io.StringIO):
                with self.assertRaises(SystemExit) as error: starter.main(['--nur-dienst', other])
                self.assertEqual(error.exception.code, 2); request.assert_not_called()

    def hold_status(self, *, running=True, enabled=False, state='off', position=False):
        data = status()
        data['desiredRunning'] = running
        data['dauerposition'] = {'enabled': enabled, 'state': state, 'hasPosition': position,
                                 'symbol': 'BTCUSDT', 'amount': 100}
        return data

    def profit_status(self, *, profit=False, **kwargs):
        data = self.hold_status(**kwargs)
        data['dauerposition'].update(takeProfitEnabled=profit, takeProfitNet=.25)
        return data

    def test_profit_paused_service_checks_capability_then_starts_enables_and_sets_profit(self):
        responses = [self.profit_status(running=False), self.profit_status(),
                     self.profit_status(enabled=True, state='waiting'),
                     self.profit_status(enabled=True, state='waiting', profit=True)]
        with patch.object(starter, 'request', side_effect=responses) as request, \
                patch.object(starter.subprocess, 'run') as spawn, \
                patch.object(starter.webbrowser, 'open') as browser, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--gewinnmitnahme']), 0)
        self.assertEqual([call.args[1] for call in request.call_args_list[1:]],
                         [{'action': 'start'}, {'action': 'hold-enable'}, {'action': 'hold-profit-on'}])
        self.assertEqual(json.loads(output.getvalue()), {'ok': True, 'paperOnly': True, 'enabled': True,
                         'state': 'waiting', 'hasPosition': False, 'symbol': 'BTCUSDT', 'amount': 100,
                         'takeProfitEnabled': True, 'takeProfitNet': .25})
        spawn.assert_not_called()
        browser.assert_not_called()

    def test_profit_existing_open_position_only_enables_profit_without_reset(self):
        initial = self.profit_status(enabled=True, state='open', position=True)
        before = copy.deepcopy(initial)
        final = self.profit_status(enabled=True, state='open', position=True, profit=True)
        with patch.object(starter, 'request', side_effect=[initial, final]) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.run(gewinnmitnahme=True), 0)
        self.assertEqual([call.args[1] for call in request.call_args_list[1:]], [{'action': 'hold-profit-on'}])
        self.assertEqual(initial, before)
        self.assertTrue(json.loads(output.getvalue())['hasPosition'])

    def test_profit_already_enabled_makes_no_post(self):
        initial = self.profit_status(enabled=True, state='open', position=True, profit=True)
        initial['dauerposition']['diagnostic'] = 'PRIVATE_RAW_DATA'
        with patch.object(starter, 'request', return_value=initial) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--gewinnmitnahme']), 0)
        self.assertEqual(request.call_count, 1)
        self.assertNotIn('PRIVATE', output.getvalue())
        self.assertNotIn('test-token', output.getvalue())

    def test_profit_missing_wrong_or_nonboolean_feature_never_posts(self):
        cases = [self.hold_status(running=False)]
        for field, value in (('takeProfitEnabled', 1), ('takeProfitEnabled', None),
                             ('takeProfitNet', '0.25'), ('takeProfitNet', .5),
                             ('takeProfitNet', float('nan')), ('takeProfitNet', True)):
            data = self.profit_status(running=False)
            data['dauerposition'][field] = value
            cases.append(data)
        for data in cases:
            with self.subTest(data=data), patch.object(starter, 'request', return_value=data) as request:
                with self.assertRaises(ValueError):
                    starter.run(gewinnmitnahme=True)
                self.assertEqual(request.call_count, 1)

    def test_profit_unconfirmed_or_failed_action_never_retries(self):
        initial = self.profit_status(enabled=True, state='open', position=True)
        for final in (initial, RuntimeError('SECRET_RAW_ERROR')):
            with patch.object(starter, 'request', side_effect=[initial, final]) as request, \
                    patch('sys.stdout', new_callable=io.StringIO) as output:
                self.assertEqual(starter.main(['--gewinnmitnahme']), 1)
            self.assertEqual(request.call_count, 2)
            self.assertEqual(json.loads(output.getvalue()),
                             {'ok': False, 'paperOnly': True, 'error': 'GEWINNMITNAHME_NICHT_BESTAETIGT'})

    def test_profit_unreachable_never_spawns(self):
        with patch.object(starter, 'request', side_effect=urllib.error.URLError(ConnectionRefusedError(111, 'refused'))), \
                patch.object(starter.subprocess, 'run') as spawn, \
                patch.object(starter.webbrowser, 'open') as browser:
            with self.assertRaises(RuntimeError):
                starter.run(gewinnmitnahme=True)
            spawn.assert_not_called()
            browser.assert_not_called()

    def test_mutually_exclusive_modes_rejected_before_requests(self):
        with patch.object(starter, 'request') as request, patch('sys.stderr', new_callable=io.StringIO):
            with self.assertRaises(SystemExit) as raised:
                starter.main(['--dauerposition', '--gewinnmitnahme'])
            self.assertEqual(raised.exception.code, 2)
            request.assert_not_called()

    def test_hold_running_service_only_enables_and_prints_sanitized_state(self):
        responses = [self.hold_status(), self.hold_status(enabled=True, state='waiting')]
        responses[-1]['dauerposition']['privateDiagnostic'] = 'must-not-be-printed'
        with patch.object(starter, 'request', side_effect=responses) as request, \
                patch.object(starter.subprocess, 'run') as spawn, \
                patch.object(starter.webbrowser, 'open') as browser, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--dauerposition']), 0)
        self.assertEqual([call.args[1] for call in request.call_args_list[1:]], [{'action': 'hold-enable'}])
        self.assertEqual(json.loads(output.getvalue()), {'ok': True, 'paperOnly': True, 'enabled': True,
                         'state': 'waiting', 'hasPosition': False, 'symbol': 'BTCUSDT', 'amount': 100})
        self.assertNotIn('test-token', output.getvalue())
        self.assertNotIn('must-not-be-printed', output.getvalue())
        spawn.assert_not_called()
        browser.assert_not_called()

    def test_hold_paused_service_starts_once_before_enable(self):
        responses = [self.hold_status(running=False), self.hold_status(),
                     self.hold_status(enabled=True, state='open', position=True)]
        with patch.object(starter, 'request', side_effect=responses) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.run(dauerposition=True), 0)
        self.assertEqual([call.args[1] for call in request.call_args_list[1:]],
                         [{'action': 'start'}, {'action': 'hold-enable'}])
        self.assertTrue(json.loads(output.getvalue())['hasPosition'])

    def test_hold_unreachable_never_spawns_or_opens_browser(self):
        for reason in (ConnectionRefusedError(111, 'refused'), TimeoutError(), 'unconfirmed'):
            with patch.object(starter, 'request', side_effect=urllib.error.URLError(reason)), \
                    patch.object(starter.subprocess, 'run') as spawn, \
                    patch.object(starter.webbrowser, 'open') as browser:
                with self.assertRaises(RuntimeError):
                    starter.run(dauerposition=True)
                spawn.assert_not_called()
                browser.assert_not_called()

    def test_hold_unsupported_or_wrong_feature_has_no_post_even_if_paused(self):
        invalid = [None, {}, {'enabled': True},
                   dict(self.hold_status()['dauerposition'], symbol='ETHUSDT'),
                   dict(self.hold_status()['dauerposition'], amount=300),
                   dict(self.hold_status()['dauerposition'], hasPosition=1)]
        for feature in invalid:
            data = self.hold_status(running=False)
            data['dauerposition'] = feature
            with self.subTest(feature=feature), patch.object(starter, 'request', return_value=data) as request:
                with self.assertRaises(ValueError):
                    starter.run(dauerposition=True)
                self.assertEqual(request.call_count, 1)

    def test_hold_unconfirmed_start_never_enables(self):
        with patch.object(starter, 'request', side_effect=[self.hold_status(running=False),
                                                        self.hold_status(running=False)]) as request:
            with self.assertRaises(ValueError):
                starter.run(dauerposition=True)
            self.assertEqual(request.call_count, 2)
            self.assertEqual(request.call_args.args[1], {'action': 'start'})

    def test_hold_error_json_never_echoes_raw_error_and_never_retries(self):
        with patch.object(starter, 'request', side_effect=[self.hold_status(),
                                                         RuntimeError('SECRET_RAW_DIAGNOSTIC')]) as request, \
                patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(starter.main(['--dauerposition']), 1)
        self.assertEqual(request.call_count, 2)
        self.assertEqual(json.loads(output.getvalue()),
                         {'ok': False, 'paperOnly': True, 'error': 'DAUERPOSITION_NICHT_BESTAETIGT'})
        self.assertNotIn('SECRET', output.getvalue())

    def test_hold_enable_response_must_confirm_enabled_and_running(self):
        for final in (self.hold_status(), self.hold_status(running=False, enabled=True, state='waiting')):
            with patch.object(starter, 'request', side_effect=[self.hold_status(), final]):
                with self.assertRaises(ValueError):
                    starter.run(dauerposition=True)

    def test_malformed_service_status_never_validates(self):
        for data in ([], None, dict(status(), settings=[]), dict(status(), settings={'execution': []})):
            opener = Mock()
            opener.open.return_value = io.BytesIO(json.dumps(data).encode())
            with self.subTest(data=data), self.assertRaises(ValueError):
                starter.request(opener)

    def test_running_service_control(self):
        opener = Mock()
        opener.open.side_effect = [io.BytesIO(json.dumps(status()).encode()) for _ in range(2)]
        with patch.object(starter.urllib.request, 'build_opener', return_value=opener), \
                patch.object(starter.subprocess, 'run') as spawn, patch.object(starter.webbrowser, 'open'):
            self.assertEqual(starter.run(), 0)
        spawn.assert_not_called()
        requests = [call.args[0] for call in opener.open.call_args_list]
        self.assertEqual(requests[0].full_url, starter.BASE + '/api/autobot')
        self.assertEqual(len(requests),2)
        self.assertEqual(json.loads(requests[1].data), {'action': 'full-paper'})
        self.assertEqual(requests[1].get_header('Origin'), starter.BASE)
        self.assertEqual(requests[1].get_header('X-autobot-token'), 'test-token')

    def test_wrong_profile_or_real_execution_rejected(self):
        for path, value in [('profile', 'scalping-risiko-v1'), ('amount', 300), ('privateOrders', True)]:
            data = copy.deepcopy(status())
            target = data if path == 'profile' else data['settings'] if path == 'amount' else data['settings']['execution']
            target[path] = value
            opener = Mock()
            opener.open.return_value = io.BytesIO(json.dumps(data).encode())
            with self.assertRaises(ValueError):
                starter.request(opener)

    def test_only_refused_connection_launches(self):
        for reason, launches in [(ConnectionRefusedError(111, 'refused'), True), (TimeoutError(), False), ('unknown', False)]:
            with patch.object(starter, 'request', side_effect=urllib.error.URLError(reason)), \
                    patch.object(starter.subprocess, 'run', return_value=Mock(returncode=0)) as spawn:
                if launches:
                    self.assertEqual(starter.run(), 0)
                    self.assertIn('--papier-maximum', spawn.call_args.args[0])
                    self.assertIn(starter.PROFILE, spawn.call_args.args[0])
                else:
                    with self.assertRaises(RuntimeError):
                        starter.run()
                    spawn.assert_not_called()

    def test_failed_command_not_retried(self):
        with patch.object(starter, 'request', side_effect=[status(), ValueError('failed')]) as request, \
                patch.object(starter.subprocess, 'run') as spawn:
            with self.assertRaises(ValueError):
                starter.run()
            self.assertEqual(request.call_count, 2)
            spawn.assert_not_called()

    def test_missing_token_or_unconfirmed_commands_stop(self):
        missing = status()
        missing.pop('controlToken')
        limited = status()
        limited['settings']['limits']['maxPositions'] = 2
        paused = status()
        paused['desiredRunning'] = False
        no_analysis=status();no_analysis['continuousAnalysis']=False
        mismatch=status();mismatch['parallel']['maxPositions']=2
        for responses in ([missing], [status(), limited], [status(), paused], [status(),no_analysis], [status(),mismatch]):
            with patch.object(starter, 'request', side_effect=responses), \
                    patch.object(starter.subprocess, 'run') as spawn:
                with self.assertRaises(ValueError):
                    starter.run()
                spawn.assert_not_called()

    def test_oversized_status_rejected(self):
        opener = Mock()
        opener.open.return_value = io.BytesIO(b' ' * (1024 * 1024 + 1))
        with self.assertRaises(ValueError):
            starter.request(opener)

    def test_contradictory_maximum_flags_fail_before_server_start(self):
        path=Path(starter.__file__).with_name('daytrading_start.py')
        for flags in (['--parallel-trades','3'],['--keine-daueranalyse'],['--ohne-autobot']):
            result=subprocess.run([sys.executable,str(path),'--papier-maximum',*flags],capture_output=True,text=True,timeout=5)
            self.assertEqual(result.returncode,2)
            self.assertIn('error:',result.stderr)

    def test_redirect_disabled(self):
        self.assertIsNone(starter.NoRedirect().redirect_request(None, None, 302, '', {}, 'https://example.com'))


if __name__ == '__main__':
    unittest.main()
