"""Getrenntes Bitcoin-Papierhalten mit künstlichen Buchkursen und SQLite."""
from decimal import Decimal, localcontext
import json
import math
from pathlib import Path
import sqlite3
import tempfile
import unittest

from daytrading_hold import PaperHold

NOW = 1800000000000


def quote(now=NOW, bid=99.9, ask=100.):
    return {'bid': bid, 'ask': ask, 'time': now, 'bookRequestedAt': now}


class PaperHoldTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'paper.sqlite3'
        self.db = sqlite3.connect(self.path)
        self.hold = PaperHold(self.db)

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def reload(self):
        self.db.close()
        self.db = sqlite3.connect(self.path)
        self.hold = PaperHold(self.db)

    def stored(self):
        return json.loads(self.db.execute('SELECT payload FROM paper_hold_state WHERE id=1').fetchone()[0])

    def open(self):
        self.hold.set_enabled(True)
        self.hold.apply_quote(quote(), NOW, True)
        self.assertTrue(self.hold.has_position)

    def test_default_off_waiting_and_open_permission_are_separate(self):
        self.assertFalse(self.hold.enabled)
        self.assertEqual(self.hold.status(None, NOW)['state'], 'off')
        self.assertFalse(self.hold.status(None, NOW)['takeProfitEnabled'])
        self.assertEqual(self.hold.status(None, NOW)['takeProfitNet'], .25)
        self.hold.set_enabled(True)
        self.assertEqual(self.hold.status(None, NOW)['state'], 'waiting')
        self.assertIsNone(self.hold.apply_quote(quote(), NOW, False))
        self.assertFalse(self.hold.has_position)
        self.assertEqual(self.hold.status(quote(), NOW)['fees'], 0)
        self.hold.apply_quote(quote(), NOW, True)
        status = self.hold.status(quote(), NOW)
        self.assertEqual((status['state'], status['amount'], status['symbol']), ('open', 100, 'BTCUSDT'))
        self.assertEqual((status['entryPrice'], status['entryAt']), (100, NOW))
        self.assertAlmostEqual(status['fees'], .05)
        self.assertEqual(status['closedNet'], 0)

    def test_entry_uses_ask_mark_uses_bid_and_both_costs_are_in_open_net(self):
        self.open()
        status = self.hold.status(quote(), NOW)
        expected = Decimal('99.9') - Decimal('100') - Decimal('.05') - Decimal('99.9') * Decimal('.0005')
        self.assertEqual(status['entryPrice'], 100)
        self.assertEqual(status['markPrice'], 99.9)
        self.assertAlmostEqual(status['openNet'], float(expected))
        self.assertEqual(self.stored()['position']['entryFee'], '0.0500')

    def test_hold_has_no_automatic_stop_target_or_repeated_entry_fee(self):
        self.open()
        for index, (bid, ask) in enumerate(((1., 1.01), (1000000., 1000001.), (99., 100.)), 1):
            q = quote(NOW + index * 1000, bid, ask)
            self.hold.apply_quote(q, NOW + index * 1000, True)
            self.assertTrue(self.hold.has_position)
            status = self.hold.status(q, NOW + index * 1000)
            self.assertEqual(status['closedTrades'], 0)
            self.assertAlmostEqual(status['fees'], .05)
            self.assertEqual(status['entryPrice'], 100)

    def test_take_profit_uses_bid_net_after_both_fees_not_gross_or_ask(self):
        self.open(); self.hold.set_take_profit(True)
        below = quote(NOW + 1000, 100.35, 110.)
        self.hold.apply_quote(below, NOW + 1000, True)
        self.assertTrue(self.hold.has_position)
        self.assertAlmostEqual(self.hold.status(below, NOW + 1000)['openNet'], .249825)
        above = quote(NOW + 2000, 100.36, 110.)
        self.hold.apply_quote(above, NOW + 2000, True)
        status = self.hold.status(above, NOW + 2000)
        self.assertFalse(status['hasPosition']); self.assertTrue(status['enabled'])
        self.assertEqual((status['state'], status['closedTrades'], status['lastExitReason']),
                         ('waiting', 1, 'take-profit'))
        self.assertAlmostEqual(status['closedNet'], .25982)
        self.assertAlmostEqual(status['fees'], .10018)

    def test_take_profit_reentry_requires_new_request_and_receipt_even_after_restart_and_toggle(self):
        self.open(); self.hold.set_take_profit(True)
        exited = quote(NOW + 1000, 110., 110.1)
        self.hold.apply_quote(exited, NOW + 1050, True)
        self.reload()
        self.assertTrue(self.hold.status(None, NOW + 1050)['takeProfitEnabled'])
        self.hold.set_take_profit(False); self.hold.set_take_profit(True)
        for q in (exited, quote(NOW + 1050, 110., 110.1),
                  {**quote(NOW + 1051, 110., 110.1), 'bookRequestedAt': NOW + 1050},
                  {**quote(NOW + 1051, 110., 110.1), 'bookRequestedAt': NOW + 1000}):
            self.hold.apply_quote(q, NOW + 1051, True)
            self.assertFalse(self.hold.has_position)
            self.assertEqual(self.hold.status(q, NOW + 1051)['closedTrades'], 1)
        newer = quote(NOW + 1051, 110., 110.1)
        self.hold.apply_quote(newer, NOW + 1051, True)
        self.assertTrue(self.hold.has_position)
        status = self.hold.status(newer, NOW + 1051)
        self.assertEqual(status['amount'], 100)
        self.assertEqual(status['entryPrice'], 110.1)
        self.assertAlmostEqual(status['closedNet'], 9.895)
        self.assertAlmostEqual(status['fees'], .155)
        with localcontext() as ctx:
            ctx.prec = 50
            self.assertEqual(Decimal(self.stored()['position']['quantity']), Decimal(100) / Decimal('110.1'))

    def test_take_profit_respects_pause_freshness_and_manual_close_precedence(self):
        self.open(); self.hold.set_take_profit(True)
        profit = quote(NOW + 1000, 110., 110.1)
        self.hold.apply_quote(profit, NOW + 1000, False)
        self.hold.apply_quote(profit, NOW + 11001, True)
        self.hold.apply_quote(quote(NOW - 1, 110., 110.1), NOW + 1, True)
        self.assertTrue(self.hold.has_position)
        self.hold.set_enabled(False)
        loss = quote(NOW + 12000, 90., 90.1)
        self.hold.apply_quote(loss, NOW + 12000, False)
        status = self.hold.status(loss, NOW + 12000)
        self.assertEqual((status['state'], status['closedTrades'], status['lastExitReason']), ('off', 1, 'manual'))
        self.assertAlmostEqual(status['closedNet'], -10.095)
        self.assertTrue(status['takeProfitEnabled'])

    def test_take_profit_preference_change_is_durable_and_does_not_trade(self):
        self.open()
        before = self.stored()
        self.hold.set_take_profit(True); self.reload()
        after = self.stored()
        self.assertTrue(after.pop('takeProfitEnabled'))
        before.pop('takeProfitEnabled')
        self.assertEqual(after, before)
        self.hold.set_take_profit(False); self.reload()
        self.assertFalse(self.hold.status(None, NOW)['takeProfitEnabled'])
        self.hold.apply_quote(quote(NOW + 1000, 1000., 1001.), NOW + 1000, True)
        self.assertTrue(self.hold.has_position)

    def legacy(self):
        state = self.stored()
        state['version'] = 1
        del state['takeProfitEnabled']; del state['lastExitReason']
        raw = json.dumps(state)
        with self.db:
            self.db.execute('UPDATE paper_hold_state SET payload=? WHERE id=1', (raw,))
        return state, raw

    def test_migration_preserves_exact_open_position_costs_and_closed_history(self):
        self.open(); self.hold.set_enabled(False)
        self.hold.apply_quote(quote(NOW + 1000, 110., 111.), NOW + 1000, False)
        self.hold.set_enabled(True)
        self.hold.apply_quote(quote(NOW + 2000, 110., 111.), NOW + 2000, True)
        self.hold.set_enabled(False)
        legacy, _ = self.legacy()
        self.reload()
        state = self.stored()
        self.assertEqual(state['version'], 2)
        self.assertFalse(state['takeProfitEnabled']); self.assertIsNone(state['lastExitReason'])
        for key in legacy:
            if key != 'version': self.assertEqual(state[key], legacy[key])
        self.assertEqual(self.hold.status(None, NOW + 2000)['state'], 'closing')
        self.hold.apply_quote(quote(NOW + 3000, 120., 121.), NOW + 3000, False)
        self.assertEqual(self.hold.status(None, NOW + 3000)['closedTrades'], 2)

    def test_migration_failure_keeps_v1_and_corrupt_v1_is_not_migrated(self):
        self.open()
        legacy, raw = self.legacy()
        with self.db:
            self.db.execute("CREATE TRIGGER fail_hold BEFORE UPDATE ON paper_hold_state BEGIN SELECT RAISE(ABORT,'synthetic'); END")
        with self.assertRaises(sqlite3.IntegrityError): PaperHold(self.db)
        self.assertEqual(self.db.execute('SELECT payload FROM paper_hold_state WHERE id=1').fetchone()[0], raw)
        with self.db: self.db.execute('DROP TRIGGER fail_hold')
        legacy['position']['quantity'] = '2'
        raw = json.dumps(legacy)
        with self.db: self.db.execute('UPDATE paper_hold_state SET payload=? WHERE id=1', (raw,))
        with self.assertRaises(ValueError): PaperHold(self.db)
        self.assertEqual(self.db.execute('SELECT payload FROM paper_hold_state WHERE id=1').fetchone()[0], raw)

    def test_disable_waits_for_fresh_quote_across_restart_then_closes_without_open_permission(self):
        self.open()
        self.hold.set_enabled(False)
        self.hold.apply_quote(quote(), NOW + 10001, False)
        status = self.hold.status(quote(), NOW + 10001)
        self.assertEqual(status['state'], 'closing')
        self.assertIsNone(status['markPrice']); self.assertIsNone(status['openNet'])
        self.assertFalse(status['quoteFresh']); self.assertTrue(status['hasPosition'])
        self.reload()
        self.assertFalse(self.hold.enabled); self.assertTrue(self.hold.has_position)
        fresh = quote(NOW + 11000, 110., 110.1)
        self.hold.apply_quote(fresh, NOW + 11000, False)
        status = self.hold.status(fresh, NOW + 11000)
        self.assertEqual((status['state'], status['closedTrades']), ('off', 1))
        self.assertAlmostEqual(status['closedNet'], 9.895)
        self.assertAlmostEqual(status['fees'], .105)
        self.assertIsNone(status['entryPrice']); self.assertIsNone(status['entryAt'])
        self.assertEqual(self.stored()['lastExit']['exitFee'], '0.05500')
        self.reload()
        self.assertEqual(self.hold.status(None, NOW + 12000)['closedTrades'], 1)
        self.assertAlmostEqual(self.hold.status(None, NOW + 12000)['closedNet'], 9.895)

    def test_old_quote_cannot_close_persisted_entry_even_inside_ten_second_window(self):
        self.open(); self.hold.set_enabled(False); self.reload()
        for q in (quote(NOW - 1), {**quote(NOW + 10), 'bookRequestedAt': NOW - 1}):
            self.hold.apply_quote(q, NOW + 100, False)
            self.assertTrue(self.hold.has_position)
            self.assertTrue(self.hold.status(q, NOW + 100)['quoteFresh'])
        self.hold.apply_quote(quote(NOW + 100, 101., 101.01), NOW + 100, False)
        self.assertFalse(self.hold.has_position)

    def test_just_used_quote_can_mark_entry_but_cannot_backdate_exit(self):
        self.hold.set_enabled(True)
        q = {**quote(NOW - 50), 'bookRequestedAt': NOW - 100}
        self.hold.apply_quote(q, NOW, True)
        status = self.hold.status(q, NOW)
        self.assertEqual(status['entryAt'], NOW)
        self.assertTrue(status['quoteFresh']); self.assertEqual(status['markPrice'], 99.9)
        self.assertIsNotNone(status['openNet'])
        self.hold.set_enabled(False)
        self.hold.apply_quote(q, NOW + 1, False)
        self.assertTrue(self.hold.has_position)
        self.hold.apply_quote(quote(NOW + 1, 101., 101.1), NOW + 1, False)
        self.assertFalse(self.hold.has_position)

    def test_bad_missing_future_or_out_of_order_quote_does_not_open(self):
        self.hold.set_enabled(True)
        cases = [None, {}, quote(NOW - 10001), quote(NOW + 1),
                 {**quote(), 'bookRequestedAt': NOW + 1}, {**quote(), 'time': True},
                 {**quote(), 'bookRequestedAt': None}, {**quote(), 'symbol': 'ETHUSDT'},
                 {**quote(), 'bid': True}, {**quote(), 'bid': '99.9'},
                 {**quote(), 'bid': math.nan}, {**quote(), 'ask': math.inf},
                 {**quote(), 'ask': 0}, {**quote(), 'bid': 101},
                 {**quote(), 'time': NOW - 1, 'bookRequestedAt': NOW}]
        for q in cases:
            self.hold.apply_quote(q, NOW, True)
            self.assertFalse(self.hold.has_position)
            self.assertFalse(self.hold.status(q, NOW)['quoteFresh'])
        self.assertEqual(self.stored()['fees'], '0')

    def test_duplicate_quote_does_not_close_twice_and_reentry_requires_explicit_enable(self):
        self.open(); self.hold.set_enabled(False)
        q = quote(NOW + 1000, 101., 101.01)
        self.hold.apply_quote(q, NOW + 1000, True)
        self.hold.apply_quote(q, NOW + 1000, True)
        first = self.hold.status(q, NOW + 1000)
        self.assertEqual(first['closedTrades'], 1); self.assertFalse(first['hasPosition'])
        self.hold.set_enabled(True)
        self.hold.apply_quote(q, NOW + 1000, False)
        self.assertFalse(self.hold.has_position)
        newer = quote(NOW + 2000, 101., 102.)
        self.hold.apply_quote(newer, NOW + 2000, True)
        self.assertTrue(self.hold.has_position)
        self.assertAlmostEqual(self.hold.status(newer, NOW + 2000)['fees'], first['fees'] + .05)
        self.assertEqual(self.hold.status(newer, NOW + 2000)['closedTrades'], 1)

    def test_write_failure_does_not_change_enabled_or_position_in_memory(self):
        with self.db:
            self.db.execute("CREATE TRIGGER fail_hold BEFORE UPDATE ON paper_hold_state BEGIN SELECT RAISE(ABORT,'synthetic'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.hold.set_enabled(True)
        with self.assertRaises(sqlite3.IntegrityError): self.hold.set_take_profit(True)
        self.assertFalse(self.hold.enabled); self.assertFalse(self.stored()['enabled'])
        self.assertFalse(self.hold.status(None, NOW)['takeProfitEnabled'])
        with self.db: self.db.execute('DROP TRIGGER fail_hold')
        self.hold.set_enabled(True)
        with self.db:
            self.db.execute("CREATE TRIGGER fail_hold BEFORE UPDATE ON paper_hold_state BEGIN SELECT RAISE(ABORT,'synthetic'); END")
        with self.assertRaises(sqlite3.IntegrityError): self.hold.apply_quote(quote(), NOW, True)
        self.assertFalse(self.hold.has_position); self.assertIsNone(self.stored()['position'])
        self.assertEqual(self.stored()['fees'], '0')

    def test_close_rollback_preserves_holding_and_costs(self):
        self.open(); self.hold.set_enabled(False)
        with self.db:
            self.db.execute("CREATE TRIGGER fail_hold BEFORE UPDATE ON paper_hold_state BEGIN SELECT RAISE(ABORT,'synthetic'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.hold.apply_quote(quote(NOW + 1000, 110., 111.), NOW + 1000, False)
        self.assertTrue(self.hold.has_position)
        status = self.hold.status(None, NOW + 1000)
        self.assertEqual(status['closedTrades'], 0); self.assertEqual(status['closedNet'], 0)
        self.assertAlmostEqual(status['fees'], .05)

    def test_unrelated_transaction_and_tables_are_not_committed_or_modified(self):
        self.db.execute('CREATE TABLE unrelated (value TEXT)')
        self.db.execute("INSERT INTO unrelated VALUES ('pending')")
        with self.assertRaisesRegex(RuntimeError, 'fremde Transaktion'):
            self.hold.set_enabled(True)
        self.assertTrue(self.db.in_transaction)
        self.db.rollback()
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM unrelated').fetchone()[0], 0)
        self.assertFalse(self.hold.enabled)

    def test_stale_instance_cannot_overwrite_durable_state(self):
        second = PaperHold(self.db)
        self.hold.set_enabled(True)
        with self.assertRaisesRegex(RuntimeError, 'außerhalb dieser Instanz'):
            second.set_enabled(True)
        self.assertTrue(self.stored()['enabled']); self.assertFalse(second.enabled)

    def test_corrupt_position_is_not_silently_reset(self):
        self.open()
        damaged = self.stored(); damaged['position']['quantity'] = '2'
        raw = json.dumps(damaged)
        with self.db: self.db.execute('UPDATE paper_hold_state SET payload=? WHERE id=1', (raw,))
        with self.assertRaises(ValueError): PaperHold(self.db)
        self.assertEqual(self.db.execute('SELECT payload FROM paper_hold_state WHERE id=1').fetchone()[0], raw)

    def test_json_safe_under_extreme_values_and_invalid_control_types(self):
        for value in (1, None, 'false'):
            with self.assertRaises(ValueError): self.hold.set_enabled(value)
            with self.assertRaises(ValueError): self.hold.set_take_profit(value)
            with self.assertRaises(ValueError): self.hold.apply_quote(quote(), NOW, value)
        self.hold.set_enabled(True)
        self.hold.apply_quote(quote(NOW, 5e-324, 5e-324), NOW, True)
        self.assertFalse(self.hold.has_position)
        self.hold.apply_quote(quote(NOW, 1., 1.), NOW, True)
        self.hold.set_enabled(False)
        extreme = quote(NOW + 1000, 1e308, 1e308)
        self.hold.apply_quote(extreme, NOW + 1000, False)
        status = self.hold.status(extreme, NOW + 1000)
        self.assertTrue(status['hasPosition']); self.assertIsNone(status['openNet'])
        self.assertFalse(status['quoteFresh'])
        json.dumps(status, allow_nan=False)


if __name__ == '__main__':
    unittest.main()
