"""Serieller Orderzustand, asynchroner Marktdatenpfad und persistenter Not-Aus."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
import hashlib
import re
import time
from typing import Any
from uuid import uuid4

from .journal import Journal
from .orders import Broker, BrokerRejected, BrokerUnknown, OPEN, TERMINAL, Order, OrderState, Side, Snapshot, TimeInForce
from .risk import Drawdown, Instrument, Quote, RiskConfig, TradePlan, plan_trade, quote_fresh, update_drawdown

ORDER_LIFETIME_MS = 5_000
SIGNAL_LIFETIME_MS = 2_000
POSITION_LIFETIME_MS = 180_000
MAX_CLOSE_ATTEMPTS = 3
MAX_CANCEL_ATTEMPTS = 3


@dataclass(frozen=True)
class Signal:
    side: Side
    stop_distance: Decimal
    close_ms: int


@dataclass(frozen=True)
class Bracket:
    side: Side
    quantity: Decimal
    stop: Decimal
    target: Decimal
    opened_ms: int

    def encode(self) -> dict[str, Any]:
        return {"side": self.side, "quantity": str(self.quantity), "stop": str(self.stop),
                "target": str(self.target), "openedMs": self.opened_ms}

    @classmethod
    def decode(cls, value: dict[str, Any]) -> Bracket:
        return cls(value["side"], Decimal(value["quantity"]), Decimal(value["stop"]),
                   Decimal(value["target"]), value["openedMs"])

    def exit_due(self, quote: Quote | None, now_ms: int) -> bool:
        if now_ms - self.opened_ms >= POSITION_LIFETIME_MS:
            return True
        if quote is None:
            return False
        if self.side == "BUY":
            return quote.bid <= self.stop or quote.bid >= self.target
        return quote.ask >= self.stop or quote.ask <= self.target


class Engine:
    def __init__(
        self, broker: Broker, journal: Journal, instrument: Instrument, risk: RiskConfig,
        tif: TimeInForce = "FOK", *, wall: Callable[[], int] = lambda: time.time_ns() // 1_000_000,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self.broker = broker
        self.journal = journal
        self.instrument = instrument
        self.risk = risk
        self.tif = tif
        self.wall = wall
        self.monotonic = monotonic
        self.state: dict[str, Any] = {}

    async def load(self) -> None:
        self.state = await self.journal.read()
        if not self.state:
            self.state["namespace"] = uuid4().hex
            await self._save("journal-angelegt")
        if not re.fullmatch(r"[0-9a-f]{32}", self.state.get("namespace", "")):
            raise ValueError("Unbekannter Order-Namensraum im Journal.")

    async def _save(self, event: str | None = None) -> None:
        await self.journal.write(self.state, self.wall(), event)

    @property
    def halted(self) -> bool:
        return bool(self.state.get("drawdown", {}).get("latched"))

    async def _risk_update(self, equity: Decimal) -> None:
        previous = self.state.get("drawdown")
        day = datetime.fromtimestamp(self.wall() / 1000, tz=timezone.utc).date().isoformat()
        old = Drawdown(previous["day"], Decimal(previous["high"]), previous["latched"]) if previous else None
        new = update_drawdown(old, day, equity, self.risk)
        if new != old:
            self.state["drawdown"] = {"day": new.day, "high": str(new.high), "latched": new.latched}
            event = "tageslimit-ausgeloest" if new.latched and not (old and old.latched) else None
            await self._save(event)

    async def _snapshot(self) -> Snapshot:
        result = await self.broker.snapshot()
        if not result.equity.is_finite() or not result.position.is_finite():
            raise BrokerUnknown("Kontostand ungültig.")
        pending = self.state.get("pending")
        allowed = {pending["id"]} if pending else set()
        if set(result.open_orders) - allowed:
            raise BrokerUnknown("Fremde offene Aufträge. Eigenes Testkonto prüfen.")
        return result

    def _verify_result(self, value: OrderState, pending: dict[str, Any]) -> None:
        quantity = Decimal(pending["quantity"])
        if (
            value.client_id != pending["id"] or value.status not in OPEN | TERMINAL
            or not value.executed.is_finite() or not Decimal(0) <= value.executed <= quantity
            or value.status == "FILLED" and value.executed != quantity
            or value.status == "REJECTED" and value.executed != 0
        ):
            raise BrokerUnknown("Orderantwort passt nicht zur gespeicherten Absicht.")

    async def _submit(
        self, order: Order, position_before: Decimal,
        still_valid: Callable[[], bool] | None = None,
    ) -> str:
        pending: dict[str, Any] = {
            "id": order.client_id, "side": order.side, "quantity": str(order.quantity),
            "limit": str(order.limit) if order.limit is not None else None, "tif": order.tif,
            "reduceOnly": order.reduce_only, "positionBefore": str(position_before),
            "submittedMs": self.wall(), "cancelAttempts": 0,
        }
        self.state["pending"] = pending
        await self._save("ausstiegsabsicht" if order.reduce_only else "einstiegsabsicht")
        try:
            if still_valid is not None and not still_valid():
                raise BrokerRejected("Kurs oder Signal während der Vorbereitung veraltet.")
            result = await self.broker.place(order, before_send=still_valid)
        except BrokerRejected:
            result = OrderState(order.client_id, "REJECTED", Decimal(0))
        except BrokerUnknown:
            return "order-unbestaetigt"
        self._verify_result(result, pending)
        if result.status in TERMINAL:
            pending["terminal"] = {"status": result.status, "executed": str(result.executed)}
            await self._save("orderantwort")
        return "order-" + result.status.lower()

    async def _reconcile(self, snapshot: Snapshot) -> str:
        pending = self.state["pending"]
        terminal = pending.get("terminal")
        if terminal:
            value = OrderState(pending["id"], terminal["status"], Decimal(terminal["executed"]))
        else:
            value = await self.broker.lookup(pending["id"])
        if value is None:
            # Ein einzelnes „nicht gefunden“ beweist nach einem Timeout keine Nichtausführung.
            return "order-unbestaetigt"
        self._verify_result(value, pending)
        if value.status in OPEN:
            expired = self.wall() - pending["submittedMs"] >= ORDER_LIFETIME_MS
            if not (self.halted or expired):
                return "order-offen"
            if pending["cancelAttempts"] >= MAX_CANCEL_ATTEMPTS:
                return "storno-manuell-pruefen"
            pending["cancelAttempts"] += 1
            await self._save("stornoabsicht")
            try:
                response = await self.broker.cancel(value.client_id)
            except (BrokerUnknown, BrokerRejected):
                return "storno-unbestaetigt"
            self._verify_result(response, pending)
            if response.status in TERMINAL:
                pending["terminal"] = {"status": response.status, "executed": str(response.executed)}
                await self._save("stornoantwort")
            return "storno-abgleich"
        expected = Decimal(pending["positionBefore"])
        expected += value.executed if pending["side"] == "BUY" else -value.executed
        if value.client_id in snapshot.open_orders or snapshot.position != expected:
            # Snapshot und Orderstatus können während eines Fills auseinanderlaufen.
            return "positionsabgleich-ausstehend"
        self.state.pop("pending")
        if snapshot.position == 0:
            self.state.pop("bracket", None)
            self.state.pop("closeAttempts", None)
        await self._save("order-abgeglichen")
        return "order-abgeglichen"

    def _id(self, purpose: str, sequence: int) -> str:
        seed = f"{self.state['namespace']}:{purpose}:{sequence}".encode()
        return "aban-" + hashlib.blake2s(seed, digest_size=12).hexdigest()

    async def clear_halt(self) -> None:
        snapshot = await self._snapshot()
        if snapshot.position != 0 or snapshot.open_orders or self.state.get("pending") or self.state.get("bracket"):
            raise BrokerUnknown("Not-Aus erst bei bestätigtem flachem Konto zurücksetzen.")
        if snapshot.equity <= 0:
            raise BrokerUnknown("Kein positiver bestätigter Kontowert.")
        self.state.pop("drawdown", None)
        await self._risk_update(snapshot.equity)
        await self._save("not-aus-manuell-zurueckgesetzt")

    async def step(self, current_quote: Callable[[], Quote | None], signal: Signal | None = None) -> str:
        snapshot = await self._snapshot()
        await self._risk_update(snapshot.equity)
        if "pending" in self.state:
            return await self._reconcile(snapshot)

        quote = current_quote()
        if quote is not None and (
            quote.symbol != self.instrument.symbol or not quote_fresh(quote, self.monotonic(), self.risk)
        ):
            quote = None
        bracket = Bracket.decode(self.state["bracket"]) if "bracket" in self.state else None
        if snapshot.position != 0:
            expected = "BUY" if snapshot.position > 0 else "SELL"
            if bracket is None or bracket.side != expected or abs(snapshot.position) > bracket.quantity:
                raise BrokerUnknown("Position ohne passende gespeicherte Absicht. Konto prüfen.")
            if self.halted or bracket.exit_due(quote, self.wall()):
                attempt = self.state.get("closeAttempts", 0)
                if attempt >= MAX_CLOSE_ATTEMPTS:
                    return "ausstieg-manuell-pruefen"
                sequence = self.state.get("exitSequence", 0) + 1
                self.state.update(closeAttempts=attempt + 1, exitSequence=sequence)
                order = Order(self._id("exit", sequence), self.instrument.symbol,
                              "SELL" if snapshot.position > 0 else "BUY",
                              abs(snapshot.position), None, None, True)
                return await self._submit(order, snapshot.position)
            return "position-offen"

        if bracket is not None:
            # Kein stilles Verwerfen einer extern veränderten offenen Position.
            raise BrokerUnknown("Gespeicherte Position ist am Broker nicht bestätigt. Konto prüfen.")
        if self.halted:
            return "not-aus"
        if quote is None or signal is None or snapshot.equity <= 0:
            return "beobachtet"
        age = self.wall() - signal.close_ms
        if not 0 <= age <= SIGNAL_LIFETIME_MS or signal.close_ms <= self.state.get("lastSignalMs", 0):
            return "signal-alt"
        if quote.event_ms <= signal.close_ms:
            return "wartet-auf-kurs-nach-signal"
        self.state["lastSignalMs"] = signal.close_ms
        plan = plan_trade(quote, self.instrument, self.risk, snapshot.equity,
                          signal.stop_distance, signal.side, self.monotonic())
        if plan is None:
            await self._save("signal-gefiltert")
            return "signal-gefiltert"
        order = self._entry(plan, quote, signal.close_ms)
        self.state["bracket"] = Bracket(plan.side, plan.quantity, plan.stop, plan.target, self.wall()).encode()
        def still_valid() -> bool:
            latest = current_quote()
            return (
                latest is not None and latest.symbol == quote.symbol
                and (latest.bid, latest.ask) == (quote.bid, quote.ask)
                and quote_fresh(latest, self.monotonic(), self.risk)
                and 0 <= self.wall() - signal.close_ms <= SIGNAL_LIFETIME_MS
            )

        return await self._submit(order, Decimal(0), still_valid)

    def _entry(self, plan: TradePlan, quote: Quote, close_ms: int) -> Order:
        price = plan.limit
        if self.tif == "GTX":
            tick = self.instrument.tick_size
            if plan.side == "BUY":
                price = (quote.bid / tick).to_integral_value(rounding=ROUND_FLOOR) * tick
            else:
                price = (quote.ask / tick).to_integral_value(rounding=ROUND_CEILING) * tick
        return Order(self._id("entry", close_ms), self.instrument.symbol, plan.side,
                     plan.quantity, price, self.tif, False)


def valid_symbol(symbol: str) -> str:
    if not re.fullmatch(r"[A-Z0-9]{2,15}USDT", symbol):
        raise ValueError("USDT-Futures-Symbol erwartet, zum Beispiel BTCUSDT.")
    return symbol
