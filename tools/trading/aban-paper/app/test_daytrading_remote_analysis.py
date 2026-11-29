"""Künstliche Entscheidungsstände; keine echten Preise, Orders oder Gewinnmessung."""
import copy
import json
import unittest
from daytrading_remote_analysis import remote_analysis

T=1800000000000

def fixture():
    books=[dict(symbol=s,strategy=r,trades=0,seen=T-1,position=None,pendingClose=False) for s in ('BTCUSDT','ETHUSDT') for r in ('cross','breakout','pullback','reversion')]
    return dict(lastTick=T,health={'state':'recent'},desiredRunning=True,running=True,profile='scalping-aggressiv-v1',continuousAnalysis=True,
                settings={'markets':['BTCUSDT','ETHUSDT']},books=books,analysisFresh=True,
                analysis={'profile':'scalping-aggressiv-v1','createdAt':T,'books':[{**b,'gate':''} for b in books],
                    'reports':{s:dict(status='observed',profile='scalping-aggressiv-v1',candidates=[dict(strategy=r,side=None,status='no-signal') for r in ('cross','breakout','pullback','reversion')]) for s in ('BTCUSDT','ETHUSDT')}})

class AnalysisTests(unittest.TestCase):
    def test_waiting_is_not_a_trade_or_failed_filter(self):
        status=fixture();before=copy.deepcopy(status);report=remote_analysis(status,T)
        self.assertEqual(report['decisionCounts']['no-signal'],8)
        self.assertEqual(report['decisionCounts']['candidate'],0)
        self.assertEqual(sum(report['failedCheckCounts'].values()),0)
        self.assertEqual(status,before)

    def test_filter_reasons_are_bounded_and_no_raw_secrets_escape(self):
        status=fixture();candidate=status['analysis']['reports']['BTCUSDT']['candidates'][0]
        candidate.update(side='long',status='blocked',checks=[dict(id='spread',passed=False,label='PRIVATE'),dict(id='secret',passed=False)])
        report=remote_analysis(status,T)
        self.assertEqual(report['decisionCounts']['profile-blocked'],1)
        self.assertEqual(report['failedCheckCounts']['spread'],1)
        self.assertNotIn('PRIVATE',json.dumps(report));self.assertNotIn('secret',json.dumps(report))

    def test_fresh_tick_does_not_hide_stopped_service_or_fault(self):
        for update in (dict(health={'state':'stopped'}),dict(error='fault'),dict(lastTick=T+1),dict(health={})):
            report=remote_analysis({**fixture(),**update},T)
            self.assertFalse(report['fresh']);self.assertEqual(report['mode'],'unconfirmed')
            self.assertEqual(report['decisionCounts']['unknown'],8)

    def test_start_wish_is_not_running_and_pause_is_preserved(self):
        report=remote_analysis({**fixture(),'running':False},T)
        self.assertEqual(report['mode'],'start-pending');self.assertEqual(report['decisionCounts']['start-pending'],8)
        report=remote_analysis({**fixture(),'desiredRunning':False},T)
        self.assertEqual(report['mode'],'paused');self.assertEqual(report['decisionCounts']['paused'],8)

    def test_stale_or_mismatched_analysis_unknown(self):
        for change in ('age','seen','profile'):
            status=fixture()
            if change=='age':status['analysis']['createdAt']=T-10001
            elif change=='profile':status['analysis']['profile']='standard'
            else:
                for book in status['analysis']['books']:book['seen']=T-2
            self.assertEqual(remote_analysis(status,T)['decisionCounts']['unknown'],8)

    def test_open_risk_and_duplicate_books_separate(self):
        status=fixture();status['books'][0]['position']={'side':'long'}
        status['analysis']['books'][1]['gate']='PRIVATE LOSS DETAIL'
        status['books'].append(copy.deepcopy(status['books'][2]))
        report=remote_analysis(status,T)
        self.assertEqual(report['decisionCounts']['open'],1)
        self.assertEqual(report['decisionCounts']['risk-blocked'],1)
        self.assertEqual(report['decisionCounts']['unknown'],1)
        self.assertNotIn('PRIVATE',json.dumps(report))

    def test_malformed_nested_status_reports_unknown_without_crashing(self):
        cases=[None, [], 'invalid', {'health': []},
               {**fixture(), 'settings': {'markets': [{}, 'BTCUSDT']}},
               {**fixture(), 'books': [None, 1, 'invalid']},
               {**fixture(), 'analysis': {'createdAt': T, 'profile': 'scalping-aggressiv-v1', 'books': [None], 'reports': []}},
               {**fixture(), 'analysis': {**fixture()['analysis'], 'reports': {'BTCUSDT': {'candidates': [None]}, 'ETHUSDT': []}}}]
        for value in cases:
            with self.subTest(value=value):
                result=remote_analysis(value,T)
                self.assertEqual(result['decisionCounts']['candidate'],0)
                self.assertNotIn('invalid',json.dumps(result))

    def test_consumed_candle_waits_instead_of_becoming_candidate(self):
        for candle,expected in ((T-2,'next-candle'),(T-1,'next-candle'),(T,'candidate')):
            with self.subTest(candle=candle):
                status=fixture()
                status['analysis']['reports']['BTCUSDT']['candidates'][0].update(side='long',status='research-only',candle=candle)
                result=remote_analysis(status,T)
                self.assertEqual(result['decisions'][0]['state'],expected)
                self.assertEqual(result['decisionCounts'][expected],1)
                self.assertEqual(result['decisionCounts']['candidate'],int(expected=='candidate'))

    def test_invalid_running_controls_never_claim_running_or_candidates(self):
        for field in ('desiredRunning','running'):
            for value in ('true',1,None,{},[]):
                with self.subTest(field=field,value=value):
                    status=fixture();status[field]=value
                    status['analysis']['reports']['BTCUSDT']['candidates'][0].update(side='long',status='research-only',candle=T)
                    result=remote_analysis(status,T)
                    self.assertEqual(result['mode'],'unconfirmed')
                    self.assertEqual(result['decisionCounts']['unknown'],8)
                    self.assertEqual(result['decisionCounts']['candidate'],0)
                    self.assertFalse(result['analysisFresh'])
