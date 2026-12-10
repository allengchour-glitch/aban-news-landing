import re
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from luxestyle_growth.analyse.angebot import analyse_angebot, angebot, focus
from luxestyle_growth.daten import Line, Order, Product, Snapshot
from luxestyle_growth.safety import PROTECTED_TAGS


def product(variant: str, **changes: object) -> Product:
    return Product.model_validate(
        {
            "id": variant,
            "variant_id": variant,
            "handle": "beispiel",
            "sku": variant,
            "title": "Muster " + variant,
            "category": "Wohnen",
            "price": "10.00",
            "tags": ["wohnartikel"],
            "available": True,
            "active": True,
            "tracked": True,
            "inventory_policy": "deny",
            "stock": 1,
            "ships_to": ["CH", "LI"],
            "image_evidence": "freigabe",
            "image_url": "https://example.invalid/bild.png",
            **changes,
        }
    )


def order(key: str, day: int, customer: str | None, **changes: object) -> Order:
    return Order.model_validate(
        {
            "id": key,
            "customer_key": customer,
            "created_at": datetime(2026, 3, day, tzinfo=UTC),
            "country": "CH",
            "paid": True,
            "lines": [
                Line(variant_id="v1", unit_price=Decimal(10), quantity=2, unit_cost=Decimal(3)),
                Line(variant_id="v2", unit_price=Decimal(20), quantity=1, unit_cost=Decimal(4)),
            ],
            **changes,
        }
    )


def test_signed_orders_rankings_cost_coverage_and_customers() -> None:
    products = [product("v1", sku="fortura-beispiel"), product("v2")]
    orders = [
        order("o1", 1, "kunde-a", discount="4", refund="4"),
        order(
            "o2", 11, "kunde-a", lines=[Line(variant_id="v1", quantity=1, unit_price=Decimal(8))]
        ),
        order("o3", 3, "kunde-b", country="LI"),
        order("o4", 4, None, currency="USD"),
        order("o5", 4, None, cancelled=True),
        order("o6", 4, None, test=True),
        order("o7", 4, None, paid=False),
        order("o8", 4, None, refund="40"),
        order("o9", 4, None, country="DE"),
    ]
    data = Snapshot(as_of=date(2026, 4, 1), products=products, orders=orders)
    result = analyse_angebot(data)
    assert (result.orders, result.net_revenue, result.average_order) == (3, 80, Decimal(80) / 3)
    assert result.known_customers == 2 and result.repeat_rate == Decimal("0.5")
    assert result.median_days_to_second == 10
    assert result.by_variant == {"v1": Decimal(44), "v2": Decimal(36)}
    assert result.categories == {"Wohnen": Decimal(80)}
    assert result.stock_source == {"Schweizer Lager": Decimal(44), "Übriges Sortiment": Decimal(36)}
    assert result.known_margin_orders == 2 and result.margin_rate == Decimal(52) / 72
    report = angebot(data)
    assert len(re.findall(r"^\d+\. ", report, flags=re.MULTILINE)) == 10
    assert "kunde-a" not in report and "kunde-b" not in report
    assert report == angebot(
        data.model_copy(update={"products": products[::-1], "orders": orders[::-1]})
    )


@pytest.mark.parametrize("tag", sorted(PROTECTED_TAGS))
def test_focus_never_promotes_a_protected_product_or_sibling(tag: str) -> None:
    products = [
        product("a", id="same", tags=[tag]),
        product("b", id="same"),
        product("c", available=False),
        product("d", image_evidence=None),
        product("e", ships_to=["CH", "DE"]),
        product("f", is_gift_card=True),
        product("g", tags=[]),
        product("h", stock=0),
        product("v2"),
        product("v1", sku="fortura-muster"),
        product("v3", id="v2"),
    ]
    data = Snapshot(as_of=date(2026, 4, 1), products=products)
    assert [p.variant_id for p in focus(data)] == ["v1", "v2"]


def test_empty_snapshot_and_unknown_catalog_data() -> None:
    data = Snapshot(as_of=date(2026, 4, 1))
    assert "Wiederkäuferquote: unbekannt" in angebot(data)
    assert analyse_angebot(data).average_order is None
    data = data.model_copy(update={"orders": [order("o", 1, None)]})
    assert analyse_angebot(data).categories == {"Unbekannt": Decimal(40)}
    assert "Artikel ohne Produktbeleg" in angebot(data)


@pytest.mark.parametrize(
    "tag",
    [
        "nicht-bewerben",
        "adult-nicht-bewerben",
        "18plus",
        "social-pause-aktion",
        "nicht-google-bewerben",
        "harness-google-raus-2026",
        "compliance-pruefen",
        "marge-verlust",
        "nicht-versendbar",
        "raucher-rueckhol",
        "medizinprodukt",
        "google-policy-flag",
        "GEPRUEFT-GESPERRT",
        "verdeckte-ueberwachung",
    ],
)
def test_marketing_exclusions_apply_to_every_variant_of_the_article(tag: str) -> None:
    snapshot = Snapshot(
        as_of=date(2026, 4, 1),
        products=[
            product("v1", id="a", tags=["ware", tag]),
            product("v2", id="a"),
            product("v3", tags=["rueckhol-0907"]),
        ],
    )
    assert [p.variant_id for p in focus(snapshot)] == ["v3"]


def test_whitespace_only_tags_block_product_family() -> None:
    blank = Product.model_validate(product("a", id="gleich").model_dump() | {"tags": ["   "]})
    snapshot = Snapshot(as_of=date(2026, 4, 1), products=[blank, product("b", id="gleich")])
    assert focus(snapshot) == []
