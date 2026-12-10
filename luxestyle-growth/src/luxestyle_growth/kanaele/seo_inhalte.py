"""Suchthemen, belegbare Seitenentwürfe und interner Linkabgleich."""

import itertools
import json
import re
from collections import defaultdict, deque
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Annotated

import typer

from ..analyse.angebot import focus
from ..ausgabe import Plan, publish
from ..config import delivery_window
from ..daten import Product, Snapshot
from ..eingang import snapshot
from ..vorlagen import environment

app = typer.Typer(no_args_is_help=True)
_ENV = environment().overlay()
_ENV.filters = _ENV.filters.copy()
_FORBIDDEN = re.compile(
    r"Swiss[ -]?made|hergestellt in der Schweiz|heilt|Heilversprechen|klinisch bewiesen|"
    r"nur noch \d+|garantierter Erfolg|garantiert wirksam|fünf Sterne|"
    r"\b5[ -]Sterne\b|Fake-Countdown|Nr\.\s*1\b",
    re.IGNORECASE,
)
_COUNTRIES = {"CH": "Schweiz", "LI": "Liechtenstein"}


def _safe_products(data: Snapshot) -> list[Product]:
    return [
        p
        for p in focus(data)
        if not _FORBIDDEN.search(p.title + " " + p.category)
        and not any(c in p.title + p.category for c in "<>\n\r")
    ]


def _text(value: str) -> str:
    return " ".join(value.replace("ß", "ss").split())


def _shorten(value: str, limit: int) -> str:
    value = _text(value)
    if len(value) <= limit:
        return value
    head = value[: limit - 1]
    return (head.rsplit(" ", 1)[0] or head) + "…"


def _md(value: str) -> str:
    return re.sub(r"([\\`*_\[\]|#])", r"\\\1", value)


_ENV.filters["md"] = _md
_ENV.filters["quoted"] = lambda value: json.dumps(value, ensure_ascii=False)


def keywords(data: Snapshot) -> Plan:
    rows: list[str] = []
    for p in _safe_products(data):
        name = _md(_text(p.title))
        cluster = _md(_text(p.category))
        term = name
        if re.search(r"fahrrad|velo", name, re.IGNORECASE):
            term = "Velo und Zubehör"
        elif re.search(r"brotdose|znüni", name, re.IGNORECASE):
            term = "Znüni und Verpflegung"
        for intent, query in (
            ("kaufen", f"{name} kaufen"),
            ("vergleichen", f"{name} Preis und Lieferung"),
            ("informieren", f"{name} Rückgabe und Auswahl"),
        ):
            rows.append(f"| {cluster} · {term} | {intent} | {query} | [Produkt]({p.url}) |")
    report = [
        "# Themen und Suchintentionen",
        "",
        f"Datenstand {data.as_of}.",
        "",
        "| Thema | Absicht | Suchbegriff | Ziel |",
        "|---|---|---|---|",
        *rows,
    ]
    return Plan({"reports/seo-keywords.md": "\n".join(report) + "\n"}, len(rows))


@dataclass(frozen=True)
class Page:
    kind: str
    items: tuple[Product, ...]


def _pages(products: list[Product]) -> Iterator[Page]:
    categories: dict[str, list[Product]] = defaultdict(list)
    for product in products:
        categories[product.category].append(product)
    # Je Vergleich zwei unterschiedliche Artikel, dieselbe Kombination nur einmal.
    pools = [
        deque(Page("kollektion", tuple(group[:4])) for group in categories.values()),
        deque(Page("kaufberater", (p,)) for p in products),
        deque(Page("faq", (p,)) for p in products),
        deque(
            Page("vergleich", (a, b))
            for group in categories.values()
            for a, b in itertools.pairwise(group)
            if a.handle != b.handle
        ),
    ]
    while any(pools):
        for pool in pools:
            if pool:
                yield pool.popleft()


def _detail(p: Product) -> str:
    value = p.description or ""
    if _FORBIDDEN.search(value) or any(token in value for token in ("<", ">", "://", "\n")):
        return ""
    return _text(value) if len(value) <= 300 else ""


def _shipping(p: Product) -> str:
    return ", ".join(
        f"{_COUNTRIES[c]} {delivery_window(c, p.is_ch_stock)}" for c in sorted(set(p.ships_to))
    )


def _return(p: Product) -> str:
    if p.personalized:
        return "Selbst gestaltete Artikel sind von der 30-tägigen Rückgabe ausgenommen."
    return "Für diesen Artikel gilt eine Rückgabefrist von 30 Tagen."


def _product_schema(p: Product) -> dict[str, object]:
    return {
        "@type": "Product",
        "name": _text(p.title),
        "url": p.url,
        "image": p.image_url,
        "offers": {
            "@type": "Offer",
            "url": p.url,
            "priceCurrency": "CHF",
            "price": f"{p.price:.2f}",
        },
    }


def _render(page: Page, data: Snapshot) -> tuple[str, str]:
    p = page.items[0]
    name = _text(p.title)
    second = _text(page.items[-1].title)
    titles = {
        "kollektion": f"{_text(p.category)} bei LuxeStyle",
        "kaufberater": f"{name} auswählen",
        "faq": f"Fragen zu {name}",
        "vergleich": f"{name} und {second} im Vergleich",
    }
    title = titles[page.kind]
    descriptions = {
        "kollektion": "Diese Auswahl zeigt die Preise und Liefergebiete einzelner Ausführungen.",
        "kaufberater": f"Prüfe vor der Bestellung von {name} den Preis deiner Ausführung, "
        "das Liefergebiet und die Rückgabefrist.",
        "faq": f"Hier findest du die Lieferzeit und die Rückgaberegel für {name}.",
        "vergleich": f"Vergleiche {name} und {second} nach Preis und Lieferzeit für dein Land.",
    }
    intro = descriptions[page.kind]
    faqs = (
        [
            (f"Wohin wird {name} geliefert und wie lange dauert es?", _shipping(p) + "."),
            ("Welche Rückgabefrist gilt für diese Ausführung?", _return(p)),
        ]
        if page.kind == "faq"
        else []
    )
    graph: list[dict[str, object]] = [
        {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "LuxeStyle",
                    "item": "https://luxestyle.ch/",
                },
                {"@type": "ListItem", "position": 2, "name": title},
            ],
        },
        *[_product_schema(item) for item in page.items],
    ]
    if faqs:
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faqs
                ],
            }
        )
    rows = [
        {
            "name": _text(item.title),
            "url": item.url,
            "price": f"{item.price:.2f}",
            "shipping": _shipping(item),
            "returns": _return(item),
            "detail": _detail(item),
        }
        for item in page.items
    ]
    fields = {
        "kind": page.kind,
        "title": title,
        "meta_title": _shorten(title + " | LuxeStyle", 60),
        "description": _shorten(intro, 155),
        "intro": intro,
        "items": rows,
        "faqs": faqs,
        "schema": {"@context": "https://schema.org", "@graph": graph},
        "as_of": data.as_of,
        "is_fixture": data.is_fixture,
    }
    return (
        _ENV.get_template("seo/seite.md").render(fields),
        _ENV.get_template("seo/seite.html").render(fields),
    )


def inhalte(data: Snapshot, anzahl: int) -> Plan:
    if anzahl < 1:
        raise ValueError("Anzahl muss mindestens eins sein.")
    files: dict[str, str] = {}
    pages = 0
    for page in _pages(_safe_products(data)):
        stem = f"entwuerfe/seo/{page.kind}-{page.items[0].handle}"
        md, html = _render(page, data)
        files[stem + ".md"] = md
        files[stem + ".html"] = html
        pages += 1
        if pages == anzahl:
            break
    if pages < anzahl:
        files["reports/seo-kapazitaet.md"] = (
            f"# Offene SEO-Entwürfe\n\n{pages} von {anzahl} Entwürfen haben geeignete Fokusartikel.\n"
        )
    return Plan(files, pages)


def sitemap_check(data: Snapshot) -> Plan:
    products = _safe_products(data)
    paths = {url.split("?", 1)[0] for url in data.sitemap}
    rows = ["# Sitemap und interne Links", "", f"Lokaler Datenstand {data.as_of}.", ""]
    for handle, handles in sorted(data.collections.items()):
        path = f"/collections/{handle}"
        if not handles:
            rows.append(f"- Leere Kollektion: `{path}`.")
        if path not in paths:
            rows.append(f"- Kollektionspfad fehlt in der Sitemap: `{path}`.")
        for p in products:
            if p.handle in handles:
                rows.append(f"- Interner Link für `{path}`: [{_md(_text(p.title))}]({p.url}).")
    for p in products:
        if f"/products/{p.handle}" not in paths:
            rows.append(f"- Produktpfad fehlt in der Sitemap: [{_md(_text(p.title))}]({p.url}).")
    return Plan({"reports/seo-sitemap.md": "\n".join(rows) + "\n"}, 1)


@app.command("keywords")
def keywords_command(ctx: typer.Context) -> None:
    publish(ctx, keywords(snapshot(ctx)))


@app.command("inhalte")
def inhalte_command(ctx: typer.Context, anzahl: Annotated[int, typer.Option(min=1)] = 10) -> None:
    publish(ctx, inhalte(snapshot(ctx), anzahl))


@app.command("sitemap-check")
def sitemap_command(ctx: typer.Context) -> None:
    publish(ctx, sitemap_check(snapshot(ctx)))
