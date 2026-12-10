"""Redaktionelle Vorlagen für das Schweizer Sortiment und die manuelle Freigabe."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MailText:
    subject_a: str
    subject_b: str
    preheader: str
    heading: str
    paragraphs: tuple[str, ...]
    cta: str


MAILS: dict[str, MailText] = {
    "willkommen-1": MailText(
        "Willkommen bei LuxeStyle",
        "Was interessiert dich bei LuxeStyle?",
        "Entdecke Mode, Beauty, Technik und Wohnen.",
        "Schön, bist du dabei",
        (
            (
                "Du hast deine Anmeldung bestätigt. Bei LuxeStyle findest du Mode, Beauty, "
                "Technik und Produkte fürs Wohnen. Wir liefern in die Schweiz und nach Liechtenstein."
            ),
            (
                "Starte mit der Auswahl, die dich interessiert. Auf der Produktseite siehst "
                "du den Preis der gewählten Ausführung in Franken."
            ),
        ),
        "Sortiment entdecken",
    ),
    "willkommen-2": MailText(
        "So findest du die passende Ausführung",
        "Ein genauer Blick vor der Auswahl",
        "Produktbild und Preis helfen dir beim Vergleichen.",
        "Welche Ausführung passt zu dir?",
        (
            (
                "Öffne die Produktseite und wähle die gewünschte Ausführung. Prüfe das "
                "zugehörige Bild und den angezeigten Preis, bevor du den Artikel in den Warenkorb legst."
            ),
            (
                "Fehlt dir eine Angabe für deinen Entscheid? Schreib uns an info@luxestyle.ch und "
                "nenn uns den Artikel und die Ausführung. So können wir gezielt nachsehen."
            ),
        ),
        "Auswahl ansehen",
    ),
    "willkommen-3": MailText(
        "Welche Lieferzeit gilt für dein Land?",
        "Lieferung und Rückgabe bei LuxeStyle",
        "Die Lieferzeit hängt von Lager und Lieferland ab.",
        "Gut zu wissen vor der Bestellung",
        (
            (
                "Bei Lieferung in die Schweiz gilt für Artikel aus dem Schweizer Lager eine "
                "Lieferzeit von 1–2 Werktagen, für die übrige Ware von 7–20 Werktagen. "
                "Für Liechtenstein gilt eine Lieferzeit von 15–45 Tagen."
            ),
            "Die Rückgabefrist beträgt 30 Tage. Selbst gestaltete Artikel sind davon ausgenommen.",
        ),
        "Zum Sortiment",
    ),
    "warenkorb-1": MailText(
        "Möchtest du deinen Einkauf fortsetzen?",
        "Dein Weg zurück zum Warenkorb",
        "Prüfe die ausgewählten Artikel und Ausführungen nochmals in Ruhe.",
        "Zurück zu deiner Auswahl",
        (
            (
                "Du hast einen Einkauf begonnen. Wenn du ihn fortsetzen möchtest, öffne den Warenkorb "
                "und prüfe, welche Artikel und Ausführungen aktuell angezeigt werden."
            ),
            "Vergleiche die Mengen und die Preise in Franken, bevor du zur Kasse gehst.",
        ),
        "Warenkorb öffnen",
    ),
    "warenkorb-2": MailText(
        "Ist bei deinem Einkauf eine Frage offen?",
        "Eine Frage zu deiner Auswahl?",
        "Wir helfen dir bei Fragen zum Artikel oder zur gewählten Ausführung.",
        "Fehlt dir eine Angabe?",
        (
            (
                "Wenn dir für deinen Einkauf noch eine Produktangabe fehlt, erreichst du uns "
                "unter info@luxestyle.ch. Ein Produktlink oder der Name der Ausführung hilft uns weiter."
            ),
            "Über den Warenkorb kannst du deine aktuelle Auswahl nochmals prüfen.",
        ),
        "Warenkorb ansehen",
    ),
    "browse": MailText(
        "Noch einmal ins Sortiment schauen?",
        "Deine Auswahl bei LuxeStyle",
        "Hier findest du den Einstieg für einen zweiten Blick.",
        "In Ruhe weiterschauen",
        (
            (
                "Manche Entscheidungen brauchen einen zweiten Blick. Im Sortiment kannst du "
                "Produktbilder, Ausführungen und Preise nochmals anschauen."
            ),
            "Für die Lieferzeit zählen das Lager des Artikels und dein Lieferland.",
        ),
        "Auswahl öffnen",
    ),
    "nachkauf": MailText(
        "Danke für deinen Einkauf bei LuxeStyle",
        "Deine Anlaufstelle nach dem Einkauf",
        "So erreichst du uns bei Fragen zu deinem Artikel.",
        "Wir sind für deine Fragen erreichbar",
        (
            (
                "Danke für deinen Einkauf. Wenn du eine Frage zum Artikel hast, schreib uns an "
                "info@luxestyle.ch. Mit der Bezeichnung der Ausführung können wir dir gezielter helfen."
            ),
            "Die Rückgabefrist beträgt 30 Tage. Selbst gestaltete Artikel sind davon ausgenommen.",
        ),
        "Zum Shop",
    ),
    "bewertung": MailText(
        "Wie war dein Einkauf bei LuxeStyle?",
        "Deine Erfahrung mit LuxeStyle",
        "Eine freiwillige Rückmeldung zu deinem tatsächlichen Einkauf.",
        "Deine Erfahrung zählt",
        (
            (
                "Wenn du deinen Einkauf bewerten möchtest, kannst du deine Erfahrung auf "
                "Trustpilot schildern. Was hat beim Bestellen und bei der Lieferung gut "
                "funktioniert? Wo können wir etwas verbessern?"
            ),
            "Deine Bewertung ist freiwillig. Wir freuen uns über eine ehrliche Rückmeldung.",
        ),
        "Erfahrung auf Trustpilot teilen",
    ),
    "reaktivierung": MailText(
        "Wieder einmal bei LuxeStyle stöbern?",
        "Was passt heute zu dir?",
        "Dein Einstieg in die aktuelle Auswahl.",
        "Ein neuer Blick aufs Sortiment",
        (
            (
                "Seit deinem letzten Einkauf ist einige Zeit vergangen. Wenn du wieder stöbern "
                "möchtest, findest du hier den Einstieg ins Sortiment."
            ),
            (
                "Auf der jeweiligen Produktseite kannst du prüfen, welche Ausführung zu dir passt. "
                "Wenn du keine weiteren Nachrichten möchtest, findest du die Abmeldung unten."
            ),
        ),
        "Sortiment ansehen",
    ),
    "anlass": MailText(
        "Eine Idee für deinen Anlass",
        "Für deinen vorgemerkten Tag",
        "Ideen für einen Tag, den du bei der Anmeldung angegeben hast.",
        "Für deinen Anlass",
        (
            (
                "Du hast uns freiwillig ein Datum für diesen Anlass mitgeteilt. Vielleicht suchst du "
                "etwas für dich selbst oder eine Aufmerksamkeit für jemanden, der dir wichtig ist."
            ),
            "Im Shop findest du die Auswahl mit den jeweiligen Preisen in Franken.",
        ),
        "Geschenkidee ansehen",
    ),
}

FORMULARE = """# Anmeldung zum LuxeStyle-Newsletter

Status: Entwurf

## Pop-up

**Neuigkeiten von LuxeStyle erhalten**

Erhalte per E-Mail Hinweise zu unserem Sortiment und zu Angeboten für die Schweiz und
Liechtenstein. E-Mail-Adresse eingeben und die Einwilligung aktiv auswählen.

[ ] Ja, ich möchte den Newsletter von LuxeStyle erhalten.

**Bestätigungslink anfordern**

## Footer

**LuxeStyle per E-Mail**

Interesse an Neuigkeiten zu Mode, Beauty, Technik und Wohnen? Trage deine E-Mail-Adresse ein.

[ ] Ich willige ein, dass LuxeStyle mir Neuigkeiten und Angebote per E-Mail sendet.

**Anmeldung per E-Mail bestätigen**

## Checkout

[ ] Ja, ich möchte zusätzlich zu meiner Bestellung den Newsletter von LuxeStyle mit Neuigkeiten
und Angeboten per E-Mail erhalten.

Diese Auswahl ist freiwillig. Du kannst deinen Einkauf unabhängig davon abschliessen.

## Unter allen Formularen anzeigen

Nach der Anmeldung erhältst du einen Bestätigungslink. Erst mit deinem Klick ist die Anmeldung
abgeschlossen (Double-Opt-in). Über den Abmeldelink in jeder Marketing-Mail kannst du dich
jederzeit wieder abmelden. Verantwortlich ist LuxeStyle, Alleng Chour, 3123 Belp.
Bei Fragen erreichst du uns unter info@luxestyle.ch.

## Vorgabe für die Einrichtung

Alle Einwilligungsfelder starten leer. Quelle, Einwilligungstext und Zeitpunkt der Bestätigung
müssen nachvollziehbar sein. Das freiwillige Anlassdatum ist ein eigenes, optionales Feld.
Vor Einbau den aktuellen Link auf die Datenschutzerklärung des Shops prüfen und einfügen.
"""

SEGMENTE = """# Segmente für die manuelle Klaviyo-Einrichtung

Status: Entwurf

Für alle Marketing-Segmente sind ein belegtes Double-Opt-in mit Zeitpunkt und Quelle,
eine gültige Einwilligung ohne späteren Widerruf sowie ein belegtes Zielland CH oder LI
erforderlich. Unterdrückte und abgemeldete Profile ausschliessen. Die Bestellzahl zählt
abgeschlossene, bezahlte, gültige Bestellungen. Testkäufe, Stornos und vollständig erstattete
Bestellungen ausschliessen. Fehlende Ereignisdaten als unbekannt behandeln.

| Segment | Aufnahmekriterium |
|---|---|
| Interessent | Bestätigte Anmeldung und nachweislich noch kein gültiger Kauf. |
| Erstkäufer | Genau eine gültige Bestellung. |
| Stammkunde | Mindestens zwei gültige Bestellungen. |
| Inaktiv | Mindestens ein gültiger Kauf. Der jüngste liegt mindestens 90 volle Tage zurück. Bei einem neuen Kauf beginnt die Frist erneut. |
| Nur CH-Lager-Interessenten | Ausdrückliche freiwillige Themenwahl «ausschliesslich Schweizer Lager». Eine Lieferadresse in der Schweiz genügt dafür allein nicht. |

Vor jedem vorgesehenen Schritt die Einwilligung, Abmeldung und die Austrittskriterien erneut
prüfen. Die Inaktivität und die Themenwahl können sich mit den Kaufsegmenten überschneiden.
"""
