"""Synthetischer Nachweis zusätzlicher Papierchancen, kein Gewinn-/Häufigkeitsnachweis."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

# Nur Testauswahl: denselben Nachweis gegen eine installierte Altversion ausführen.
APP=Path(os.environ.get('ABAN_TEST_BOT_ROOT',str(Path(__file__).resolve().parent))).resolve()
sys.path.insert(0,str(APP))
import daytrading_autobot as A

T=1800000000000
BASE_MARKETS=('BTCUSDT','ETHUSDT','DOGEUSDT')
NEW_MARKETS=('SOLUSDT','BNBUSDT','XRPUSDT')
SIX_MARKETS=BASE_MARKETS+NEW_MARKETS
PROFILE='scalping-aggressiv-v1'


class SyntheticMarkets:
    """Nur gewählte neue Märkte erhalten eine abgeschlossene Crossover-Kerze."""
    def __init__(self,targets):
        self.now=T
        self.targets=set(targets)
        self.signal_enabled=False
        self.calls=[]

    def fetch(self,symbol,kind):
        self.calls.append((symbol,kind))
        signal=self.signal_enabled and symbol in self.targets
        if kind=='quote':
            bid=102 if signal else 100
            return {'bid':bid,'ask':bid+.001,'time':self.now,'bookRequestedAt':self.now}
        if kind!='bars':raise AssertionError('Unbekannte synthetische Datenart')
        rows=[]
        for i in range(25):
            stamp=self.now-(25-i)*60000
            price=102 if signal and i==24 else 100
            rows.append([stamp,price,price+.3,price-.3,price,.85 if i==24 else 1,stamp+59999])
        return rows


class SixMarketOpportunityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # Auch versehentliche Rückfälle auf echte Börsendaten müssen den Test stoppen.
        self.network=patch.object(A.MarketData,'get',side_effect=AssertionError('Echte Marktabfrage im Offline-Test'))
        self.network.start();self.addCleanup(self.network.stop)

    def service(self,name,symbols,fixture):
        service=A.PaperService(Path(self.tmp.name)/(name+'.sqlite3'),profile=PROFILE,
                               symbols=symbols,continuous=True,fetch=fixture.fetch,clock=lambda:fixture.now)
        self.addCleanup(service.close)
        return service

    def activate_and_cross(self,services,fixture):
        for service in services:
            service.command('start');service.cycle()
        # Kein künstlicher Überwachungsausfall: Prüfungen bleiben unter 20 Sekunden Abstand.
        for _ in range(3):
            fixture.now+=15000
            for service in services:service.cycle()
        fixture.now+=15000;fixture.signal_enabled=True
        for service in services:service.cycle()

    def assert_limits(self,service):
        state=service.status();parallel=state['parallel'];settings=state['settings']
        self.assertEqual(state['profile'],PROFILE)
        self.assertTrue(state['paperOnly']);self.assertFalse(settings['execution']['privateOrders'])
        self.assertEqual(settings['amount'],100)
        self.assertEqual(parallel['maxPositions'],8)
        self.assertEqual(parallel['maxAmount'],800)
        self.assertEqual(parallel['maxStopRisk'],12)
        self.assertLessEqual(parallel['openPositions'],8)
        self.assertLessEqual(parallel['amount'],800)
        self.assertLessEqual(parallel['stopRisk'],12)
        return state

    @staticmethod
    def entries(service):
        return [event for event in service.journal_page()['events'] if event['type']=='entry']

    def test_each_added_market_produces_real_paper_entries_absent_from_three_market_baseline(self):
        for symbol in NEW_MARKETS:
            with self.subTest(new_market=symbol):
                fixture=SyntheticMarkets([symbol])
                baseline=self.service('baseline-'+symbol,BASE_MARKETS,fixture)
                expanded=self.service('six-'+symbol,SIX_MARKETS,fixture)
                self.activate_and_cross([baseline,expanded],fixture)
                self.assertEqual(self.entries(baseline),[])
                self.assertEqual(self.assert_limits(baseline)['parallel']['openPositions'],0)
                state=self.assert_limits(expanded)
                entries=self.entries(expanded)
                self.assertGreater(len(entries),0,'Zusätzlicher Markt erzeugt trotz passendem Setup keinen Papiereinstieg')
                self.assertEqual({event['data']['symbol'] for event in entries},{symbol})
                opened=[book for book in state['books'] if book['position']]
                self.assertEqual(len(opened),len(entries));self.assertEqual({book['symbol'] for book in opened},{symbol})
                for book in opened:
                    evidence=book['position']['scalping']
                    self.assertEqual(evidence['profile'],PROFILE)
                    self.assertGreater(evidence['quoteTime'],evidence['candleTime'])
                    self.assertTrue(all(check['passed'] for check in evidence['checks']))
                # Neuer Status-/Kerzenabruf derselben Kerze darf keinen weiteren Einstieg erzeugen.
                entry_ids=[event['id'] for event in entries]
                expanded.last_bars=None
                expanded.cycle()
                self.assertEqual([event['id'] for event in self.entries(expanded)],entry_ids)
                self.assertEqual(self.assert_limits(expanded)['parallel']['openPositions'],len(opened))
                self.assertNotIn('SHIBUSDT',state['settings']['markets'])

    def test_simultaneous_new_market_signals_share_existing_eight_position_budget(self):
        fixture=SyntheticMarkets(NEW_MARKETS)
        expanded=self.service('simultaneous-six',SIX_MARKETS,fixture)
        self.activate_and_cross([expanded],fixture)
        state=self.assert_limits(expanded)
        # Je neuer Markt gibt die Fixture drei gültige Regeln her; das gemeinsame Limit lässt acht zu.
        self.assertEqual(state['parallel']['openPositions'],8)
        self.assertEqual(state['parallel']['amount'],800)
        self.assertEqual(len(self.entries(expanded)),8)
        self.assertTrue(any(event['type']=='limit' for event in expanded.journal_page()['events']))
        self.assertTrue(all(event['data']['symbol'] in NEW_MARKETS for event in self.entries(expanded)))
        before=[event['id'] for event in self.entries(expanded)]
        expanded.last_bars=None;expanded.cycle()
        self.assertEqual([event['id'] for event in self.entries(expanded)],before)
        self.assert_limits(expanded)


if __name__=='__main__':unittest.main()
