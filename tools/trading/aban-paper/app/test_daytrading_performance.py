"""Abschlussrechnung mit künstlichen Journalereignissen, keine Börsenzugriffe."""
import math
from datetime import datetime, timezone
import json
import unittest
from unittest.mock import patch
from daytrading_performance import performance_report,SYMBOLS,STRATEGIES

T=1800000000000
KEYS={(s,r):0 for s in SYMBOLS for r in STRATEGIES}

def event(i,net,fees=.1,side='long',strategy='cross',symbol='BTCUSDT'):
    price=100+(net+fees)*(1 if side=='long' else -1)
    trade={'symbol':symbol,'strategy':strategy,'side':side,'amount':100,'quantity':1,'entry':100,'exit':price,
           'fees':fees,'net':net,'time':T+i*60000,'closed':T+(i+1)*60000,'entrySettingsHash':'a'*64}
    return i,{'symbol':symbol,'strategy':strategy,'trade':trade}

def report(events,expected=None):
    if expected is None:
        expected=dict(KEYS)
        for _,p in events:expected[(p['symbol'],p['strategy'])]+=1
    return performance_report(iter(events),expected,'test',T+86400000,events[-1][0] if events else 0)

class PerformanceTests(unittest.TestCase):
    def test_foreign_supported_market_marks_report_incomplete(self):
        r=performance_report([event(1,1,symbol='SUIUSDT')],dict(KEYS),'test',T,1)
        self.assertFalse(r['complete']);self.assertIsNone(r['summary']['closedNet'])

    def test_net_fees_profit_factor_holding_and_streaks(self):
        r=report([event(1,2),event(2,-1),event(3,-1),event(4,3),event(5,0)])
        s=r['summary'];self.assertTrue(r['complete']);self.assertEqual(s['closedNet'],3)
        self.assertAlmostEqual(s['modeledClosedFees'],.5);self.assertEqual(s['profitFactor'],2.5)
        self.assertEqual(s['maxLossStreakPerBook'],2);self.assertEqual(s['winRate'],.4)
        self.assertEqual(s['meanHoldingMinutes'],1);self.assertEqual(s['meanNet'],.6)
        self.assertFalse(r['limits']['equityDrawdownComputed'])

    def test_all_closed_trades_not_just_last_hundred(self):
        r=report([event(i,.2 if i%2 else -.1) for i in range(1,151)])
        self.assertEqual(r['summary']['count'],150);self.assertAlmostEqual(r['summary']['closedNet'],7.5)

    def test_no_trades_or_no_losses_never_infinite_profit_factor(self):
        self.assertIsNone(report([])['summary']['profitFactor'])
        self.assertIsNone(report([event(1,1)])['summary']['profitFactor'])
        self.assertEqual(report([])['summary']['closedNet'],0)
        self.assertIsNone(report([])['summary']['meanNet'])

    def test_separate_books_do_not_create_fictional_cross_book_loss_streak(self):
        r=report([event(1,-1),event(2,-1,symbol='ETHUSDT'),event(3,1),event(4,1,symbol='ETHUSDT')])
        self.assertEqual(r['summary']['maxLossStreakPerBook'],1)

    def test_missing_event_makes_total_unknown(self):
        expected=dict(KEYS);expected[('BTCUSDT','cross')]=2
        r=report([event(1,5)],expected)
        self.assertFalse(r['complete']);self.assertIsNone(r['summary']['closedNet'])
        self.assertEqual(r['summary']['knownNet'],5)

    def test_wrong_fees_quantity_and_time_do_not_pass_as_profit(self):
        for field,value in [('fees',None),('net',500),('quantity',2),('closed',T),('entry',math.inf)]:
            bad=event(1,5);bad[1]['trade'][field]=value
            r=report([bad]);self.assertFalse(r['complete']);self.assertIsNone(r['summary']['closedNet'])
            self.assertEqual(len(r['issues']),1)

    def test_short_prices_and_missing_entry_reference(self):
        e=event(1,1,side='short');e[1]['trade'].pop('entrySettingsHash')
        r=report([e]);self.assertTrue(r['complete']);self.assertEqual(r['summary']['closedNet'],1)
        self.assertEqual(r['summary']['missingEntrySettings'],1)

    def test_state_balance_mismatch_or_unknown_cost_cannot_pass(self):
        events=[event(1,5)];expected=dict(KEYS);expected[('BTCUSDT','cross')]=1
        balances={key:0 for key in KEYS};balances[('BTCUSDT','cross')]=4
        r=performance_report(iter(events),expected,'test',T+999999,1,balances)
        self.assertFalse(r['complete']);self.assertIsNone(r['summary']['closedNet'])
        balances[('BTCUSDT','cross')]=None
        self.assertFalse(performance_report(iter(events),expected,'test',T+999999,1,balances)['complete'])
        balances[('BTCUSDT','cross')]=5
        self.assertTrue(performance_report(iter(events),expected,'test',T+999999,1,balances)['limits']['stateCashReconciled'])

    def test_duplicate_or_future_event_ids_rejected(self):
        with self.assertRaises(ValueError):report([event(1,1),event(1,1)])
        with self.assertRaises(ValueError):performance_report([event(2,1)],KEYS,'test',T,1)


def utc_ms(value):
    return int(datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()*1000)


def dated_event(i,net,closed,fees=.1,symbol='BTCUSDT'):
    item=event(i,net,fees=fees,symbol=symbol)
    end=utc_ms(closed) if isinstance(closed,str) else closed
    item[1]['trade'].update(time=end-60000,closed=end)
    return item


def dated_report(events,created='2026-11-21T18:00:00Z',balances=None,expected=None):
    counters=dict(KEYS);cash={key:0. for key in KEYS}
    for _,payload in events:
        key=(payload['symbol'],payload['strategy'])
        counters[key]+=1;cash[key]+=payload['trade']['net']
    return performance_report(iter(events),counters if expected is None else expected,'test',
                              utc_ms(created) if isinstance(created,str) else created,
                              events[-1][0] if events else 0,cash if balances is None else balances)


class ClosedHistoryTests(unittest.TestCase):
    def test_daily_net_includes_fees_once_and_sorting_uses_exit_date(self):
        events=[dated_event(1,3,'2026-11-20T23:30:00Z',fees=.25),
                dated_event(2,-1,'2026-11-19T12:00:00Z',fees=.4),
                dated_event(3,2,'2026-11-20T23:45:00Z',fees=.5,symbol='ETHUSDT')]
        report=dated_report(events);h=report['history']
        self.assertTrue(h['complete']);self.assertEqual(h['openingNet'],0)
        self.assertEqual([d['date'] for d in h['days']],['2026-11-19','2026-11-20','2026-11-21'])
        self.assertEqual([d['net'] for d in h['days']],[-1,0,5])
        self.assertEqual([d['count'] for d in h['days']],[1,0,2])
        self.assertEqual([d['cumulativeNet'] for d in h['days']],[-1,-1,4])
        self.assertEqual(h['days'][-1]['cumulativeNet'],report['summary']['closedNet'])
        self.assertAlmostEqual(h['months'][0]['fees'],1.15)
        self.assertEqual(h['months'][0]['net'],4)
        self.assertTrue(h['months'][0]['partial'])
        self.assertEqual(h['zeroDaysMean'],'no-recorded-closed-trades')

    def test_zurich_spring_dst_uses_calendar_days_not_fixed_offset(self):
        moments=['2026-03-28T23:30:00Z','2026-03-29T00:30:00Z','2026-03-29T01:30:00Z',
                 '2026-03-29T22:30:00Z']
        h=dated_report([dated_event(i,1,t) for i,t in enumerate(moments,1)],'2026-03-30T03:00:00Z')['history']
        self.assertEqual([d['date'] for d in h['days']],['2026-03-29','2026-03-30'])
        self.assertEqual([d['count'] for d in h['days']],[3,1])
        self.assertEqual(h['timezone'],'Europe/Zurich')

    def test_zurich_autumn_repeated_hour_is_not_lost_or_double_counted(self):
        moments=['2026-10-24T22:30:00Z','2026-10-25T00:30:00Z','2026-10-25T01:30:00Z',
                 '2026-10-25T23:30:00Z']
        h=dated_report([dated_event(i,1,t) for i,t in enumerate(moments,1)],'2026-10-26T03:00:00Z')['history']
        self.assertEqual([d['date'] for d in h['days']],['2026-10-25','2026-10-26'])
        self.assertEqual([d['count'] for d in h['days']],[3,1])

    def test_year_window_retains_older_net_and_bounds_days_months_and_payload(self):
        events=[dated_event(1,10,'2024-01-02T12:00:00Z',fees=.5),
                dated_event(2,5,'2025-11-20T22:59:59Z',fees=.25),
                dated_event(3,-2,'2025-11-20T23:00:00Z',fees=.3),
                dated_event(4,3,'2026-11-21T12:00:00Z',fees=.4)]
        report=dated_report(events);h=report['history']
        self.assertEqual((h['startDate'],h['endDate']),('2025-11-21','2026-11-21'))
        self.assertEqual(len(h['days']),366);self.assertEqual(len(h['months']),13)
        self.assertEqual((h['openingCount'],h['openingNet']), (2,15))
        self.assertAlmostEqual(h['openingFees'],.75)
        self.assertEqual(h['days'][0]['cumulativeNet'],13)
        self.assertEqual(h['days'][-1]['cumulativeNet'],16)
        self.assertEqual(sum(m['net'] for m in h['months']),1)
        self.assertTrue(h['months'][0]['partial']);self.assertTrue(h['months'][-1]['partial'])
        self.assertTrue(all(not m['partial'] for m in h['months'][1:-1]))
        self.assertLess(len(json.dumps(h)),60000)

    def test_leap_day_and_month_totals(self):
        events=[dated_event(1,1,'2024-02-28T23:30:00Z'),dated_event(2,2,'2024-02-29T23:30:00Z')]
        h=dated_report(events,'2024-03-01T10:00:00Z')['history']
        self.assertEqual([d['date'] for d in h['days']],['2024-02-29','2024-03-01'])
        self.assertEqual([m['month'] for m in h['months']],['2024-02','2024-03'])
        self.assertEqual([m['net'] for m in h['months']],[1,2])
        self.assertEqual([m['cumulativeNet'] for m in h['months']],[1,3])
        self.assertTrue(all(m['partial'] for m in h['months']))

    def test_confirmed_empty_journal_has_only_today_not_fake_prior_service_history(self):
        h=dated_report([])['history']
        self.assertTrue(h['complete']);self.assertEqual(h['startDate'],h['endDate'])
        self.assertEqual(h['openingNet'],0);self.assertEqual(h['openingCount'],0)
        self.assertEqual(h['days'],[{'date':'2026-11-21','count':0,'net':0.,'fees':0.,'cumulativeNet':0.}])

    def test_unreconciled_or_missing_journal_produces_no_false_zero_curve(self):
        events=[dated_event(1,1,'2026-11-21T12:00:00Z')]
        expected=dict(KEYS);expected[('BTCUSDT','cross')]=1
        without_cash=performance_report(iter(events),expected,'test',utc_ms('2026-11-21T18:00:00Z'),1)
        self.assertTrue(without_cash['complete'])
        wrong_cash=dated_report(events,balances={key:0 for key in KEYS})
        missing=dict(expected);missing[('BTCUSDT','cross')]=2
        absent=dated_report(events,expected=missing)
        for report,reason in [(without_cash,'cash-unreconciled'),(wrong_cash,'cash-unreconciled'),(absent,'journal-incomplete')]:
            h=report['history'];self.assertFalse(h['complete']);self.assertEqual(h['reason'],reason)
            self.assertEqual(h['days'],[]);self.assertEqual(h['months'],[])
            for key in ('startDate','endDate','openingNet','openingCount','openingFees'):
                self.assertIsNone(h[key])

    def test_future_exit_is_invalid_for_summary_and_history(self):
        report=dated_report([dated_event(1,5,'2026-11-21T18:00:01Z')])
        self.assertFalse(report['complete']);self.assertIsNone(report['summary']['closedNet'])
        self.assertFalse(report['history']['complete']);self.assertEqual(report['history']['days'],[])
        self.assertIn('Berichtszeitpunkt',report['issues'][0]['reason'])
        valid=dated_report([dated_event(1,5,'2026-11-21T18:00:00Z')])
        self.assertTrue(valid['history']['complete'])

    def test_invalid_report_time_and_oversized_numbers_fail_cleanly(self):
        for moment in (True,-1,math.inf,math.nan,10**1000,8640000000000000):
            with self.assertRaises(ValueError):dated_report([],created=moment)
        item=dated_event(1,5,'2026-11-21T12:00:00Z');item[1]['trade']['net']=10**1000
        expected=dict(KEYS);expected[('BTCUSDT','cross')]=1
        report=performance_report([item],expected,'test',utc_ms('2026-11-21T18:00:00Z'),1,{key:0 for key in KEYS})
        self.assertFalse(report['history']['complete']);self.assertEqual(report['history']['days'],[])

    def test_aggregate_overflow_rejected(self):
        items=[]
        for index,symbol in enumerate(SYMBOLS,1):
            item=dated_event(index,1,'2026-11-21T12:00:00Z',symbol=symbol)
            item[1]['trade'].update(entry=1.,exit=1e308,amount=1.,quantity=1.,fees=0.,net=1e308)
            items.append(item)
        expected=dict(KEYS);balances={key:0 for key in KEYS}
        for symbol in SYMBOLS:expected[(symbol,'cross')]=1;balances[(symbol,'cross')]=1e308
        with self.assertRaisesRegex(ValueError,'Zahlenüberlauf'):
            dated_report(items,expected=expected,balances=balances)

    def test_missing_iana_timezone_does_not_crash_existing_report_or_guess_dates(self):
        with patch('daytrading_performance.ZURICH',None):
            report=dated_report([])
        self.assertTrue(report['complete']);self.assertEqual(report['summary']['closedNet'],0)
        self.assertFalse(report['history']['complete']);self.assertEqual(report['history']['reason'],'timezone-unavailable')
        self.assertEqual(report['history']['days'],[])

if __name__=='__main__':unittest.main()
