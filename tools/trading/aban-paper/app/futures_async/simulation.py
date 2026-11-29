"""Dauerhafter Papierbroker: Preise/Volumen modelliert, keine Margin oder Liquidation.

Cash und signierter Bestand bilden die Marktbewertung ab. Alle Ausführungen tragen
Gebühren und adverse Slippage. Funding, Queue-Priorität und Börsenmatching werden
nicht simuliert; eine GTX-Ausführung braucht ein strikt späteres Quote-Ereignis.
"""
import asyncio
from collections.abc import Callable
from decimal import Decimal
from contextlib import contextmanager
from pathlib import Path
from types import TracebackType
import sqlite3

from .orders import BrokerUnknown, Order, OrderState, BrokerRejected as Rejected, Snapshot
from .risk import Quote

ZERO = Decimal('0')
ONE = Decimal('1')
GTX_LIFETIME_MS = 5000


def _decimal(value, *, positive=False, nonnegative=False):
    if not isinstance(value, Decimal) or not value.is_finite():
        raise ValueError('Endlicher Decimal-Wert erforderlich.')
    if positive and value <= ZERO or nonnegative and value < ZERO:
        raise ValueError('Ungültiger Betrag.')
    return value


class PaperBroker:
    """Async-Schnittstelle; SQLite-Arbeit läuft seriell außerhalb des Eventloops."""

    def __init__(self, db_path: Path, symbol: str, starting_equity: Decimal,
                 fee_rate: Decimal, slippage_bps: Decimal) -> None:
        _decimal(starting_equity, positive=True)
        _decimal(fee_rate, nonnegative=True)
        _decimal(slippage_bps, nonnegative=True)
        if fee_rate >= ONE or slippage_bps >= Decimal('10000'):
            raise ValueError('Gebühren oder Slippage außerhalb des Modells.')
        if not isinstance(symbol, str) or not symbol or len(symbol) > 32:
            raise ValueError('Symbol fehlt.')
        self.path, self.symbol = Path(db_path), symbol
        self.starting_equity, self.fee_rate = starting_equity, fee_rate
        self.slippage = slippage_bps / Decimal('10000')
        self.lock = asyncio.Lock()
        self.opened = False
        self.marked = False

    async def __aenter__(self) -> "PaperBroker":
        async with self.lock:
            await asyncio.to_thread(self._initialize)
            self.opened = True
            self.marked = False
        return self

    async def __aexit__(self, exc_type: type[BaseException] | None,
                        exc: BaseException | None, traceback: TracebackType | None) -> None:
        async with self.lock:
            self.opened = False
            self.marked = False

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA busy_timeout=5000')
        db.execute('PRAGMA synchronous=FULL')
        try:
            with db:
                yield db
        finally:
            db.close()

    def _initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript('''
                CREATE TABLE IF NOT EXISTS paper_account (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1), symbol TEXT NOT NULL,
                    starting TEXT NOT NULL, fee TEXT NOT NULL, slippage TEXT NOT NULL,
                    cash TEXT NOT NULL, position TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS paper_orders (
                    id TEXT PRIMARY KEY, symbol TEXT NOT NULL, side TEXT NOT NULL,
                    quantity TEXT NOT NULL, limit_price TEXT, tif TEXT, reduce_only INTEGER NOT NULL,
                    status TEXT NOT NULL, executed TEXT NOT NULL, created_event INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS paper_quote (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1), event INTEGER NOT NULL,
                    bid TEXT NOT NULL, ask TEXT NOT NULL, bid_qty TEXT NOT NULL, ask_qty TEXT NOT NULL,
                    used_bid TEXT NOT NULL, used_ask TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS paper_fills (
                    id INTEGER PRIMARY KEY, order_id TEXT NOT NULL, event INTEGER NOT NULL,
                    quantity TEXT NOT NULL, price TEXT NOT NULL, fee TEXT NOT NULL);
            ''')
            row = db.execute('SELECT * FROM paper_account WHERE singleton=1').fetchone()
            expected = (self.symbol, self.starting_equity, self.fee_rate, self.slippage)
            if row:
                actual = (row['symbol'], Decimal(row['starting']), Decimal(row['fee']), Decimal(row['slippage']))
                if actual != expected:
                    raise ValueError('Bestehendes Papierkonto passt nicht zur Konfiguration.')
            else:
                db.execute('INSERT INTO paper_account VALUES(1,?,?,?,?,?,?)',
                           (self.symbol, str(self.starting_equity), str(self.fee_rate),
                            str(self.slippage), str(self.starting_equity), '0'))

    async def _run(self, function, *args):
        async with self.lock:
            if not self.opened:
                raise BrokerUnknown('Papierbroker ist nicht geöffnet.')
            # Auch bei Task-Abbruch darf die nächste Operation nicht gleichzeitig
            # mit einer noch laufenden SQLite-Transaktion starten.
            task = asyncio.create_task(asyncio.to_thread(function, *args))
            try:
                return await asyncio.shield(task)
            except asyncio.CancelledError:
                try:
                    await task
                finally:
                    raise

    @staticmethod
    def _state(row):
        return OrderState(client_id=row['id'], status=row['status'], executed=Decimal(row['executed']))

    @staticmethod
    def _account(db):
        row = db.execute('SELECT * FROM paper_account WHERE singleton=1').fetchone()
        return Decimal(row['cash']), Decimal(row['position'])

    async def invalidate_quote(self) -> None:
        async with self.lock:
            self.marked = False

    async def snapshot(self) -> Snapshot:
        return await self._run(self._snapshot)

    def _snapshot(self):
        with self._connect() as db:
            db.execute('BEGIN')
            cash, position = self._account(db)
            quote = db.execute('SELECT * FROM paper_quote WHERE singleton=1').fetchone()
            if position and (not self.marked or quote is None):
                raise BrokerUnknown('Für die Position fehlt eine aktuelle Modellbewertung.')
            mark = ZERO if not position else Decimal(quote['bid'] if position > ZERO else quote['ask'])
            ids = tuple(row['id'] for row in db.execute(
                "SELECT id FROM paper_orders WHERE status IN ('NEW','PARTIALLY_FILLED') ORDER BY rowid"))
            return Snapshot(equity=cash + position * mark, position=position, open_orders=ids)

    async def lookup(self, client_id: str) -> OrderState | None:
        return await self._run(self._lookup, client_id)

    def _lookup(self, client_id):
        with self._connect() as db:
            row = db.execute('SELECT * FROM paper_orders WHERE id=?', (client_id,)).fetchone()
            return None if row is None else self._state(row)

    async def cancel(self, client_id: str) -> OrderState:
        return await self._run(self._cancel, client_id)

    def _cancel(self, client_id):
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            row = db.execute('SELECT * FROM paper_orders WHERE id=?', (client_id,)).fetchone()
            if row is None:
                raise BrokerUnknown('Unbekannte Papierorder.')
            if row['status'] in ('NEW', 'PARTIALLY_FILLED'):
                db.execute("UPDATE paper_orders SET status='CANCELED' WHERE id=?", (client_id,))
            return self._state(db.execute('SELECT * FROM paper_orders WHERE id=?', (client_id,)).fetchone())

    @staticmethod
    def _fields(order):
        if not isinstance(order.client_id, str) or not order.client_id or len(order.client_id) > 128:
            raise Rejected('Ungültige Auftragskennung.')
        try:
            _decimal(order.quantity, positive=True)
            if order.limit is not None:
                _decimal(order.limit, positive=True)
        except ValueError as error:
            raise Rejected(str(error)) from None
        if order.side not in ('BUY', 'SELL') or type(order.reduce_only) is not bool:
            raise Rejected('Ungültige Order.')
        if order.limit is None and (order.tif is not None or not order.reduce_only):
            raise Rejected('Marktorder nur zum Reduzieren zulässig.')
        if order.limit is not None and order.tif not in ('IOC', 'FOK', 'GTX'):
            raise Rejected('Ungültige Zeitbedingung.')
        return (order.symbol, order.side, str(order.quantity), None if order.limit is None else str(order.limit),
                order.tif, int(order.reduce_only))

    async def place(self, order: Order, *, before_send: Callable[[], bool] | None = None) -> OrderState:
        if before_send is not None and not before_send():
            raise Rejected('Kurs vor simulierter Order veraltet.')
        fields = self._fields(order)
        if order.symbol != self.symbol:
            raise Rejected('Symbol gehört nicht zum Papierkonto.')
        state = await self._run(self._place, order, fields)
        if state.status == 'REJECTED':
            raise Rejected('Papierorder abgewiesen; Auftrag über lookup prüfbar.')
        return state

    def _place(self, order, fields):
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT * FROM paper_orders WHERE id=?', (order.client_id,)).fetchone()
            if old:
                saved = (old['symbol'], old['side'], old['quantity'], old['limit_price'], old['tif'], old['reduce_only'])
                # Decimal-Formate 1 und 1.0 bedeuten dieselbe Order.
                same = saved[:2] == fields[:2] and Decimal(saved[2]) == order.quantity and saved[4:] == fields[4:]
                same = same and ((saved[3] is None and order.limit is None) or
                                 (saved[3] is not None and order.limit is not None and Decimal(saved[3]) == order.limit))
                if not same:
                    raise Rejected('Auftragskennung bereits mit anderem Inhalt verwendet.')
                return self._state(old)
            quote = db.execute('SELECT * FROM paper_quote WHERE singleton=1').fetchone()
            if not self.marked or quote is None:
                raise BrokerUnknown('Noch kein Quote für eine Papierausführung.')
            db.execute('INSERT INTO paper_orders VALUES(?,?,?,?,?,?,?,?,?,?)',
                       (order.client_id, *fields, 'NEW', '0', quote['event']))
            row = db.execute('SELECT * FROM paper_orders WHERE id=?', (order.client_id,)).fetchone()
            if order.tif == 'GTX':
                crossing = order.limit >= Decimal(quote['ask']) if order.side == 'BUY' else order.limit <= Decimal(quote['bid'])
                _, position = self._account(db)
                reducing = (order.side == 'BUY' and position < ZERO) or (order.side == 'SELL' and position > ZERO)
                if crossing or order.reduce_only and not reducing:
                    db.execute("UPDATE paper_orders SET status='REJECTED' WHERE id=?", (order.client_id,))
            else:
                self._execute(db, row, quote, resting=False)
            return self._state(db.execute('SELECT * FROM paper_orders WHERE id=?', (order.client_id,)).fetchone())

    def _execute(self, db, order, quote, *, resting):
        cash, position = self._account(db)
        buy = order['side'] == 'BUY'
        remaining = Decimal(order['quantity']) - Decimal(order['executed'])
        available = Decimal(quote['ask_qty' if buy else 'bid_qty']) - Decimal(quote['used_ask' if buy else 'used_bid'])
        raw = Decimal(quote['ask' if buy else 'bid'])
        price = raw * (ONE + self.slippage if buy else ONE - self.slippage)
        limit = None if order['limit_price'] is None else Decimal(order['limit_price'])
        can_cross = limit is None or (price <= limit if buy else price >= limit)
        reduction = (buy and position < ZERO) or (not buy and position > ZERO)
        cap = abs(position) if order['reduce_only'] and reduction else ZERO if order['reduce_only'] else remaining
        quantity = min(remaining, max(ZERO, available), cap) if can_cross else ZERO
        if order['tif'] == 'FOK' and quantity < remaining:
            db.execute("UPDATE paper_orders SET status='REJECTED' WHERE id=?", (order['id'],))
            return
        if quantity:
            fee = quantity * price * self.fee_rate
            cash += (-quantity * price if buy else quantity * price) - fee
            position += quantity if buy else -quantity
            db.execute('UPDATE paper_account SET cash=?,position=? WHERE singleton=1', (str(cash), str(position)))
            used = 'used_ask' if buy else 'used_bid'
            db.execute(f'UPDATE paper_quote SET {used}=? WHERE singleton=1', (str(Decimal(quote[used]) + quantity),))
            db.execute('INSERT INTO paper_fills(order_id,event,quantity,price,fee) VALUES(?,?,?,?,?)',
                       (order['id'], quote['event'], str(quantity), str(price), str(fee)))
        executed = Decimal(order['executed']) + quantity
        status = 'FILLED' if executed == Decimal(order['quantity']) else ('PARTIALLY_FILLED' if executed else 'NEW') if resting else 'CANCELED'
        if order['reduce_only'] and (not reduction or quantity == cap) and status != 'FILLED':
            status = 'CANCELED'
        db.execute('UPDATE paper_orders SET status=?,executed=? WHERE id=?', (status, str(executed), order['id']))

    async def quote(self, quote: Quote) -> None:
        if quote.symbol != self.symbol:
            raise ValueError('Quote für anderes Symbol.')
        for value in (quote.bid, quote.ask):
            _decimal(value, positive=True)
        for value in (quote.bid_qty, quote.ask_qty):
            _decimal(value, nonnegative=True)
        if quote.bid > quote.ask or type(quote.event_ms) is not int or quote.event_ms <= 0:
            raise ValueError('Ungültiger Quote.')
        await self._run(self._quote, quote)

    def _quote(self, quote):
        with self._connect() as db:
            db.execute('BEGIN IMMEDIATE')
            previous = db.execute('SELECT event FROM paper_quote WHERE singleton=1').fetchone()
            if previous and quote.event_ms <= previous['event']:
                return
            db.execute('INSERT OR REPLACE INTO paper_quote VALUES(1,?,?,?,?,?,?,?)',
                       (quote.event_ms, str(quote.bid), str(quote.ask), str(quote.bid_qty), str(quote.ask_qty), '0', '0'))
            for order in db.execute("SELECT * FROM paper_orders WHERE tif='GTX' AND status IN ('NEW','PARTIALLY_FILLED') ORDER BY rowid").fetchall():
                if quote.event_ms - order['created_event'] >= GTX_LIFETIME_MS:
                    db.execute("UPDATE paper_orders SET status='CANCELED' WHERE id=?", (order['id'],))
                    continue
                if order['created_event'] < quote.event_ms:
                    current = db.execute('SELECT * FROM paper_quote WHERE singleton=1').fetchone()
                    self._execute(db, order, current, resting=True)
        self.marked = True
