"""Lokale Kurs-API: keine externe Verbindung und keine Handelssteuerung."""
import http.client
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import Mock

import daytrading_start as app
from daytrading_observation import ObservationSources


class ObservationHttpTests(unittest.TestCase):
    def setUp(self):
        self.loader = Mock(side_effect=AssertionError('Kein externer Abruf im Offline-Test'))
        self.old = app.Seite.observation_sources
        app.Seite.observation_sources = ObservationSources(enabled=False, loader=self.loader)
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), app.Seite)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.origin = 'http://127.0.0.1:' + str(self.server.server_port)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        app.Seite.observation_sources = self.old
        self.loader.assert_not_called()

    def get(self, path, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=3)
        try:
            connection.request('GET', path, headers=headers or {})
            response = connection.getresponse()
            return response.status, response.read(), response.getheader('Cache-Control')
        finally:
            connection.close()

    def test_public_selection_is_read_only_and_offline_flag_holds(self):
        status, body, cache = self.get('/api/markets/observation?symbol=MGC&range=1y')
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data['status'], 'disabled')
        self.assertEqual(data['instrument']['sourceSymbol'], 'GC=F')
        self.assertEqual(data['range'], '1y')
        self.assertFalse(data['ordersEnabled'])
        self.assertIsNone(data['quote'])
        self.assertEqual(cache, 'no-store')
        self.assertNotIn('controlToken', data)

    def test_queries_cannot_choose_arbitrary_network_target(self):
        for query in ('', '?symbol=AAPL', '?symbol=AAPL&range=',
                      '?symbol=AAPL&range=1y&range=1d', '?symbol=AAPL&range=20y',
                      '?symbol=https%3A%2F%2Fexample.invalid&range=1d',
                      '?symbol=AAPL&range=1d&url=https%3A%2F%2Fexample.invalid'):
            with self.subTest(query=query):
                self.assertEqual(self.get('/api/markets/observation' + query)[0], 400)

    def test_external_origins_and_changed_host_are_rejected(self):
        path = '/api/markets/observation?symbol=BTCUSDT&range=1d'
        for headers in ({'Origin': 'https://example.invalid'},
                        {'Sec-Fetch-Site': 'cross-site'}, {'Host': 'example.invalid'}):
            self.assertEqual(self.get(path, headers)[0], 403)
        self.assertEqual(self.get(path, {'Origin': self.origin})[0], 200)


if __name__ == '__main__':
    unittest.main()
