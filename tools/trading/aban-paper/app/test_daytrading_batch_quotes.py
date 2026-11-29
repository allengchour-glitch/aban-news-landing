"""Sammelkurse: echtes Papierkonto/JS, ausschließlich künstliche HTTP-Antworten."""
import io
import json
import tempfile
import unittest
import urllib.error
from email.message import Message
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import daytrading_autobot as A

T = 1800000000000
SIX = ('BTCUSDT', 'ETHUSDT', 'DOGEUSDT', 'SOLUSDT', 'BNBUSDT', 'XRPUSDT')


class Transport:
    def __init__(self):
        self.now = T
        self.delay = 0
        self.price = 100
        self.cross = False
        self.calls = []
        self.batch_count = 0
        self.with_quantities = False
        self.change_batch = lambda data, number: data
        self.before = lambda kind, symbol: None

    def open(self, request, timeout):
        url = urlsplit(request.full_url)
        if url.scheme != 'https' or url.hostname != 'data-api.binance.vision':
            raise AssertionError('Nur festes öffentliches Kursziel erwartet.')
        query = parse_qs(url.query)
        kind = 'bars' if url.path.endswith('/klines') else 'batch' if 'symbols' in query else 'quote'
        symbols = json.loads(query['symbols'][0]) if kind == 'batch' else [query['symbol'][0]]
        self.calls.append((kind, tuple(symbols), self.now))
        self.before(kind, symbols[0])
        self.now += self.delay
        if kind == 'bars':
            base = self.now // 60000 * 60000
            values = [100] * 22
            if self.cross:
                values[-1] = 102
            data = [[base-(22-i)*60000, c, c, c, c, 1, base-(22-i)*60000+59999]
                    for i, c in enumerate(values)]
        else:
            data = [dict(symbol=s, bidPrice=str(self.price), askPrice=str(self.price+.01)) for s in symbols]
            if self.with_quantities:
                for quote in data:
                    quote.update(bidQty='100', askQty='100')
            if kind == 'batch':
                self.batch_count += 1
                data = self.change_batch(data, self.batch_count)
            else:
                data = data[0]
        return io.BytesIO(json.dumps(data).encode())

    @staticmethod
    def throttle(code=429):
        headers = Message()
        headers['Retry-After'] = '120'
        raise urllib.error.HTTPError('https://data-api.binance.vision', code, '', headers, io.BytesIO())


class MarketBatchTests(unittest.TestCase):
    def setUp(self):
        self.transport = Transport()
        self.enterContext(patch.object(A, 'ms', side_effect=lambda: self.transport.now))
        self.urlopen = self.enterContext(patch.object(A.urllib.request, 'urlopen', side_effect=self.transport.open))
        self.data = A.MarketData()

    def test_exact_targeted_symbols_and_receipt_time(self):
        self.transport.delay = 1200
        result = self.data.get_quotes(SIX)
        self.assertEqual(list(result), list(SIX))
        self.assertEqual(self.transport.calls, [('batch', SIX, T)])
        self.assertTrue(all(q['time'] == T+1200 and q['bookRequestedAt'] == T for q in result.values()))
        self.assertEqual(self.urlopen.call_args.kwargs, {'timeout': 3})

    def test_book_quantities_are_optional_and_independent(self):
        def update(data, _number):
            data[0].update(bidQty='0.125', askQty='0')
            data[1].update(bidQty='Infinity', askQty=2)
            return data

        self.transport.change_batch = update
        result = self.data.get_quotes(SIX)
        self.assertEqual(result['BTCUSDT'], {'bid': 100.0, 'ask': 100.01, 'time': T,
                                             'bookRequestedAt': T, 'bidQty': .125, 'askQty': 0.0})
        self.assertNotIn('bidQty', result['ETHUSDT'])
        self.assertEqual(result['ETHUSDT']['askQty'], 2.0)
        self.assertNotIn('askQty', result['DOGEUSDT'])
        self.assertEqual(self.transport.calls, [('batch', SIX, T)])

        for bad in (True, None, {}, [], '-0.01', 'NaN', 'bad', 10**400):
            with self.subTest(quantity=type(bad)):
                self.transport.change_batch = lambda data, _: [dict(q, bidQty=bad, askQty=.25) for q in data]
                quote = self.data.get_quotes(A.SYMBOLS)['BTCUSDT']
                self.assertNotIn('bidQty', quote)
                self.assertEqual(quote['askQty'], .25)

    def test_missing_unknown_duplicate_and_malformed_are_not_complete(self):
        variants = (
            (lambda data: data[:1], {'BTCUSDT'}),
            (lambda data: data+[dict(symbol='SHIBUSDT', bidPrice='1', askPrice='1')], set(A.SYMBOLS)),
            (lambda data: data+[data[0]], {'ETHUSDT'}),
            (lambda data: data+[None], set(A.SYMBOLS)),
            (lambda data: {'symbol': 'BTCUSDT'}, set()),
        )
        for change, valid in variants:
            with self.subTest(valid=valid):
                self.transport.change_batch = lambda data, number: change(data)
                with self.assertRaises(A.MarketQuoteError) as caught:
                    self.data.get_quotes(A.SYMBOLS)
                self.assertEqual(set(caught.exception.quotes), valid)

    def test_invalid_quote_preserves_only_other_valid_symbols(self):
        for bad in (True, 'NaN', '-1', 'Infinity', None, '101'):
            with self.subTest(bid=bad):
                def change(data, number):
                    data[0]['bidPrice'] = bad
                    return data
                self.transport.change_batch = change
                with self.assertRaises(A.MarketQuoteError) as caught:
                    self.data.get_quotes(A.SYMBOLS)
                self.assertEqual(set(caught.exception.quotes), {'ETHUSDT'})

    def test_bad_selection_rejected_before_http(self):
        for symbols in ((), ('BTCUSDT', 'BTCUSDT'), ('UNKNOWN',), 'BTCUSDT', tuple(SIX)*4):
            with self.subTest(symbols=symbols), self.assertRaises(ValueError):
                self.data.get_quotes(symbols)
        self.urlopen.assert_not_called()

    def test_batch_throttle_blocks_all_public_routes(self):
        for code in (418, 429):
            with self.subTest(code=code):
                self.data = A.MarketData()
                before = len(self.transport.calls)
                self.transport.before = lambda kind, symbol: self.transport.throttle(code)
                with self.assertRaises(RuntimeError):
                    self.data.get_quotes(SIX)
                for action in (lambda: self.data.get_quotes(SIX), lambda: self.data.get('BTCUSDT', 'quote'),
                               lambda: self.data.get('ETHUSDT', 'bars')):
                    with self.assertRaises(RuntimeError):
                        action()
                self.assertEqual(len(self.transport.calls), before+1)
                self.assertEqual(self.data.retry_until, T+120000)


class ServiceBatchTests(unittest.TestCase):
    def setUp(self):
        self.transport = Transport()
        self.transport.with_quantities = True
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.enterContext(patch.object(A, 'ms', side_effect=lambda: self.transport.now))
        self.enterContext(patch.object(A.urllib.request, 'urlopen', side_effect=self.transport.open))

    def service(self, **kwargs):
        service = A.PaperService(Path(self.tmp.name)/'paper.sqlite3', clock=lambda: self.transport.now, **kwargs)
        self.addCleanup(service.close)
        return service

    def positions(self, service, symbol=None):
        return [b for b in service.arena['books'] if b['account']['position'] and (not symbol or b['symbol'] == symbol)]

    def trade(self, service, count=6):
        service.command('start')
        service.cycle()
        for _ in range(3):
            self.transport.now += 15000
            service.cycle()
        self.transport.now += 15000
        self.transport.cross = True
        self.transport.price = 102
        service.cycle()
        self.assertEqual(len(self.positions(service)), count)

    def test_paper_service_uses_visible_entry_quantity_and_keeps_stop_protection_without_it(self):
        service = self.service()
        def change(data, _number):
            for quote in data:
                if quote['symbol'] == 'BTCUSDT':
                    quote['askQty'] = '1.97'
                else:
                    quote.pop('askQty')
            return data
        self.transport.change_batch = change
        self.trade(service, count=2)
        self.assertEqual(len(self.positions(service, 'BTCUSDT')), 2)
        self.assertFalse(self.positions(service, 'ETHUSDT'))
        status = service.status()
        self.assertEqual(status['settings']['execution']['entryBookLiquidity'], 'best-price-shared-per-side-v1')
        self.assertIsNone(service.incident)
        filters = [event['data'] for event in service.journal_page()['events'] if event['type'] == 'filter']
        self.assertEqual(len(filters), 4)
        self.assertTrue(all(e['filterDetails']['checks'][0]['id'] == 'book-liquidity' for e in filters))
        self.assertEqual(sum(e['entryLiquidity']['remainingQuantity'] is None for e in filters), 3)
        self.transport.with_quantities = False
        self.transport.change_batch = lambda data, _number: data
        self.transport.now += 5000
        self.transport.price = 95
        service.cycle()
        self.assertFalse(self.positions(service))
        self.assertEqual(service.status()['closedTrades'], 2)

    def test_six_markets_use_two_batches_and_all_final_quotes_follow_all_bars(self):
        self.transport.delay = 1000
        service = self.service(symbols=SIX)
        observed = []
        original = service.fetch
        def wrapped(symbol, kind):
            observed.append((symbol, kind))
            return original(symbol, kind)
        service.fetch = wrapped
        service.command('start')
        service.cycle()
        self.assertEqual([c[0] for c in self.transport.calls], ['batch']+['bars']*6+['batch'])
        self.assertEqual(observed, [(symbol, 'bars') for symbol in SIX])
        self.assertTrue(service.status()['analysisFresh'])
        self.assertTrue(service.arena['running'])
        self.assertEqual(service.status()['closedTrades'], 0)
        self.assertEqual(self.positions(service), [])
        self.assertEqual(service.market_data.retry_until, 0)
        for market in service.markets.values():
            self.assertEqual(market['quote']['bookRequestedAt'], T+7000)
            self.assertEqual(market['quote']['time'], T+8000)
        self.assertEqual(set(service.analysis['reports']), set(SIX))

    def test_constructor_custom_fetch_keeps_single_quote_order(self):
        data = A.MarketData()
        observed = []
        def custom(symbol, kind):
            observed.append((symbol, kind))
            return data.get(symbol, kind)
        service = self.service(fetch=custom)
        self.assertIsNone(service.fetch_quotes)
        service.command('start')
        service.cycle()
        self.assertEqual(observed, [('BTCUSDT', 'quote'), ('ETHUSDT', 'quote'), ('BTCUSDT', 'bars'),
                                    ('BTCUSDT', 'quote'), ('ETHUSDT', 'bars'), ('ETHUSDT', 'quote')])

    def test_partial_initial_batch_protects_existing_valid_market_and_never_loads_bars(self):
        service = self.service()
        self.trade(service)
        service.command('pause')
        self.transport.now += 5000
        self.transport.price = 99
        self.transport.change_batch = lambda data, number: data[:1]
        self.transport.calls.clear()
        service.cycle()
        self.assertEqual([c[0] for c in self.transport.calls], ['batch'])
        self.assertEqual(self.positions(service, 'BTCUSDT'), [])
        self.assertEqual(len(self.positions(service, 'ETHUSDT')), 3)
        self.assertEqual(service.status()['closedTrades'], 3)
        self.assertFalse(service.arena['running'])
        self.assertTrue(service.incident['active'])

    def test_initial_protection_committed_before_candle_failure(self):
        service = self.service()
        self.trade(service)
        service.last_bars = None
        self.transport.now += 5000
        self.transport.price = 99
        observed_protection = []
        def before(kind, symbol):
            if kind == 'bars':
                observed_protection.append((len(self.positions(service)), service.status()['closedTrades']))
                raise RuntimeError('Künstlicher Kerzenausfall')
        self.transport.before = before
        self.transport.calls.clear()
        service.cycle()
        self.assertEqual([c[0] for c in self.transport.calls], ['batch', 'bars', 'bars'])
        self.assertEqual(observed_protection, [(0, 6), (0, 6)])
        self.assertEqual(service.status()['closedTrades'], 6)
        self.assertTrue(service.incident['active'])

    def test_partial_final_batch_cannot_arm_or_enter(self):
        service = self.service()
        self.transport.change_batch = lambda data, number: data[:1] if number == 2 else data
        service.command('start')
        service.cycle()
        self.assertEqual([c[0] for c in self.transport.calls], ['batch', 'bars', 'bars', 'batch'])
        self.assertFalse(service.arena['running'])
        self.assertTrue(service.incident['active'])
        self.assertEqual(self.positions(service), [])
        self.assertIsNone(service.last_bars)

    def test_stale_final_batch_request_time_rejected_despite_fresh_receipt(self):
        service = self.service()
        def change(data, number):
            if number == 2:
                self.transport.now += 11000
            return data
        self.transport.change_batch = change
        service.command('start')
        service.cycle()
        self.assertFalse(service.arena['running'])
        self.assertTrue(service.incident['active'])
        self.assertEqual(self.positions(service), [])
        self.assertIsNone(service.last_bars)

    def test_throttle_at_each_stage_persisted_and_no_followup_requests(self):
        service = self.service()
        service.command('start')
        for stage, expected in (('initial', 1), ('bars', 2), ('final', 4)):
            with self.subTest(stage=stage):
                self.transport.calls.clear()
                self.transport.batch_count = 0
                service.market_data.retry_until = 0
                self.transport.now += 180000
                def before(kind, symbol):
                    if ((stage == 'initial' and kind == 'batch') or (stage == 'bars' and kind == 'bars')
                            or (stage == 'final' and kind == 'batch' and self.transport.batch_count == 1)):
                        self.transport.throttle()
                self.transport.before = before
                service.cycle()
                self.assertEqual(len(self.transport.calls), expected)
                deadline = service.market_data.retry_until
                self.assertEqual(deadline, self.transport.now+120000)
                self.assertEqual(service.db.execute('SELECT retry_until FROM runtime WHERE id=1').fetchone()[0], deadline)
                self.assertEqual(self.positions(service), [])
                service.cycle()
                self.assertEqual(len(self.transport.calls), expected)

    def test_partial_initial_batch_never_opens_hold_account(self):
        service = self.service(profile='scalping-aggressiv-v1')
        service.command('hold-enable')
        service.command('start')
        self.transport.change_batch = lambda data, number: data[:1]
        service.cycle()
        self.assertFalse(service.hold.has_position)
        self.assertEqual([c[0] for c in self.transport.calls], ['batch'])


if __name__ == '__main__':
    unittest.main()
