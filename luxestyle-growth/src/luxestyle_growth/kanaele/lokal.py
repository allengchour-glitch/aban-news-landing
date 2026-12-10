"""Öffentliche Shopangaben und Voraussetzungen lokaler Einträge."""

import typer

from ..ausgabe import Plan, publish
from ..config import Settings
from ..runtime import options

app = typer.Typer(no_args_is_help=False)


def lokal_plan(settings: Settings) -> Plan:
    profile = (
        f"LuxeStyle ist ein Online-Shop aus Belp BE für Mode, Beauty, Technik und Wohnen. "
        f"Inhaber ist Alleng Chour. Der Shop liefert in die Schweiz und nach Liechtenstein. "
        f"Auskunft gibt LuxeStyle unter {settings.contact}."
    )
    checklist = """# Lokale Auffindbarkeit prüfen

## Google-Unternehmensprofil

**Berechtigung offen.** Prüfe zuerst, ob LuxeStyle am Standort während der angegebenen
Öffnungszeiten tatsächlich Kundschaft persönlich bedient oder persönlich bei Kunden vor Ort
Dienstleistungen erbringt. Ein reiner Online-Shop mit Paketversand erfüllt diese Voraussetzung
nicht. Der Geschäftsadresse in Belp allein lässt sich kein Kundenlokal zuordnen.

Bei belegter Berechtigung den real verwendeten Namen, die passende Kategorie und das
nachgewiesene Kundenangebot zusammenstellen. Einträge und Eigentümerschaft zuerst auf
Dubletten prüfen. Adresse, Öffnungszeiten, Vor-Ort-Angebot und Bildrechte einzeln bestätigen.
Bei einem tatsächlichen Dienstleistungsgebiet die Regeln zur Adressanzeige beachten.
Der Betreiber entscheidet nach der Prüfung über die Einreichung.

[Google-Richtlinien für die Darstellung von Unternehmen](https://support.google.com/business/answer/3038177?hl=de)

## Schweizer Branchen- und Shopverzeichnisse

- Im Verzeichnis local.ch nach dem bestehenden Geschäfts- oder Shopnamen suchen. Bei einem
  Treffer zuerst den Betreiber und die öffentlich zulässigen Angaben abgleichen.
- Für ein Fach- oder Shopverzeichnis die Eignung für einen Online-Shop mit Sitz in der Schweiz
  prüfen. Lieferländer, Sprache und Kategorie müssen zur Rubrik passen.
- Vor einer Einreichung Name, öffentliche Domain, Impressum, Kosten und laufende Verpflichtungen
  abgleichen. Nur einen ausdrücklich kostenlosen Eintrag zur manuellen Freigabe vormerken.
- Eine allfällige UID oder Handelsregisternummer erst nach amtlicher Gegenprüfung eintragen.

## Vertrauen und Alternativen zu Gütesiegeln

- Geschäftsinformationen, Kontakt, Rückgaberegel und Liefergebiete auf der eigenen Website
  gut auffindbar darstellen.
- Beim vorhandenen Trustpilot-Gratiskonto die Profilzuordnung prüfen. Für Bewertungseinladungen
  den lokalen Entwurf mit `luxestyle-growth bewertungen planen` vorbereiten. Bestandene Käufe,
  Zustellung, Einwilligung und Opt-out gehören zur Freigabe.
- Mitgliedschaften und Prüfzeichen nur mit aktuellem Nachweis verwenden. Konditionen und
  mögliche Gebühren einer Zertifizierung vor einer Entscheidung separat prüfen.
"""
    local_texts = (
        "# Vorlagen für Einträge und Presse\n\nStatus: Entwurf\n\n"
        "## Kurzprofil für lokale Medien\n\n" + profile + "\n\n"
        "## Beschreibung für Schweizer Shopverzeichnisse\n\n"
        "LuxeStyle, Online-Shop aus Belp BE. Sortiment in den Bereichen Mode, Beauty, "
        "Technik und Wohnen. Lieferung in die Schweiz und nach Liechtenstein. "
        f"Website https://{settings.domain}.\n\n"
        "## Beschreibung für ein berechtigtes Google-Unternehmensprofil\n\n"
        + profile
        + " Vor Einreichung das nachgewiesene persönliche Kundenangebot ergänzen.\n\n"
        f"Öffentliche Kontaktdaten · LuxeStyle · {settings.owner} · {settings.contact}\n"
    )
    return Plan(
        {"entwuerfe/lokal/checkliste.md": checklist, "entwuerfe/lokal/kurzprofil.md": local_texts},
        2,
    )


@app.callback(invoke_without_command=True)
def lokal(ctx: typer.Context) -> None:
    """Checkliste und Kurzprofile für Belp und Schweizer Verzeichnisse vorbereiten."""
    publish(ctx, lokal_plan(options(ctx).settings))
