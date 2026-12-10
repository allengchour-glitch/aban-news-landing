import csv
import io
import json
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from luxestyle_growth.daten import load_snapshot
from luxestyle_growth.kanaele.feeds import NS, SUFFIXES, build_feeds, validate_feeds

GOLDEN = Path(__file__).parent / "golden" / "feeds"


def sample():
    snap = load_snapshot()
    snap.products = [
        p for p in snap.products if p.variant_id in {"99001", "99002", "99003", "99013"}
    ]
    return snap


@pytest.mark.parametrize("target,extension", SUFFIXES.items())
def test_golden_market_feed(target, extension):
    snap = sample()
    plan = build_feeds(snap, target)
    assert plan.count == 4
    assert (
        plan.files[f"feeds/{target}/CH.{extension}"]
        == (GOLDEN / f"{target}.{extension}").read_text()
    )
    manifest = json.loads(plan.files[f"feeds/{target}/import.json"])
    assert manifest["datenquelle"] == "synthetische Beispieldaten"
    assert {m["lieferland"] for m in manifest["maerkte"]} == {"CH", "LI"}
    checked = validate_feeds(snap, target, plan.files)
    assert len(list(csv.reader(io.StringIO(next(iter(checked.files.values())))))) == 1
    notes = plan.files[f"feeds/pruefung/hinweise-{target}.csv"]
    assert "99002,Ohne GTIN mit belegter Marke und Hersteller-MPN exportiert" in notes


def test_native_identifier_and_stock_sorting():
    snap = sample()
    doc = ET.fromstring(build_feeds(snap, "google").files["feeds/google/CH.xml"])
    items = [
        {node.tag.removeprefix("{" + NS + "}"): node.text for node in item}
        for item in doc.findall("./channel/item")
    ]
    assert [item["custom_label_0"] for item in items] == sorted(
        (item["custom_label_0"] for item in items), key=lambda stock: stock != "ch-lager"
    )
    data = {item["id"]: item for item in items}
    assert data["99001"]["gtin"] == "7612345678900"
    assert data["99002"]["identifier_exists"] == "true" and data["99002"]["mpn"] == "MW-002"
    assert data["99003"]["identifier_exists"] == "false"
    assert data["99013"]["custom_label_0"] == "ch-lager"


@pytest.mark.parametrize(
    "updates,reason",
    [
        ({"gtin": "7612345678901"}, "GTIN ungültig"),
        ({"gtin": None, "brand": None}, "Herstellerkennung ungeklärt"),
        ({"identifiers_unassigned": True}, "Widersprüchliche Herstellerkennungen"),
        ({"feed_targets": []}, "Freigabe für dieses Feedziel fehlt"),
        ({"tags": ["nicht-bewerben"]}, "Werbesperre"),
        ({"tags": []}, "Werbesperre"),
        ({"ships_to": ["CH", "DE"]}, "Lieferbarkeit"),
        ({"image_evidence": None}, "Bildfreigabe"),
        ({"available": False}, "Lieferbarkeit"),
        ({"description": None}, "Produktbeschreibung"),
    ],
)
def test_invalid_product_only_in_exclusion_report(updates, reason):
    snap = sample()
    snap.products = [snap.products[0].model_copy(update=updates)]
    out = build_feeds(snap, "alle").files
    assert reason in out["feeds/pruefung/auswahl-alle.csv"]
    assert "99001" not in out["feeds/google/CH.xml"]
    assert "99001" not in out["feeds/microsoft/LI.tsv"]
    assert "99001" not in out["feeds/tiktok/CH.csv"]


def test_country_restriction_personalised_and_tiktok_condition():
    snap = sample()
    p = snap.products[0].model_copy(
        update={"ships_to": ["LI"], "personalized": True, "condition": None}
    )
    snap.products = [p]
    files = build_feeds(snap, "alle").files
    assert "99001" not in files["feeds/google/CH.xml"]
    assert "15–45 Tage" in files["feeds/google/LI.xml"]
    assert "ausgenommen-selbst-gestaltet" in files["feeds/google/LI.xml"]
    assert "99001" not in files["feeds/tiktok/LI.csv"]
    assert "belegte Marke und Artikelzustand" in files["feeds/pruefung/auswahl-alle.csv"]


def test_validator_identifies_changed_country_duplicate_missing_and_unknown():
    snap = sample()
    files = build_feeds(snap, "alle").files
    xml = files["feeds/google/CH.xml"]
    files["feeds/google/CH.xml"] = xml.replace(">CH</g:custom_label_3>", ">DE</g:custom_label_3>")
    ts = files["feeds/microsoft/CH.tsv"].splitlines()
    files["feeds/microsoft/CH.tsv"] = "\n".join([*ts, ts[-1]]) + "\n"
    tt = files["feeds/tiktok/LI.csv"]
    files["feeds/tiktok/LI.csv"] = tt.replace("99001", "unbekannt")
    del files["feeds/microsoft/LI.tsv"]
    files["feeds/tiktok/import.json"] = "{}"
    csv_data = next(iter(validate_feeds(snap, "alle", files).files.values()))
    assert "google,CH,99001,Abweichung im Feld custom_label_3" in csv_data
    assert "Doppelter Eintrag" in csv_data and "Format ungültig" in csv_data
    assert "Freigegebene Variante fehlt" in csv_data and "Unzulässige oder unbekannte" in csv_data
    assert "Importmanifest" in csv_data


@pytest.mark.parametrize(
    "path,text",
    [
        ("feeds/google/CH.xml", "<!DOCTYPE test><rss/>"),
        ("feeds/google/CH.xml", "<feed/>"),
        ("feeds/microsoft/CH.tsv", "foo\tbar\n"),
        ("feeds/tiktok/LI.csv", "id,sku_id\n"),
    ],
)
def test_invalid_input_is_a_csv_issue(path, text):
    snap = sample()
    files = build_feeds(snap, "alle").files
    files[path] = text
    result = next(iter(validate_feeds(snap, "alle", files).files.values()))
    assert "Format ungültig" in result


def test_dropship_zero_accepts_orders_but_does_not_claim_stock():
    snap = sample()
    p = snap.products[0].model_copy(update={"stock": 0, "inventory_policy": "continue"})
    snap.products = [p]
    files = build_feeds(snap, "alle").files
    assert "99001" not in files["feeds/google/CH.xml"]
    assert "available for order" in files["feeds/tiktok/CH.csv"]
    assert "Lagerverfügbarkeit für Feed nicht bestätigt" in files["feeds/pruefung/auswahl-alle.csv"]
    snap.products = [p.model_copy(update={"supplier_in_stock": True})]
    assert "99001" in build_feeds(snap, "google").files["feeds/google/CH.xml"]


def test_feed_respects_marketing_exclusion_across_variants_but_retains_ordinary_stock_tags():
    snap = sample()
    first = snap.products[0]
    for tag in ("nicht-bewerben", "   "):
        blocked_sibling = first.model_copy(update={"variant_id": "zweite", "tags": [tag]})
        snap.products = [first, blocked_sibling]
        result = build_feeds(snap, "alle").files
        for target, suffix in SUFFIXES.items():
            assert first.variant_id not in result[f"feeds/{target}/CH.{suffix}"]
            assert f"{target},,{first.variant_id},Produkttyp oder Werbesperre" in result["feeds/pruefung/auswahl-alle.csv"]
    snap.products = [first.model_copy(update={"tags": ["fortura", "bild-ok"]})]
    assert first.variant_id in build_feeds(snap, "google").files["feeds/google/CH.xml"]
