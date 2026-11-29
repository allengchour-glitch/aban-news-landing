"""Separates Bitcoin-Papier-Haltekonto: 100 USDT, optionales Netto-Gewinnziel."""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, DecimalException, localcontext
import json
import math
import sqlite3

SYMBOL = 'BTCUSDT'
AMOUNT = Decimal('100')
FEE_RATE = Decimal('0.0005')
TAKE_PROFIT_NET = Decimal('0.25')
MAX_TIME = 8640000000000000


def _stamp(value):
    return type(value) is int and 0 <= value <= MAX_TIME


def _numeric(value):
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value) and value > 0
    except OverflowError:
        return False


def _amount(value, *, nonnegative=False, positive=False):
    if not isinstance(value, str) or not 1 <= len(value) <= 400:
        raise ValueError('Papier-Haltekonto enthält einen ungültigen Betrag.')
    try:
        result = Decimal(value)
        converted = float(result)
    except (DecimalException, ValueError, OverflowError):
        raise ValueError('Papier-Haltekonto enthält einen ungültigen Betrag.') from None
    if not result.is_finite() or not math.isfinite(converted) or (nonnegative and result < 0) or (positive and result <= 0):
        raise ValueError('Papier-Haltekonto enthält einen ungültigen Betrag.')
    return result


def _json(value):
    return json.dumps(value, allow_nan=False, separators=(',', ':'), sort_keys=True)


def _load(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('Doppeltes Feld im Papier-Haltekonto.')
            result[key] = value
        return result
    try:
        result = json.loads(raw, object_pairs_hook=pairs,
                            parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (ValueError, TypeError, RecursionError):
        raise ValueError('Gespeichertes Papier-Haltekonto nicht bestätigt.') from None
    _validate(result)
    return result


def _validate_position(position):
    if not isinstance(position, dict) or set(position) != {'entryPrice', 'entryAt', 'quantity', 'entryFee'}:
        raise ValueError('Papier-Halteposition nicht bestätigt.')
    price = _amount(position['entryPrice'], positive=True)
    quantity = _amount(position['quantity'], positive=True)
    fee = _amount(position['entryFee'], nonnegative=True)
    if not _stamp(position['entryAt']):
        raise ValueError('Einstiegszeit des Papier-Haltekontos ungültig.')
    with localcontext() as ctx:
        ctx.prec = 50
        if quantity != AMOUNT / price or fee != AMOUNT * FEE_RATE:
            raise ValueError('Menge oder Gebühr des Papier-Haltekontos widersprüchlich.')


def _validate(state):
    keys = {'format', 'version', 'enabled', 'position', 'closedNet', 'fees', 'closedTrades', 'lastExit'}
    if not isinstance(state, dict) or type(state.get('version')) is not int or state['version'] not in (1, 2):
        raise ValueError('Gespeichertes Papier-Haltekonto nicht bestätigt.')
    if state['version'] == 2:
        keys |= {'takeProfitEnabled', 'lastExitReason'}
    if (set(state) != keys or state['format'] != 'aban-paper-btc-hold' or type(state['enabled']) is not bool
            or type(state['closedTrades']) is not int or not 0 <= state['closedTrades'] <= 9007199254740991):
        raise ValueError('Gespeichertes Papier-Haltekonto nicht bestätigt.')
    if state['version'] == 2 and (type(state['takeProfitEnabled']) is not bool
            or state['lastExitReason'] not in (None, 'manual', 'take-profit')
            or (state['closedTrades'] == 0 and state['lastExitReason'] is not None)):
        raise ValueError('Gewinnmitnahme des Papier-Haltekontos nicht bestätigt.')
    net = _amount(state['closedNet'])
    fees = _amount(state['fees'], nonnegative=True)
    position = state['position']
    if position is not None:
        _validate_position(position)
        if fees < _amount(position['entryFee']):
            raise ValueError('Einstiegsgebühr des Papier-Haltekontos fehlt.')
    previous = state['lastExit']
    if state['closedTrades'] == 0:
        if previous is not None or net != 0 or fees != (AMOUNT * FEE_RATE if position else 0):
            raise ValueError('Abschlussstand des Papier-Haltekontos widersprüchlich.')
    else:
        if not isinstance(previous, dict) or set(previous) != {'position', 'exitPrice', 'exitAt', 'exitFee', 'net'}:
            raise ValueError('Letzter Papier-Halteabschluss fehlt.')
        _validate_position(previous['position'])
        price = _amount(previous['exitPrice'], positive=True)
        fee = _amount(previous['exitFee'], nonnegative=True)
        result = _amount(previous['net'])
        if not _stamp(previous['exitAt']) or previous['exitAt'] < previous['position']['entryAt']:
            raise ValueError('Abschlusszeit des Papier-Haltekontos ungültig.')
        with localcontext() as ctx:
            ctx.prec = 50
            proceeds = price * _amount(previous['position']['quantity'])
            if fee != proceeds * FEE_RATE or result != proceeds - AMOUNT - AMOUNT * FEE_RATE - fee:
                raise ValueError('Letzter Papier-Halteabschluss widersprüchlich.')
            if state.get('lastExitReason') == 'take-profit' and result < TAKE_PROFIT_NET:
                raise ValueError('Netto-Gewinnziel des Papier-Haltekontos nicht bestätigt.')


class PaperHold:
    """Aufruf unter Dienstsperre, außerhalb fremder SQLite-Transaktionen."""
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        self._boundary()
        try:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS paper_hold_state (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL)')
            row = db.execute('SELECT payload FROM paper_hold_state WHERE id=1').fetchone()
            raw = row[0] if row else _json({'format': 'aban-paper-btc-hold', 'version': 2, 'enabled': False,
                                          'position': None, 'closedNet': '0', 'fees': '0', 'closedTrades': 0,
                                          'lastExit': None, 'takeProfitEnabled': False, 'lastExitReason': None})
            state = _load(raw)
            if state['version'] == 1:
                # Keine Neuberechnung: alte Mengen, Kosten und Abschlüsse bleiben exakt erhalten.
                state.update(version=2, takeProfitEnabled=False, lastExitReason=None)
                _validate(state)
                raw = _json(state)
                db.execute('UPDATE paper_hold_state SET payload=? WHERE id=1', (raw,))
            if row is None:
                db.execute('INSERT INTO paper_hold_state VALUES (1,?)', (raw,))
            db.commit()
        except BaseException:
            db.rollback()
            raise
        self._state, self._raw = state, raw

    def _boundary(self):
        if self.db.in_transaction:
            raise RuntimeError('Papier-Haltekonto darf keine fremde Transaktion übernehmen.')

    def _save(self, candidate):
        _validate(candidate)
        raw = _json(candidate)
        self._boundary()
        try:
            self.db.execute('BEGIN IMMEDIATE')
            changed = self.db.execute('UPDATE paper_hold_state SET payload=? WHERE id=1 AND payload=?', (raw, self._raw))
            if changed.rowcount != 1:
                raise RuntimeError('Papier-Haltekonto wurde außerhalb dieser Instanz verändert.')
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        self._state, self._raw = candidate, raw

    @property
    def enabled(self):
        return self._state['enabled']

    @property
    def has_position(self):
        return self._state['position'] is not None

    def set_enabled(self, enabled: bool):
        if type(enabled) is not bool:
            raise ValueError('Papier-Haltemodus erwartet einen Wahrheitswert.')
        if enabled != self.enabled:
            candidate = deepcopy(self._state)
            candidate['enabled'] = enabled
            self._save(candidate)

    def set_take_profit(self, enabled: bool):
        if type(enabled) is not bool:
            raise ValueError('Papier-Gewinnmitnahme erwartet einen Wahrheitswert.')
        if enabled != self._state['takeProfitEnabled']:
            candidate = deepcopy(self._state)
            candidate['takeProfitEnabled'] = enabled
            self._save(candidate)

    def _quote(self, q, now, *, for_execution=False):
        if (not _stamp(now) or not isinstance(q, dict) or q.get('symbol', SYMBOL) != SYMBOL
                or not all(_numeric(q.get(key)) for key in ('bid', 'ask'))
                or q['bid'] > q['ask'] or not all(_stamp(q.get(key)) and 0 <= now - q[key] <= 10000
                                                for key in ('bookRequestedAt', 'time'))
                or q['bookRequestedAt'] > q['time']):
            return None
        position = self._state['position']
        last_exit = self._state['lastExit']
        after = position['entryAt'] if position else last_exit['exitAt'] if last_exit else 0
        if for_execution and (q['time'] < after or q['bookRequestedAt'] < after):
            return None
        if (for_execution and not position and last_exit and self._state['lastExitReason'] == 'take-profit'
                and (q['time'] <= after or q['bookRequestedAt'] <= after)):
            return None
        return Decimal(str(q['bid'])), Decimal(str(q['ask']))

    def apply_quote(self, q: dict, now: int, can_open: bool):
        if type(can_open) is not bool:
            raise ValueError('Papier-Haltefreigabe erwartet einen Wahrheitswert.')
        prices = self._quote(q, now, for_execution=True)
        if prices is None:
            return
        candidate = deepcopy(self._state)
        with localcontext() as ctx:
            ctx.prec = 50
            if not self.has_position and self.enabled and can_open:
                quantity = AMOUNT / prices[1]
                candidate['position'] = {'entryPrice': str(prices[1]), 'entryAt': now,
                                         'quantity': str(quantity), 'entryFee': str(AMOUNT * FEE_RATE)}
                candidate['fees'] = str(_amount(candidate['fees']) + AMOUNT * FEE_RATE)
            elif self.has_position:
                position = candidate['position']
                proceeds = prices[0] * _amount(position['quantity'])
                exit_fee = proceeds * FEE_RATE
                net = proceeds - AMOUNT - _amount(position['entryFee']) - exit_fee
                if self.enabled:
                    if not (can_open and candidate['takeProfitEnabled'] and net >= TAKE_PROFIT_NET):
                        return
                    candidate['lastExitReason'] = 'take-profit'
                else:
                    candidate['lastExitReason'] = 'manual'
                candidate['lastExit'] = {'position': position, 'exitPrice': str(prices[0]), 'exitAt': now,
                                         'exitFee': str(exit_fee), 'net': str(net)}
                candidate['closedNet'] = str(_amount(candidate['closedNet']) + net)
                candidate['fees'] = str(_amount(candidate['fees']) + exit_fee)
                candidate['closedTrades'] += 1
                candidate['position'] = None
            else:
                return
        # Nicht darstellbare Rechenergebnisse ändern keine Position und kein Geld.
        try:
            _validate(candidate)
        except (ValueError, DecimalException, OverflowError):
            return
        self._save(candidate)

    def status(self, q: dict | None, now: int):
        prices = self._quote(q, now)
        position = self._state['position']
        open_net = 0.0
        if position:
            open_net = None
            if prices:
                try:
                    with localcontext() as ctx:
                        ctx.prec = 50
                        proceeds = prices[0] * _amount(position['quantity'])
                        value = proceeds - AMOUNT - _amount(position['entryFee']) - proceeds * FEE_RATE
                        open_net = float(value)
                    if not math.isfinite(open_net):
                        raise ValueError()
                except (ValueError, DecimalException, OverflowError):
                    prices, open_net = None, None
        state = 'open' if position and self.enabled else 'closing' if position else 'waiting' if self.enabled else 'off'
        return {'enabled': self.enabled, 'hasPosition': self.has_position, 'state': state, 'symbol': SYMBOL,
                'takeProfitEnabled': self._state['takeProfitEnabled'], 'takeProfitNet': float(TAKE_PROFIT_NET),
                'lastExitReason': self._state['lastExitReason'],
                'amount': 100, 'entryPrice': float(Decimal(position['entryPrice'])) if position else None,
                'entryAt': position['entryAt'] if position else None, 'markPrice': float(prices[0]) if prices else None,
                'openNet': open_net, 'closedNet': float(Decimal(self._state['closedNet'])),
                'fees': float(Decimal(self._state['fees'])), 'closedTrades': self._state['closedTrades'],
                'quoteFresh': prices is not None}
