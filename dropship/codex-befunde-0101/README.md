# Codex-Befunde 01.01.2027 — Rechts- und Sicherheitsmeldungen aus Paket 2

Codex hat beim Schreiben der Produkttexte **1 171 Meldungen** hinterlassen (Feld `melden`).
Die meisten sind echte Rückfragen zum Lieferumfang. **76 davon sind keine Fragen, sondern
Befunde**, die ein rechtliches oder sicherheitsrelevantes Problem benennen:

| Art | Zahl | Worum es geht |
|---|---|---|
| `stecker` | 36 | Bild zeigt US-, UK- oder AU-Stecker, eine Schweizer Ausführung ist nicht wählbar oder nicht belegt |
| `fremdes-bild` | 19 | fremdes Markenlogo, fremde Webadresse oder Händleraufruf im Produktbild |
| `gesundheit` | 16 | Heilversprechen auf einem Bild oder im Text (Schmerzlinderung, Akne, Blutdruck, Kollagenbildung) |
| `funk` | 5 | Funkfrequenz ohne belegte Schweizer Zulassung (730 MHz, 765,40 MHz, UHF-Mikrofone) |

Warum das zählt: Heilversprechen sind in der Schweiz ohne Nachweis unzulässig, fremde Logos im
Bild lehnt Google als Werbeeinblendung ab und bergen ein Markenrechtsrisiko, nicht zugelassene
Funkfrequenzen sind ein BAKOM-Thema, und ein Gerät mit fremdem Stecker ist die Fehlerklasse,
die in diesem Shop schon elf Erstattungen verursacht hat.

## Werkzeug

- `befunde.json` — die 76 Befunde, aus `dropship/codex-uebernahme-0101/paket2/*.jsonl` gezogen.
- `lib.mjs` — reine Regeln: `textAus()`, `WIRKUNG`, `einordnen()`. Kein Netz, keine Dateien.
- `lesen.mjs` — **liest nur.** Holt je Produkt Status, Bilder, Text, Optionen und Varianten aus
  dem Admin und fällt ein Urteil.
- `test.mjs` — 42 Prüfungen, läuft in `deploy-check`. Mutationsprobe: 17 von 17 erkannt.
- Workflow **«Codex-Befunde 01.01.2027 lesen»** (Handstart, Eingaben `arten`, `grenze`).

## Die Urteile

| Urteil | Bedeutung |
|---|---|
| `schon-entwurf` | Produkt steht nicht im Verkauf, nichts zu tun |
| `text-entschaerfen` | Das Wirkungswort steht **im Text** und lässt sich dort streichen |
| `bild-pruefen` | Der Befund betrifft ein Bild, und es blieben genug andere Bilder übrig |
| `produkt-klaeren` | Befund am Produkt selbst (Funk, Stecker) oder es bliebe kein Bild übrig |
| `unklar` | Keine Regel trifft zu — von Hand ansehen |

`funk` schlägt jede Bildregel, weil die Frequenz eine Eigenschaft des Geräts ist. Ein Produkt,
das nicht ACTIVE ist, wird gar nicht erst beurteilt.

## Was dieses Werkzeug NICHT tut

Es ändert nichts. Es sagt nur, welcher Befund sich wie beheben liesse. Das Lösen eines Bildes,
das Entschärfen eines Textes und das Zurückziehen eines Produkts sind je ein eigener
Arbeitsgang mit Sicherung und Rücklesen — und bei `produkt-klaeren` ein Entscheid des Besitzers,
weil ein zurückgezogenes Produkt keinen Umsatz mehr macht.

**Nicht geprüft:** ob die Bilder wirklich zeigen, was Codex beschreibt. Die Bilder wurden nie
angesehen (`/products/<handle>.js` antwortete am 1.1. durchgehend mit 429). Die Befunde sind
Codex' Lesung, nicht meine Messung.
