"""Vorab festgelegter Minuten-Breakout mit ATR-Stop."""
from collections import deque
from decimal import Decimal

from .engine import Signal
from .feed import Candle


class Breakout:
    """Neue Session oder fehlende Minute verwirft das Warmup."""

    def __init__(self) -> None:
        self.bars: deque[Candle] = deque(maxlen=22)

    def reset(self) -> None:
        self.bars.clear()

    def push(self, bar: Candle) -> Signal | None:
        if self.bars and bar.open_ms != self.bars[-1].open_ms + 60_000:
            self.reset()
        self.bars.append(bar)
        if len(self.bars) < 22:
            return None
        rows = list(self.bars)
        prior = rows[-21:-1]
        ma9 = sum(row.close for row in rows[-9:]) / 9
        ma21 = sum(row.close for row in rows[-21:]) / 21
        true_ranges = [
            max(current.high - current.low, abs(current.high - before.close), abs(current.low - before.close))
            for before, current in zip(rows[-15:-1], rows[-14:])
        ]
        distance = sum(true_ranges) * Decimal("1.5") / 14
        if distance <= 0:
            return None
        if ma9 > ma21 and bar.close > max(item.high for item in prior):
            return Signal("BUY", distance, bar.close_ms)
        if ma9 < ma21 and bar.close < min(item.low for item in prior):
            return Signal("SELL", distance, bar.close_ms)
        return None
