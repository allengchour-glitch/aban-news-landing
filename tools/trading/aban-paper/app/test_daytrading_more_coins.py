"""Sechs öffentliche Papiermärkte, Migration und Schutz ohne Börsenaufrufe."""
import json
from daytrading_autobot import PaperService, PAPER_SYMBOLS
from test_daytrading_autobot import ServiceFixture

class MoreCoinsTests(ServiceFixture):
    def test_existing_books_and_journal_survive_extension_and_restart(self):
        self.trade()
        old=json.loads(json.dumps(self.service.arena['books']))
        count=self.service.status()['journalCount']
        self.service.close()
        self.service=PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now,more_coins=True)
        self.assertEqual(len(self.service.arena['books']),24)
        for before,after in zip(old,self.service.arena['books']):
            self.assertEqual(before['account'],after['account'])
            self.assertEqual(before['totals'],after['totals'])
        self.assertGreaterEqual(self.service.status()['journalCount'],count)
        self.assertEqual(self.service.status()['settings']['markets'],list(PAPER_SYMBOLS))
        self.assertEqual(self.service.performance()['summary']['count'],0)
        self.service.close()
        self.service=PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now)
        self.assertEqual(self.service.symbols,PAPER_SYMBOLS)
        self.assertEqual(len(self.service.arena['books']),24)

    def test_all_markets_analyzed_with_same_aggregate_limits(self):
        self.service.close()
        self.service=PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now,more_coins=True,continuous=True)
        self.service.command('start');self.service.cycle()
        self.assertEqual(set(self.service.analysis['reports']),set(PAPER_SYMBOLS))
        for _ in range(4):self.f.now+=15000;self.service.cycle()
        self.f.cross=True;self.f.price=102;self.service.cycle()
        status=self.service.status()
        self.assertLessEqual(status['parallel']['openPositions'],8)
        self.assertLessEqual(status['parallel']['amount'],800)
        self.assertLessEqual(status['parallel']['stopRisk'],12)
        self.assertEqual({s for s,k in self.f.calls},set(PAPER_SYMBOLS))
