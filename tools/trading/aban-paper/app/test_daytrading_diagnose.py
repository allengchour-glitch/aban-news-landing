"""Diagnose mit synthetischem Status; keine Börsenabfragen oder Steuerbefehle."""
import copy
import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch
from test_daytrading_remote_analysis import fixture, T
from daytrading_diagnose import diagnose, main


def status():
    return {**fixture(), 'available': True, 'paperOnly': True,
            'parallel': {'openPositions': 0}, 'closedTrades': 0, 'health': {'state':'recent','lastCheck':T}}


class DiagnoseTests(unittest.TestCase):
    def test_observation_does_not_claim_trades_or_mutate_state(self):
        value=status();before=copy.deepcopy(value);result=diagnose(value,T)
        self.assertEqual(result['state'],'observing')
        self.assertEqual(result['decisionCounts']['no-signal'],8)
        self.assertFalse(result['actionsExecuted']);self.assertEqual(value,before)

    def test_pause_stays_pause_without_analysis(self):
        value=status();value.update(desiredRunning=False,analysis=None,analysisFresh=False)
        self.assertEqual(diagnose(value,T)['state'],'paused')

    def test_fault_and_provider_wait_override_running_flags(self):
        value=status();value.update(error='PRIVATE SECRET',controlToken='TOKEN',retryUntil=T+61000)
        result=diagnose(value,T)
        self.assertEqual(result['state'],'provider-wait');self.assertEqual(result['retrySeconds'],61)
        self.assertNotIn('PRIVATE',json.dumps(result));self.assertNotIn('TOKEN',json.dumps(result))
        waiting=diagnose({**status(),'retryUntil':T+61000},T)
        self.assertFalse(waiting['analysisComplete']);self.assertFalse(waiting['analysisFresh'])
        value['retryUntil']=T
        self.assertEqual(diagnose(value,T)['state'],'fault')

    def test_stopped_delayed_future_and_invalid_inputs_not_healthy(self):
        for value in (None,[],{**status(),'paperOnly':False},{**status(),'lastTick':T+1},
                      {**status(),'lastTick':T-20001},{**status(),'health':{'state':'stopped'}},
                      {**status(),'health':{'state':'recent'}}, {**status(),'books':[None]},{**status(),'running':'true'}):
            with self.subTest(value=value):
                self.assertNotIn(diagnose(value,T)['state'],('observing','paused'))

    def test_pending_exit_and_start_are_distinct(self):
        self.assertEqual(diagnose({**status(),'pendingClosures':1},T)['state'],'closing')
        self.assertEqual(diagnose({**status(),'running':False},T)['state'],'starting')

    def test_cli_is_read_only_and_sanitizes_failure(self):
        calls=[]
        def fetch():calls.append('GET');return status()
        out=io.StringIO()
        with redirect_stdout(out):code=main(['--json'],fetch=fetch,clock=lambda:T)
        self.assertEqual(calls,['GET']);self.assertEqual(code,0)
        self.assertEqual(json.loads(out.getvalue())['state'],'observing')
        def failure():raise RuntimeError('SECRET bearer-token')
        out=io.StringIO()
        with redirect_stdout(out):code=main(['--json'],fetch=failure,clock=lambda:T)
        self.assertEqual(code,1);self.assertNotIn('SECRET',out.getvalue())
        self.assertEqual(json.loads(out.getvalue())['state'],'unreachable')

    def test_recent_report_with_unknown_market_is_not_full_coverage(self):
        value=status()
        for book in value['books']:book['position']={'side':'long'}
        value['analysis']['reports']['BTCUSDT']['status']='unknown'
        result=diagnose(value,T)
        self.assertTrue(result['analysisFresh'])
        self.assertFalse(result['analysisComplete'])
        self.assertEqual(result['state'],'analysis-wait')

    def test_real_request_path_sends_one_get_and_no_control_token(self):
        value=status();value['controlToken']='PRIVATE'
        value['settings'].update(format='aban-paper-settings', profile=value['profile'], paperOnly=True,
                                 amount=100, execution={'privateOrders':False})
        opener=MagicMock();opener.open.return_value.__enter__.return_value.read.return_value=json.dumps(value).encode()
        out=io.StringIO()
        with patch('daytrading_diagnose.urllib.request.build_opener',return_value=opener), redirect_stdout(out):
            self.assertEqual(main(['--json'],clock=lambda:T),0)
        self.assertEqual(opener.open.call_count,1)
        sent=opener.open.call_args.args[0]
        self.assertEqual(sent.get_method(),'GET')
        self.assertEqual(sent.full_url,'http://127.0.0.1:8781/api/autobot')
        self.assertIsNone(sent.data)
        self.assertNotIn('PRIVATE',out.getvalue());self.assertNotIn('PRIVATE',str(sent.headers))
