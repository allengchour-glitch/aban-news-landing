"""SEO-Entwürfe mit lokalem Schema und veröffentlichten Produktmerkmalen prüfen."""

import json
import re
from html import unescape
from pathlib import Path

import jsonschema
import pytest

from luxestyle_growth.daten import load_snapshot
from luxestyle_growth.kanaele.seo_inhalte import inhalte, keywords, sitemap_check


def graph(html: str):
    return json.loads(re.search(r'application/ld\+json">(.*?)</script>', html, re.DOTALL)[1])


def test_four_kinds_and_structured_data():
    data = load_snapshot()
    result = inhalte(data, 10)
    schema = json.loads((Path(__file__).parent / "fixtures/seo-schema.json").read_text())
    assert result.count == 10 and len(result.files) == 20
    kinds = {p.split("/")[-1].split("-", 1)[0] for p in result.files}
    assert kinds == {"faq", "vergleich", "kaufberater", "kollektion"}
    for path, content in result.files.items():
        if path.endswith(".md"):
            assert "status: entwurf" in content
            title, description = [
                json.loads(re.search(rf"^{key}: (.+)$", content, re.MULTILINE)[1])
                for key in ("meta_titel", "meta_beschreibung")
            ]
            assert 0 < len(title) <= 60 and 0 < len(description) <= 155
            assert "ß" not in content
            continue
        doc = graph(content)
        jsonschema.validate(doc, schema)
        nodes = doc["@graph"]
        products = [node for node in nodes if node["@type"] == "Product"]
        assert products
        if "/vergleich-" in path:
            assert len({node["url"].split("?")[0] for node in products}) == 2
        if "/faq-" in path:
            faq = next(node for node in nodes if node["@type"] == "FAQPage")
            for question in faq["mainEntity"]:
                assert question["name"] in unescape(content.split("<script")[0])
        for product in products:
            assert product["url"] in content.split("<script")[0]
    assert inhalte(data, 10).files == result.files


def test_limits_and_region_and_return():
    data = load_snapshot()
    p = data.products[0].model_copy(
        update={"title": ("Grosse Tasche " * 30).strip(), "ships_to": ["LI"], "personalized": True}
    )
    result = inhalte(data.model_copy(update={"products": [p]}), 6)
    md = result.files[f"entwuerfe/seo/kaufberater-{p.handle}.md"]
    assert "Liechtenstein 15–45 Tage" in md and "1–2 Werktage" not in md
    assert "ausgenommen" in md
    assert len(json.loads(re.search(r"^meta_titel: (.+)$", md, re.MULTILINE)[1])) <= 60
    assert len(json.loads(re.search(r"^meta_beschreibung: (.+)$", md, re.MULTILINE)[1])) <= 155
    assert "3 von 6" in result.files["reports/seo-kapazitaet.md"]


@pytest.mark.parametrize(
    "title",
    [
        "Swiss-made Uhr",
        "Nur noch 2!",
        "Diese Creme heilt",
        "Fünf Sterne für Ihr Zuhause",
        "<script>",
    ],
)
def test_block_claims_and_markup(title):
    data = load_snapshot()
    data = data.model_copy(
        update={"products": [data.products[0].model_copy(update={"title": title})]}
    )
    assert inhalte(data, 2).count == 0
    assert title not in next(iter(keywords(data).files.values()))


def test_keywords_and_sitemap():
    data = load_snapshot()
    p = data.products[0]
    data = data.model_copy(
        update={"products": [p], "sitemap": [], "collections": {"leer": [], "velos": [p.handle]}}
    )
    content = next(iter(keywords(data).files.values()))
    assert {"kaufen", "vergleichen", "informieren"} <= set(re.findall(r"\| (\w+) \|", content))
    assert "Velo und Zubehör" in content and "Znüni" not in content
    report = next(iter(sitemap_check(data).files.values()))
    assert "/collections/leer" in report and "Leere Kollektion" in report
    assert p.url in report and "Produktpfad fehlt" in report and "Interner Link" in report


def test_anzahl_positive():
    with pytest.raises(ValueError):
        inhalte(load_snapshot(), 0)


def test_only_approved_catalogue_details():
    data = load_snapshot()
    for description, expected in [
        ("Modell mit Frontfach.", True),
        ("Swiss-made", False),
        ("<script>fremd()</script>", False),
    ]:
        p = data.products[0].model_copy(update={"description": description})
        article = next(iter(inhalte(data.model_copy(update={"products": [p]}), 1).files.values()))
        assert (description in article) == expected
