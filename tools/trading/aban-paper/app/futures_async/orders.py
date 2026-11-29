"""Gemeinsamer Vertrag für Simulator und Testnetz."""
from collections.abc import Callable
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, Protocol

Side = Literal["BUY", "SELL"]
TimeInForce = Literal["IOC", "FOK", "GTX"]
OPEN = frozenset({"NEW", "PARTIALLY_FILLED", "PENDING_CANCEL"})
TERMINAL = frozenset({"FILLED", "CANCELED", "REJECTED", "EXPIRED", "EXPIRED_IN_MATCH"})


class BrokerUnknown(RuntimeError):
    """Verbindung oder Zustand unklar. Kein neuer Auftrag als Wiederholung."""


class BrokerRejected(RuntimeError):
    """Anfrage wurde eindeutig abgelehnt."""


@dataclass(frozen=True)
class Order:
    client_id: str
    symbol: str
    side: Side
    quantity: Decimal
    limit: Decimal | None
    tif: TimeInForce | None
    reduce_only: bool


@dataclass(frozen=True)
class OrderState:
    client_id: str
    status: str
    executed: Decimal


@dataclass(frozen=True)
class Snapshot:
    equity: Decimal
    position: Decimal
    open_orders: tuple[str, ...]


class Broker(Protocol):
    async def snapshot(self) -> Snapshot: ...
    async def place(self, order: Order, *, before_send: Callable[[], bool] | None = None) -> OrderState: ...
    async def lookup(self, client_id: str) -> OrderState | None: ...
    async def cancel(self, client_id: str) -> OrderState: ...
