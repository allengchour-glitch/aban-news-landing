"""Lokale Katalogdateien je Plattform und Lieferland, mit Gegenprüfung am Datenstand."""

import csv
import io
import json
from collections.abc import Iterable, Mapping
from enum import StrEnum
from pathlib import Path
from typing import Annotated
from xml.etree import ElementTree as ET

import typer

from ..analyse.angebot import marketing_blocked, social_blocked
from ..ausgabe import Plan, publish
from ..belege import UNBELEGTE_AUSSAGE
from ..config import delivery_window
from ..daten import Product, Snapshot
from ..eingang import snapshot
from ..runtime import options

app = typer.Typer(no_args_is_help=True)
NS = "http://base.google.com/ns/1.0"
MARKETS = ("CH", "LI")
SUFFIXES = {"google": "xml", "microsoft": "tsv", "tiktok": "csv"}
Row = dict[str, str]
Issue = tuple[str, str, str, str]


class Target(StrEnum):
    google = "google"
    microsoft = "microsoft"
    tiktok = "tiktok"
    alle = "alle"


def _targets(target: str) -> list[str]:
    return list(SUFFIXES) if Target(target) == Target.alle else [target]


def _path(target: str, market: str) -> str:
    return f"feeds/{target}/{market}.{SUFFIXES[target]}"


def _fields(target: str) -> tuple[str, ...]:
    return (
        "sku_id" if target == "tiktok" else "id",
        "item_group_id",
        "title",
        "description",
        "link",
        "image_link",
        "availability",
        "condition",
        "price",
        "product_type",
        "brand",
        "gtin",
        "mpn",
        *(("identifier_exists",) if target != "tiktok" else ()),
        "custom_label_0",
        "custom_label_1",
        "custom_label_2",
        "custom_label_3",
    )


def _valid_gtin(gtin: str) -> bool:
    if len(gtin) not in (8, 12, 13, 14) or not gtin.isascii() or not gtin.isdecimal():
        return False
    weighted = sum(int(n) * (3 if i % 2 == 0 else 1) for i, n in enumerate(gtin[-2::-1]))
    return int(gtin[-1]) == (-weighted) % 10 and int(gtin) != 0


def _stock_confirmed(p: Product) -> bool:
    return p.supplier_in_stock is True or (
        p.tracked is True and p.stock is not None and p.stock > 0
    )


def _reason(p: Product, target: str) -> str | None:
    if target not in p.feed_targets:
        return "Freigabe für dieses Feedziel fehlt"
    if not p.deliverable or not p.image_checked:
        return "Lieferbarkeit oder Bildfreigabe fehlt"
    if not p.description or p.price <= 0:
        return "Produktbeschreibung oder positiver CHF-Preis fehlt"
    if p.supplier_in_stock is False or (target != "tiktok" and not _stock_confirmed(p)):
        return "Lagerverfügbarkeit für Feed nicht bestätigt"
    if target == "tiktok" and not (p.brand and p.condition):
        return "TikTok benötigt belegte Marke und Artikelzustand"
    if UNBELEGTE_AUSSAGE.search(p.description):
        return "Unbelegtes Werbe-, Bestands- oder Lieferversprechen"
    if p.gtin and not _valid_gtin(p.gtin):
        return "GTIN ungültig"
    if p.identifiers_unassigned and (p.gtin or p.mpn):
        return "Widersprüchliche Herstellerkennungen"
    if not (p.gtin or (p.brand and p.mpn) or p.identifiers_unassigned):
        return "Herstellerkennung ungeklärt"
    return None


def _item(p: Product, target: str, country: str) -> Row:
    availability = "in_stock" if target == "google" else "in stock"
    if target == "tiktok" and not _stock_confirmed(p):
        availability = "available for order"
    return {
        _fields(target)[0]: p.variant_id,
        "item_group_id": p.id,
        "title": p.title,
        "description": p.description or "",
        "link": p.url,
        "image_link": p.image_url or "",
        "availability": availability,
        "condition": p.condition or "",
        "price": f"{p.price:.2f} CHF",
        "product_type": p.category,
        "brand": p.brand or "",
        "gtin": p.gtin or "",
        "mpn": p.mpn or "",
        **(
            {"identifier_exists": "false" if p.identifiers_unassigned else "true"}
            if target != "tiktok"
            else {}
        ),
        "custom_label_0": "ch-lager" if p.is_ch_stock else "uebriges-sortiment",
        "custom_label_1": delivery_window(country, p.is_ch_stock),
        "custom_label_2": (
            "ausgenommen-selbst-gestaltet"
            if p.personalized or "printful_personalized_product" in p.tags
            else "rueckgabe-30-tage"
        ),
        "custom_label_3": country,
    }


def _table(fields: tuple[str, ...], rows: Iterable[Row], delimiter: str) -> str:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fields, delimiter=delimiter, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def _render(target: str, market: str, rows: list[Row]) -> str:
    if target != "google":
        return _table(_fields(target), rows, "\t" if target == "microsoft" else ",")
    root = ET.Element("rss", {"version": "2.0", "xmlns:g": NS})
    channel = ET.SubElement(root, "channel")
    for key, value in (
        ("title", f"LuxeStyle {market}"),
        ("link", "https://luxestyle.ch"),
        ("description", f"Produktkatalog für {market}"),
    ):
        ET.SubElement(channel, key).text = value
    for row in rows:
        item = ET.SubElement(channel, "item")
        for key, val in row.items():
            if val:
                ET.SubElement(item, "g:" + key).text = val
        ET.SubElement(item, "g:excluded_destination").text = "Shopping_ads"
    ET.indent(root)
    return ET.tostring(root, encoding="unicode", xml_declaration=True) + "\n"


def _manifest(snap: Snapshot, target: str) -> str:
    settings = {
        "plattform": target,
        "datenquelle": "synthetische Beispieldaten" if snap.is_fixture else "lokaler Datenstand",
        "stichtag": str(snap.as_of),
        "import": "Manueller Import je Zieldatei und genau einem Lieferland. Vorher die "
        "Versandkosten und die hinterlegten Versand- und Rückgaberegeln im Konto abgleichen.",
        "waehrung": "CHF",
        "maerkte": [
            {
                "datei": _path(target, c),
                "lieferland": c,
                "schweizer_lager": delivery_window(c, True),
                "uebriges_sortiment": delivery_window(c, False),
            }
            for c in MARKETS
        ],
        "rueckgabe": {"frist_tage": 30, "ausnahme": "Selbst gestaltete Artikel"},
        "labels": ["Lager", "Lieferzeit im Zielland", "Rückgaberegel", "Lieferland"],
    }
    return json.dumps(settings, ensure_ascii=False, indent=2) + "\n"


def _report(snap: Snapshot, issues: list[Issue]) -> str:
    fields = ("datenquelle", "plattform", "markt", "variante", "grund")
    label = "synthetische Beispieldaten" if snap.is_fixture else "lokaler Datenstand"
    return _table(
        fields, (dict(zip(fields, (label, *issue), strict=True)) for issue in issues), ","
    )


def _items(snap: Snapshot, target: str) -> tuple[dict[str, list[Row]], list[Issue]]:
    markets: dict[str, list[Row]] = {country: [] for country in MARKETS}
    issues = []
    blocked_products = {
        p.id for p in snap.products
        if p.is_gift_card or marketing_blocked(p) or (target == "tiktok" and social_blocked(p))
    }
    for p in sorted(snap.products, key=lambda v: (not v.is_ch_stock, v.variant_id)):
        reason = "Produkttyp oder Werbesperre" if p.id in blocked_products else _reason(p, target)
        if reason:
            issues.append((target, "", p.variant_id, reason))
            continue
        for market in MARKETS:
            if market in p.ships_to:
                markets[market].append(_item(p, target, market))
    return markets, issues


def build_feeds(snap: Snapshot, target: str) -> Plan:
    files: dict[str, str] = {}
    all_issues: list[Issue] = []
    notes: list[Issue] = []
    for platform in _targets(target):
        markets, issues = _items(snap, platform)
        all_issues.extend(issues)
        for market, rows in markets.items():
            notes.extend(
                (
                    platform,
                    market,
                    row[_fields(platform)[0]],
                    "Ohne GTIN mit belegter Marke und Hersteller-MPN exportiert",
                )
                for row in rows
                if not row["gtin"] and row["brand"] and row["mpn"]
            )
            files[_path(platform, market)] = _render(platform, market, rows)
        files[f"feeds/{platform}/import.json"] = _manifest(snap, platform)
    files[f"feeds/pruefung/hinweise-{target}.csv"] = _report(snap, notes)
    files[f"feeds/pruefung/auswahl-{target}.csv"] = _report(snap, all_issues)
    # Jede Variante wird einmal entschieden, auch wenn sie in mehrere Zieldateien fliesst.
    return Plan(files, len(snap.products))


def _parse(platform: str, content: str) -> list[Row]:
    fields = _fields(platform)
    if platform != "google":
        reader = csv.DictReader(
            io.StringIO(content), delimiter="\t" if platform == "microsoft" else ",", strict=True
        )
        if reader.fieldnames != list(fields):
            raise ValueError("Unbekannte Spalten")
        result = []
        for record in reader:
            if None in record or any(v is None for v in record.values()):
                raise ValueError("Ungültige Spaltenzahl")
            result.append(dict(record))
        return result
    if "<!DOCTYPE" in content or "<!ENTITY" in content:
        raise ValueError("Unzulässige Deklaration")
    root = ET.fromstring(content)
    if root.tag != "rss" or len(root.findall("channel")) != 1:
        raise ValueError("Ungültiger RSS-Kanal")
    result = []
    for item in root.findall("channel/item"):
        values = {}
        for field in item:
            if not field.tag.startswith("{" + NS + "}"):
                raise ValueError("Fremdes XML-Feld")
            key = field.tag.split("}", 1)[1]
            if key in values or key not in (*fields, "excluded_destination") or len(field):
                raise ValueError("Doppeltes oder fremdes XML-Feld")
            values[key] = field.text or ""
        if values.pop("excluded_destination", "") != "Shopping_ads":
            raise ValueError("Anzeigen-Ausschluss fehlt")
        result.append({key: values.get(key, "") for key in fields})
    return result


def _check_rows(snap: Snapshot, platform: str, files: Mapping[str, str]) -> list[Issue]:
    expected, _ = _items(snap, platform)
    issues: list[Issue] = []
    mf = f"feeds/{platform}/import.json"
    try:
        if json.loads(files[mf]) != json.loads(_manifest(snap, platform)):
            raise ValueError
    except (ValueError, KeyError):
        issues.append((platform, "", "", "Importmanifest oder Länderregeln ungültig"))
    id_key = _fields(platform)[0]
    for market, correct_rows in expected.items():
        try:
            rows = _parse(platform, files[_path(platform, market)])
        except (ValueError, KeyError, ET.ParseError, csv.Error):
            issues.append((platform, market, "", "Datei fehlt oder Format ungültig"))
            continue
        by_id = {r[id_key]: r for r in correct_rows}
        seen = set()
        for row in rows:
            vid = row[id_key]
            if vid not in by_id:
                issues.append((platform, market, "", "Unzulässige oder unbekannte Variante"))
                continue
            if vid in seen:
                issues.append((platform, market, vid, "Doppelter Eintrag"))
            seen.add(vid)
            for key, value in by_id[vid].items():
                if row[key] != value:
                    issues.append((platform, market, vid, f"Abweichung im Feld {key}"))
        issues.extend(
            (platform, market, vid, "Freigegebene Variante fehlt")
            for vid in sorted(by_id.keys() - seen)
        )
    return issues


def validate_feeds(snap: Snapshot, target: str, files: Mapping[str, str]) -> Plan:
    issues = [issue for p in _targets(target) for issue in _check_rows(snap, p, files)]
    return Plan(
        {f"feeds/pruefung/validierung-{target}.csv": _report(snap, issues)}, len(snap.products)
    )


@app.command("bauen")
def build_command(ctx: typer.Context, ziel: Target = Target.alle) -> None:
    """Katalogdateien und Importvorgaben je Plattform und Lieferland planen."""
    publish(ctx, build_feeds(snapshot(ctx), ziel))


def feed_input(
    snap: Snapshot, target: str, directory: Path, *, stored_only: bool = False
) -> tuple[str, dict[str, str]]:
    """Gleiche Prüfquelle für CLI und Wochenbericht, auch bei unvollständiger Ablage."""
    if not stored_only and not (directory / "feeds").exists():
        return "aktueller Feedplan im Speicher", build_feeds(snap, target).files
    files: dict[str, str] = {}
    for platform in _targets(target):
        for path in [f"feeds/{platform}/import.json", *(_path(platform, m) for m in MARKETS)]:
            try:
                files[path] = (directory / path).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                # Der Validator meldet fehlende oder unlesbare Dateien je Plattform und Markt.
                continue
    return "gespeicherte Feeddateien", files


@app.command("validieren")
def validate_command(
    ctx: typer.Context,
    ziel: Target = Target.alle,
    ordner: Annotated[Path | None, typer.Option(help="Arbeitsordner mit feeds/.")] = None,
) -> None:
    """Gespeicherte Feeds prüfen. Ohne vorhandene Dateien den aktuellen Plan prüfen."""
    snap = snapshot(ctx)
    directory = ordner or options(ctx).root
    source, files = feed_input(snap, ziel, directory, stored_only=ordner is not None)
    typer.echo(f"Prüfquelle · {source}")
    report = validate_feeds(snap, ziel, files)
    publish(ctx, report)
    entries = list(csv.reader(io.StringIO(next(iter(report.files.values())))))
    if len(entries) > 1:
        typer.echo(f"Feedprüfung mit {len(entries) - 1} Befunden.", err=True)
        raise typer.Exit(1)
    typer.echo("Feedprüfung ohne Befund.")
