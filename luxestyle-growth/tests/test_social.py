import csv
import io
import itertools
import json
from collections import defaultdict
from datetime import date, timedelta
from urllib.parse import parse_qs, urlsplit

import pytest

from luxestyle_growth.analyse.utm import campaign_url
from luxestyle_growth.daten import load_snapshot
from luxestyle_growth.kanaele.social import CSV_FIELDS, STATE_KEY, occasion, social_plan


def test_calendar_and_metricool_drafts():
    data = load_snapshot()
    plan = social_plan(data, 65)
    rows = json.loads(plan.files["entwuerfe/social/kalender.json"])
    assert len(rows["posts"]) + len(rows["gaps"]) == 130
    assert rows["gaps"]
    dates = defaultdict(list)
    for item in rows["posts"]:
        dates[item["channel"], item["product_id"]].append(date.fromisoformat(item["date"]))
        params = parse_qs(urlsplit(item["bio_target"]).query)
        assert params["utm_source"] == [item["channel"].lower()]
        assert params["variant"] == [item["variant_id"]]
        assert 5 <= len(item["hashtags"]) <= 8
        assert len(item["caption"]) <= 2200
        assert "Link in der Bio" in item["caption"] and "https://" not in item["caption"]
    for planned in dates.values():
        assert all((later - earlier).days >= 30 for earlier, later in itertools.pairwise(planned))
    reader = csv.DictReader(io.StringIO(plan.files["entwuerfe/social/metricool.csv"]))
    assert tuple(reader.fieldnames) == CSV_FIELDS
    imports = list(reader)
    assert len(imports) == len(rows["posts"])
    for row in imports:
        assert row["Draft"] == "TRUE"
        assert {row["TikTok"], row["Instagram"]} == {"TRUE", "FALSE"}
        assert not row["Picture Url 1"]
    assert set(CSV_FIELDS) == set(reader.fieldnames)
    assert all(
        name in plan.files["entwuerfe/social/drehbuecher.md"]
        for name in ("Mode", "Technik", "Wohnen", "Beauty")
    )
    assert social_plan(data, 65, plan.state[STATE_KEY]).files == plan.files


def test_rolling_window_and_changed_catalog():
    data = load_snapshot()
    first = social_plan(data, 5)
    later = data.model_copy(
        update={"as_of": data.as_of + timedelta(days=2), "products": list(reversed(data.products))}
    )
    second = social_plan(later, 30, first.state[STATE_KEY])
    saved = json.loads(first.state[STATE_KEY])
    for channel, reservations in json.loads(second.state[STATE_KEY]).items():
        assert set(saved[channel].items()).issubset(reservations.items())
        for before, pid in saved[channel].items():
            for after, new_id in reservations.items():
                if 0 < (date.fromisoformat(after) - date.fromisoformat(before)).days < 30:
                    assert pid != new_id


def test_selection_regions_and_claims():
    data = load_snapshot()
    good = data.products[0].model_copy(update={"title": "Straßenlicht", "ships_to": ["LI"]})
    bad = [
        good.model_copy(
            update={
                "id": str(i),
                "variant_id": f"var{i}",
                "handle": f"item-{i}",
                "title": title,
                "tags": tags,
            }
        )
        for i, (title, tags) in enumerate(
            [
                ("Nur noch 2!", ["ok"]),
                ("Schal", ["rueckhol-09"]),
                ("Swiss Made", ["ok"]),
                ("Buch", [" "]),
                ("Heilt garantiert", ["ok"]),
            ]
        )
    ]
    plan = social_plan(data.model_copy(update={"products": [good, *bad]}), 30)
    rows = json.loads(plan.files["entwuerfe/social/kalender.json"])["posts"]
    assert len(rows) == 2 and {item["product_id"] for item in rows} == {good.id}
    for item in rows:
        assert "#Liechtenstein" in item["hashtags"] and "#Schweiz" not in item["hashtags"]
        assert "ß" not in item["caption"] and "1–2" not in item["caption"]


@pytest.mark.parametrize(
    ("day", "event"),
    [
        (date(2026, 12, 15), "Weihnachten"),
        (date(2027, 2, 14), "Valentinstag"),
        (date(2027, 5, 9), "Muttertag"),
        (date(2027, 7, 4), None),
    ],
)
def test_gift_occasion(day, event):
    assert occasion(day) == event
    data = load_snapshot()
    gift = next(p for p in data.products if p.is_gift_card)
    plan = social_plan(data.model_copy(update={"as_of": day, "products": [gift]}), 1)
    posts = json.loads(plan.files["entwuerfe/social/kalender.json"])["posts"]
    if event:
        assert len(posts) == 2 and all(
            event in p["caption"] and "Werktag" not in p["caption"] for p in posts
        )
    else:
        assert not posts


def test_utm_and_invalid_plan():
    attrs = {
        "source": "instagram",
        "campaign": "weihnachten",
        "content": "reel-1",
        "medium": "organic_social",
    }
    url = "https://luxestyle.ch/products/beispiel?utm_source=alt&variant=1"
    link = campaign_url(url, **attrs)
    assert link.count("utm_source") == 1 and "variant=1" in link
    with pytest.raises(ValueError):
        campaign_url("https://fremd.example.invalid/", **attrs)
    with pytest.raises(ValueError):
        campaign_url(url, **(attrs | {"content": "Info @ Anbieter"}))
    with pytest.raises(ValueError):
        social_plan(load_snapshot(), 0)
