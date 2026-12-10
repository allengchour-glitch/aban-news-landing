"""Datenstand, Herkunft, Verfügbarkeit und Datenschutz im Offline-Pfad."""

import json
import sqlite3
from pathlib import Path

import pytest
from pydantic import ValidationError

from luxestyle_growth.daten import Order, Product, Snapshot, load_snapshot


def test_fixture_domain_numbers_and_evidence() -> None:
    data = load_snapshot()
    first = data.products[0]
    assert data == load_snapshot()
    assert first.image_checked and first.deliverable and first.is_ch_stock
    assert first.url == f"https://luxestyle.ch/products/{first.handle}?variant={first.variant_id}"
    assert data.is_fixture and len(data.products) > 10
    assert data.orders[0].net_total == 68
    assert sum(o.qualifies for o in data.orders) == 8
    assert data.orders[0].marketing_consent.valid_at(data.as_of)
    assert not data.orders[4].marketing_consent.valid
    assert data.products[7].is_ch_stock
    assert data.products[12].is_ch_stock
    assert not data.products[13].deliverable
    assert data.products[-1].is_gift_card


@pytest.mark.parametrize(
    ("updates", "allowed"),
    [
        ({"active": False}, False),
        ({"available": None}, False),
        ({"ships_to": ["CH", "FR"]}, False),
        ({"ships_to": []}, False),
        ({"tracked": None}, False),
        ({"inventory_policy": None}, False),
        ({"stock": 0}, False),
        ({"stock": None}, False),
        ({"stock": -3, "inventory_policy": "continue"}, True),
        ({"stock": None, "tracked": False}, True),
    ],
)
def test_variant_requires_positive_evidence(updates: dict[str, object], allowed: bool) -> None:
    product = load_snapshot().products[0].model_dump()
    assert Product.model_validate(product | updates).deliverable is allowed


def test_sensitive_and_offsite_inputs_are_rejected() -> None:
    data = load_snapshot()
    product = data.products[0].model_dump()
    for url in ("http://invalid", "https://name:password@host.com/t.jpg"):
        with pytest.raises(ValidationError):
            Product.model_validate(product | {"image_url": url})
    order = data.orders[0].model_dump()
    for change in (
        {"raw_email": "test@example.invalid"},
        {"landing_path": "https://other.ch/a"},
        {"landing_path": "/cart/user@example.invalid"},
        {"referrer": "https://u@host.ch"},
        {"delivered_at": "1999-01-01"},
    ):
        with pytest.raises(ValidationError):
            Order.model_validate(order | change)
    clean = Order.model_validate(
        order
        | {
            "referrer": "https://www.google.ch/a?private=3",
            "landing_path": "/?utm_source=blog&email=secret",
        }
    )
    assert clean.referrer == "www.google.ch" and clean.landing_path == "/?utm_source=blog"
    clean = Order.model_validate(clean.model_dump() | {"tracking_consent": False})
    assert clean.referrer is None and clean.landing_path is None


def test_only_anonymous_examples_on_disk_and_sqlite_read_only(tmp_path: Path) -> None:
    path = tmp_path / "sample.json"
    packaged = load_snapshot()
    payload = packaged.model_dump(mode="json")
    path.write_text(json.dumps(payload))
    assert load_snapshot(path) == packaged
    payload["is_fixture"] = False
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="synthetische Fixtures"):
        load_snapshot(path)
    path.write_text('{"email":"private@example.invalid"}')
    with pytest.raises(ValueError, match="E-Mail"):
        load_snapshot(path)
    path.write_text('{"invalid":true}')
    with pytest.raises(ValueError, match="Datenvertrag"):
        load_snapshot(path)
    db_file = tmp_path / "source.db"
    with pytest.raises(ValueError, match="Datenstand"):
        load_snapshot(db_file)
    assert not db_file.exists()
    db = sqlite3.connect(db_file)
    db.execute("CREATE TABLE growth_snapshot(payload TEXT)")
    db.execute("INSERT INTO growth_snapshot VALUES(?)", (json.dumps(payload),))
    db.commit()
    assert not load_snapshot(db_file).is_fixture
    db.execute("INSERT INTO growth_snapshot VALUES(?)", (json.dumps(payload),))
    db.commit()
    db.close()
    with pytest.raises(ValueError, match="genau einen"):
        load_snapshot(db_file)
    with pytest.raises(ValueError, match="Datei"):
        load_snapshot(tmp_path / "import.csv")


def test_duplicate_or_inconsistent_snapshots_are_rejected() -> None:
    snapshot = load_snapshot()
    data = snapshot.model_dump()
    for invalid in (
        {"products": snapshot.products * 2},
        {"orders": snapshot.orders * 2},
        {"as_of": "2020-01-01"},
        {"sitemap": ["//fake.test"]},
    ):
        with pytest.raises(ValidationError):
            Snapshot.model_validate(data | invalid)
