"""Persistiertes Abschlussjournal: vollständige Seiten ohne Börsenzugriff."""
import json
from concurrent.futures import ThreadPoolExecutor
from test_daytrading_autobot import ServiceFixture

class TradesTests(ServiceFixture):
    def append_exit(self, invalid=False):
        trade=dict(symbol='BTCUSDT',strategy='cross',side='long',entry=100,exit=101,amount=100,quantity=1,fees=.2,net=.8,time=1000,closed=2000)
        payload={} if invalid else dict(symbol='BTCUSDT',strategy='cross',trade=trade)
        self.service.db.execute("INSERT INTO journal(time,type,payload) VALUES(?, 'exit', ?)",(2000,json.dumps(payload)))
        self.service.db.commit()

    def test_all_pages_frozen_while_new_exits_arrive(self):
        for _ in range(121):self.append_exit()
        first=self.service.trade_page()
        self.assertEqual((first['totalRecords'],len(first['items'])),(121,50))
        self.append_exit()
        second=self.service.trade_page(first['nextBefore'],first['throughId'])
        third=self.service.trade_page(second['nextBefore'],first['throughId'])
        ids=[i['id'] for p in (first,second,third) for i in p['items']]
        self.assertEqual(len(ids),121);self.assertEqual(len(set(ids)),121)
        self.assertIsNone(third['nextBefore']);self.assertEqual(second['totalRecords'],121)
        self.assertEqual(self.service.trade_page()['totalRecords'],122)

    def test_invalid_record_visible_and_no_trading_lock_needed(self):
        self.append_exit(True)
        with ThreadPoolExecutor() as pool:
            with self.service.lock:
                page=pool.submit(self.service.trade_page).result(timeout=2)
        self.assertEqual(page['totalRecords'],1)
        self.assertFalse(page['items'][0]['valid']);self.assertIsNone(page['items'][0]['trade'])

    def test_invalid_cursor_and_empty_history(self):
        self.assertEqual(self.service.trade_page()['items'],[])
        for value in (-1,True,2**63,'1'):
            with self.assertRaises(ValueError):self.service.trade_page(before=value)
        with self.assertRaises(ValueError):self.service.trade_page(through=2**62)
