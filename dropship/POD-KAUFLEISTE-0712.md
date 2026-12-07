# Selbstgestalten-Seiten: klebende Kaufleiste am Handy (07.12.2026, Marke `LX-KAUFLEISTE-POD-0712`)

**In drei Zeilen:** Auf den Selbstgestalten-Seiten stand am Handy weder Preis noch Kaufknopf im ersten Bildschirm. Seit 07.12.2026 21:13 UTC klebt dort unten eine Leiste mit Preis
und «Jetzt gestalten» (springt zum Gestalter, legt nichts in den Warenkorb). Zwei unabhängige Prüfer: bestanden, Rückbau nicht empfohlen; der tägliche Wächter
`POD-KAUFLEISTE` (`tools/pod_kaufleiste_wache.mjs`) hält es fest.

## Befund (vorher, gemessen 07.12.2026 ~20:3x UTC mit `tools/kaufleiste_pruefen.mjs`, Handy 390 × 844)

| Seite | klebende Leiste | Kaufknopf-Block liegt bei |
|---|---|---|
| `/products/shirt-zum-selbstgestalten` (Rang 7 der Landeseiten) | keine (`stuck=keine-leiste`) | 1623 px |
| `/products/tasse-zum-selbstgestalten` | keine | 1406 px |
| `/products/unisex-hoodie-selbst-gestalten` | keine | 1695 px |
| `/products/spiral-notizbuch-selbst-gestalten` | keine | 1218 px |

Im ersten Bildschirm (844 px) standen weder Preis noch Knopf. Gegenprobe: normale Produktseiten (`/products/schwarzer-langmantel-mit-fellkragen-602100`,
`/products/vintage-cap-heritage-washed-bestickt-unisex`) haben die Leiste (`stuck=true`).

## Ursache

`blocks/buy-buttons.liquid` (Live 577 Zeilen, zuletzt geändert 03.12.) rendert für Produkte mit eigenem Gestalter (Variable `lspod_designzwang == '1'`, aus
`snippets/lspod-designzwang.liquid`) im Zweig `{% if lspod_designzwang == '1' %}` nur den Link «Zuerst dein Design gestalten» (`href="#lspod-start"`, der Klick-Handler im selben
Zweig springt zum Gestalter) statt des add-to-cart-Blocks, in dem die klebende Leiste steckt. Die Theme-Leiste fehlt dort absichtlich: sie wäre ein zweiter Kaufknopf OHNE Design.

## Änderung

- **Datei:** `blocks/buy-buttons.liquid` im Live-Theme `gid://shopify/OnlineStoreTheme/214565814663` (Rolle MAIN), geändert 07.12.2026 21:13:15 UTC.
- **Eine Einfügung** (135 Zeilen, Zeilen 282–416) = `dropship/pod-kaufleiste-0712/block.liquid`, im then-Zweig von `lspod_designzwang == '1'` direkt hinter dem Designzwang-Link.
  Alles andere in der Datei ist byte-gleich zur Sicherung.
- **Was der Block tut:** `<div class="lspod-leiste">` mit Preis links («ab …», solange die Variante offen ist) und «🎨 Jetzt gestalten» rechts (Link auf `#lspod-start`; DE/FR/EN-Text),
  CSS nur bis 749 px (fixed unten, `z-index` 4: über den Merken-Knöpfen 3, unter dem Hilfe-Knopf 5; rechts 66 px frei für diesen). Das Skript blendet die Leiste aus, solange der
  Gestalter oder die Fusszeile im Bild sind (sie verdeckt dessen Warenkorb-Knopf nie), setzt sie über den Cookie-Banner und hält den Preis bei Variantenwechsel aktuell. **Kein
  Warenkorb-Knopf**, keine Netzwerkaufrufe, nicht bei gesperrter Personalisierung (`data-lspod-blocked`), nicht ausserhalb der Produktseite.
- **Werkzeuge** in `dropship/pod-kaufleiste-0712/`: `apply.mjs` (Trockenlauf Vorgabe · `LIVE=1` Sicherung → Schreiben → Rücklesen, sonst Rückstellung · `ZURUECK=1` · `--selbsttest`),
  `block.liquid`, `pruefen_live.mjs` (Einmalprüfung im echten Browser), `sicherung/buy-buttons.liquid.vor-0712` (+ `.sha256`), `seiten.txt` (Adressen des Wächters),
  `mutation_wache.mjs` (Mutationsprobe des Wächters).

## Prüfung (nachher) — zwei unabhängige Prüfer, 07.12.2026 21:2x–22:06 UTC

Beide Urteile: **bestanden**, `zurückrollen_empfohlen: false`. Zahlen stehen so in den Prüfberichten; «Layout» = Prüfer Layout (echter Browser, Handy), «QA» = Prüfer QA (Liquid, Auslieferung, Editor).

| Messung | vorher | nachher | Prüfer |
|---|---|---|---|
| Ausgeliefert wird der neue Stand (keine Altkopie) | – | 4 Gestalter-Seiten je 1 Leistenblock, Marke dreimal im HTML; 2 normale Seiten 0. Live-Datei per Admin-API gelesen: Unterschied zur Sicherung genau EINE Einfügung (135 Zeilen, 282–416), identisch mit `block.liquid` (Zeilenzahl: Layout 712, QA 711 — dieselbe Datei, einmal mit der leeren Schlusszeile gezählt, einmal wie `wc -l`; die Sicherung hat entsprechend 577 bzw. 576, nachgerechnet; beide +135). QA: `cf-cache-status` DYNAMIC, `cache-control` private max-age=0, `server-timing` theme=214565814663 | Layout, QA |
| Leiste beim Laden sichtbar, im Bild, unten bündig (4 Seiten, Handy 390 × 844 mit Touch) | keine Leiste; Kaufknopf-Block bei 1623 / 1406 / 1695 / 1218 px | schon beim ersten Messpunkt (DOMContentLoaded, ~1.7 s) bis 8 s stabil: `display` flex, visible, opacity 1, fixed, z-index 4, **y 787..844 (57 px hoch)**, bottom 0, Knopf **168 × 44 px** «Jetzt gestalten»; alle 24 Prüfpunkte auf dem Knopf treffen den Knopf; `scrollWidth` 390 | Layout |
| Preis der Leiste = Seitenpreis | – | Shirt «ab CHF 27.90» = 27.90 · Tasse «ab 22.90» = 22.90 · Hoodie «ab 39.90» = 39.90 · Notizbuch «CHF 28.90» = 28.90. Variantenwahl mit echtem Tippen: Shirt 15/15, Hoodie 13/13 (7 Preisstufen 39.90–79.90), Tasse 2/2, Direktlinks `?variant=` 4/4; Leiste = Seite = Shopify-Preisliste, das «ab» verschwindet nach der Wahl | Layout |
| Tippen auf «Jetzt gestalten» springt zum Gestalter | – | echter Touch-Tap: `#lspod-start` landet bei 99.7–100.4 px (Kopfzeile unten 59 px), erstes Bedienelement bei 153–155 bis 197–199 px im Bild, Hash `#lspod-start`, Leiste danach versteckt; Direktaufruf mit `#lspod-start`: Leiste versteckt, nach Hochscrollen wieder da | Layout |
| Leiste weg, solange Gestalter oder Fusszeile im Bild sind (Sweep) | – | 60–68 Scrollpositionen je Seite inkl. Grenzen (±1/3/40 px): 0 Fälle «Gestalter/Fusszeile im Bild und Leiste sichtbar», 0 Fälle «weder noch und Leiste fehlt», 0 verdeckte Gestalter-Bedienelemente; Shirt sichtbar bei scrollY 0–1980 und 3919–6554. Menü, Warenkorb-Schublade, Suche, Bildzoom blenden sie aus | Layout |
| Überdeckung fester Elemente am unteren Rand | – | Hilfe-Knopf `#luxas` x 332–380, y 779–830: 8 px links neben dem Leistenknopf, Knopf und Preis frei. Sprechblase unten 767 / Hilfefenster unten 766 (Leiste ab 787): 20 px frei. Cookie-Banner (z 99999, kommt nach dem ersten Scrollen, y 798–844): Leiste steigt auf 741..798, Überlappung 0; nach «Alle akzeptieren» / «Nur notwendige» zurück auf 787..844. Warenkorb-Hinweis `#lx-ww` 67 px über der Leiste | Layout |
| Desktop 1440 × 900, Umschaltpunkt | – | Leiste `display: none`, Rechteck 0, `scrollWidth` 1440. DOM-A/B (8162 Elemente, Rauschen abgezogen): ausser dem Block ändert sich kein Element; Seitenhöhe 6471 = 6471, am Handy 7698 = 7698. 749 px: Leiste an, 750 / 768 / 1024 px: aus | Layout |
| Querscrollen am Handy | – | `scrollWidth` 390 in allen Messungen (16 Gestalter-Seiten mit Leiste, alle Zustände); 320 / 340 / 360 / 375 / 412 px: `scrollWidth` = Fensterbreite, Preis und Knopf überlappen nicht | Layout |
| Gegenprobe normale Produktseiten | `stuck=true` | Langmantel und Cap: `data-stuck=true`, Theme-Leiste 776..844 (68 px), 0 `.lspod-leiste`; `tools/kaufleiste_pruefen.mjs` 2/2; 12 weitere normale Produkte per HTML: 0 Leisten. Von 19 Produkten der Kollektion «Selbst gestalten» tragen 16 genau eine Leiste, die 3 gesperrten (Magnet, Bügeltransfer, Dad-Cap, `data-lspod-blocked`) keine | Layout |
| Layoutsprung (CLS), Selbstgestalten-Seiten am Handy | 0 (dasselbe HTML mit herausgeschnittenem Block: Shirt 3/3, Tasse 2/2, Hoodie 2/2, Notizbuch 1/1 Läufe) | 0 beim reinen Laden und mit gesetzter Cookie-Zustimmung; **0.0061** beim ersten Besuch, sobald nach dem ersten Scrollen der Banner kommt (8/8 Läufe gleich), Grenze 0.1 | Layout |
| **Editor (heilige Kuh)** `automation/pod_editor_qa.mjs` | – | 15 Editor-Produkte (14 mit V6), **0 Befunde**, Exit 0, zwei Läufe (21:22 und 21:46 UTC) gleich. Rauchtest Shirt nach dem Sprung über die Leiste: Bühne 356 × 417 sichtbar, Reiter Bearbeiten/Vorschau schalten um, Gestalter-Bilder vorher/nachher identisch, 0 Seitenfehler | Layout, QA |
| Live-Datei gegen Sicherung | 576 Zeilen, 23632 Bytes | 711 Zeilen, 33689 Bytes (genau +135 Zeilen, +10057 Bytes = Länge von `block.liquid`); `diff`: ein Hunk `281a282,416` (135 hinzugefügt, 0 gelöscht, 0 geändert); Sicherungs-sha256 `dae2a1e0…` passt; Live ohne die 135 Zeilen = Sicherung | QA |
| Liquid-Klammern, Block genau einmal | 44 geöffnet / 44 geschlossen | 49 / 49, 0 Fehler; `apply.mjs --selbsttest` 19 von 19; Start-, Schluss- und HTML-Marke je genau 1× (die wörtliche Zeichenfolge steht 5×, weil der Block sie in eigenen Kommentaren trägt); eingefügt im then-Zweig von `lspod_designzwang == '1'` (das `else` erst in Zeile 454) | QA |
| Ausgelieferte Seiten auf Liquid-Fehler | – | 464 aktive Produkte mit Tag `printful_personalized_product`, je DE und FR = **928 Seiten, alle HTTP 200, 0× «Liquid error»**. 34 Seiten mit Designzwang-Link (17 Produkte): 30 mit genau 1 Leiste (15 Produkte), 4 ohne (die gesperrten `dad-cap-selbst-gestalten` und `magnet-zum-selbstgestalten`); Leiste ohne Designzwang 0, doppelte Leiste 0, Leiste auf gesperrter Seite 0 | QA |
| Sprachen | – | DE «ab CHF 27.90» + «Jetzt gestalten» (alle 15 Editor-Produkte); FR «dès CHF 27.90» + «Personnaliser», kein deutscher Rest. EN/IT sind im Shop unveröffentlicht (`/en/…` HTTP 404, hreflang nur de und fr) | QA |
| Bedienbarkeit | – | Tippfläche 167.8 × 44 (DE), 159.1 × 44 (FR); bei 320 px 147.3 × 44 und 139.3 × 44; Kontrast Knopftext 13.07 : 1, Preis 7.3 : 1; **«ab»/«dès» 3.5 : 1** (unter 4.5 : 1, s. «Offen») | QA |
| Rückweg-Trockenlauf `ZURUECK=1` | – | Exit 0, «TROCKENLAUF: nichts geschrieben»; würde 135 Zeilen / 10050 Zeichen entfernen; Soll-sha256 `dae2a1e0…` = Sicherung (byte-gleich); «ausserhalb des Blocks unverändert: ja» | QA |

## Rückweg

```
ZURUECK=1 node dropship/pod-kaufleiste-0712/apply.mjs            # Trockenlauf: Diff und Prüfsummen lesen, schreibt nichts
ZURUECK=1 LIVE=1 node dropship/pod-kaufleiste-0712/apply.mjs     # spielt die Sicherung ein und liest zurück
```

Hat sich die Datei seither anderweitig geändert, entfernt `apply.mjs` nur den Block (`SICHERUNG_ERZWINGEN=1` spielt trotzdem die ganze Sicherung ein, spätere Fremdänderungen gehen dann
verloren). Von Hand: den Block von `LX-KAUFLEISTE-POD-0712` (Kommentar vor `{%- if template.name == 'product' -%}`) bis zur Schlussmarke `/LX-KAUFLEISTE-POD-0712` löschen. Der Gestalter selbst
wird nicht angefasst. **Danach den Wächter mit zurücknehmen** (`git revert` des Commits, der `tools/pod_kaufleiste_wache.mjs` anlegt: Eintrag, Tests, Werkzeug, Liste und Treiber gehen zusammen),
sonst meldet er täglich «Leiste fehlt».

## Wächter «POD-KAUFLEISTE» (07.12.2026, Folgeaufgabe 4)

**Warum:** `tools/kaufleiste_pruefen.mjs` und `automation/handy_kaufknopf_pruefen.mjs` messen nur die Theme-Leiste `.sticky-add-to-cart__bar` und melden für diese vier Seiten weiter
`keine-leiste` / `KAUFLEISTE 0/4` — das war nie der Nachweis für die neue Leiste (und keines der beiden hat einen Aufrufer im Aufseher, gemessen: kein Dauer-Alarm). Ohne eigenes Gerät könnte ein
Theme-Update den Block still überschreiben, und niemand sähe es.

| Teil | Wo | Was |
|---|---|---|
| Messgerät | `tools/pod_kaufleiste_wache.mjs` | öffnet die Adressen aus `dropship/pod-kaufleiste-0712/seiten.txt` (eine je Zeile, `#` = Kommentar) im echten Browser (Handy 390 × 844, Touch, frischer Kontext, 10 s Abstand, Zeitbudget 420 s) und meldet je Seite `SICHTBAR` / `NICHT` mit Grund |
| Was «SICHTBAR» heisst | genau 1 `.lspod-leiste`; sichtbar (display, visibility, wirksame Deckkraft inkl. Vorfahren) und zu ≥ 98 % im Bild; Preis mit Zahl > 0; Knopf mit Text, ≥ 60 × 36 px, `href="#lspod-start"` mit vorhandenem Sprungziel, Mittelpunkt trifft den Knopf. Zwei Messungen hintereinander (bis 9 s) |
| Gegenprobe | dasselbe Werkzeug | eine normale Produktseite (die erste klappende aus `GEGENPROBEN`): Theme-Leiste `data-stuck="true"` UND keine `.lspod-leiste`. Eine `.lspod-leiste` auf einer normalen Seite ist sofort ein Befund |
| Eichprobe | im Werkzeug, vor jeder Messung | 4 künstliche Leisten-Seiten (im Bild / keine / `display:none` / ausserhalb) und 2 normale durch DIESELBE Messung; schlägt eine falsch aus: «Messgerät defekt», keine Seite wird bewertet |
| Tagesprüfung | `tools/taegliche_pruefungen.py`, Eintrag `POD-KAUFLEISTE` (Art `wache`) | läuft mit dem Tagesblock des Aufsehers (`fixer_keepalive.sh`, einmal je 24 h, **kein Neustart des Aufsehers nötig**: das Skript wird jedes Mal frisch gestartet; das Log vom 07.12. ist von 06:14 UTC, der erste Lauf mit dem neuen Eintrag also frühestens am 08.12. danach). ✅ im Log, ⚠️-Zeile im Aufseher bei Befund, Absturz, Zeitüberschreitung oder «unklar» |
| Ausstieg | | 0 = alles stimmt · 1 = Befund oder unklar (letzte Zeile `⚠️ POD-KAUFLEISTE: …`) · 2 = falscher Aufruf. Nicht messbar (HTTP 429/403/5xx, Zeitüberschreitung, Seite weg, Budget leer) ist «unklar» = ⚠️, nie sauber |

**Befehle** (Node `/opt/node22/bin/node`):

```
node tools/pod_kaufleiste_wache.mjs                                   # Live-Prüfung der Liste (≈ 45 s)
node tools/pod_kaufleiste_wache.mjs /products/<handle> …              # nur diese Seiten
node tools/pod_kaufleiste_wache.mjs --selbsttest                      # künstliche Seiten + Ende-zu-Ende gegen lokalen Server, kein Internet (≈ 15 s)
node dropship/pod-kaufleiste-0712/mutation_wache.mjs                  # Mutationsprobe: 39 Mutanten an Kopien in einem anderen Pfad (≈ 5 min)
python3 tools/taegliche_pruefungen.py --selbsttest | --mutation       # Auswertung «wache», Kreuzprobe mit dem echten Erzeuger (--formatprobe)
```

**Eine Meldung lesen**

| Meldung | Heisst | Tun |
|---|---|---|
| `…: Leiste fehlt (Marke fehlt: Rückbau oder alter Zwischenspeicher?)` | der Block fehlt im ausgelieferten HTML | zuerst `blocks/buy-buttons.liquid` live lesen (Marke `LX-KAUFLEISTE-POD-0712` da?) oder die Seite mit `?preview_theme_id=<MAIN>` / WebFetch ansehen: unsere IP bekommt teils eine ältere Kopie. Marke wirklich weg (Theme-Update?) → `apply.mjs` (Trockenlauf, dann `LIVE=1`) |
| `…: Leiste fehlt (Marke da, Leiste nicht)` | der Block steht im HTML, rendert aber keine Leiste | Theme-Änderung am Zweig `lspod_designzwang`; Block und Umgebung lesen |
| `…: Leiste fehlt (gesperrt, data-lspod-blocked …)` | Personalisierung gesperrt: Absicht | Adresse aus `seiten.txt` streichen |
| `nicht im Bild …` / `display:none` / `visibility:…` / `opacity:…` / `Vorfahr ausgeblendet` | die Leiste steht, ist aber weg oder verschoben | CSS-/Skript-Änderung (`data-lspod-aus` hängt am Seitenanfang?) |
| `Preis fehlt` / `Preis 0` / `Knopf fehlt` / `Knopf ohne Text` / `springt nicht zum Gestalter` / `Sprungziel … fehlt` | Inhalt der Leiste kaputt (die Klassen `.lspod-leiste__betrag` und `.lspod-leiste__button` stammen aus `block.liquid`: wer sie umbenennt, zieht das Werkzeug mit) | Block lesen |
| `Knopf verdeckt oder nicht antippbar (oben liegt …)` | ein anderes festes Element liegt über dem Knopf | das genannte Element suchen (Hilfe-Knopf `#luxas` darf nur die rechten 66 px nehmen) |
| `unklar — HTTP 429 …` / `Abruf misslungen` / `Zeitbudget` | nicht gemessen | am nächsten Tag wieder; hält es an, Ursache klären (nie als sauber lesen) |
| `…: HTTP 404 — Seite nicht mehr da` | Produkt gelöscht oder umbenannt | Adresse in `seiten.txt` nachziehen |
| `Gegenprobe: …` | die normale Seite zeigt keine klebende Theme-Leiste, oder die `.lspod-leiste` ist auf normale Seiten durchgeschlagen | zuerst die Seiten der Liste `GEGENPROBEN` prüfen (404?), dann das Theme |
| `Messgerät defekt (Eichprobe: …)` | Browser oder Messfunktion liefert auf künstlichen Seiten Falsches | `--selbsttest` ausführen; keine Seite wurde bewertet |

**Ersterfolg am Live-Shop (07.12.2026 22:24 UTC, 43 s, Exit 0, eigene Messung dieses Wächters):** Eichprobe ok (6 künstliche Seiten); Shirt, Tasse, Hoodie, Notizbuch je `SICHTBAR`, Leiste y 787..844,
Preise CHF 27.90 / 22.90 / 39.90 / 28.90, Knopf 168 × 44 px, Marke im HTML; Gegenprobe Langmantel: Theme-Leiste `stuck=true`, keine `.lspod-leiste`. **Gegenprobe am echten Shop (22:25 UTC, Exit 1):**
`/products/magnet-zum-selbstgestalten` (gesperrt) und die normale Langmantel-Seite als «Selbstgestalten-Seite» angegeben melden beide `NICHT … Leiste fehlt`, die erste mit dem Zusatz «gesperrt,
data-lspod-blocked»; die Gegenprobe selbst bleibt ok.
**Über den echten Startweg der Tagesprüfungen** (`_start()` + `bewerte()` aus `tools/taegliche_pruefungen.py`, nur dieser Eintrag, 22:36 UTC, Exit 0, 43 s): `✅ POD-KAUFLEISTE: 4 von 4 Selbstgestalten-Seiten mit Leiste im Bild (Preis + Knopf), Gegenprobe ok (schwarzer-langmantel-mit-fellkragen-602100: Theme-Leiste stuck=true, keine .lspod-leiste)`. Die Umgebung des Aufsehers trägt dieselben Proxy-Variablen wie diese Sitzung (nur Namen geprüft).

**Tests (alle ohne Netz, schreiben nichts im Repo):**
- `node tools/pod_kaufleiste_wache.mjs --selbsttest` — **116 Prüfungen, alle grün** (reine Funktionen · 25 Leisten-Seiten · 5 Normalseiten · 15 Ende-zu-Ende-Szenarien gegen einen lokalen Server: alles gut, Seite ohne Leiste, 404, 429 bleibt, 429 nur einmal, Umleitung, gesperrte Seite, Ausweichseite der Gegenprobe, durchgeschlagene Leiste, keine Gegenprobe, leere Liste, Zeitbudget leer, blindes / taubes Gerät, blinde Gegenprobe)
- derselbe Selbsttest an einer **Kopie in einem anderen Pfad** (samt `browser.mjs`, Arbeitsverzeichnis `/`): **116 Prüfungen grün**, Exit 0 (die Kopie ist nur `pod_kaufleiste_wache.mjs` + `browser.mjs` in einem Wegwerf-Ordner; die Prüfung der echten `seiten.txt` entfällt dort, weil sie fehlt, und sagt das)
- Mutationsprobe `mutation_wache.mjs`: **39 von 39 Mutanten erkannt** (je eine Schutzbedingung ausgebaut: display/visibility/Deckkraft/Vorfahr, Bildanteil und seine Schwelle, Preis leer/0, Knopf fehlt/zu klein/ohne Text/falsches oder fehlendes Sprungziel/verdeckt, doppelte Leiste, «keine Leiste = sichtbar», Normalseiten-Bedingungen, Schlusszeile und Ausstiegscode, Eichprobe, Gegenprobe, 404, zweiter Versuch, Zeitbudget, Stabilität über zwei Messungen, Adressliste, Aufruf), die unveränderte Kopie an anderem Pfad zuerst grün; ≈ 5 min
- `python3 tools/taegliche_pruefungen.py --selbsttest` — **105 Prüfungen** und Mutationsprobe **31 von 31** (vorher 79 Prüfungen und 19 Mutanten; ein Mutant — «Meldung nimmt die letzte statt der ersten ⚠️-Zeile» — überlebte zuerst und bekam seinen Test): Art `wache` mit allen Schutzbedingungen einzeln, Kreuzprobe mit dem echten Erzeuger
  (`--formatprobe`: ändert jemand dort das Präfix oder den Ausstiegscode, schlägt es hier an), Zeitgrenze, Umgebung.

**Grenzen:** nur Chromium mit Handy-Emulation (kein WebKit/Firefox, keine echten iOS-/Android-Geräte, keine Safari-Werkzeugleiste, kein TikTok-In-App-Browser); EN/IT sind unveröffentlicht
(nicht messbar); der Wächter misst den Zustand beim Laden und beim Stehenbleiben, er tippt nichts an (der Sprung wird als Ziel `#lspod-start` + `href` geprüft, nicht ausgeführt); die Zahl der Gestalter-Seiten
in `seiten.txt` (4) ist von Hand gepflegt: kommt ein weiteres Produkt mit Gestalter dazu, die Adresse eintragen.

## Offen (Reste aus den Prüfberichten, nichts davon blockiert)

1. **(mittel) Preis weicht im Ausgangszustand auf 3 von 16 Gestalter-Seiten sichtbar ab:** Samsung-Hülle Seite CHF 29.90 / Leiste «ab CHF 23.90»; iPhone-Hülle 33.90 / «ab 23.90»; Poster 27.90 / «ab 25.90».
   Formal richtig (mit «ab» beschriftet, Mindestpreis aller Varianten), aber der Seitenpreis zeigt die vorgewählte erste Variante. Auf den vier geprüften Seiten ist die erste Variante die günstigste: dort kein Unterschied;
   nach der Variantenwahl stimmen Seite und Leiste überall. Vorschlag des Prüfers: bei solchen Produkten den Preis der vorgewählten Variante zeigen (ohne «ab») oder das «ab» auch im Seitenpreis tragen.
2. **(niedrig) Layoutsprung 0.0061 nur beim Erstbesuch**, sobald nach dem ersten Scrollen der Cookie-Banner kommt: die Leiste gleitet über eine `bottom`-Animation (0.2 s, Layout-Eigenschaft) nach oben und überdeckt den Banner-Rand
   kurz (bis ca. 10600 px², rund 0.2 s). Vermeidbar, wenn die Anhebung per `transform` statt `bottom` animiert wird.
3. **(niedrig) Kontrast «ab»/«dès» 3.5 : 1** (11 px, `opacity` 0.7) unter 4.5 : 1; `.lspod-leiste__ab { opacity: 0.85 }` ergibt rund 4.9 : 1 (der Preis daneben hat 7.3 : 1).
4. **(niedrig) `tools/kaufleiste_pruefen.mjs` und `automation/handy_kaufknopf_pruefen.mjs` kennen die neue Leiste nicht** (suchen nur `.sticky-add-to-cart__bar`): wer sie auf diese vier Seiten richtet, liest fälschlich «kaputt».
   Für Selbstgestalten-Seiten gilt `tools/pod_kaufleiste_wache.mjs`; ein Hinweis im Kopf der beiden Dateien wäre sinnvoll (hier nicht geändert: ausserhalb des Auftrags).
5. **(niedrig) Italienisch und Englisch sind unveröffentlicht** (`/en/` 404, hreflang nur de und fr): der englische Knopftext war nicht messbar; würde Italienisch veröffentlicht, zeigt die Leiste deutschen Text (else-Zweig,
   wie der bestehende Designzwang-Link): dann ein `elsif` für `it` ergänzen. Der Prüfer Layout nennt zusätzlich, `/en` und `/fr` hätten bei seinen Abrufen die deutsche Seite geliefert; der Prüfer QA hat Französisch dagegen gemessen
   («dès CHF 27.90» + «Personnaliser») — der Unterschied ist nicht aufgeklärt (QA: WebFetch kappt die französische Seite vor der Leiste, das Roh-HTML gilt).
6. **Prüfmethodik (Hinweis):** ein echter Shopify-Liquid-Parser liess sich nicht installieren (npm-Installation vom Berechtigungsfilter verweigert, nicht umgangen); Ersatz waren zwei unabhängige Klammerprüfungen, der `apply.mjs`-Selbsttest
   und die Shopify-Engine selbst (928 Seiten ohne Liquid-Fehler). Die Zählung «16 von 19 Produkten der Kollektion» (Layout) und «15 Produkte, 30 Seiten» (QA, Tag `printful_personalized_product`) nehmen verschiedene Grundmengen
   und sind nicht zusammengeführt.
