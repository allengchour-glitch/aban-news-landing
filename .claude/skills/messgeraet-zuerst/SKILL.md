---
name: messgeraet-zuerst
description: Vor jeder Aufgabe, die "besser", "schöner", "eleganter", "cooler", "nicht so KI-generiert", "aufräumen" oder "optimieren" verlangt - und vor jeder Änderung, deren Erfolg man nur nach Gefühl beurteilen könnte. Baut zuerst ein Messgerät mit Gegenprobe, misst vorher, ändert, misst nachher. Auch bei Behauptungen aus dem Gedächtnis ("X ist kaputt", "es gibt keine Y"), die man messen statt glauben kann.
---

# Messgerät zuerst — nie nach Gefühl ändern

Dieses Repo hat drei Mal teuer gelernt: **wer ohne Messgerät ändert, meldet Erfolg, den es
nicht gibt.** Die Reihenfolge ist nicht verhandelbar.

## Die fünf Schritte

1. **Messgerät bauen.** Ein kleines Skript in `tools/`, das die Sache in einer Zahl ausdrückt.
   Beispiele im Repo: `tools/ki_look.py` (Bestandszählung), `tools/kopfleiste.mjs`
   (Durchschlag), `tools/produktdichte.mjs` (Spalten/Bildgrösse/Seitenhöhe),
   `spiele-dev/tools/th-handschrift.py` (Verläufe, Emoji, HUD).
2. **Gegenprobe in das Messgerät einbauen.** Das Gerät muss an einem künstlich verschlechterten
   Fall **ausschlagen**. Ohne diesen Selbsttest ist eine 0 kein Befund, sondern ein Verdacht.
3. **Vorher messen** und die Zahl aufschreiben.
4. **Ändern** — so chirurgisch wie möglich.
5. **Nachher messen** und beide Zahlen nennen. Ohne Vorher/Nachher gibt es keine Meldung.

## Warum die Gegenprobe (Schritt 2) Pflicht ist

`tools/kopfleiste.mjs` meldete auf 54 Seiten überall **0,00** Durchschlag — Ergebnis sah fehlerfrei
aus. Die eingebaute Gegenprobe (eine künstlich halbtransparente Leiste MUSS ausschlagen) entlarvte
das Gerät: `page.screenshot({clip})` rechnet in **Dokument**-, nicht in Bildschirmkoordinaten, der
Ausschnitt lag also weit unterhalb der Leiste. Ohne Selbsttest wäre "alles sauber" gemeldet worden,
während der Fehler unverändert live stand.

## Ein Messgerät, das Bauteile als Fehler zählt, treibt in die falsche Richtung

Nach der Radien-Leiter stieg die Kennzahl "Kästen ≥ 14 px" von 4119 auf 9591 — weil 14 px die
**gewählte** Sprosse ist. "Auf einen Blick" (433 Treffer) ist das **Label** des Antwort-Kastens,
keine Floskel. Beide Kennzahlen waren falsch definiert und mussten korrigiert werden.

→ **Prüfe vor dem Messen: zählt das Gerät Fehler, oder zählt es Absicht?** Wenn eine Kennzahl
durch eine gewollte Entscheidung steigt, ist die Kennzahl kaputt, nicht die Entscheidung.

## Behauptungen messen statt glauben

Im Gedächtnis stand als Tatsache: "CJ hat keine Reviews, listLen=0 ist eine echte 0, kein Bug."
Eine Messung mit gültigen Zugangsdaten widerlegte das: 13 von 60 Produkten hatten Kommentare,
198 davon ≥ 4★. Ursache war ein Feldname im eigenen Importer (`apiKey` statt `password`). Eine
falsche "Decke" im Gedächtnis hat monatelang den billigsten Conversion-Hebel blockiert.

→ **Jede "das geht nicht"-Aussage im Gedächtnis ist eine Hypothese mit Datum, kein Naturgesetz.**
Bevor du darauf aufbaust: einmal messen.

## Die Gegenprobe läuft gegen eine Kopie an einem anderen Pfad

Beim Bau der vier Gedächtnis-Werkzeuge fanden die Selbsttests **zwei echte Fehler im eigenen
Code** — beide in Werkzeugen, die am Gutfall fehlerfrei liefen:

- `tools/skills_pruefen.py` hatte den Repo-Pfad fest verdrahtet und stürzte ab, sobald der
  Selbsttest es auf eine Kopie in `/tmp` anwandte. Dasselbe Muster wie bei
  `spiele-dev/tools/th-pruef.mjs` mit seiner festen `REPO`-Konstante.
- `tools/lehre.py` ersetzte Umlaute **nach** `unicodedata.normalize("NFKD", …)`. NFKD zerlegt „ä"
  in „a" plus kombinierendes Trema, die Ersetzung traf deshalb nie etwas. Aus „öäü" wurde „oau"
  statt „oeaeue" — still, ohne Fehlermeldung.

**Regel:** Das Messgerät bekommt seine Gegenprobe **im selben Arbeitsgang**, und die Gegenprobe
arbeitet auf einer **Kopie an einem anderen Pfad**. Fest verdrahtete Pfade und
Reihenfolge-Fallen (normalisieren vor ersetzen) sind die zwei Fehler, die sie zuverlässig fängt.

Vorbilder mit `--selbsttest`: `tools/vault.py`, `tools/gedaechtnis.py`,
`tools/skills_pruefen.py`, `tools/lehre.py`.

## Ein `…Count`-Feld mit Filter ist keine Messung, bis der Unsinn-Filter es beweist

Shopifys Zählfelder **ignorieren ihr `query`-Argument stillschweigend**. Gemessen an zwei
Stellen:

- `productsCount(query: "variants.price:>99999")` → **10000** (deckelt zusätzlich bei 10000).
- `customersCount` mit `email_marketing_state:subscribed`, mit `orders_count:>0` und mit
  `email:zzzgibtesnicht@example.invalid` → **jedes Mal 1498**.

Aufgefallen ist es beide Male nur daran, dass **mehrere verschiedene Filter exakt dieselbe Zahl
lieferten**. Es filtern: `customerSegmentMembers { totalCount }` und die Listenabfragen
`customers(query:)` / `products(query:)` — die geben auf den Unsinn-Filter korrekt eine leere
Liste zurück.

**Regel:** Jede gefilterte Zahl bekommt sofort einen zweiten Aufruf mit einem Filter, der **0**
ergeben muss. Ändert sich die Zahl nicht, filtert das Feld nicht — und die erste Zahl ist
wertlos.

## Erst nachsehen, wie die Sache auf der Seite heisst, dann das Muster schreiben

`tools/shop_conversion.mjs` suchte in der ersten Fassung nach „Grössentabelle" und meldete bei
allen Kleidern **NEIN**. Die Seiten nennen es **„Mass-Tabellen"** — Schweizer Schreibweise.
Eine vorhandene Sache als fehlend zu melden ist genauso schädlich wie ein übersehener Defekt:
es schickt die nächste Session auf Arbeit, die es nicht braucht.

Zweite Regel desselben Geräts: **vor jeder Textprüfung `<script>`, `<style>` und
HTML-Kommentare entfernen.** Auf der Produktseite steht in einem JS-Kommentar
„Gratis-Versand ab CHF 49", während der Kunde überall CHF 50 liest. Wer roh greppt, meldet zwei
widersprechende Versprechen, die es nie gab.

## Die Kundensicht abrufen, nicht der API-Antwort glauben

Die Admin-API liefert Produkte in der Sortierung der Collection — **einschliesslich DRAFT**.
Der Laden blendet sie aus. Wer die API-Liste für das Schaufenster hält, zählt Produkte mit, die
kein Kunde sieht. `tools/shop_conversion.mjs` misst darum die echte Seite.

⚠️ **Shopify drosselt Storefront-Abrufe** (HTTP 429) nach etlichen `curl`-Aufrufen am Stück.
Eine leere oder winzige Antwort ist **kein Messergebnis** — Grösse prüfen, sonst meldet man
„0 Treffer" aus einer Fehlerseite.

## Mutationsprobe je Schutzbedingung, Korpus-Probe vor dem Scharfschalten (01.12.2026)

Eine Regel mit mehreren Schutzbedingungen (Lookahead, Wortgrenze, Sperrliste, Kopf-Teil) ist erst getestet, wenn **jede einzelne** Bedingung
ausgebaut einen Kanarienvogel rot macht — nicht nur die Regel als Ganzes. Gemessen an der Kategorie-Wache: 29 Fälle, aber 5 von 5 Bedingungen
blieben bei der Mutationsprobe grün, weil ein anderes Wort im Titel dieselbe Wirkung hatte. Darum je Bedingung einen Fall bauen, in dem **nur sie**
entscheidet («Binokular für Teleskop» für die Wortgrenze vor `okular`, «Mülleimer-Beutel» für die Beutel-Sperre). Und: eine neue Titelregel vor dem
Scharfschalten gegen den ganzen Titel-Korpus laufen lassen und die **neuen** Treffer lesen (Vergleich mit der heutigen Kategorie) — 57'435 Titel
zeigten vier Fehlgriffe, die kein Einzelbeispiel gezeigt hätte.

**Zweitmuster erben keinen Schutz (06.12.2026):** Hat ein Wächter dasselbe Ding in zwei Schreibweisen (Ziffern «1–2 Werktage», ausgeschrieben «ein bis zwei Tagen»), braucht JEDE Schreibweise ihren eigenen Kontext-Kanarienvogel mit dem echten Fehlfall. `kassen_lieferdatum_wache.py` meldete ⚠️ ZUSAGE CH-LAGER wegen des Gangreserve-Satzes im eigenen Uhren-Kollektionstext: nur das Ziffernmuster verlangte ein CH-Lager-Wort, das ausgeschriebene nicht. Texte, die wir selbst schreiben (Fachsprache: Gangreserve, Akkulaufzeit, Garantie), treffen sonst irgendwann die eigene Wache.

**Vor einem Alarm die ganze Menge messen, nicht eine Stichprobe (06.12.2026):** Eine einzige Uhr stand für Shopping-Anzeigen in CH auf «Over capacity» — fast wäre der bezahlte Google-Test als ausgefallen gemeldet worden. `shopping_product` (Google Ads, Gross-ZZ-IDs, je Sprache eine Zeile) für alle 35 Artikel zeigte 34 ELIGIBLE. **Und: ein Wächter, der nur misst, heilt nichts** — die Tageskette `versprechen_kette.sh` hat «Gratis-Versand ohne Land» bei 85 Kollektionen nur gezählt; der geprüfte Heiler `kollektion_versprechen_s3.py` läuft seit dem 06.12. als Schritt davor (CAP 40, bei null Befunden schreibt er nichts).

## Eine Schutzregel nach oben braucht ihren Gegenfall — und Grundgesamtheit vor Urteil (06.12.2026)

`cj_preis.mjs` preist die Standardvariante einer CJ-Preisspanne mit dem **Maximum** (Schutz vor Verlust bei der teuersten Variante). Ohne den Gegenfall im Messgerät
wurde daraus ein Kissenbezug für CHF 441.90 in sieben Kanälen. Beim Bau der Wache `automation/preis_ausreisser_wache.py` gilt dasselbe wie bei jeder Regel mit mehreren
Schutzbedingungen: **jede** Bedingung (Preisboden, Faktor, billigste Variante, Gruppengrösse 30/29, Absolutpreis, Ausnahmeart) bekommt einen Köder, in dem **nur sie** entscheidet,
und die Mutationsprobe (Bedingung ausbauen → Köder kippt) ist Teil des Selbsttests (21/21). Eine **Heilung** liest vor jedem Schreiben den Ist-Zustand frisch — erst der Lauf durch die echte Ketten-Funktion zeigte, dass sie auf dem 12-h-Export-Cache Gedraftetes blind ein zweites Mal angefasst hätte. Und: **1 von 60 ist ein Verdacht, 40 von 58'086 ist das Mass** — erst die Grundgesamtheit
(ein Bulk-Export, ~100 s) sagte, dass die Klasse klein ist (0,07 %) und eine Wache mit enger Heilung genügt, kein Umbau des laufenden Importers. Eine **laufende bash-Datei** wird nie
VOR ihrer aktuellen Zeile geändert (bash liest sie fortlaufend): neue Schritte ans Ende hängen, vor `exit 0`.

## Einen Schutzhinweis an der Gefahr festmachen, nicht am Kanal-Etikett (06.12.2026)

Der Sicherheitshinweis für Ozon-/UV-C-Geräte (`automation/ozon_sicherheit_0612.py`) ging zuerst nur an die 71 Produkte mit dem Klassen-Tag `google-kanal-desinfektion`; die Gegenprobe über die
Gesamtheit (14 Suchbegriffe, 665 Produkte) fand 9 weitere Geräte ohne Hinweis («UV-Sterilisation» nur im Text, Pinselbox mit Ozon, UV-Tasche für Babyflaschen). Das Kanal-Etikett beantwortet
«was darf beworben werden» (Titel-Treffer, Betreiber-Linie), ein Hinweis beantwortet «was gefährdet die Käuferin» — die beiden Mengen sind nicht gleich. Der Zugang braucht eindeutige Wörter plus
Gegenfälle aus dem Bestand (Nagellampe, UV-Schutz, «Ozonmenge», «Ozonschicht», «beständig gegen UV-Desinfektion»); die Gegenfälle zeigte erst der Trockenlauf, darum die Liste der geplanten
Änderungen vor dem Scharfschalten lesen. Bei Ersatz-Tabellen ist «Stelle fehlt» nach einer ENTFERNUNG der Erfolg des Erstlaufs: den Zielzustand prüfen, nicht die Fundstelle.

## Wortschatz und Fremdbestand messen, bevor ein Wächter sperrt (06.12.2026)

Ein Wächter, der auf den Status einer Fremdquelle hin SPERRT, braucht vorab zwei Messungen: (1) **alle vorkommenden Status-Werte der ganzen Grundgesamtheit** — bei Printful nicht nur `in_stock`, sondern auch
`stocked_on_demand` (Druck auf Bestellung, immer lieferbar); das globale Feld `in_stock` ist dort False und bei «nur US» True, ein Wächter «nur `in_stock` zählt» hätte jede POD-Variante gesperrt. Unbekannter Status =
«unklar» = nie schreiben. (2) **wer das Feld, das er schreiben will, selbst pflegt:** der Bestand der Printful-Varianten liegt an einem Fremdlager, das nur der Dienst beschreibt (Sync 9999/0) — der Schreibtest an einem
Entwurf zeigte «location could not be found», bevor ein Kunde betroffen war. Schreibpfade immer zuerst an Entwurfsprodukten UND gegen einen Nachbau mit Fehlereinspritzung prüfen (inkl. «Rückweg scheitert»).
Zwei Wächter am selben Zustand rufen EINE Urteilsfunktion (`pod_lager_wache.bewerte`, auch von `lagerstand_hygiene` benutzt). Vollständig: `GEDAECHTNIS-JOURNAL.md` 06.12. 🧵.

## Alter der letzten GÜLTIGEN Prüfung je Risikogruppe — und der globale Stopp-Schalter (06.12.2026)

Ein Ledger mit 99'000 Zeilen sah gesund aus; **nur das Ergebnis «ok» ist eine Prüfung** («keine-cj-sku», «unklar», «netz» sind Versuche). Gemessen am CJ-Bestand: 21'672 von 55'979 aktiven
Produkten nie gültig geprüft, 49 BESUCHTE Seiten (43 pid-Ware) seit der Kontosperre keine einzige. **Regel:** jede Prüfroutine bekommt ein Gerät, das das ALTER der letzten gültigen Prüfung je
Risikogruppe (besucht / bestellt / Rest) misst (`automation/cj_lager_alter_wache.py`, Aufseher «CJ-BESTANDSALTER:»), nicht «Prüfungen je Tag». Zwei Fallen daraus: (1) ein **globaler Stopp-Schalter,
den ein einzelner nicht erlaubter Eintrag setzt, sperrt alle dahinter aus** — der DRY-Lauf zeigte es nur in der Statistik (`pid-hauptkonto 0, pid-gestoppt 37`), nicht als Fehler: Statistik lesen,
nicht nur «lief durch»; (2) eine **Arbeitsliste mit Timeout** muss die Risikogruppen VOR dem Rest führen (SKU und pid gemeinsam), sonst erreicht der Lauf die hintere Hälfte nie. Und: das Gerät,
das auf «0 offen» läuft, zeigt den nächsten Restfall (hier eine unbekannte SKU-Form, `cj_sku.py` Form C) — den letzten Rest immer einzeln lesen, bevor man «Kapazität» sagt.
Eine Stichprobe von 50 trägt keine Hochrechnung (1/50 = 0,35–10,5 %): beides sagen, «vorhanden» und «Grösse unbekannt». Vollständig: `GEDAECHTNIS-JOURNAL.md` 06.12. 🔬.

## Die Mutationsprobe darf nie in die echten Dateien schreiben (06.12.2026)

Beim Test der Kimi-Reserve (`automation/groq_text_kimi_test.mjs`) schrieb die Mutation «Attrappen-Schutz ausgebaut» zwei Mock-Zeilen ins ECHTE `/tmp/kimi_text_log.tsv` und ein
Mock-Guthaben (15.8) in die echte Sperrdatei: hartkodierte Standardpfade, und der Fall «ohne umgelenkte Datei» lässt sie absichtlich ungesetzt. **Regel:** jeder Test-Lauf bekommt den
Standardpfad per Umgebungsvariable in einen Wegwerf-Ordner (`KIMI_TMP_DIR`), auch der Ohne-Umleitung-Fall; dort wird zusätzlich geprüft, dass NICHTS entsteht. Nach einer Mutationsprobe
`ls -la` auf die echten Dateien — sie dürfen nicht existieren. Dazu: ein Guthaben-Endpunkt, der hinkt, ist kein Kostenzähler (Ausgaben aus `usage` lokal summieren), und ein Test, der nur
Muster im Quelltext prüft, wird still rot, wenn jemand den Code umformt — in eine regelmässig laufende Kette aufnehmen.

**Zweiter Fall am selben Tag (Konten-Karte, `GROQ_TMP_DIR`):** die Mutation «Schreib-Schutz ausgebaut» schrieb Attrappen-Einträge (`k1`, `k3`) in die ECHTE `/tmp/groq_org_karte.json`; der
nächste Mutationslauf blieb deshalb GRÜN, weil die Einträge schon dastanden und der Code nichts mehr schreiben musste — **ein Zustand von vorher ist keine Prüfung.** Folgen: (1) jede NEUE Datei
bekommt von Anfang an eine Umlenkung des Standardpfads (`*_TMP_DIR`), nicht erst nach dem ersten Vorfall; (2) wenn eine Mutation, die vorher erkannt wurde, plötzlich «nicht erkannt» meldet,
zuerst nach verschmutzten echten Dateien suchen (`ls -la` auf die Standardpfade), dann am Test zweifeln; (3) Mutationen an Bibliotheksdateien brauchen eine Kopie des Lib-Ordners (Dateien einzeln
verlinken, nur die mutierte als Kopie) — sonst bleibt der Schutz in der Lib ungeprüft.

## Fehlerbehandlung ist keine Weisse Liste; Schutzschichten einzeln beweisen (06.12.2026, Groq-Gegenlesung)

- **«Erkannte Fehler zählen» lässt jeden künftigen Fehler still durch.** `groq_text.mjs` zählte nur 429-Tageslimit und 401/403/404/5xx als Ausfall; ein «400 organization_restricted» setzte nie einen Merker, und die Importer zahlten weiter
  CJ-Punkte für Produkte ohne Text. Richtig: **alles ausser Erfolg und bekanntem Limit ist ein Fehler**, und Unbekanntes wird erst durch WIEDERHOLUNG (Folgezähler je Schlüssel, Erfolg setzt zurück) zur Dauerstörung.
- **Eine Sperre/Frist wird VOR jedem Versuch geprüft**, nicht am Ende der Schleife: ein `continue` umging die Frist, der Test mit abgestelltem `unlinkSync` fand die Endlosschleife.
- **Redundante Schutzschichten (Zufallsname UND exklusives Anlegen) verstecken sich gegenseitig vor der Mutationsprobe.** Jede einzeln testbar machen (Zufallszahl festnageln) und prüfen, WAS die Funktion leisten soll
  (der Eintrag steht in der Datei), nicht nur ihren Rückgabewert.
- **Ein Mutations-Läufer zählt Absturz und Hänger als «erkannt» — aber nur, wenn die Mutante kompiliert (`--check` zuerst), und er verändert nur den Code VOR seiner eigenen Liste.**
- **Test-Hermetik gilt für jede Datei, die ein Modul beim LADEN liest** (Konten-Karte) — auch in den Fällen «ohne Umlenkung»; fs-Aufzeichnungen müssen die umgelenkte Datei durchlassen.
- **Eine Ampel, die nie wieder fragt, bleibt grün** (Schlüssel mit bekanntem Konto wurde nie neu geprüft): sie misst täglich neu, was sie behauptet.

## Ein Sicherheitsnetz ist erst eines, wenn sein Trockenlauf gegen den echten Stand gelesen wurde (06.12.2026)

`apply.mjs` fürs neue Titelbild hatte Rückweg und Selbsttest — und der Rückweg spielte trotzdem fünf Dateien zurück, die das Einspielen nie angefasst hatte
(fremde Änderungen daran wären still verloren gegangen). Gezeigt hat es erst der Trockenlauf `ZURUECK=1` gegen den Live-Stand: Zeile für Zeile lesen.
Dasselbe für Entwürfe: der eigene Prüfrahmen findet Verdeckung und Überlauf, nicht aber, was der echte Renderer macht (geschütztes Leerzeichen als «fl»,
fehlender Abstand) — vor LIVE einmal im echten Renderer ansehen.

## Werkzeug-Hinweise für dieses Repo

- Node ist `/opt/node22/bin/node` (v22).
- Playwright ist **nicht** vorinstalliert: `npm i playwright --no-save`, und der Browser braucht
  `executablePath` auf `/opt/pw-browsers/chromium-1194/chrome-linux/chrome`. **Nie**
  `playwright install` aufrufen.
- Seiten in **Bildschirmhöhen** ansehen (`tools/seiten_blick.mjs`), nicht als 21 000-px-Bild.
- Messgeräte gehören nach `tools/`, Berichte nach `reports/`.
