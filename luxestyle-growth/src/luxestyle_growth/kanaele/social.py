"""Lokale Redaktionsplanung für Instagram und TikTok."""

import csv
import hashlib
import io
import json
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from typing import Annotated, Literal

import typer
from pydantic import TypeAdapter

from ..analyse.angebot import focus, marketing_blocked
from ..analyse.utm import campaign_url
from ..ausgabe import Plan, publish
from ..belege import UNBELEGTE_AUSSAGE
from ..daten import Product, Snapshot
from ..eingang import snapshot
from ..runtime import options
from ..safety import protected_tags
from ..undo import Journal

app = typer.Typer(no_args_is_help=True)
Network = Literal["Instagram", "TikTok"]
NETWORKS: tuple[Network, ...] = ("Instagram", "TikTok")
RESERVATIONS = TypeAdapter(dict[str, dict[date, str]])
STATE_KEY = "social-reservierungen-v1"
FORMATS = ("Reel-Idee", "Karussell", "Story-Umfrage", "Lager im Detail", "Einblick aus Belp")
CATEGORY_SHOTS = {
    "Mode": "Zeige die gesamte Form und danach ein sichtbares Detail der konkreten Ausführung.",
    "Beauty": "Zeige Produkt und Beschriftung im Original. Filme einen Detailwechsel im Seitenlicht.",
    "Technik": "Zeige das Gerät von zwei Seiten. Filme eine Bedienhandlung nur mit geprüftem Beleg.",
    "Wohnen": "Beginne mit der Silhouette im Raum. Wechsle zur Nahaufnahme derselben Ausführung.",
}
# Metricool Help Center, Kalender-CSV, Feldliste 3zwxj. Ergänzungen des Betreibers
# (z. B. Medien und Bio-Ziel) erfolgen erst nach der manuellen Abnahme.
NETWORK_FIELDS = (
    "Facebook",
    "Twitter/X",
    "LinkedIn",
    "GBP",
    *NETWORKS[:1],
    "Pinterest",
    *NETWORKS[1:],
    "YouTube",
    "Threads",
    "Bluesky",
)
CSV_FIELDS = (
    "Text",
    "Date",
    "Time",
    "Draft",
    *NETWORK_FIELDS,
    *(f"Picture Url {n}" for n in range(1, 11)),
    *(f"Alt text picture {n}" for n in range(1, 11)),
    "Document title",
    "Shortener",
    "Video Thumbnail Url",
    "Video Cover Frame",
    "Twitter/X Can reply",
    "Twitter/X Type",
    "Twitter/X Poll Duration minutes",
    *(f"Twitter/X Poll Option {n}" for n in range(1, 5)),
    "Pinterest Board",
    "Pinterest Pin Title",
    "Pinterest Pin Link",
    "Pinterest Pin New Format",
    "Instagram Post Type",
    "Instagram Show Reel On Feed",
    "YouTube Video Title",
    "YouTube Video Type",
    "YouTube Video Privacy",
    "YouTube video for kids",
    "YouTube Video Category",
    "YouTube Video Tags",
    "YouTube Playlist",
    "YouTube Notify Subscribers",
    "GBP Post Type",
    "Facebook Post Type",
    "Facebook Title",
    "First Comment Text",
    "TikTok Title",
    "TikTok disable comments",
    "TikTok disable duet",
    "TikTok disable stitch",
    "TikTok Post Privacy",
    "TikTok Branded Content",
    "TikTok Your Brand",
    "TikTok Auto Add Music",
    "TikTok Photo Cover Index",
    "TikTok musicId",
    "TikTok music title",
    "TikTok music author",
    "TikTok music previewUrl",
    "TikTok music thumbnailUrl",
    "TikTok music soundVolume",
    "TikTok music originalVolume",
    "TikTok music startMillis",
    "TikTok music endMillis",
    "LinkedIn Type",
    "LinkedIn Poll Question",
    *(f"LinkedIn Poll Option {n}" for n in range(1, 5)),
    "LinkedIn Poll Duration",
    "LinkedIn Show link preview",
    "LinkedIn Images as Carousel",
    "Threads Reply Control",
    "Threads Is Spoiler",
    "Threads Post Type",
    "Brand name",
)


@dataclass(frozen=True)
class Post:
    date: str
    time: str
    channel: Network
    format: str
    product_id: str
    variant_id: str
    caption: str
    hashtags: tuple[str, ...]
    bio_target: str
    image_reference: str | None


def occasion(day: date) -> str | None:
    may = date(day.year, 5, 1)
    mothers_day = may + timedelta(days=(6 - may.weekday()) % 7 + 7)
    for event, name in (
        (date(day.year, 2, 14), "Valentinstag"),
        (mothers_day, "Muttertag"),
        (date(day.year, 12, 25), "Weihnachten"),
    ):
        if 0 <= (event - day).days <= 20:
            return name
    return None


def _eligible(data: Snapshot) -> tuple[list[Product], Product | None]:
    blocked = {
        p.id
        for p in data.products
        if marketing_blocked(p)
        or protected_tags(p.tags)
        or UNBELEGTE_AUSSAGE.search(p.title)
        or any(c in p.title for c in "<>\n\r#")
        or not any(tag.strip() for tag in p.tags)
        or any("rueckhol" in tag.casefold() for tag in p.tags)
    }
    products = [p for p in focus(data) if p.id not in blocked]
    gift = next(
        (
            p
            for p in sorted(data.products, key=lambda p: p.variant_id)
            if p.id not in blocked
            and p.is_gift_card
            and p.handle == "luxestyle-gutschein"
            and p.deliverable
            and p.image_checked
        ),
        None,
    )
    return products, gift


def _post(p: Product, day: date, network: Network, season: str | None) -> Post:
    format_index = (day.toordinal() + NETWORKS.index(network)) % len(FORMATS)
    form = FORMATS[format_index]
    if form == "Lager im Detail" and (not p.is_ch_stock or "CH" not in p.ships_to):
        form = "Reel-Idee"
    if form == "Story-Umfrage" and network == "TikTok":
        form = "Video-Frage"
    hooks = {
        "Reel-Idee": "Welches Detail fällt dir zuerst auf?",
        "Karussell": "Worauf schaust du beim Vergleichen?",
        "Story-Umfrage": "Was möchtest du zuerst sehen: Gesamtansicht oder Detail?",
        "Video-Frage": "Gesamtansicht oder Detail: Was hilft dir bei der Auswahl?",
        "Lager im Detail": "Suchst du etwas aus dem Schweizer Lager?",
        "Einblick aus Belp": "Wie wählen wir in Belp ein Produkt für den nächsten Beitrag?",
    }
    title = p.title.replace("ß", "ss").replace("ẞ", "SS").removesuffix(".")
    benefit = f"Die Produktseite zeigt dir {title} und den Preis der gewählten Ausführung."
    if form == "Lager im Detail":
        benefit = f"{title} aus dem Schweizer Lager. Lieferung in die Schweiz in 1–2 Werktagen."
    hook = hooks[form]
    if p.is_gift_card:
        form = "Geschenkidee"
        hook = f"Noch auf der Suche nach einer Idee für {season}?"
        benefit = f"Mit dem {title} kann die beschenkte Person selbst auswählen."
    countries = tuple(
        tag for code, tag in (("CH", "#Schweiz"), ("LI", "#Liechtenstein")) if code in p.ships_to
    )
    tags = (
        "#LuxeStyleCH",
        *countries,
        "#Produktauswahl",
        "#Inspiration",
        "#Geschenkidee" if p.is_gift_card else "#Produktdetails",
    )
    text = "\n".join([hook, benefit, "Produkt über den Link in der Bio ansehen.", " ".join(tags)])
    limit = 2200 if network == "Instagram" else 4000
    if len(text) > limit:
        raise ValueError("Caption überschreitet die Plattformgrenze.")
    identifier = hashlib.sha256(p.variant_id.encode()).hexdigest()[:20]
    link = campaign_url(
        p.url,
        source=network.lower(),
        medium="organic_social",
        campaign="sortiment-ch-li",
        content=f"{day:%Y%m%d}-{identifier}",
    )
    return Post(
        day.isoformat(),
        "18:00" if network == "Instagram" else "19:00",
        network,
        form,
        p.id,
        p.variant_id,
        text,
        tags,
        link,
        p.image_url,
    )


def _metricool(posts: list[Post]) -> str:
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=CSV_FIELDS, lineterminator="\n")
    writer.writeheader()
    for post in posts:
        row = {name: "FALSE" for name in NETWORK_FIELDS}
        row.update(
            {
                "Text": post.caption,
                "Date": post.date,
                "Time": post.time,
                "Draft": "TRUE",
                post.channel: "TRUE",
                "Shortener": "FALSE",
            }
        )
        if post.channel == "Instagram":
            row["Instagram Post Type"] = {"Story-Umfrage": "STORY", "Karussell": "POST"}.get(
                post.format, "REEL"
            )
        writer.writerow(row)
    return out.getvalue()


def _scripts() -> str:
    sections = ["# Drehvorlagen für die Redaktion", ""]
    for category, scene in CATEGORY_SHOTS.items():
        sections.extend(
            [
                f"## {category}",
                "",
                "0–3 s · Hook als Einblendung «Welches Detail fällt dir auf?»",
                f"3–15 s · {scene}",
                (
                    "15–19 s · Zeige die ganze Variante ruhig im Hochformat. "
                    "Einblendung «Produkt ansehen · Link in der Bio»."
                ),
                "",
            ]
        )
    sections.append(
        "Videos in 9:16 aufnehmen. Für die Story-Umfrage eine Videosequenz verwenden. "
        "Für Belp nur die belegte redaktionelle Arbeit am Standort zeigen. "
        "Je Beitrag Originalmaterial, Variante, Preis, Nutzungsrechte und Bio-Ziel prüfen."
    )
    return "\n".join(sections) + "\n"


def social_plan(data: Snapshot, days: int, previous: str | None = None) -> Plan:
    if days < 1:
        raise ValueError("Die Planungsdauer muss positiv sein.")
    history = RESERVATIONS.validate_json(previous) if previous is not None else {}
    pool, gift = _eligible(data)
    posts: list[Post] = []
    gaps: list[dict[str, str]] = []
    for offset in range(days):
        day = data.as_of + timedelta(days=offset)
        season = occasion(day)
        for channel in NETWORKS:
            records = history.setdefault(channel, {})
            ordered = pool if channel == "Instagram" else pool[1:] + pool[:1]
            if gift is not None and season:
                ordered = [gift, *ordered]
            reserved = records.get(day)
            candidate = next((p for p in ordered if p.id == reserved), None)
            if candidate is None:
                forbidden = {
                    pid
                    for when, pid in records.items()
                    if abs((when - day).days) < 30 and when != day
                }
                candidate = next((p for p in ordered if p.id not in forbidden), None)
            if candidate is None:
                gaps.append(
                    {
                        "date": day.isoformat(),
                        "channel": channel,
                        "reason": "Kein weiteres geeignetes Produkt in der 30-Tage-Rotation.",
                    }
                )
                continue
            records[day] = candidate.id
            posts.append(_post(candidate, day, channel, season))
    calendar = {
        "status": "entwurf",
        "timezone": "Europe/Zurich",
        "fixture": data.is_fixture,
        "media_status": "Produktion, Nutzungsrechte und Bio-Ziele manuell prüfen.",
        "posts": [asdict(post) for post in posts],
        "gaps": gaps,
    }
    return Plan(
        {
            "entwuerfe/social/kalender.json": json.dumps(calendar, indent=2, ensure_ascii=False)
            + "\n",
            "entwuerfe/social/metricool.csv": _metricool(posts),
            "entwuerfe/social/drehbuecher.md": _scripts(),
        },
        count=2 * days + len(CATEGORY_SHOTS),
        state={STATE_KEY: RESERVATIONS.dump_json(history).decode()},
        expected_state={STATE_KEY: previous},
    )


@app.command("planen")
def planen(ctx: typer.Context, tage: Annotated[int, typer.Option(min=1)] = 30) -> None:
    """Kanalbezogenen Kalender und CSV-Entwürfe für die Redaktion erzeugen."""
    prior = Journal(options(ctx).root).get(STATE_KEY)
    publish(ctx, social_plan(snapshot(ctx), tage, prior))
