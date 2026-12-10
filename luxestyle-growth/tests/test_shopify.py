import asyncio
import json

import httpx
import pytest
import respx

from luxestyle_growth.shopify.bulk import iter_bulk
from luxestyle_growth.shopify.client import ShopifyClient, ShopifyError
from luxestyle_growth.shopify.queries import API_VERSION, allowed_operation

ADMIN = f"https://luxestyle-ch.myshopify.com/admin/api/{API_VERSION}/graphql.json"
CDN = "https://storage.googleapis.com/shopify-bulk-operations/data.jsonl?signature=private"
JOB = "gid://shopify/BulkOperation/41"
SHOP = {"shop": {"primaryDomain": {"host": "luxestyle.ch"}, "currencyCode": "CHF"}}
START = {"bulkOperationRunQuery": {"userErrors": [], "bulkOperation": {"id": JOB}}}


def response(data, **extra):
    return httpx.Response(200, json={"data": data, **extra})


def status(state="COMPLETED", **extra):
    return response({"node": dict(id=JOB, status=state, **extra)})


def client(**kwargs):
    return ShopifyClient("luxestyle-ch.myshopify.com", "fixture-token", **kwargs)


async def collect(*, kind="products", **kwargs):
    async with client() as shop:
        return [x async for x in iter_bulk(shop, kind=kind, **kwargs)]


def test_catalog_rejects_unknown_and_injected_operations():
    async def run():
        async with client() as shop:
            for invalid in ("productDelete", "setBudget", "mutation { bulkOperationRunMutation }"):
                with pytest.raises(ValueError):
                    allowed_operation(invalid)
                with pytest.raises(ValueError):
                    await shop.request(invalid, apply=True)
            with pytest.raises(ValueError):
                await shop.request("bulk_status", bulk_id='") { shop { id } }')
            with pytest.raises(ValueError):
                await shop.request("bulk_products", bulk_id="stranger", apply=True)
            with pytest.raises(ValueError):
                await shop.request("bulk_orders")
        with pytest.raises(ValueError):
            await collect()
        with pytest.raises(ValueError):
            await collect(kind="products) { bad", apply=True)

    with respx.mock() as routes:
        asyncio.run(run())
        assert not routes.calls
    with pytest.raises(ValueError):
        ShopifyClient("luxestyle-ch.myshopify.com@other.example", "key")


def test_ping_retry_backoff_and_cost_pause():
    waits = []

    async def sleep(n):
        waits.append(n)

    async def run():
        async with client(sleep=sleep) as shop:
            assert (await shop.ping()).domain == "luxestyle.ch"

    with respx.mock:
        route = respx.post(ADMIN).mock(
            side_effect=[
                httpx.Response(200, json={"errors": [{"extensions": {"code": "UPSTREAM_ERROR"}}]}),
                httpx.Response(429, headers={"Retry-After": "80"}),
                response(
                    SHOP,
                    extensions={
                        "cost": {
                            "requestedQueryCost": 15,
                            "throttleStatus": {"currentlyAvailable": 3, "restoreRate": 4},
                        },
                    },
                ),
            ]
        )
        asyncio.run(run())
        assert route.call_count == 3
        assert waits == [30, 80, 3]


def test_only_five_total_attempts():
    waits = []

    async def run():
        async def record(n):
            waits.append(n)

        async with client(sleep=record) as shop:
            with pytest.raises(ShopifyError):
                await shop.ping()

    with respx.mock:
        route = respx.post(ADMIN).mock(return_value=httpx.Response(503))
        asyncio.run(run())
        assert route.call_count == 5
        assert waits == [30, 60, 120, 240]


@pytest.mark.parametrize(
    "bad",
    [
        httpx.Response(403),
        httpx.Response(200, content=b"secret-private-text"),
        httpx.Response(200, json={"errors": [{"message": "personal@example.invalid"}]}),
        response({"shop": {"primaryDomain": {"host": "othershop.ch"}, "currencyCode": "CHF"}}),
    ],
)
def test_fail_closed_without_exposing_error_details(bad):
    async def run():
        async with client() as shop:
            with pytest.raises(ShopifyError) as error:
                await shop.ping()
            assert "private-text" not in str(error.value)
            assert "example.invalid" not in str(error.value)

    with respx.mock:
        route = respx.post(ADMIN).mock(return_value=bad)
        asyncio.run(run())
        assert route.call_count == 1


@pytest.mark.parametrize("kind", ["products", "orders"])
def test_bulk_streams_and_polls_specific_id(kind):
    with respx.mock:
        admin = respx.post(ADMIN).mock(
            side_effect=[
                response(SHOP),
                response(START),
                status("RUNNING"),
                status(objectCount="2", url=CDN),
            ]
        )
        download = respx.get(CDN).mock(
            return_value=httpx.Response(
                200, text=('{"id":"parent"}\n{"id":"child","__parentId":"parent"}\n')
            )
        )
        assert asyncio.run(collect(kind=kind, apply=True, interval=0)) == [
            {"id": "parent"},
            {"id": "child", "__parentId": "parent"},
        ]
        assert admin.call_count == 4 and download.call_count == 1
        assert kind in json.loads(admin.calls[1].request.content)["query"]
        assert json.loads(admin.calls[2].request.content)["variables"] == {"id": JOB}
        assert "X-Shopify-Access-Token" not in download.calls[0].request.headers
        assert "Authorization" not in download.calls[0].request.headers


def test_no_retry_ambiguous_start_or_partial_data():
    with respx.mock:
        admin = respx.post(ADMIN).mock(side_effect=[response(SHOP), httpx.ReadTimeout("private")])
        with pytest.raises(ShopifyError, match="unbestätigt"):
            asyncio.run(collect(apply=True))
        assert admin.call_count == 2
    with respx.mock:
        respx.post(ADMIN).mock(
            side_effect=[response(SHOP), response(START), status(objectCount=2, url=CDN)]
        )
        respx.get(CDN).mock(return_value=httpx.Response(200, text='{"id":1}\n'))
        with pytest.raises(ShopifyError, match="Objektzahl"):
            asyncio.run(collect(apply=True))


@pytest.mark.parametrize(
    "forbidden",
    [
        "https://not-shopify.test/data",
        "http://cdn.shopify.com/data",
        "https://user@cdn.shopify.com/data",
        "https://storage.googleapis.com/unrelated/a.jsonl",
        "https://cdn.shopify.com:3000/data",
    ],
)
def test_never_follow_untrusted_download(forbidden):
    with respx.mock:
        respx.post(ADMIN).mock(
            side_effect=[response(SHOP), response(START), status(objectCount="1", url=forbidden)]
        )
        with pytest.raises(ShopifyError, match="nicht zugelassen"):
            asyncio.run(collect(apply=True))


def test_bulk_zero_and_failed():
    with respx.mock:
        respx.post(ADMIN).mock(
            side_effect=[response(SHOP), response(START), status(objectCount="0", url=None)]
        )
        assert asyncio.run(collect(apply=True)) == []
    with respx.mock:
        respx.post(ADMIN).mock(
            side_effect=[response(SHOP), response(START), status("FAILED", partialDataUrl=CDN)]
        )
        with pytest.raises(ShopifyError, match="vollständiges Ergebnis"):
            asyncio.run(collect(apply=True))
