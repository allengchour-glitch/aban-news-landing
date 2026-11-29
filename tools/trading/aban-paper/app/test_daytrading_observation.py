"""Kursbeobachtung mit künstlichen Quellen; keine Konto-/Orderanfragen."""
import copy
import io
import json
import unittest
import urllib.error
from email.utils import formatdate
from unittest.mock import patch

import daytrading_observation as obs

NOW = 1794852000000


def yahoo(symbol='AAPL'):
    return {'chart': {'error': None, 'result': [{
        'meta': {'symbol': symbol, 'currency': 'USD', 'regularMarketPrice': 110,
                 'regularMarketTime': NOW // 1000 - 5, 'chartPreviousClose': 100},
        'timestamp': [NOW // 1000 - 900, NOW // 1000 - 600, NOW // 1000 - 300],
        'indicators': {'quote': [{'close': [100, 90, 110]}]},
    }]}}


def ticker(symbol='BTCUSDT'):
    return {'symbol': symbol, 'lastPrice': '110', 'openPrice': '100', 'closeTime': NOW - 1000}


def candles():
    return [[NOW - 900000, '100', '105', '90', '100', '1', NOW - 600001],
            [NOW - 600000, '100', '100', '90', '90', '1', NOW - 300001],
            [NOW - 300000, '90', '110', '90', '110', '1', NOW + 299999]]


class ObservationTests(unittest.TestCase):
    def source(self, loader, enabled=True):
        self.tasks, self.now = [], NOW
        return obs.ObservationSources(enabled=enabled, loader=loader, clock=lambda: self.now,
                                      schedule=self.tasks.append)

    def test_allowlist_has_all_catalog_markets_and_year_without_extra_hosts(self):
        self.assertEqual(len(obs.INSTRUMENTS), 31)
        self.assertEqual(set(obs.RANGES), {'1d', '5d', '1mo', '3mo', '1y'})
        self.assertIn('limit=366', obs.urls_for('BTCUSDT', '1y')[1])
        self.assertIn('interval=1h', obs.urls_for('BTCUSDT', '5d')[1])
        self.assertIn('GC%3DF', obs.urls_for('MGC', '1d')[0])
        self.assertIn('%5EGSPC', obs.urls_for('MES', '1y')[0])
        self.assertEqual(obs.INSTRUMENTS['MES']['unit'], 'Punkte')
        self.assertIn('kein bestätigter', obs.INSTRUMENTS['MGC']['referenceNote'])
        source = self.source(lambda _: self.fail('Kein Abruf erlaubt'))
        for symbol, period in [('http://localhost', '1d'), ('BTCUSDT', 'all'), ([], '1d'), ('AAPL', [])]:
            with self.assertRaises(ValueError):
                source.get(symbol, period)
        with patch.object(obs.urllib.request, 'build_opener') as opener:
            with self.assertRaises(ValueError):
                obs.download('http://169.254.169.254/latest/meta-data/')
            opener.assert_not_called()

    def test_binance_quote_is_separate_from_series_stats(self):
        quote, points = obs.parse_binance(ticker(), candles(), 'BTCUSDT', NOW)
        self.assertEqual(quote['price'], 110)
        self.assertEqual(quote['asOf'], NOW - 1000)
        self.assertAlmostEqual(quote['changePct'], 10)
        stats = obs.series_stats(points)
        self.assertAlmostEqual(stats['changePct'], 10)
        self.assertAlmostEqual(stats['maxDrawdownPct'], -10)
        self.assertEqual((stats['low'], stats['high'], stats['count']), (90, 110, 3))
        self.assertLess(stats['endAt'], quote['asOf'])
        self.assertIsNone(obs.series_stats(points[:1]))

    def test_wrong_symbol_bad_numbers_future_or_duplicate_points_rejected(self):
        mutations = [lambda t, c: t.update(symbol='ETHUSDT'),
                     lambda t, c: t.update(lastPrice=True),
                     lambda t, c: t.update(openPrice='0'),
                     lambda t, c: t.update(closeTime=NOW + 1),
                     lambda t, c: c[0].__setitem__(4, 'nan'),
                     lambda t, c: c[0].__setitem__(0, NOW + 1),
                     lambda t, c: c[1].__setitem__(0, c[0][0])]
        for mutate in mutations:
            t, c = ticker(), candles()
            mutate(t, c)
            with self.assertRaises(ValueError):
                obs.parse_binance(t, c, 'BTCUSDT', NOW)

    def test_yahoo_nullable_bars_not_zero_and_unknown_delay_not_live_claim(self):
        raw = yahoo()
        raw['chart']['result'][0]['indicators']['quote'][0]['close'][1] = None
        quote, points = obs.parse_yahoo(raw, 'AAPL', '1d', NOW)
        self.assertEqual(len(points), 2)
        self.assertEqual([p['close'] for p in points], [100, 110])
        self.assertIsNone(quote['delaySeconds'])
        self.assertEqual(quote['marketState'], 'unknown')
        self.assertAlmostEqual(quote['changePct'], 10)

    def test_yahoo_long_range_base_is_never_yesterday(self):
        raw = yahoo()
        for period in ('5d', '1mo', '3mo', '1y'):
            quote, _ = obs.parse_yahoo(raw, 'AAPL', period, NOW)
            self.assertIsNone(quote['change'])
            self.assertIsNone(quote['changePct'])
        raw['chart']['result'][0]['meta']['previousClose'] = 105
        quote, _ = obs.parse_yahoo(raw, 'AAPL', '1y', NOW)
        self.assertEqual(quote['change'], 5)

    def test_yahoo_rejects_wrong_identity_currency_future_and_malformed_series(self):
        mutations = [lambda r: r['meta'].update(symbol='TSLA'),
                     lambda r: r['meta'].update(currency='EUR'),
                     lambda r: r['meta'].update(regularMarketPrice=True),
                     lambda r: r['meta'].update(regularMarketTime=NOW // 1000 + 1),
                     lambda r: r.update(timestamp=[NOW // 1000]),
                     lambda r: r['indicators']['quote'][0].update(close=[None, None, None]),
                     lambda r: r['indicators']['quote'][0].update(close=[100, float('inf'), 110]),
                     lambda r: r.update(timestamp=[NOW // 1000 - 5] * 3)]
        for mutate in mutations:
            raw = yahoo()
            mutate(raw['chart']['result'][0])
            with self.assertRaises(ValueError):
                obs.parse_yahoo(raw, 'AAPL', '1d', NOW)

    def test_single_worker_latest_pending_selection_and_cached_copy(self):
        calls = []
        def loader(url):
            calls.append(url)
            if 'AAPL' in url:
                return yahoo()
            if 'MSFT' in url:
                return yahoo('MSFT')
            self.fail('Verdrängte Auswahl darf nicht abgerufen werden')
        source = self.source(loader)
        self.assertEqual(source.get('AAPL', '1d')['status'], 'loading')
        source.get('AAPL', '1d')
        source.get('TSLA', '1d')
        source.get('MSFT', '1d')
        self.assertEqual(len(self.tasks), 1)
        self.assertEqual(calls, [])
        self.tasks.pop()()
        self.assertEqual(len(calls), 2)
        self.assertIsNone(source.active)
        first = source.get('AAPL', '1d')
        first['quote']['price'] = -1
        first['instrument']['name'] = 'falsch'
        current = source.get('AAPL', '1d')
        self.assertEqual(current['quote']['price'], 110)
        self.assertEqual(current['instrument']['name'], 'Apple')
        self.assertEqual(len(self.tasks), 0)
        self.assertEqual(current['nextTry'], NOW + 120000)
        self.now += 120001
        self.assertEqual(source.get('AAPL', '1d')['status'], 'loading')
        self.assertEqual(len(self.tasks), 1)

    def test_crypto_refresh_thirty_seconds_no_requests_until_demand(self):
        calls = []
        def loader(url):
            calls.append(url)
            return ticker() if 'ticker/24hr' in url else candles()
        source = self.source(loader)
        source.get('BTCUSDT', '1d')
        self.tasks.pop()()
        current = source.get('BTCUSDT', '1d')
        self.assertEqual(current['nextTry'], NOW + 30000)
        self.assertEqual(len(calls), 2)
        self.now += 30001
        self.assertEqual(self.tasks, [])
        source.get('BTCUSDT', '1d')
        self.assertEqual(len(self.tasks), 1)

    def test_provider_429_backoff_all_symbols_and_ranges_not_other_provider(self):
        calls = []
        def loader(url):
            calls.append(url)
            if 'yahoo' in url:
                raise urllib.error.HTTPError(url, 429, 'secret-msg', {'Retry-After': '1800'}, None)
            return ticker() if 'ticker/24hr' in url else candles()
        source = self.source(loader)
        source.get('AAPL', '1d')
        source.get('TSLA', '1y')
        self.tasks.pop()()
        self.assertEqual(len(calls), 1)
        blocked = source.get('MSFT', '3mo')
        self.assertEqual(blocked['status'], 'error')
        self.assertEqual(blocked['nextTry'], NOW + 1800000)
        self.assertNotIn('secret-msg', json.dumps(blocked))
        self.assertEqual(self.tasks, [])
        source.get('BTCUSDT', '1d')
        self.tasks.pop()()
        self.assertEqual(len(calls), 3)
        self.now += 1800001
        source.get('MSFT', '3mo')
        self.assertEqual(len(self.tasks), 1)

    def test_retry_after_http_date_and_invalid_values(self):
        future = formatdate((NOW + 3600000) / 1000, usegmt=True)
        self.assertEqual(obs._retry_deadline(future, NOW), NOW + 3600000)
        for value in (None, '', 'nan', 'inf', '-1', '1', 'garbage'):
            self.assertEqual(obs._retry_deadline(value, NOW), NOW + 900000)

    def test_error_preserves_timestamped_prior_data_and_redacts_raw_exception(self):
        def loader(_):
            if self.now > NOW:
                raise RuntimeError('private-token-test')
            return yahoo()
        source = self.source(loader)
        source.get('AAPL', '1d')
        self.tasks.pop()()
        self.now += 120001
        source.get('AAPL', '1d')
        self.tasks.pop()()
        result = source.get('AAPL', '1d')
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['fetchedAt'], NOW)
        self.assertEqual(result['quote']['asOf'], NOW - 5000)
        self.assertNotIn('private-token-test', json.dumps(result))
        self.assertEqual(self.tasks, [])

    def test_disabled_sources_do_not_schedule_or_fetch(self):
        source = self.source(lambda _: self.fail('Kein Abruf im Offlinebetrieb'), enabled=False)
        result = source.get('AAPL', '1d')
        self.assertEqual(result['status'], 'disabled')
        self.assertEqual(self.tasks, [])
        self.assertIsNone(result['quote'])
        self.assertFalse(result['ordersEnabled'])

    def test_download_limits_bytes_timeout_and_disables_proxy_redirect(self):
        class Response(io.BytesIO):
            def __enter__(self):
                return self
            def __exit__(self, *args):
                self.close()
        with patch.object(obs.urllib.request, 'build_opener') as factory:
            factory.return_value.open.return_value = Response(b'{}')
            self.assertEqual(obs.download(obs.urls_for('AAPL', '1d')[0]), {})
            args, kwargs = factory.return_value.open.call_args
            self.assertEqual(kwargs['timeout'], 7)
            self.assertEqual(args[0].get_method(), 'GET')
            handlers = factory.call_args.args
            self.assertTrue(any(isinstance(h, obs._NoRedirect) for h in handlers))
            self.assertTrue(any(isinstance(h, obs.urllib.request.ProxyHandler) and h.proxies == {} for h in handlers))
            self.assertIsNone(obs._NoRedirect().redirect_request(None, None, 302, '', {}, 'http://localhost'))
            factory.return_value.open.return_value = Response(b'x' * (obs.MAX_BYTES + 1))
            with self.assertRaises(ValueError):
                obs.download(obs.urls_for('AAPL', '1d')[0])


if __name__ == '__main__':
    unittest.main()
