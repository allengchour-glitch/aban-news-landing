from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from luxestyle_growth.config import Settings
from luxestyle_growth.daten import Line, Order, Product, Snapshot
from luxestyle_growth.kanaele.anzeigen_entwuerfe import Channel, campaign_plan
from luxestyle_growth.safety import SafetyError, require_operation


def data() -> Snapshot:
    item = Product(
        id="p1",
        variant_id="v1",
        sku="fortura-muster",
        handle="muster",
        title="Musterprodukt",
        category="Wohnen",
        tags=["muster"],
        active=True,
        available=True,
        tracked=False,
        ships_to=["CH", "LI"],
        price=Decimal(50),
        cost=Decimal(20),
        image_url="https://example.invalid/produkt.png",
        image_evidence="muster",
    )
    order = Order(
        id="o1",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        country="CH",
        paid=True,
        lines=[Line(variant_id="v1", quantity=1, unit_price=Decimal(50), unit_cost=Decimal(20))],
    )
    return Snapshot(products=[item], orders=[order], as_of=date(2026, 1, 2), is_fixture=True)


@pytest.mark.parametrize("channel", list(Channel))
def test_local_drafts_costed_positive_case(channel: Channel) -> None:
    plan = campaign_plan(
        data(),
        channel,
        Settings(min_marge=Decimal("0.1")),
        fixed_cost=Decimal(2),
        variable_rate=Decimal("0.04"),
    )
    assert set(plan.files) == {f"campaigns/entwurf-{channel}.md"}
    text = next(iter(plan.files.values()))
    assert text.startswith("NICHT GESTARTET – Freigabe durch Betreiber nötig\n")
    assert "PAUSIERT / nicht gestartet" in text and "Standorte: CH / LI" in text
    assert "Negativ-Keywords" in text and "utm_source=" + channel.value in text
    # Netto 50, Warenkosten 20, Zusatzkosten 4: Break-even=50/26. Reserve 5.
    assert "1.93×" in text and "CHF 10.50" in text
    assert "Deutschland" not in text and "Österreich" not in text


def test_costs_unknown_losses_or_incomplete_history_withhold_budget() -> None:
    snap = data()

    def text(s: Snapshot, fixed: str | None, rate: str | None) -> str:
        return next(
            iter(
                campaign_plan(
                    s,
                    Channel.google,
                    Settings(),
                    fixed_cost=Decimal(fixed) if fixed else None,
                    variable_rate=Decimal(rate) if rate else None,
                ).files.values()
            )
        )

    assert "Tagesbudget-Vorschlag und Break-even-ROAS offen" in text(snap, None, None)
    assert "Tagesbudget-Vorschlag und Break-even-ROAS offen" in text(snap, "35", "0")
    snap.orders[0].lines[0].unit_cost = None
    assert "Tagesbudget-Vorschlag und Break-even-ROAS offen" in text(snap, "0", "0")
    snap.orders = []
    assert "Keine kalkulierbare" in text(snap, "0", "0")


def test_full_refund_swiss_evidence_and_channel_suppression() -> None:
    snap = data()
    reversal = snap.orders[0].model_copy(update={"id": "o2", "refund": Decimal(50)})
    snap.orders.append(reversal)
    text = next(
        iter(
            campaign_plan(
                snap, Channel.meta, Settings(), fixed_cost=Decimal(0), variable_rate=Decimal(0)
            ).files.values()
        )
    )
    assert "5.00×" in text and "CHF 2.50" in text
    for changes in [
        {"tags": ["rueckhol-charge"]},
        {"sku": "cj-muster"},
        {"tags": ["marge-verlust"]},
    ]:
        item = snap.products[0].model_copy(update=changes)
        result = campaign_plan(
            snap.model_copy(update={"products": [item]}), Channel.tiktok, Settings()
        )
        assert "utm_source=" not in next(iter(result.files.values()))
    with pytest.raises(ValidationError):
        campaign_plan(snap, Channel.google, Settings(), variable_rate=Decimal("-0.1"))


@pytest.mark.parametrize(
    "name",
    [
        "campaignCreate",
        "budgetUpdate",
        "activateCampaign",
        "campaignDelete",
        "fundAccount",
        "ads.publish",
    ],
)
def test_ad_api_disabled(name: str) -> None:
    with pytest.raises(SafetyError):
        require_operation(name)
