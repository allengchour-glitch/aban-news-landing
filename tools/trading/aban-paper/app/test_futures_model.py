"""Reiner Tagesmodelltest mit künstlichen Preisen; kein Datenabruf oder Brokerzugriff."""
import unittest

import futures as F


class FuturesCostModelTest(unittest.TestCase):
    def model(self, targets, *, funding=0, lows=None):
        prices=[100.0]*len(targets)
        returns,liquidated,fees,paid_funding=F.lauf(targets,prices,lows or prices,prices,0,len(prices),funding)
        return F.kennz(returns,[]),liquidated,fees,paid_funding

    def test_flat_price_entry_fee_reduces_reported_equity_and_drawdown(self):
        metrics,liquidated,fees,funding=self.model([1.0,1.0])
        self.assertIsNone(liquidated)
        self.assertAlmostEqual(fees,0.0005,places=12)
        self.assertEqual(funding,0)
        self.assertAlmostEqual(metrics['endwert'],0.9995,places=12)
        self.assertAlmostEqual(metrics['einbruch'],-0.0005,places=12)

    def test_flat_price_exit_charges_both_sides(self):
        metrics,liquidated,fees,_=self.model([1.0,0.0,0.0])
        self.assertIsNone(liquidated)
        self.assertAlmostEqual(fees,0.001,places=12)
        self.assertAlmostEqual(metrics['endwert'],0.999,places=12)

    def test_direction_change_counts_close_and_new_entry_once(self):
        metrics,liquidated,fees,_=self.model([1.0,-1.0,-1.0])
        self.assertIsNone(liquidated)
        # Erst 1 Long, danach 0,9995 Short: Wechselumsatz 1,9995.
        self.assertAlmostEqual(fees,0.00149975,places=12)
        self.assertAlmostEqual(metrics['endwert'],0.99850025,places=12)

    def test_funding_and_fees_both_reach_reported_equity(self):
        for side,expected in [(1.0,0.9989),(-1.0,1.0001)]:
            with self.subTest(side=side):
                metrics,liquidated,fees,funding=self.model([side,side,side],funding=0.0001)
                self.assertIsNone(liquidated)
                self.assertAlmostEqual(fees,0.0005,places=12)
                self.assertAlmostEqual(funding,side*0.0006,places=12)
                self.assertAlmostEqual(metrics['endwert'],expected,places=12)

    def test_liquidation_still_uses_equity_after_fee_and_stops_at_zero(self):
        # Ohne Gebühr läge das Intraday-Eigenkapital von 0,05 über der
        # Mindestmarge 0,04525; nach 0,005 Gebühr liegt es darunter.
        metrics,liquidated,fees,funding=self.model([10.0,10.0],lows=[100.0,90.5])
        self.assertEqual(liquidated,1)
        self.assertAlmostEqual(fees,0.005,places=12)
        self.assertEqual(funding,0)
        self.assertEqual(metrics['endwert'],0)
        self.assertEqual(metrics['einbruch'],-1)


if __name__=='__main__':unittest.main()
