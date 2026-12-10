"""Nur die gestartete Bulk-Operation verfolgen und deren Ergebnis zeilenweise lesen."""

from collections.abc import AsyncIterator
from typing import Literal

from .client import ShopifyClient, ShopifyError, as_object
from .queries import BULK_ID

BulkKind = Literal["products", "orders"]


async def iter_bulk(
    client: ShopifyClient,
    kind: BulkKind,
    *,
    apply: bool = False,
    max_polls: int = 360,
    interval: float = 10,
) -> AsyncIterator[dict[str, object]]:
    """Bei einem Fehler darf der Verbraucher keine Teilmenge als vollständig verbuchen."""
    if kind not in {"products", "orders"} or max_polls < 1 or interval < 0:
        raise ValueError("Ungültiger Bulk-Auftrag.")
    if not apply:
        raise ValueError("Ein Bulk-Start benötigt --apply.")
    await client.ping()
    start = await client.request(f"bulk_{kind}", apply=True)
    result = as_object(start.get("bulkOperationRunQuery"))
    if result.get("userErrors") != []:
        raise ShopifyError("Shopify hat den Bulk-Auftrag nicht bestätigt.")
    job_id = as_object(result.get("bulkOperation")).get("id")
    if not isinstance(job_id, str) or not BULK_ID.fullmatch(job_id):
        raise ShopifyError("Unbestätigte Auftrags-ID.")
    for i in range(max_polls):
        if i:
            await client.sleep(interval)
        state = as_object((await client.request("bulk_status", bulk_id=job_id)).get("node"))
        if state.get("id") != job_id:
            raise ShopifyError("Auftrags-ID stimmt nicht überein.")
        status = state.get("status")
        if status in ("CREATED", "RUNNING"):
            continue
        if status != "COMPLETED" or state.get("errorCode"):
            raise ShopifyError("Bulk-Auftrag ohne vollständiges Ergebnis beendet.")
        count = state.get("objectCount")
        if (
            not isinstance(count, (str, int))
            or not str(count).isascii()
            or not str(count).isdigit()
        ):
            raise ShopifyError("Objektzahl im Bulk-Ergebnis fehlt.")
        expected = int(count)
        url = state.get("url")
        if url is None and expected == 0:
            return
        if not isinstance(url, str):
            raise ShopifyError("Download-Adresse fehlt.")
        seen = 0
        async for row in client.rows(url):
            seen += 1
            if seen > expected:
                raise ShopifyError("Bulk-Objektzahl stimmt nicht überein.")
            yield row
        if seen != expected:
            raise ShopifyError("Bulk-Objektzahl stimmt nicht überein.")
        return
    raise ShopifyError("Bulk-Auftrag noch offen. Keine neue Abfrage gestartet.")
