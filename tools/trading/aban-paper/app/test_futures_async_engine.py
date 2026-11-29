"""Synthetische Ausfälle am dauerhaften Orderzustand, ohne Börsenverbindung."""
from decimal import Decimal as D
from pathlib import Path
import tempfile
import unittest

from futures_async.engine import Engine, Signal
from futures_async.journal import Journal
from futures_async.orders import BrokerUnknown, OrderState, Snapshot
from futures_async.risk import Instrument, Quote, RiskConfig


class FakeBroker:
    def __init__(self):
        self.equity = D(100)
        self.position = D(0)
        self.open_orders = ()
        self.orders = []
        self.results = {}
        self.events = []
        self.failure = None

    async def snapshot(self):
        return Snapshot(self.equity, self.position, self.open_orders)

    async def place(self, order, *, before_send=None):
        self.orders.append(order)
        self.events.append("place")
        if self.failure == "unknown":
            raise BrokerUnknown("Transport abgerissen")
        if self.failure == "rest" and not order.reduce_only:
            state = OrderState(order.client_id, "PARTIALLY_FILLED", order.quantity / 2)
            self.position += state.executed
            self.open_orders = (order.client_id,)
        else:
            state = OrderState(order.client_id, "FILLED", order.quantity)
            self.position += order.quantity if order.side == "BUY" else -order.quantity
        self.results[order.client_id] = state
        return state

    async def lookup(self, client_id):
        self.events.append("lookup")
        return self.results.get(client_id)

    async def cancel(self, client_id):
        self.events.append("cancel")
        self.open_orders = ()
        result = OrderState(client_id, "CANCELED", self.results[client_id].executed)
        self.results[client_id] = result
        return result


class EngineTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "orders.sqlite"
        self.journal = await self.enterAsyncContext(Journal(self.path, "paper:BTCUSDT"))
        self.broker = FakeBroker()
        self.ms = 1_800_000_000_000
        self.mono = 5.0
        self.instrument = Instrument("BTCUSDT", D("0.01"), D("0.001"), D("0.001"), D(5))
        self.engine = await self.make_engine()
        self.quote = Quote("BTCUSDT", D("99.99"), D("100"), D(2), D(2), self.ms, self.mono)
        self.signal = Signal("BUY", D("0.5"), self.ms - 1)

    async def make_engine(self):
        engine = Engine(self.broker, self.journal, self.instrument, RiskConfig(),
                        wall=lambda: self.ms, monotonic=lambda: self.mono)
        await engine.load()
        return engine

    async def test_timeout_then_restart_reconciles_without_resending(self):
        self.broker.failure = "unknown"
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "order-unbestaetigt")
        sent = self.broker.orders[0]
        self.engine = await self.make_engine()
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "order-unbestaetigt")
        self.assertEqual(self.broker.orders, [sent])
        self.broker.position = sent.quantity
        self.broker.results[sent.client_id] = OrderState(sent.client_id, "FILLED", sent.quantity)
        self.broker.failure = None
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "order-abgeglichen")
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "position-offen")
        self.assertEqual(self.broker.orders, [sent])

    async def test_hard_circuit_stops_open_order_then_reduces_partial_position(self):
        self.engine.tif = "GTX"
        self.broker.failure = "rest"
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "order-partially_filled")
        partial = self.broker.position
        self.broker.equity = D("96")
        self.assertEqual(await self.engine.step(lambda: None), "storno-abgleich")
        self.assertTrue((await self.journal.read())["drawdown"]["latched"])
        self.assertEqual(self.broker.open_orders, ())
        self.assertEqual(await self.engine.step(lambda: None), "order-abgeglichen")
        self.assertEqual(await self.engine.step(lambda: None), "order-filled")
        exit_order = self.broker.orders[-1]
        self.assertTrue(exit_order.reduce_only)
        self.assertIsNone(exit_order.limit)
        self.assertEqual((exit_order.side, exit_order.quantity), ("SELL", partial))
        self.assertEqual(self.broker.position, 0)
        self.assertLess(self.broker.events.index("cancel"), len(self.broker.events) - 1)
        await self.engine.step(lambda: None)
        self.ms += 86_400_000
        self.broker.equity = D(110)
        self.engine = await self.make_engine()
        self.assertEqual(await self.engine.step(lambda: None), "not-aus")
        await self.engine.clear_halt()
        self.assertFalse(self.engine.halted)

    async def test_wrong_snapshot_does_not_clear_uncertain_order(self):
        self.broker.failure = "unknown"
        await self.engine.step(lambda: self.quote, self.signal)
        sent = self.broker.orders[0]
        self.broker.results[sent.client_id] = OrderState(sent.client_id, "FILLED", sent.quantity)
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "positionsabgleich-ausstehend")
        self.assertIn("pending", await self.journal.read())
        self.assertEqual(len(self.broker.orders), 1)

    async def test_foreign_order_blocks_processing(self):
        self.broker.open_orders = ("something-else",)
        with self.assertRaises(BrokerUnknown):
            await self.engine.step(lambda: self.quote, self.signal)
        self.assertEqual(self.broker.orders, [])

    async def test_entry_rechecks_quote_after_durable_intent(self):
        calls = 0

        def quote_after_commit():
            nonlocal calls
            calls += 1
            return self.quote if calls == 1 else None

        self.assertEqual(await self.engine.step(quote_after_commit, self.signal), "order-rejected")
        self.assertEqual(self.broker.orders, [])
        await self.engine.step(lambda: None)
        self.assertEqual(await self.engine.step(lambda: self.quote, self.signal), "signal-alt")

    async def test_exit_works_with_wide_spread_and_unblocks_only_after_confirmed_flat(self):
        await self.engine.step(lambda: self.quote, self.signal)
        await self.engine.step(lambda: self.quote)
        wide = Quote("BTCUSDT", D("97"), D("101"), D(2), D(2), self.ms + 1, self.mono)
        self.assertEqual(await self.engine.step(lambda: wide), "order-filled")
        with self.assertRaises(BrokerUnknown):
            await self.engine.clear_halt()
        await self.engine.step(lambda: wide)
        self.assertEqual(self.broker.position, 0)

    async def test_second_process_cannot_share_the_journal(self):
        with self.assertRaisesRegex(RuntimeError, "bereits verwendet"):
            async with Journal(self.path, "paper:BTCUSDT"):
                self.fail("Doppelte Journalinstanz")
