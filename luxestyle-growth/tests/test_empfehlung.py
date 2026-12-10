import json
from datetime import timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from luxestyle_growth.config import Settings
from luxestyle_growth.daten import load_snapshot
from luxestyle_growth.kanaele.empfehlung import (
    Terms,
    permitted_margin,
    referral_plan,
    reward_eligible,
)


def test_both_credits_and_costs_are_reserved_at_break_even():
    product = (
        load_snapshot()
        .products[0]
        .model_copy(update={"price": Decimal("50.00"), "cost": Decimal("36.00")})
    )
    terms = Terms(fixed_cost=Decimal("3.00"), variable_rate=Decimal("0.02"))
    assert permitted_margin(product, terms, Decimal(0))
    assert not permitted_margin(product, terms, Decimal("0.001"))
    assert not permitted_margin(
        product.model_copy(update={"cost": Decimal("36.01")}), terms, Decimal(0)
    )
    for patch in ({"cost": None}, {"price": Decimal(0)}, {"is_gift_card": True}):
        assert not permitted_margin(product.model_copy(update=patch), terms, Decimal(0))
    assert not permitted_margin(product, Terms(), Decimal(0))
    assert not permitted_margin(
        product, terms.model_copy(update={"reward": Decimal(50)}), Decimal(0)
    )
    with pytest.raises(ValueError):
        permitted_margin(product, terms, Decimal(1))
    with pytest.raises(ValidationError):
        Terms(fixed_cost="-1", variable_rate="0.1")


def test_safe_rounding_and_minimum_margin():
    # 50 * 1/3 cents cannot be rounded down for the margin guarantee.
    product = (
        load_snapshot()
        .products[0]
        .model_copy(update={"price": Decimal("3.00"), "cost": Decimal("1.00")})
    )
    terms = Terms(fixed_cost=Decimal("23.34"), variable_rate=Decimal(0))
    assert not permitted_margin(product, terms, Decimal(0))
    terms = Terms(fixed_cost=Decimal(0), variable_rate=Decimal(0))
    assert permitted_margin(product, terms, Decimal("0.50"))


def test_spec_and_mail_are_drafts_without_private_data():
    data = load_snapshot()
    settings = Settings()
    blocked = referral_plan(data, settings, Terms())
    path = "entwuerfe/empfehlung/spezifikation.json"
    spec = json.loads(blocked.files[path])
    assert spec["freigabe"] == "nicht freigabefähig"
    assert "willkommensvorteil_chf" not in spec and "gutschein_bestandskunde_chf" not in spec
    assert "CHF 5" not in blocked.files["entwuerfe/empfehlung/freunde-einladen.html"]
    for name, value in blocked.files.items():
        if name.endswith("mail.html"):
            assert "{% unsubscribe_link %}" in value and "Alleng Chour, 3123 Belp" in value
    approved = referral_plan(data, settings, Terms(fixed_cost="1.00", variable_rate="0.03"))
    spec = json.loads(approved.files[path])
    assert spec["zugelassene_varianten"] and spec["fixture"]
    assert spec["status"] == "entwurf" and spec["einloesungen"] == 1 and not spec["kombinierbar"]
    assert spec["gueltigkeit_tage_ab_ausstellung"] == 30
    assert spec["willkommensvorteil_chf"] == spec["gutschein_bestandskunde_chf"] == "5.00"
    assert "CHF 5.00" in approved.files["entwuerfe/empfehlung/mail.html"]


def test_first_purchase_returns_and_abuse():
    data = load_snapshot()
    base = next(o for o in data.orders if o.qualifies)
    first = base.model_copy(update={"id": "a", "customer_key": "one"})
    later = base.model_copy(
        update={
            "id": "b",
            "customer_key": "two",
            "created_at": base.created_at + timedelta(days=1),
            "delivered_at": base.created_at.date() + timedelta(days=10),
        }
    )
    day = later.delivered_at + timedelta(days=30)
    kwargs = {
        "as_of": day,
        "referrer_key": "one",
        "confirmed_history": True,
        "already_rewarded": False,
        "referrer_email": "kunde-a@example.invalid",
        "newcomer_email": "kunde-b@example.invalid",
        "referrer_address": "Musterweg 1, 0000 Musterort",
        "newcomer_address": "Musterweg 2, 0000 Musterort",
    }
    assert reward_eligible(later, [first, later], **kwargs)
    assert not reward_eligible(later, [], **kwargs)
    assert not reward_eligible(later, [first, later.model_copy(update={"id": "c"})], **kwargs)
    for patch in (
        {"as_of": day - timedelta(days=1)},
        {"confirmed_history": False},
        {"already_rewarded": True},
        {"newcomer_address": kwargs["referrer_address"]},
        {"referrer_key": "two"},
    ):
        assert not reward_eligible(later, [first], **(kwargs | patch))
    assert not reward_eligible(
        later.model_copy(update={"refund": Decimal("0.01")}), [first], **kwargs
    )
