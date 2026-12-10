"""GraphQL-Transport mit festem Operationskatalog und begrenztem Wiederholen."""

from __future__ import annotations

import asyncio
import json
import math
from collections.abc import AsyncIterator, Awaitable, Callable
from types import TracebackType
from typing import Self
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel
from tenacity import (
    AsyncRetrying,
    RetryCallState,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from ..logging_setup import private_transport
from ..safety import require_operation
from .queries import API_VERSION, BULK_ID, allowed_operation

SHOP_HOSTS = frozenset({"luxestyle-ch.myshopify.com", "au3j0y-hq.myshopify.com"})
Sleep = Callable[[float], Awaitable[None]]


class ShopifyError(RuntimeError):
    """Meldung ohne URL, Quelldaten oder Zugangsinformationen."""


class _Retryable(ShopifyError):
    pass


class _Busy(_Retryable):
    def __init__(self, minimum: float = 0) -> None:
        super().__init__("Shopify ist vorübergehend ausgelastet.")
        self.minimum = minimum


class ShopIdentity(BaseModel):
    domain: str
    currency: str


def as_object(value: object) -> dict[str, object]:
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        return value
    raise ShopifyError("Unerwartetes Antwortformat.")


def _cost_pause(extensions: object) -> float:
    if not isinstance(extensions, dict):
        return 0
    cost = extensions.get("cost")
    if not isinstance(cost, dict):
        return 0
    bucket = cost.get("throttleStatus")
    if not isinstance(bucket, dict):
        return 0
    requested = cost.get("requestedQueryCost")
    free, rate = bucket.get("currentlyAvailable"), bucket.get("restoreRate")
    if not isinstance(requested, (int, float)) or not isinstance(free, (int, float)):
        return 0
    if not isinstance(rate, (int, float)) or rate <= 0:
        return 0
    if not all(math.isfinite(x) for x in (requested, free, rate)):
        return 0
    return max(0.0, float((requested - free) / rate))


def _download_url(url: str) -> bool:
    try:
        parts = urlsplit(url)
        if parts.scheme != "https" or parts.username or parts.password or parts.port:
            return False
        host = parts.hostname
        if host == "storage.googleapis.com":
            return parts.path.startswith("/shopify-")
        return host == "cdn.shopify.com" or bool(
            host and host.startswith("shopify-") and host.endswith(".storage.googleapis.com")
        )
    except ValueError:
        return False


class ShopifyClient:
    def __init__(
        self,
        shop_host: str,
        token: str,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
        sleep: Sleep = asyncio.sleep,
    ) -> None:
        if shop_host not in SHOP_HOSTS or not token.strip():
            raise ValueError("Shop-Host oder Zugang ungültig.")
        self._url = f"https://{shop_host}/admin/api/{API_VERSION}/graphql.json"
        self._token = token
        self.sleep = sleep
        self._http = httpx.AsyncClient(transport=transport, trust_env=False, follow_redirects=False)

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        typ: type[BaseException] | None,
        value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self._http.aclose()

    async def _once(self, document: str, variables: dict[str, str]) -> dict[str, object]:
        try:
            with private_transport():
                response = await self._http.post(
                    self._url,
                    headers={"X-Shopify-Access-Token": self._token},
                    json={"query": document, "variables": variables},
                )
        except httpx.TransportError:
            raise _Retryable("Shopify-Verbindung unterbrochen.") from None
        if response.status_code == 429:
            delay = response.headers.get("Retry-After", "")
            raise _Busy(float(delay) if delay.isascii() and delay.isdecimal() else 0)
        if response.status_code >= 500:
            raise _Retryable("Shopify vorübergehend nicht verfügbar.")
        if response.status_code != 200:
            raise ShopifyError(f"Shopify antwortete mit HTTP {response.status_code}.")
        try:
            body = as_object(response.json())
        except ValueError:
            raise ShopifyError("Ungültige Shopify-Antwort.") from None
        errors = body.get("errors")
        if errors:
            items = errors if isinstance(errors, list) else [errors]
            known = {"upstream_error", "throttled", "internal_server_error"}
            for item in items:
                code = ""
                if isinstance(item, dict):
                    ext = item.get("extensions")
                    code = str(ext.get("code", "")) if isinstance(ext, dict) else ""
                    if not code:
                        code = str(item.get("message", ""))
                elif isinstance(item, str):
                    code = item
                if code.strip().lower() not in known:
                    raise ShopifyError("Shopify hat die Abfrage abgelehnt.")
            raise _Retryable("Shopify hat einen vorübergehenden Fehler gemeldet.")
        pause = _cost_pause(body.get("extensions"))
        if pause:
            await self.sleep(pause)
        return as_object(body.get("data"))

    async def request(
        self, name: str, *, bulk_id: str | None = None, apply: bool = False
    ) -> dict[str, object]:
        require_operation(name)
        document = allowed_operation(name)
        if name == "bulk_status":
            if not bulk_id or not BULK_ID.fullmatch(bulk_id):
                raise ValueError("Ungültige Bulk-ID.")
        elif bulk_id is not None:
            raise ValueError("Dieses Dokument erlaubt keine Variablen.")
        if name in {"bulk_products", "bulk_orders"}:
            if not apply:
                raise ValueError("Ein Bulk-Start benötigt --apply.")
            try:
                return await self._once(document, {})
            except _Retryable:
                raise ShopifyError("Bulk-Start unbestätigt. Auftragsstatus prüfen.") from None
        backoff = wait_exponential(multiplier=30, min=30, max=240)

        def delay(state: RetryCallState) -> float:
            exc = state.outcome.exception() if state.outcome else None
            return max(backoff(state), exc.minimum if isinstance(exc, _Busy) else 0)

        async for attempt in AsyncRetrying(
            retry=retry_if_exception_type(_Retryable),
            stop=stop_after_attempt(5),
            wait=delay,
            sleep=self.sleep,
            reraise=True,
        ):
            with attempt:
                return await self._once(document, {"id": bulk_id} if bulk_id else {})
        raise AssertionError("Retry-Schleife ohne Ergebnis.")

    async def ping(self) -> ShopIdentity:
        shop = as_object((await self.request("shop_identity")).get("shop"))
        host = as_object(shop.get("primaryDomain")).get("host")
        currency = shop.get("currencyCode")
        if host != "luxestyle.ch" or currency != "CHF":
            raise ShopifyError("Shop-Identität stimmt nicht überein.")
        return ShopIdentity(domain=host, currency=currency)

    async def rows(self, url: str) -> AsyncIterator[dict[str, object]]:
        if not _download_url(url):
            raise ShopifyError("Download-Adresse nicht zugelassen.")
        try:
            with private_transport():
                request = self._http.build_request("GET", url)
                response = await self._http.send(request, stream=True)
            try:
                if response.status_code != 200:
                    raise ShopifyError(f"Bulk-Download lieferte HTTP {response.status_code}.")
                lines = response.aiter_lines()
                while True:
                    with private_transport():
                        line = await anext(lines, None)
                    if line is None:
                        break
                    if line.strip():
                        yield as_object(json.loads(line))
            finally:
                with private_transport():
                    await response.aclose()
        except (ValueError, UnicodeError, httpx.TransportError):
            raise ShopifyError("Bulk-Datei unvollständig oder ungültig.") from None
