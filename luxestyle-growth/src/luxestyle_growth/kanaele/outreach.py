"""Recherche und Einzelentwürfe für die redaktionelle Prüfung durch den Betreiber."""

import csv
import io
from dataclasses import dataclass

import typer

from ..ausgabe import Plan, publish
from ..config import Settings
from ..runtime import options

app = typer.Typer(no_args_is_help=True)


@dataclass(frozen=True)
class Zielgruppe:
    code: str
    bezeichnung: str
    auswahl: str
    betreff: str
    anknuepfung: str
    angebot: str


ZIELE = (
    Zielgruppe(
        "micro-influencer",
        "Schweizer Micro-Influencer",
        "Eigene Beiträge zum Produktgebiet, erkennbare CH-Zielgruppe und ausdrücklich "
        "vorgesehener Weg für geschäftliche Anfragen.",
        "Produktangaben für einen Beitrag in deinem Themengebiet",
        "Dein Beitrag «[geprüfter Beitragstitel]» hat mich auf deine Arbeit aufmerksam gemacht.",
        "Falls du eine Vergleichsübersicht planst, stelle ich dir für einen passenden Artikel "
        "den direkten Produktlink, den aktuellen Variantenpreis in CHF und die belegte "
        "Lieferzeit für dein Publikum zusammen.",
    ),
    Zielgruppe(
        "nischen-blog",
        "Schweizer Nischen-Blogs",
        "Redaktioneller Ratgeber mit erkennbarem Schweiz-Bezug und einem Thema, zu dem "
        "ein belegter Produktvergleich passt.",
        "Quellenangabe für euren Ratgeber",
        "Beim Lesen eures Ratgebers «[geprüfter Titel]» bin ich auf die Frage nach "
        "[konkretes Thema aus dem Beitrag] gestossen.",
        "Gerne liefere ich euch dafür eine Variantenangabe mit Preis in Franken, Liefergebiet "
        "und direktem Shoplink. So kann eure Redaktion die Angabe selbst prüfen.",
    ),
    Zielgruppe(
        "vergleichsportal",
        "Vergleichsportale",
        "Öffentliche Aufnahmekriterien, Schweizer Preisvergleich, passender Produktbereich "
        "und Möglichkeit einer kostenlosen redaktionellen Prüfung.",
        "Prüfbare Variantenangaben für euren Vergleich",
        "Euer Vergleich «[geprüfter Vergleichstitel]» führt Angaben für Einkäufe in der Schweiz.",
        "Für eine passende Ausführung kann ich euch den Artikel, den Preis in CHF, den "
        "Produktlink und das Liefergebiet nennen. Damit lässt sich die konkrete Ausführung "
        "in eurer Übersicht zuordnen.",
    ),
    Zielgruppe(
        "deal-portal",
        "Gutschein- und Deal-Portale",
        "Öffentliche Richtlinien prüfen. Geschenkgutscheine müssen als solche erfasst "
        "werden können. Gebührenpflichtige und rabattgebundene Einträge ausscheiden.",
        "Geschenkgutschein als Geschenkidee prüfen",
        "Ich habe euren Bereich «[geprüfter Bereich für Geschenkgutscheine]» gelesen.",
        "Passt der LuxeStyle-Gutschein in diesen Bereich? Für eure manuelle Prüfung kann "
        "ich euch den Produktlink und die im Shop verfügbaren Werte zusammenstellen. "
        "Es handelt sich um einen Geschenkgutschein zum regulären Preis.",
    ),
    Zielgruppe(
        "lokale-medien",
        "Lokale Medien im Raum Bern",
        "Lokale Redaktion mit Ressort für Unternehmen oder Konsum im Raum Bern. "
        "Aktuelles redaktionelles Thema mit belegtem Bezug zu Belp auswählen.",
        "Kurzprofil eines Online-Shops aus Belp",
        "Auf eure Rubrik «[geprüfte Lokalrubrik]» bin ich durch [konkreter Beitrag] "
        "aufmerksam geworden.",
        "Falls ihr Online-Shops aus der Region vorstellt, kann ich euch ein Kurzprofil "
        "zu LuxeStyle in Belp, Angaben zu den Liefergebieten und überprüfbare Produktbeispiele liefern.",
    ),
)


def _brief(ziel: Zielgruppe, settings: Settings) -> str:
    return (
        f"# {ziel.bezeichnung}\n\nStatus: Entwurf · einzeln manuell freizugeben\n\n"
        f"**Betreff** {ziel.betreff}\n\n"
        f"Guten Tag [passende Anrede]\n\n{ziel.anknuepfung}\n\n{ziel.angebot}\n\n"
        "Wenn das Thema für euch nicht passt, genügt ein kurzes «Nein danke». "
        "Auf Wunsch vermerken wir, dass ihr keine weiteren Anfragen möchtet.\n\n"
        "Freundliche Grüsse aus Belp\n\nAlleng Chour\n\n"
        f"[Keine weiteren Anfragen](mailto:{settings.contact}?subject=Keine%20weiteren%20Anfragen)\n\n"
        f"Impressum · LuxeStyle · {settings.owner} · {settings.contact} · https://{settings.domain}\n"
    )


def outreach_plan(settings: Settings) -> Plan:
    table = io.StringIO(newline="")
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(
        (
            "Zielgruppe",
            "Auswahlkriterium",
            "Organisation oder Publikation",
            "Öffentliche Website",
            "Öffentlicher Recherchebezug",
            "Prüfdatum",
            "Freigabestand",
            "Entwurfsdatei",
        )
    )
    drafts = {}
    for ziel in ZIELE:
        path = f"entwuerfe/outreach/{ziel.code}.md"
        writer.writerow((ziel.bezeichnung, ziel.auswahl, "", "", "", "", "Recherche offen", path))
        drafts[path] = _brief(ziel, settings)
    drafts["entwuerfe/outreach/recherche.csv"] = table.getvalue()
    drafts["entwuerfe/outreach/pruefung.md"] = """# Manuelle Recherche und Freigabe

1. Nur Organisation, öffentliche Website und einen belegbaren redaktionellen Bezug in der
   lokalen Rechercheliste ergänzen. Personenbezogene Adressen gehören ausschliesslich
   in den privaten lokalen Zustand.
2. Zielgruppe, öffentlich vorgesehenen Kontaktweg, bestehende Einwilligung oder zulässigen
   Anlass und frühere Ablehnungen einzeln prüfen. Bei fehlender Grundlage bleibt der Entwurf offen.
3. Einen Entwurf auswählen und Anrede, Titel sowie den Bezug zur aktuellen Veröffentlichung
   anhand der Quelle ergänzen. Die Ansprache an die konkrete Redaktion oder Person anpassen.
4. Produktlink, Preis und Lieferland frisch prüfen. Material nur mit passenden Nutzungsrechten
   anbieten. Kooperationen mit Kosten benötigen einen eigenen Betreiberentscheid.
5. Vor einem manuellen Einzelversand den vollständig ausgefüllten Text freigeben. Ein «Nein danke»
   beendet die Ansprache. Einen Widerspruch im privaten lokalen Zustand berücksichtigen.
"""
    return Plan(drafts, len(ZIELE))


@app.command("liste")
def liste(ctx: typer.Context) -> None:
    """Recherchevorlage und fünf unversandte Einzelentwürfe erstellen."""
    publish(ctx, outreach_plan(options(ctx).settings))
