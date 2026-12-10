import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from luxestyle_growth.daten import Consent, load_snapshot
from luxestyle_growth.kanaele.email_flows import (
    FILTERS,
    RULES,
    MailContext,
    eligible,
    email_plan,
    spam_check,
)


@pytest.fixture
def context() -> MailContext:
    start = datetime(2026, 5, 1, 12, tzinfo=UTC)
    return MailContext(
        "doi_confirmed",
        start,
        start,
        Consent(double_opt_in=True, confirmed_at=start, source="checkout"),
        "CH",
    )


def test_all_templates_and_readable_specification() -> None:
    data = load_snapshot()
    plan = email_plan(data)
    assert plan.count == 18
    assert len(plan.files) == 13
    spec = json.loads(plan.files["email/flows.json"])
    assert spec["countries"] == ["CH", "LI"]
    assert spec["status"] == "entwurf"
    assert len(spec["messages"]) == 10
    for message in spec["messages"]:
        assert message["status"] == "entwurf"
        assert all(gate in FILTERS for gate in message["gates"])
        assert len(set(message["subject_variants"])) == 2
        html = plan.files[message["html"]]
        for required in (
            "{% unsubscribe_link %}",
            "Abmelden",
            "Impressum",
            "info@luxestyle.ch",
            "Alleng Chour",
            "3123 Belp",
            "@media",
            'lang="de-CH"',
        ):
            assert required in html
    birthday = plan.files["email/vorlagen/anlass.html"]
    assert "luxestyle-gutschein?variant=" in birthday
    assert all(name in birthday for name in ("Weihnachten", "Valentinstag", "Muttertag"))
    empty = email_plan(data.model_copy(update={"products": []}))
    assert "luxestyle-gutschein?variant=" not in empty.files["email/vorlagen/anlass.html"]
    assert "{{ event.product_url }}" in plan.files["email/vorlagen/browse.html"]
    assert "{{ event.review_url }}" in plan.files["email/vorlagen/bewertung.html"]
    assert "https://luxestyle.ch/cart" in plan.files["email/vorlagen/warenkorb-1.html"]
    assert spec["messages"][0]["once"]


def test_welcome_requires_documented_doi_and_region(context: MailContext) -> None:
    assert eligible("willkommen-1", context)
    assert eligible("willkommen-1", replace(context, country="LI"))
    assert not eligible("willkommen-1", replace(context, country="AT"))
    assert not eligible("willkommen-1", replace(context, already_used=True))
    for changes in (
        {"double_opt_in": False},
        {"confirmed_at": None},
        {"source": None},
        {"opted_out": True},
        {"confirmed_at": context.now + timedelta(days=1)},
    ):
        assert not eligible(
            "willkommen-1", replace(context, consent=context.consent.model_copy(update=changes))
        )
    assert not eligible("willkommen-1", replace(context, event="other"))
    assert not eligible("willkommen-1", replace(context, now=context.now.replace(tzinfo=None)))
    assert not eligible("willkommen-1", replace(context, event_at=context.now.replace(tzinfo=None)))
    assert not eligible("willkommen-2", context)
    assert eligible("willkommen-2", replace(context, now=context.now + timedelta(hours=48)))
    after = context.event_at + timedelta(days=1)
    assert not eligible("willkommen-1", replace(context, event_at=after, now=after))


def test_recovery_and_browse_respect_new_checkout_order_and_tracking(context: MailContext) -> None:
    checkout = replace(
        context,
        event="checkout_started",
        now=context.now + timedelta(hours=24),
        tracking_at_event=True,
        tracking_now=True,
        cart_open=True,
        later_purchase=False,
    )
    assert eligible("warenkorb-1", checkout) and eligible("warenkorb-2", checkout)
    for changes in (
        {"tracking_at_event": False},
        {"tracking_now": False},
        {"cart_open": False},
        {"later_purchase": True},
        {"later_purchase": None},
    ):
        assert not eligible("warenkorb-1", replace(checkout, **changes))
    browse = replace(
        checkout, event="product_viewed", later_checkout=False, verified_product_url=True
    )
    assert eligible("browse", browse)
    assert not eligible("browse", replace(browse, later_checkout=True))
    assert not eligible("browse", replace(browse, verified_product_url=False))


def test_transactional_evidence_review_only_once_and_90_days(context: MailContext) -> None:
    post = replace(context, event="order_delivered", now=context.now + timedelta(days=7))
    assert not eligible("nachkauf", post)
    post = replace(post, completed_and_delivered=True)
    assert eligible("nachkauf", post)
    assert not eligible("bewertung", post)
    assert eligible("bewertung", replace(post, review_eligible=True))
    assert not eligible("bewertung", replace(post, review_eligible=True, already_used=True))
    winback = replace(
        context,
        event="last_paid_purchase",
        later_purchase=False,
        now=context.now + timedelta(days=89, hours=23),
    )
    assert not eligible("reaktivierung", winback)
    winback = replace(winback, now=context.now + timedelta(days=90))
    assert eligible("reaktivierung", winback)
    assert not eligible("reaktivierung", replace(winback, later_purchase=True))


def test_voluntary_occasion_local_day(context: MailContext) -> None:
    occasion = replace(context, event="occasion_today", voluntary_occasion=date(2000, 5, 1))
    assert eligible("anlass", occasion)
    assert not eligible("anlass", replace(occasion, voluntary_occasion=None))
    assert not eligible("anlass", replace(occasion, voluntary_occasion=date(2000, 5, 2)))
    assert not eligible("anlass", replace(occasion, voluntary_occasion=date(2000, 2, 29)))
    assert not eligible("anlass", replace(occasion, now=context.now + timedelta(days=1)))


@pytest.mark.parametrize(
    "bad", ["LETZTE CHANCE", "nur noch 2 Stück", "GRATIS!", "Sichere es dir!!!"]
)
def test_spam_check_negative_examples(bad: str) -> None:
    with pytest.raises(ValueError, match="Werbeaussage"):
        spam_check(bad)
    assert RULES["reaktivierung"].delay_hours == 90 * 24
