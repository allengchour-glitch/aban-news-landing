# Ratgeber: Mengenrabatt-Versprechen + Preiszeilen unter dem Produkt (17.12.2026)

## Shop-Wahrheit (live gelesen 17.12.2026, `automaticDiscountNodes`)

| Automatischer Rabatt | Status | Bedingung | Gilt für |
|---|---|---|---|
| Bundle: 2+ Artikel -10% | **EXPIRED** seit 27.10.2026 06:36 UTC | ab 2 Artikeln, 10 % | alle Artikel |
| Mengenrabatt — 10% ab 3 Artikeln | **EXPIRED** seit 27.10.2026 06:36 UTC | ab 3, 10 % | alle Artikel |
| Mengenrabatt: ab 2 Stück 5 % Rabatt | ACTIVE | ab 2, 5 % | Kollektion `mengenrabatt-ab-2-stueck` (Tag `mengenrabatt-a`, 4'945 Artikel) |
| Mengenrabatt: ab 3 Stück 10 % Rabatt | ACTIVE | ab 3, 10 % | dieselbe Kollektion |
| Mengenrabatt: ab 3 Stück 5 % Rabatt | ACTIVE | ab 3, 5 % | Kollektion `mengenrabatt-ab-3-stueck` (Tag `mengenrabatt-b`, 1'914 Artikel) |

Die drei aktiven Rabatte lassen sich nicht mit Bestell- oder Produktrabatten kombinieren (also auch nicht mit WELCOME10). Beide Kollektionen sind im Online Store veröffentlicht.
Im Theme war schon alles richtig (nur gelesen, Live-Theme 214565814663): Die Ankündigung lautet «Mengenrabatt bei ausgewählten Artikeln: ab 2 Stück –5%, ab 3 Stück bis –10%». Den Hinweis auf der Produktseite gibt es nur bei Tag `mengenrabatt-a/-b`. Den Warenkorb rechnet das Theme mit dem Tag. «2+ Artikel −10%» steht nur noch in Liquid-/JS-Kommentaren.

## Teil 1: Mengenrabatt-Versprechen

**Durchsucht:** 360 Blog-Artikel (Ratgeber + Magazin), jeweils body und summary auf DE und FR, einschliesslich FAQ und JSON-LD. Dazu 229 Seiten (DE + 88 FR-Felder), 1'773 Kollektionsbeschreibungen (DE + 2'372 FR-Felder) und die Theme-Texte.

### Vorher → nachher

| Wo | Vorher (falsch) | Nachher |
|---|---|---|
| manner-geschenke-unter-50-chf-7-ideen… (DE) | `<p>Ab 2 Artikeln im Warenkorb gibt’s automatisch 10 % Rabatt — zum Beispiel, wenn du zwei Geschenke kombinierst.</p>` | entfernt (von 10 verlinkten Produkten ist nur die Retro-Brille in A; die Kombi-Sets bekommen keinen Rabatt) |
| manner-… (FR) | `Dès 2 articles dans le panier, vous obtenez automatiquement 10 % de réduction …` | entfernt; mit frischem Digest registriert, nachgelesen `outdated=false` |
| 5-minuten-morgen-routine-jade-roller-gua-sha | «… für Spa-Feeling pur. Ab 2 Artikeln gibt’s automatisch 10 % Rabatt im Warenkorb.» | Satz entfernt (der Jade Roller ist nicht in der Rabatt-Kollektion) |
| ultimative-self-care-routine-wellness-hacks | «… Jade Roller + Aroma Diffuser zum Sparpreis.» + fetter Absatz «Ab 2 Artikeln … 10 %» | «zum Sparpreis» und der Absatz entfernt (es gibt keinen Set- oder Kombipreis) |
| welcher-aroma-diffuser-passt-zu-dir-guide-2026 | Abschnitt «🎁 Pro-Tipp: Bundle-Aktion / Ab 2 Artikeln: automatisch -10 %» | Abschnitt entfernt |
| welcher-aroma-… FAQ (HTML + JSON-LD) | «Ja, ab zwei Artikeln im Warenkorb wird automatisch ein Rabatt von 10 % gewährt …» | «Einen allgemeinen Mengenrabatt gibt es nicht: Er gilt nur für ausgewählte Artikel, und die Produktseite zeigt ihn dann direkt an. Kaufst du Diffuser und Öle-Set zusammen, zählt der Betrag gemeinsam für den Gratisversand in der Schweiz ab CHF 50.» |
| 10-wellness-geschenke-unter-chf-50-2026 | «🎁 Premium-Bundle-Aktion / Spar mit den Codes:» + Zeile «Ab 2 Artikeln = automatisch -10 %» | «🎁 Rabatt für deine erste Bestellung / Spar mit dem Code:» (WELCOME10 bleibt), die Zeile ist entfernt |
| 10-wellness-… FAQ (HTML + JSON-LD) | «Ja, ab 2 Artikeln erhältst du automatisch 10 % Rabatt …» | «Einen allgemeinen Mengenrabatt gibt es nicht: Er gilt nur für ausgewählte Artikel, und die Produktseite zeigt ihn dann direkt an. Für deine erste Bestellung kannst du den Code WELCOME10 für 10 % Nachlass nutzen.» |
| wellness-routine-100-chf | `<p style="font-style:italic">Ab 2 Artikeln gibt’s automatisch 10 % Rabatt im Warenkorb.</p>` | entfernt (Faszienrollen und Diffuser haben keinen Mengenrabatt) |
| Seite firmen-vereine (nur DE) | «Mengenrabatt: –10 % ab 2 Artikeln, automatisch im Warenkorb.» | «Mengenrabatt auf [ausgewählte Artikel](/collections/mengenrabatt-ab-2-stueck): ab 2 Stück 5 %, ab 3 Stück 10 %, automatisch im Warenkorb.» |

**Richtig und unverändert:** rizinusoel-wickel-anwendung-anleitung (DE «Ab 2 Stück 5 %, ab 3 Stück 10 %», FR «5 % de rabais dès 2 pièces, 10 % dès 3»). Das verlinkte Produkt ist in Kollektion A. Die übrigen «Bundle»-Stellen (Premium Home Wellness Bundle CHF 99.00, Gentleman-Bundle, Sommer-Bundle) beschreiben Produkte oder Empfehlungen und versprechen keinen Rabatt.
Alle JSON-LD-Blöcke wurden vor dem Schreiben geparst. Alle Felder sind über die Admin-API zurückgelesen und stimmen mit dem Geschriebenen überein. Nur der manner-Artikel hat eine FR-Fassung, die anderen fünf Artikel und die Seite nicht.

**Werkzeug:** `automation/ratgeber_mengenrabatt_1712.py` (Trockenlauf / `SCHARF=1`). Ersetzungen sind exakt und idempotent. **Sicherung:** `dropship/ratgeber-mengenrabatt-1712/vorher.json` mit 7 Zielen (DE/FR) und dazu sommer-2026 aus Teil 2.

### Neue Regel C in `automation/ratgeber_versprechen_wache.py`
- **Erkennung:** Gesucht werden Paare aus Mengenangabe und Prozentzahl, also «ab N Stück/Artikeln … P %». Das gilt auch für Zahlwörter, «N+ Artikel» und «P % dès N (pièces)». Gepaart wird im selben Teilsatz; fehlt dort die Prozentzahl, wird die eines Teilsatzes ohne eigene Mengenangabe genommen (FR «Dès 2 articles dans le panier, vous obtenez … 10 %»). Der Satz muss Rabatt-Kontext haben.
- **Prüfmassstab:** die **live** aktiven automatischen Rabatte (Status ACTIVE, endsAt in der Zukunft). Ein Paar ist gültig, wenn ein Rabatt mit genau N/P existiert und eine dieser Bedingungen erfüllt ist:
  - Der Rabatt gilt für alle Artikel.
  - Alle im Block verlinkten Produkte sind in seiner Kollektion (`Product.inCollection`).
  - Der Block hat keinen Produktlink, grenzt die Aussage aber ein («ausgewählte Artikel», «dieser Auswahl», «sélection…» oder Link auf die Rabatt-Kollektion).
- **Wo:** Artikel auf DE und FR und neu auch alle Seiten. Seiten werden nur gemeldet, nie geschrieben.
- **Korrektur:** Besteht ein Block nur aus dem Satz, wird er entfernt. FAQ, JSON-LD und Sätze mitten im Absatz sind Grenzfälle und gehen an die Hand. Die FR-Fassung wird nur über DE-Schlüssel nachgezogen; ist sie nicht sauber nachziehbar, wird sie nicht registriert.
- **Messung:** Vorher (Trockenlauf mit der neuen Regel) gab es 12 Befunde in 6 Artikeln und 1 Seite. Nachher `--wache`: «RATGEBER-VERSPRECHEN: ok — 360 Artikel (38 mit FR) + 229 Seiten, 101 Shop-Codes geprüft, 32 verlinkte Produkte mit Versprechen, 4 Mengenrabatt-Aussagen gegen 3 aktive Mengenrabatte» (Exit 0).
- **Selbsttest:** 77 Kanarien (24 neu, aus den echten Fällen: manner DE/FR, 5-Minuten, Diffuser-Liste, FAQ + JSON-LD, Firmen-Seite alt/neu, Rizinus DE/FR, B-Produkt, Header-Text, Black-Week-Statusverzug, geplanter Rabatt). Die Mutationsprobe fängt 44/44 Mutanten (14 neu).

## Teil 2: Preiszeile unter dem Produktabsatz (`automation/ratgeber_preise_wache.py`)
- **Neue Regel:** Eine `<li>` oder `<p>`, die NUR den Preis trägt («💰 CHF 39.90», «💰 Nur CHF 49.90», «Preis: CHF 16.90», ohne eigenen Link), gehört zum Produkt des `<p>` darüber.
- **Bedingungen:** Rückwärts darf nur über link-lose Listenzeilen und leere Zwischenstücke gegangen werden. Der Absatz darüber muss genau EIN Produkt und keine Kollektion verlinken.
- **Keine Zuordnung, sondern Abbruch bei:** einer Überschrift, einem Beschreibungsabsatz, einem Kollektionslink dazwischen, zwei Produkten im Absatz oder einem Satz wie «Ein Etui kostet CHF 19.90».
- **Treffer über alle Artikel (DE + FR + Zusammenfassungen):**
  - sommer-2026 `<li>💰 CHF 39.90</li>` zur Retro-Brille: Der Shop-Preis ist 16.90. Gesichtet: Der Text beschreibt das verlinkte Produkt (Unisex, Vintage, UV-Schutz). Darum steht das Paar in `FREIGABE_SPRUNG` und wurde **SCHARF korrigiert, 39.90 → 16.90**. FR gibt es dafür nicht; die Sicherung liegt in `dropship/ratgeber-preise-1712/vorher.json` und `dropship/ratgeber-mengenrabatt-1712/vorher.json`.
  - vatertag `<p><strong>💰 CHF 16.90</strong></p>` hinter `<ul>` (der Prüfer-Fall) ist jetzt zugeordnet und korrekt.
  - vatertag Slim Wallet `💰 Nur CHF 49.90` unter einem **Kollektionslink** bleibt richtigerweise ohne Zuordnung.
- **Messung:** Nachher `--wache`: «RATGEBER-PREISE: ok — 360 Artikel, 685 Produkte mit Preis im Text» (Exit 0).
- **Selbsttest:** 58 Kanarien (14 neu: Liste nach einem ANDEREN Produkt, Kollektionslink dazwischen, Kollektionslink im Produktabsatz, eigener Link in der Preiszeile, zwei Produkte, Überschrift dazwischen, Beschreibungsabsatz dazwischen, Satz statt Preiszeile, «Preis:»). Die Mutationsprobe fängt 32/32 Mutanten (7 neu).

## Prüfungen danach
- `ratgeber_versprechen_wache.py --wache` → ok (Exit 0); `--selbsttest` → OK 77 Kanarien, Mutation 44/44
- `ratgeber_preise_wache.py --wache` → ok (Exit 0); `--selbsttest` → OK 58 Kanarien, Mutation 32/32
- `tools/taegliche_pruefungen.py --selbsttest` → SELBSTTEST OK (246 Prüfungen). Beide Wachen stehen dort schon als RATGEBER-VERSPRECHEN(+TEST) und RATGEBER-PREISE(+TEST).

## Offen (nicht in diesem Lauf)
- welcher-aroma-diffuser: 5 Karten «Preis: CHF 49.90/39.90/29.90/34.90/119.90» verlinken nur die Kollektion `sub-aroma-diffuser`, nicht das Produkt. Diese Preise kann keine Wache prüfen; nötig ist eine Sichtung von Hand (Produkt verlinken oder Preis streichen).
- 5-minuten- und ultimative-Artikel nennen die Kollektion `beauty-selfcare` ein «Beauty Self-Care Set», das Jade Roller und Diffuser kombiniert. Ein solches Set-Produkt gibt es nicht; das ist eine Wortwahl-Frage und kein Preis- oder Rabattversprechen mehr.
- Die Regel C prüft keine negativen Aussagen. Die neuen FAQ-Antworten nennen deshalb bewusst keine Produkte, sodass sie auch dann stimmen, wenn sich die Tag-Zuteilung ändert.
