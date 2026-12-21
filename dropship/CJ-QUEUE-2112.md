# CJ-Suchliste 21.12.2026: 100 Begriffe angehängt

**Anlass:** Die Ampel meldete am 21.12. «⚠️ CJ-QUEUE: 0 offene Suchaufträge». Bis dahin waren 945 Suchbegriffe erledigt (`#done`) und 436 ohne Treffer geblieben (`#ohne-treffer`). Ohne offene Begriffe fällt der Queue-Runner auf den blinden Kategorie-Fill zurück.

**Getan:** Vier Finder (Saison, Nachfrage, Lücken, Trends) lieferten 150 Kandidaten. Davon sind **100 angehängt**, **20 zurückgestellt** (Saisonware, Einreihen ab 15.01. bzw. 01.02.) und **30 gestrichen**. 17 Begriffe sind umformuliert. Der Trockenlauf des Werkzeugs nahm 100 von 100 an, der Selbsttest ist grün (25 Prüfungen). Es wurde nichts committet.

## Zahlen vorher / nachher

| | vorher (21.12. 17:33 UTC) | nachher (21.12. ~17:45 UTC) |
|---|---|---|
| `--zeile` | ⚠️ 0 offene (949 erledigt) | **100 offene** (949 erledigt) |
| Zeilen in `automation/cj_search_queue.txt` | 1'466 | 1'567 (+1 Kopfzeile, +100 `search:`) |
| geänderte oder entfernte Zeilen | | 0 (`git diff … \| grep '^-'` leer, der alte Teil ist byte-gleich mit der Sicherung) |

Die «949 erledigt» der Ampel zählen alle `#done`-Zeilen, darunter 4 alte ohne `search:`. Suchbegriffe sind es 945.

## Warum kurze Begriffe

- **Ganze Datei, nach Wortzahl** (`#done` gegen `#done` + `#ohne-treffer`): 2 Wörter 80 % (81/101), 3 Wörter 77 % (516/669), 4 Wörter 57 % (285/498), 5 Wörter 55 % (51/93).
- **Seit 01.12., nach Kernwörtern** (ohne Füllwörter wie set/women/for): 2 → 12 % (9/75), 3 → 51 % (150/294), 4 → 16 % (33/208). Die Finder massen in den Runner-Logs seit dem Relevanz-Tor (13.10.) dasselbe Bild: 13 %, 51 % und 17 %.
- **Grund:** CJ liefert die 50 neuesten Artikel, deren Name irgendein Suchwort trägt. Das Tor des Importers verlangt dann 2 von 3 Kernwörtern. Ein Flutwort wie set, for, gold, car oder bag füllt die 50 Plätze. Zwei Wörter klappen deshalb nur, wenn beide selten sind.
- **Darum hat jeder neue Begriff 2 oder 3 Wörter.** 60 tragen 3 Kernwörter, 40 tragen 2 seltene. Es gibt keinen mit 4 oder mehr Wörtern.

## Je Finder

| Finder | geliefert | angehängt | später | gestrichen | Prognose `#done` |
|---|---|---|---|---|---|
| Saison | 41 | 21 | 19 | 1 | 56 % |
| Nachfrage (Käufe, Warenkörbe, Shopsuche) | 40 | 32 | 1 | 7 | 38 % |
| Lücken (Kollektionen mit Besuchen, wenig Ware) | 32 | 17 | 0 | 15 | 74 % |
| Trends (Quellen = Behauptungen) | 37 | 29 | 0 | 7 | 32 % |
| Nachfrage + Trends gemeinsam (paw cleaner) | – | 1 | – | – | 4 % |
| **Summe** | **150** | **100** | **20** | **30** | **46 von 100** |

**Prognose:** Ein Schätzer bildet das Relevanz-Tor nach und zählt, wie viele von 11'410 CJ-Namen aus den Runner-Logs jeden Begriff bestehen würden. Die Rückprobe an den 535 Queue-Zeilen seit 01.12. ergab: Schätzwert 0 → 4 % `#done`, < 0.5 → 13 %, 0.5–1 → 48 %, 1–2 → 61 %, 2–5 → 87 %, ≥ 5 → 100 %. Für diese Runde folgen daraus **46 von 100**. Die 150 Kandidaten unverändert hätten ~45 % erreicht. Die Umformulierungen heben die Erwartung nur leicht (43.7 → 45.8 auf denselben 100 Plätzen). Sie dienen vor allem dazu, Fremdware abzuhalten.

## Je Kategorie (höchstens 12, grösste 9)

Für die Nachmessung gilt folgende Zuordnung: Kategorien mit «Lücke:» stammen vom Finder Lücken, «Trend …» von Trends. Valentinstag, Fasnacht Deko, Wintersport und Winter stammen von Saison, alle übrigen von Nachfrage.

| Kategorie | n | Begriffe |
|---|---|---|
| Valentinstag | 9 | valentine day bouquet, valentine heart garland, valentine heart balloon, valentine rose bear, eternal preserved rose, crochet rose bouquet, artificial rose petals, initial letter necklace, cufflinks tie bar |
| Trend Hobby | 8 | puzzle roll, scrapbook journal kit, chess board game, scratch art, miniature house kit, needle felting kit, yarn holder, brain teaser puzzle |
| Haustier | 6 | cat window hammock, cat radiator perch, cat wall shelf, litter mat, dog bathrobe towel, paw cleaner |
| Winter | 5 | fingerless wrist warmers, snow brush scraper, garden bird feeder, dog snow boots, trapper earflap hat |
| Fasnacht Deko | 4 | rainbow pennant bunting, honeycomb tissue lanterns, foil fringe curtain, rainbow tassel garland |
| Nagelstudio | 4 | polish display rack, dual nail forms, nail arm rest, nail dust collector |
| Wärme Winter | 4 | thermal shoe insoles, knitted cat beanie, knitted leg warmers, plush headband earmuffs |
| Trend Wohnen / Wellness / Ordnung | 4 / 4 / 4 | door tassel, vinyl record holder, magazine holder, sofa tray · hotel bathrobe, spa headband, hair towel wrap, sauna hat · sneaker laundry bag, piggy bank, digital organizer, dryer balls |
| Wintersport · Trend Haustier | 3 · 3 | ski bib pants, ski jumpsuit, snow hiking gaiters · dog seat hammock, cat playpen tent, dog treat pouch |
| je 2 | 10 | Bad: shower tablet holder, bathtub spa pillow · Giessformen: resin casting mold, resin coaster mold · Gothic: punk skull bracelet, punk skull ring · Reise: travel towel, underseat backpack · Fitness: weight lifting grips, kettlebell handle |
| je 1 (13 Nachfrage-, 2 Trend-Kategorien) | 15 | locket necklace, moon phase watch, kids quartz watch, softshell hiking pants, bootcut jeans, height increasing insoles, projector screen stand, action camera mount, curtain tiebacks, jellyfish smoke humidifier, controller headset stand, faraday signal pouch, stove gap cover, friendship bracelets (Trend Geschenk), rugby shirt (Trend Mode) |
| Lücke: (16 Kollektionen) | 17 | hoop earrings, clip earrings, letter ring, letter bracelet, cuban link, heating blanket, laundry hamper, heated seat, ski gloves, yoga jumpsuit, towel rack, trash can, dash cam, bomber jacket, choker necklace, playing cards, cat litter |

## Fristen (der Runner nimmt die nächste Frist zuerst, danach Prio 1–3)

31.12.: 4 (Fasnacht) · 09.01.: 3 (Wintersport) · 10.01.: 14 (Valentinstag, Winter-Lücken) · 15.01.: 4 (Januar-Vorsätze, Freundschaft) · 24.01.: 5 (Winter) · 31.01.: 6 (Wärme, Sauna, Katze Heizkörper) · ohne Frist: 64.
Der erste Batch sind die 4 Fasnacht-Begriffe. Die Erwartung ist niedrig: 35 Partydeko-Begriffe seit 06.12. brachten keine Partydeko, und 3 der 4 haben den Schätzwert 0.

## Gestrichen (30) und warum

- **Sperrklassen (5):**
  - castor liver wrap und castor thyroid wrap: Heilversprechen, Wickel mit Organbezug.
  - hand warmer: Treffer sind meist aufladbar (Powerbank). «hand warmer power bank» ist schon `#done`.
  - easter egg decorating: Eierfarben, also Lebensmittelkontakt möglich.
  - plush hot water bottle: elektrische Wärmebeutel mit Netzstecker oder Akku, die der Importer nicht filtert.
- **Gleichbedeutend, der kürzere oder der mit Frist bleibt (13):**
  - initial letter pendant, letter pendant und 26 letter necklace → initial letter necklace
  - initial letter ring → letter ring
  - heated throw → heating blanket
  - ear clips → clip earrings
  - cuban necklace → cuban link
  - laundry basket → laundry hamper
  - towel holder → towel rack
  - waste bin → trash can
  - muddy paw cleaner → paw cleaner
  - window bird feeder → garden bird feeder
  - dog bathrobe towel stand doppelt in der Liste.
- **Katalog schon ab 40 aktiv (5):**
  - hotel slippers: 207 Hausschuhe
  - bag charm: 125 Schlüsselanhänger, dazu Risiko Lizenzfiguren
  - wave projector lamp: 117 Projektor-Leuchten
  - solar stake und solar lamp: 50 Solarleuchten. Die Lücke dort liegt an der Kollektionsregel, nicht an fehlender Ware.
- **Fremdware im Tor (4):**
  - crucifix cross necklace: «cross» trifft «Cross-border».
  - heart ring: Bauchnabel-Piercing, Smart-Ring mit Blutdruck.
  - folding umbrella: Klappstühle mit Sonnenschirm.
  - clothes storage: Kleiderschränke.
- **Abgeleitet, ohne Beleg und mit Schätzwert 0 (3):** flip clock, moss rug, backgammon set (geht in «chess board game» auf).

## Umformuliert (17)

| neuer Begriff | ersetzt | Grund |
|---|---|---|
| chess board game | chess set | Flutwort «set» entfernt |
| spa headband | spa headband set | Flutwort «set» entfernt |
| sneaker laundry bag | shoe washing machine bag | 3 statt 4 Wörter |
| dog seat hammock | dog car seat cover | 3 statt 4 Wörter, Flutwort «car» entfernt |
| letter ring | 26 letter ring | Paar 26+ring = Baumring, Puzzle |
| letter bracelet | 26 letter bracelet | «26» traf Anhänger und Puzzle |
| cat window hammock | cat window seat | Paar cat+seat = Sofabezug; Katzenhängematten sind die verkaufte Ware |
| litter mat | litter trapping mat | Paar trapping+mat = Fussmatte |
| punk skull ring | gothic skull ring | Paar gothic+skull = Hoodie, Tanga |
| bootcut jeans | bootcut flared jeans | Paar flared+jeans = Damen-Schlaghosen |
| curtain tiebacks | curtain tieback holder | CJ-Name |
| locket necklace | openable locket necklace | sinngleich, kürzer |
| ski jumpsuit | kids ski jumpsuit | «kids» flutet die Suche, CJ nennt «Children's … Ski Jumpsuit» |
| miniature house kit | book nook | CJ kennt «nook» kaum, nennt die Ware «DIY Miniature House Model Kit» |
| dog treat pouch | treat pouch | «dog» schaltet das Zielgruppen-Tor ein |
| piggy bank | money saving box | Flutwort «box» entfernt |
| paw cleaner | Nachfrage und Trends zusammengelegt | Prio 1 |

## Später einreihen (20, nicht in der Queue)

Ein Fehlgriff sperrt den Wortlaut 120 Tage. Am 07.12. brachten 7 Oster- und 6 Gartenbegriffe kein Osterprodukt. Der Saison-Finder empfahl deshalb, Ostern ab Mitte Januar einzureihen und Frühling ab Februar.

- **Ab 15.01.:**
  - Ostern (Frist 21.02., Prio 2): easter bunny figurine, easter bunny carrot, easter bunny basket, easter egg chick, pastel easter eggs.
  - Frühling Balkon (Frist 08.02.): seedling tray greenhouse.
- **Ab 01.02.:**
  - Frühling Balkon (Frist 26.03., Prio 3): climbing lattice trellis, tomato cage stakes, balcony railing planter, watering can spout, windmill wind spinner, potato grow planter, insect hotel nesting, watering spikes globes.
  - Muttertag (Frist 04.04., Prio 3): mother carnation bouquet, crochet tulip bouquet, silk peony bouquet, mom letter bracelet, mother pearl necklace.
  - Familien-Look (Prio 1, Nachfrage): family matching outfits. Im Dezember wären die Treffer Weihnachts-Pyjamas, die erst nach Weihnachten ankämen.

Die Liste mit Gründen liegt in `/tmp/claude-0/-home-user-aban-news-landing/4b3d580f-be07-56cf-9e7e-eb1e2c56b229/scratchpad/cjqueue/spaeter_2112.json`, im Werkzeugformat mit dem Zusatzfeld `ab`. Der Ordner kann verschwinden, die Liste oben genügt für das Einreihen. Der Trockenlauf heute nahm 20 von 20 an.

## Beim Import beachten

- Nur 3 der 17 Lücken-Begriffe füllen ihre Kollektion von selbst: heating blanket, laundry hamper, towel rack. Bei den anderen 14 landet neue Ware erst mit sort-Tag oder einer Regel in `automation/sort_tags_regeln.json` in der Kollektion.
- **Sichten:**
  - door tassel: kann einen Wandbehang mit Quasten bringen.
  - vinyl record holder: kann eine Schallplatten-Uhr bringen.
  - garden bird feeder: kann ein Kamera-Futterhaus über CHF 80 bringen.
  - heating blanket: Modelle mit Akku sind möglich.
  - action camera mount: kann die Kamera selbst statt der Halterung bringen.
  - cat litter: kann Geruchsspray bringen.
- Die CJ-Tagespunkte sind seit 15:31 UTC leer (144'870 verbraucht). Der Runner arbeitet die Liste ab 00:00 UTC ab.

## Nachmessung am 28.12.

Trefferquote dieser Runde = `#done` / (`#done` + `#ohne-treffer`) der heute angehängten Zeilen. Offene Zeilen und `#ohne-ergebnis` werden getrennt genannt:

```
awk '/^# 2026-12-21 CJ-Queue 21\.12\./{p=1;next} /^# [0-9][0-9][0-9][0-9]-/{p=0} p' automation/cj_search_queue.txt \
  | sed -E 's/^(#done|#ohne-treffer|#ohne-ergebnis|search:).*/\1/' | sort | uniq -c
```

Heute: `100 search:`. Vergleich gegen die Prognose von 46 % und je Finder (Zuordnung siehe «Je Kategorie»). Liegt die Runde deutlich unter 46 %, taugt der Schätzer nicht als Filter für die nächste Runde. Liegt sie darüber, Begriffe künftig vorab mit dem Schätzer prüfen.
