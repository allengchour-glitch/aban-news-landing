"""Öffentliche USDⓈ-M-Kontraktdaten. Der Code verwendet Filter, keine Anzeigepräzision."""
import json
from decimal import Decimal
from typing import Any

import aiohttp

from .feed import FeedUnavailable
from .risk import Instrument

PUBLIC_INFO = "https://fapi.binance.com/fapi/v1/exchangeInfo"
MAX_RESPONSE = 4 * 1024 * 1024


def parse_instrument(payload: dict[str, Any], symbol: str) -> Instrument:
    matches = [item for item in payload["symbols"] if item["symbol"] == symbol]
    if len(matches) != 1:
        raise ValueError("Futures-Kontrakt fehlt.")
    spec = matches[0]
    if (spec["status"], spec["contractType"], spec["quoteAsset"], spec["marginAsset"]) != (
        "TRADING", "PERPETUAL", "USDT", "USDT",
    ):
        raise ValueError("Aktiver USDT-Perpetual erwartet.")
    filters = {item["filterType"]: item for item in spec["filters"]}
    return Instrument(
        symbol, Decimal(filters["PRICE_FILTER"]["tickSize"]),
        Decimal(filters["LOT_SIZE"]["stepSize"]), Decimal(filters["LOT_SIZE"]["minQty"]),
        Decimal(filters["MIN_NOTIONAL"]["notional"]),
    )


async def public_instrument(symbol: str) -> Instrument:
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8), trust_env=False) as session:
        async with session.get(PUBLIC_INFO, allow_redirects=False) as response:
            if response.status != 200:
                raise FeedUnavailable(f"Futures-Kontraktdaten nicht verfügbar (HTTP {response.status}).")
            raw = bytearray()
            async for chunk in response.content.iter_chunked(32 * 1024):
                raw.extend(chunk)
                if len(raw) > MAX_RESPONSE:
                    raise ValueError("Zu große Kontraktliste.")
    return parse_instrument(json.loads(raw), symbol)
