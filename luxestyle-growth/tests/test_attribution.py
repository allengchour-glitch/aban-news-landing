from datetime import UTC, date, datetime
from decimal import Decimal
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

import pytest

from luxestyle_growth.analyse.attribution import attribution, attribution_report, manual_costs
from luxestyle_growth.analyse.utm import campaign_url
from luxestyle_growth.daten import Line, Order, Snapshot, load_snapshot
from luxestyle_growth.kanaele.email_flows import RULES, email_plan


def purchase(key: str, **updates: object) -> Order:
    path = campaign_url(
        "https://luxestyle.ch/products/uhr",
        source="google",
        medium="cpc",
        campaign="schweizer-lager",
        content="uhr",
    )
    return Order.model_validate(
        {
            "id": key,
            "country": "CH",
            "paid": True,
            "created_at": datetime(2026, 4, 1, 0, tzinfo=UTC),
            "customer_key": key,
            "tracking_consent": True,
            "landing_path": path,
            "lines": [Line(variant_id="v1", unit_price=Decimal(40), quantity=1)],
            **updates,
        }
    )


def test_orders_only_paid_net_chf_consent_and_referrer_precedence() -> None:
    snap = Snapshot(
        as_of=date(2026, 4, 2),
        history_complete=True,
        orders=[
            purchase("a", discount=4, refund=6, referrer="www.instagram.com"),
            purchase("b", landing_path=None, referrer="www.google.ch"),
            purchase("c", tracking_consent=False),
            purchase("d", country="DE"),
            purchase("e", currency="USD"),
            purchase("f", cancelled=True),
            purchase("g", test=True),
            purchase("h", paid=False),
            purchase("i", refund=40),
            purchase("j", landing_path="/?utm_source=instagram", referrer="instagram.com"),
            purchase("k", landing_path=None, referrer="google.ch.example.invalid"),
        ],
    )
    rows = attribution(snap, costs=manual_costs(["google=10"]))
    assert set(rows) == {"google", "unbekannt"}
    assert (rows["google"].orders, rows["google"].revenue, rows["google"].paid_revenue) == (
        2,
        70,
        30,
    )
    assert rows["google"].roas == 3 and rows["google"].cac == 5
    assert rows["unbekannt"].revenue == 120 and rows["unbekannt"].cac is None
    assert snap.orders[2].landing_path is None
    assert sum(row.revenue for row in rows.values()) == 190


def test_zurich_period_and_historical_first_purchase_and_cost_period() -> None:
    since = date(2026, 4, 1)
    orders = [
        purchase("a", customer_key="p", created_at=datetime(2026, 3, 30, tzinfo=UTC)),
        purchase("b", customer_key="p", created_at=datetime(2026, 3, 31, 23, tzinfo=UTC)),
        purchase("c", customer_key="q"),
    ]
    snap = Snapshot(
        as_of=since,
        history_complete=True,
        metrics_start=since,
        orders=orders,
        costs={"google": Decimal(12)},
    )
    week = attribution(snap, since=since)["google"]
    assert (week.orders, week.observed_firsts, week.cost, week.cac) == (2, 1, 12, 12)
    total = attribution(snap)["google"]
    assert total.orders == 3 and total.cost is None and total.cac is None
    assert (
        attribution(snap.model_copy(update={"history_complete": False}), since=since)["google"].cac
        is None
    )
    anonymous = orders[0].model_copy(update={"customer_key": None})
    assert (
        attribution(snap.model_copy(update={"orders": [anonymous, *orders[1:]]}), since=since)[
            "google"
        ].cac
        is None
    )
    with pytest.raises(ValueError):
        attribution(snap, since=date(2026, 4, 2))


def test_unknown_zero_costs_and_missing_utm_values() -> None:
    snap = Snapshot(
        as_of=date(2026, 4, 1),
        orders=[purchase("o", landing_path=None, referrer="unknown.invalid")],
    )
    result = attribution(snap, costs=manual_costs(["instagram=0,00", "tiktok=2.50"]))
    assert result["instagram"].cost == 0 and result["instagram"].roas is None
    assert result["tiktok"].roas is None and result["tiktok"].cac is None
    assert "unbekannt" in attribution_report(snap)
    for values in [
        ["privat=12"],
        ["google=NaN"],
        ["google=-1"],
        ["google=5", "google=7"],
        ["klaviyo=1.999"],
    ]:
        with pytest.raises(ValueError):
            manual_costs(values)
    with pytest.raises(ValueError):
        attribution(snap, costs={"privat": Decimal(1)})
    snap.orders = [
        purchase(
            "c", landing_path="/?utm_source=private&utm_medium=email&utm_campaign=x&utm_content=y"
        )
    ]
    assert set(attribution(snap)) == {"unbekannt"}


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.targets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            self.targets.extend(v for k, v in attrs if k == "href" and v is not None)


def test_static_mail_shop_links_roundtrip_and_dynamic_links_survive() -> None:
    plan = email_plan(load_snapshot())
    contents = set()
    for key in RULES:
        links = Links()
        links.feed(plan.files[f"email/vorlagen/{key}.html"])
        assert "{% unsubscribe_link %}" in links.targets
        for link in links.targets:
            if link.startswith("https://luxestyle.ch"):
                params = parse_qs(urlsplit(link).query)
                assert params["utm_source"] == ["klaviyo"] and params["utm_medium"] == ["email"]
                assert params["utm_campaign"] and params["utm_content"][0] not in contents
                contents.add(params["utm_content"][0])
                snap = Snapshot(as_of=date(2026, 4, 1), orders=[purchase("a", landing_path=link)])
                assert set(attribution(snap)) == {"klaviyo"}
        if key in ("browse", "bewertung"):
            assert links.targets[0].startswith("{{ event.")
