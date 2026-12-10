"""Stand der lokalen Kanalentwürfe für den Wochenbericht, ausschliesslich lesend."""

import csv
import io
import json
from collections import Counter
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

from ..daten import Snapshot
from ..kanaele.email_flows import email_plan
from ..kanaele.feeds import SUFFIXES, build_feeds, feed_input, validate_feeds
from ..kanaele.social import STATE_KEY, social_plan
from ..undo import Journal


@dataclass(frozen=True)
class Planungsstand:
    feeds: list[dict[str, str]]
    feed_errors: int
    social: str
    social_gaps: int
    email: str


def planungsstand(data: Snapshot, root: Path, journal: Journal) -> Planungsstand:
    source, files = feed_input(data, "alle", root)
    selection_path = "feeds/pruefung/auswahl-alle.csv"
    selection = files.get(selection_path)
    if selection is None:
        selection = build_feeds(data, "alle").files[selection_path]
    excluded = Counter(row["plattform"] for row in csv.DictReader(io.StringIO(selection)))
    feeds = []
    errors = 0
    for platform in SUFFIXES:
        check = validate_feeds(data, platform, files)
        csv_report = check.files[f"feeds/pruefung/validierung-{platform}.csv"]
        count = sum(1 for _ in csv.DictReader(io.StringIO(csv_report)))
        errors += count
        findings = "Prüfbefund" if count == 1 else "Prüfbefunde"
        feeds.append(
            {
                "name": platform,
                "status": f"{source} · {count} {findings} · {excluded[platform]} Varianten nach aktuellem Datenstand ausgeschlossen",
            }
        )
    horizon = 7
    end = data.as_of + timedelta(days=horizon - 1)
    calendar = social_plan(data, horizon, journal.get(STATE_KEY))
    entries = json.loads(calendar.files["entwuerfe/social/kalender.json"])
    by_network = Counter(post["channel"] for post in entries["posts"])
    gaps = len(entries["gaps"])
    channels = ", ".join(f"{name} {by_network[name]}" for name in ("Instagram", "TikTok"))
    social = f"Lokale Entwurfsvorschau {data.as_of} bis {end}: {channels}. {gaps} offene Kanaltermine. Keine Ausspielung."
    flow = json.loads(email_plan(data).files["email/flows.json"])
    mails = len(flow["messages"])
    email = f"Lokale Entwurfsvorschau: {mails} inaktive Mailvorlagen. Die Abläufe hängen vom jeweiligen Ereignis und Double-Opt-in ab. Empfänger- und Versandzahl unbekannt."
    return Planungsstand(feeds, errors, social, gaps, email)
