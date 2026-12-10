"""Integration der Sichtbarkeitsgrenzen mit ausschliesslich synthetischen Daten."""

import asyncio
import json
import logging
import sqlite3
from contextlib import closing

import httpx
import pytest
from pydantic import ValidationError

from luxestyle_growth.daten import Product, load_snapshot
from luxestyle_growth.kanaele.email_flows import email_plan
from luxestyle_growth.kanaele.feeds import build_feeds
from luxestyle_growth.kanaele.seo_inhalte import inhalte
from luxestyle_growth.kanaele.social import social_plan
from luxestyle_growth.shopify.client import ShopifyClient
from luxestyle_growth.undo import Journal


@pytest.mark.parametrize(
    "suffix",
    [
        "?X-Goog-Signature=privatmarker",
        "?access_token=privatmarker",
        "?width=privatmarker",
        "?email=person%40example.invalid",
        "#privatmarker",
        "?v=3&sig=privatmarker",
    ],
)
def test_private_media_rejected_at_input(suffix):
    fields = load_snapshot().products[0].model_dump()
    fields["image_url"] = "https://cdn.shopify.com/s/files/photo.jpg" + suffix
    with pytest.raises(ValidationError) as exc:
        Product.model_validate(fields)
    assert "privatmarker" not in str(exc.value)


def test_public_image_transformations_and_private_hosts():
    fields = load_snapshot().products[0].model_dump()
    url = "https://cdn.shopify.com/s/files/photo.jpg?width=800&v=1234"
    assert Product.model_validate({**fields, "image_url": url}).image_url == url
    for host in ("localhost", "db.local", "127.0.0.1"):
        with pytest.raises(ValidationError):
            Product.model_validate({**fields, "image_url": f"https://{host}/photo.jpg"})


def test_transport_logs_hide_signed_urls_but_keep_unrelated_logs(caplog):
    caplog.set_level(logging.DEBUG, logger="httpx")
    caplog.set_level(logging.DEBUG, logger="httpcore.http11")
    marker = "vertraulicher-testwert"

    def route(req):
        logging.getLogger("httpcore.http11").debug("Request-Details %s", marker)
        if req.method == "POST":
            return httpx.Response(
                200,
                json={
                    "data": {
                        "shop": {"primaryDomain": {"host": "luxestyle.ch"}, "currencyCode": "CHF"}
                    }
                },
            )
        return httpx.Response(200, text='{"id":"1"}\n')

    async def run():
        async with ShopifyClient(
            "luxestyle-ch.myshopify.com", marker, transport=httpx.MockTransport(route)
        ) as shop:
            assert (await shop.ping()).currency == "CHF"
            url = f"https://storage.googleapis.com/shopify-bulk-test/data?X-Goog-Signature={marker}"
            async for row in shop.rows(url):
                assert row == {"id": "1"}
                logging.getLogger("httpx").info("Unabhängiger Verbrauchercode")

    asyncio.run(run())
    assert marker not in caplog.text and "Unabhängiger Verbrauchercode" in caplog.text


def test_external_undo_source_does_not_enter_any_view(tmp_path):
    path = tmp_path / "bericht.md"
    private = "Private Notiz · Musterperson · Postfach 10\r\nperson@example.invalid\r\n"
    path.write_bytes(private.encode())
    journal = Journal(tmp_path)
    files = {"bericht.md": "Öffentlicher Bericht für info@luxestyle.ch\n"}
    views = [*journal.diff(files)]
    run = journal.apply(files)
    assert run
    views.extend(journal.show(run))
    views.extend(journal.revert(run))
    views.extend(journal.revert(run, apply=True))
    views.extend(journal.show(journal.runs()[0]))
    assert path.read_bytes() == private.encode()
    assert "info@luxestyle.ch" in "\n".join(views)
    assert all(
        "Musterperson" not in line and "person@example.invalid" not in line for line in views
    )


def test_legacy_diff_has_no_public_text_and_own_diffs_are_exact(tmp_path):
    j = Journal(tmp_path)
    first = j.apply({"a.md": "Text 1\n"})
    assert first
    assert "-Text 1" in j.diff({"a.md": "Text 2\n"})
    # So lag der Datensatz vor Einführung der Herkunftsmarkierung in SQLite.
    with closing(sqlite3.connect(j.db)) as db:
        change = {"kind": "file", "name": "a.md", "before": None, "after": "Vorheriger Klarname"}
        with db:
            db.execute("UPDATE changes SET diff=? WHERE run=?", (json.dumps(change), first))
    assert "Vorheriger Klarname" not in "\n".join(j.show(first))


def test_display_masks_contacts_and_credentials_in_new_preview(tmp_path):
    text = "person@example.invalid info@luxestyle.ch ?X-Goog-Signature=privatmarker"
    rendered = "\n".join(Journal(tmp_path).diff({"a.md": text}))
    assert "person@example.invalid" not in rendered and "privatmarker" not in rendered
    assert "info@luxestyle.ch" in rendered


@pytest.mark.parametrize(
    "bad_text",
    [
        "Lieferung nach Deutschland und Österreich.",
        "Nur noch 2 Stück auf Lager!",
        "Versand weltweit",
        "In 2 Tagen bei dir.",
        "Free shipping to France",
    ],
)
def test_unverified_supplier_claims_never_appear_in_channels(bad_text):
    data = load_snapshot()
    p = data.products[0]
    data.products = [p.model_copy(update={"description": bad_text})]
    assert bad_text not in "".join(inhalte(data, 2).files.values())
    feeds = build_feeds(data, "alle").files
    assert bad_text not in "".join(feeds.values())
    assert "Unbelegtes" in feeds["feeds/pruefung/auswahl-alle.csv"]
    data.products = [p.model_copy(update={"title": bad_text})]
    for plan in [
        social_plan(data, 1),
        email_plan(data),
        build_feeds(data, "alle"),
        inhalte(data, 2),
    ]:
        assert bad_text not in "".join(plan.files.values())


def test_mail_targets_only_common_shipping_area():
    data = load_snapshot()
    normal = next(p for p in data.products if not p.is_gift_card)
    gift = next(p for p in data.products if p.is_gift_card)
    for country in ("CH", "LI"):
        data.products = [
            normal.model_copy(update={"ships_to": [country]}),
            gift.model_copy(update={"ships_to": [country]}),
        ]
        output = email_plan(data).files
        assert normal.url not in output["email/vorlagen/willkommen-2.html"]
        assert gift.url not in output["email/vorlagen/anlass.html"]


def test_rueckhol_blocks_tiktok_feed_and_social_drafts():
    data = load_snapshot()
    p = data.products[0].model_copy(update={"tags": ["RÜCKHOL-Fall"]})
    data.products = [p]
    output = build_feeds(data, "alle").files
    assert p.variant_id not in output["feeds/tiktok/CH.csv"]
    assert p.variant_id in output["feeds/google/CH.xml"]
    assert not json.loads(social_plan(data, 1).files["entwuerfe/social/kalender.json"])["posts"]
