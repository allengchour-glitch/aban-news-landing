"""Deterministische Quellenprüfungen ohne Netzwerk, Telegram oder Orders."""
import io
import unittest
import urllib.error
from email.message import Message
from unittest.mock import patch
import daytrading_sources as S

RSS = b'''<rss><channel><item><title>Fed &amp; Daten</title><link>https://www.federalreserve.gov/new.htm</link><pubDate>Sat, 14 Nov 2026 12:00:00 GMT</pubDate></item><item><title>Unsicher</title><link>javascript:alert(1)</link><pubDate>Sat, 14 Nov 2026 12:00:00 GMT</pubDate></item></channel></rss>'''
ICS = b'''BEGIN:VCALENDAR\nBEGIN:VEVENT\nDTSTART;TZID=US-Eastern:20261117T083000\nSUMMARY:Consumer Price\n Index\nEND:VEVENT\nEND:VCALENDAR'''

class SourcesTests(unittest.TestCase):
    def test_rss_sourced_dates_and_links(self):
        data = S.parse_news(RSS, 'fed')
        self.assertEqual(len(data['items']), 1)
        self.assertEqual(data['items'][0]['title'], 'Fed & Daten')
        self.assertGreater(data['items'][0]['publishedAt'], 0)
        self.assertEqual(S.parse_news(RSS, 'coindesk')['items'], [])

    def test_xml_entities_rejected(self):
        with self.assertRaises(ValueError):
            S.parse_news(b'<!DOCTYPE rss [<!ENTITY x "evil">]><rss/>', 'fed')

    def test_calendar_folding_and_timezone(self):
        data = S.parse_calendar(ICS)
        self.assertEqual(data['items'][0]['title'], 'Consumer PriceIndex')
        self.assertEqual(data['items'][0]['timezone'], 'US-Eastern')
        self.assertEqual(data['skipped'], 0)

    def test_calendar_unknown_times_and_recurrences_are_not_guessed(self):
        invalid = ICS.replace(b'US-Eastern', b'unknown')
        self.assertEqual(S.parse_calendar(invalid)['skipped'], 1)
        repeated = ICS.replace(b'END:VEVENT', b'RRULE:FREQ=DAILY\nEND:VEVENT')
        self.assertEqual(S.parse_calendar(repeated)['skipped'], 1)
        cancelled = ICS.replace(b'END:VEVENT', b'STATUS:CANCELLED\nEND:VEVENT')
        self.assertEqual(S.parse_calendar(cancelled)['items'], [])

    def test_cache_nonblocking_only_one_inflight_per_source(self):
        tasks, now = [], [1800000000000]
        cache = S.ContextSources(loader=lambda url: ICS if url.endswith('.ics') else RSS, clock=lambda: now[0], schedule=tasks.append)
        first = cache.get()
        self.assertEqual(len(tasks), 3)
        self.assertTrue(all(s['status'] == 'loading' for s in first['sources']))
        cache.get()
        self.assertEqual(len(tasks), 3)
        for task in tasks: task()
        self.assertTrue(all(s['status'] == 'ok' for s in cache.get()['sources']))
        now[0] += 299999
        cache.get()
        self.assertEqual(len(tasks), 3)
        now[0] += 1
        cache.get()
        self.assertEqual(len(tasks), 6)

    def test_retry_after_respected_and_other_sources_survive(self):
        tasks, now = [], [1800000000000]
        headers = Message(); headers['Retry-After'] = '3600'
        def load(url):
            if 'coindesk' in url: raise urllib.error.HTTPError(url, 429, 'rate', headers, None)
            return ICS if url.endswith('.ics') else RSS
        cache = S.ContextSources(loader=load, clock=lambda: now[0], schedule=tasks.append)
        cache.get()
        for task in tasks: task()
        states = {s['id']: s for s in cache.get()['sources']}
        self.assertGreaterEqual(states['coindesk']['nextTry'], now[0] + 3600000)
        self.assertEqual(states['fed']['status'], 'ok')
        self.assertEqual(states['bls']['status'], 'ok')

    def test_failed_refresh_keeps_old_data_marked_error(self):
        cache = S.ContextSources(loader=lambda _: RSS)
        cache.refresh('fed')
        old = cache.state['fed']['items']
        cache.loader = lambda _: (_ for _ in ()).throw(ValueError('parse'))
        cache.refresh('fed')
        self.assertEqual(cache.state['fed']['items'], old)
        self.assertEqual(cache.state['fed']['status'], 'error')

    def test_disabled_sources_never_schedule(self):
        tasks = []
        cache = S.ContextSources(enabled=False, schedule=tasks.append)
        self.assertFalse(cache.get()['enabled'])
        self.assertEqual(tasks, [])

    def test_download_limit(self):
        with patch.object(S.urllib.request, 'urlopen', return_value=io.BytesIO(b'x' * (S.MAX_BYTES + 1))):
            with self.assertRaises(ValueError):
                S.download('https://www.bls.gov/schedule/news_release/bls.ics')

    def test_local_endpoint_rejects_foreign_hosts_and_arbitrary_source_urls(self):
        import json
        import threading
        import urllib.request
        from http.server import ThreadingHTTPServer
        import daytrading_start as app
        previous = app.Seite.context_sources
        app.Seite.context_sources = S.ContextSources(enabled=False)
        server = ThreadingHTTPServer(('127.0.0.1', 0), app.Seite)
        worker = threading.Thread(target=server.serve_forever, daemon=True); worker.start()
        base = 'http://127.0.0.1:' + str(server.server_port)
        try:
            with urllib.request.urlopen(base + '/api/market-context', timeout=2) as response:
                self.assertEqual(response.headers.get_content_type(), 'application/json')
                data = json.load(response)
            self.assertEqual({s['id'] for s in data['sources']}, {'bls', 'fed', 'coindesk'})
            self.assertFalse(data['enabled'])
            for path, headers, code in [('/api/market-context', {'Host': 'foreign.invalid'}, 403),
                                        ('/api/market-context', {'Sec-Fetch-Site': 'cross-site'}, 403),
                                        ('/api/market-context?url=https://foreign.invalid', {}, 404)]:
                with self.assertRaises(urllib.error.HTTPError) as caught:
                    urllib.request.urlopen(urllib.request.Request(base + path, headers=headers), timeout=2)
                self.assertEqual(caught.exception.code, code)
        finally:
            server.shutdown(); server.server_close(); worker.join(2); app.Seite.context_sources = previous

if __name__ == '__main__':
    unittest.main()
