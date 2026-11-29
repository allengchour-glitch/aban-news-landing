"""Kommandozeile für lokalen Probelauf, Papierfeed und explizites Testnetz."""
from __future__ import annotations

import argparse
import asyncio
from contextlib import AsyncExitStack
from decimal import Decimal, InvalidOperation
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from .engine import Engine, Signal, valid_symbol
from .journal import Journal
from .orders import BrokerRejected, BrokerUnknown
from .risk import Instrument, Quote, RiskConfig, quote_fresh
from .simulation import PaperBroker

D = Decimal


def report(**fields: object) -> None:
    print(json.dumps(fields, ensure_ascii=False, default=str, allow_nan=False), flush=True)


def mode() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--paper", action="store_true", help="Live-Futures-Kurse, lokale Papierausführung")
    modes.add_argument("--testnet", action="store_true", help="Aufträge an das feste Binance-Futures-Testnetz")
    parser.add_argument("--dedicated-account", action="store_true", help="Separates Testnetzkonto für genau diesen Bot bestätigen")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--state-dir", type=Path, default=Path("futures-state"))
    parser.add_argument("--tif", choices=("FOK", "IOC", "GTX"), default="FOK")
    parser.add_argument("--paper-equity", type=D, default=D("100"))
    parser.add_argument("--risk", type=D, default=D("0.01"), help="Kontorisiko pro Trade als Anteil")
    parser.add_argument("--day-drawdown", type=D, default=D("0.03"), help="Tagesrückgang vom Höchststand als Anteil")
    parser.add_argument("--max-notional", type=D, default=D("100"), help="Maximaler Positionswert in USDT")
    parser.add_argument("--max-spread-bps", type=D, default=D("5"))
    parser.add_argument("--reset-risk", action="store_true", help="Not-Aus bei bestätigtem flachem Konto manuell lösen")
    args = parser.parse_args()
    if args.testnet and not args.dedicated_account:
        parser.error("Testnetz erfordert --dedicated-account für ein eigenes Testkonto.")
    if args.reset_risk and not (args.testnet or args.paper):
        parser.error("--reset-risk benötigt --paper oder --testnet.")
    return args


async def replay() -> None:
    # Demonstriert Buchung, Stop und Not-Aus mit künstlichen Preisen.
    # Die Zeitwerte werden bewusst übergeben, damit kein Netzwerkabruf nötig ist.
    with tempfile.TemporaryDirectory(prefix="aban-futures-replay-") as folder:
        root = Path(folder)
        risk = RiskConfig(max_notional=D("90"))
        symbol = "BTCUSDT"
        instrument = Instrument(symbol, D("0.1"), D("0.001"), D("0.001"), D("5"))
        clock = 1_800_000_000_000
        mono = 5.0
        async with (
            PaperBroker(root / "fills.sqlite", symbol, D("100"), risk.fee_rate, risk.slippage_bps) as broker,
            Journal(root / "orders.sqlite", "replay") as journal,
        ):
            engine = Engine(broker, journal, instrument, risk, wall=lambda: clock, monotonic=lambda: mono)
            await engine.load()
            before = Quote(symbol, D("99.99"), D("100.0"), D("3"), D("3"), clock, mono)
            await broker.quote(before)
            signal = Signal("BUY", D("0.5"), clock - 1)
            first = await engine.step(lambda: before, signal)
            await engine.step(lambda: before)
            clock += 1_000
            mono += 1.0
            dipped = Quote(symbol, D("94.90"), D("94.91"), D("3"), D("3"), clock, mono)
            await broker.quote(dipped)
            cut = await engine.step(lambda: dipped)
            await engine.step(lambda: dipped)
            final = await broker.snapshot()
            # Auch im ausgepackten Paket dient dies als ausführbarer Ende-zu-Ende-Check.
            if first != "order-filled" or cut != "order-filled" or not engine.halted or final.position != 0:
                raise RuntimeError("Künstlicher Not-Aus-Test fehlgeschlagen.")
            report(mode="synthetischer-probelauf", entry=first, exit=cut, circuit=engine.halted,
                   final_equity=final.equity, position=final.position, open_orders=len(final.open_orders))


async def run(args: argparse.Namespace) -> None:
    if not (args.paper or args.testnet):
        await replay()
        return

    from .feed import Candle, run_feed
    from .strategy import Breakout

    symbol = valid_symbol(args.symbol)
    risk = RiskConfig(
        risk_fraction=args.risk, daily_drawdown=args.day_drawdown,
        max_notional=args.max_notional, max_spread_bps=args.max_spread_bps,
    )
    args.state_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    latest: Quote | None = None
    signal: Signal | None = None
    strategy = Breakout()

    async def on_quote(quote: Quote | None) -> None:
        nonlocal latest, signal
        latest = quote
        if quote is None:
            strategy.reset()
            signal = None

    async def on_candle(candle: Candle) -> None:
        nonlocal signal
        signal = strategy.push(candle)

    async with AsyncExitStack() as stack:
        paper: PaperBroker | None = None
        if args.testnet:
            from .demo import DemoBroker
            key = os.environ.get("ABAN_FUTURES_TESTNET_KEY", "")
            secret = os.environ.get("ABAN_FUTURES_TESTNET_SECRET", "")
            if not key or not secret:
                raise ValueError("Zugangsdaten für das Binance-Testnetz fehlen.")
            fingerprint = hashlib.sha256(key.encode()).hexdigest()[:20]
            session_label = "testnet-" + fingerprint
            journal = await stack.enter_async_context(Journal(
                args.state_dir / (session_label + "-orders.sqlite"), session_label + ":" + symbol,
            ))
            broker = await stack.enter_async_context(DemoBroker(key, secret, symbol))
            instrument = await broker.instrument()
        else:
            from .instruments import public_instrument
            session_label = "paper-" + symbol.lower()
            journal = await stack.enter_async_context(Journal(
                args.state_dir / (session_label + "-orders.sqlite"), session_label,
            ))
            paper = await stack.enter_async_context(PaperBroker(
                args.state_dir / (session_label + "-fills.sqlite"), symbol,
                args.paper_equity, risk.fee_rate, risk.slippage_bps,
            ))
            broker = paper
            instrument = await public_instrument(symbol)
        engine = Engine(broker, journal, instrument, risk, args.tif)
        await engine.load()
        if args.reset_risk:
            await engine.clear_halt()
            report(state="not-aus-zurueckgesetzt", symbol=symbol)
            return
        report(mode="binance-testnetz" if args.testnet else "papier", symbol=symbol, tif=args.tif,
               warmup_minutes=22, risk_fraction=risk.risk_fraction, drawdown=risk.daily_drawdown)
        last_quote: Quote | None = None
        last_status: str | None = None
        if args.testnet:
            # Validierung vor Öffnung der Feed-Aufgaben.
            await engine.step(lambda: None)
        feed = asyncio.create_task(run_feed(symbol, on_quote, on_candle, testnet=args.testnet))
        try:
            while True:
                if feed.done():
                    await feed
                    raise RuntimeError("Futures-Kursfeed beendet.")
                try:
                    usable = latest if latest is not None and quote_fresh(latest, time.monotonic(), risk) else None
                    if paper is not None and usable is not last_quote:
                        if usable is None:
                            await paper.invalidate_quote()
                        else:
                            await paper.quote(usable)
                        last_quote = usable
                    # Der Papierbroker darf nur anhand des tatsächlich übernommenen Buches eröffnen.
                    current = (lambda: latest) if paper is None else (lambda: usable if latest is usable else None)
                    status = await engine.step(current, signal)
                except (BrokerUnknown, BrokerRejected) as error:
                    status = str(error)
                if status != last_status:
                    report(state=status, circuit=engine.halted, symbol=symbol)
                    last_status = status
                await asyncio.sleep(1.0 if args.testnet else 0.10)
        finally:
            feed.cancel()
            await asyncio.gather(feed, return_exceptions=True)


def main() -> int:
    try:
        asyncio.run(run(mode()))
    except KeyboardInterrupt:
        return 130
    except (ValueError, InvalidOperation, RuntimeError, OSError, KeyError) as error:
        reason = type(error).__name__
        if isinstance(error, (BrokerUnknown, BrokerRejected)) or reason == "FeedUnavailable":
            reason = str(error)
        report(state="fehler", reason=reason)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
