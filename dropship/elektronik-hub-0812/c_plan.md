# C — Plan: Hub «Elektronik & Technik» dauerhaft unter die 5'000er-Filtergrenze (08.12.2026)

Stand der Rechnung: Export 2026-12-08T05:06:21Z (zweiter, unabhängiger Export 04:40 UTC mit denselben Kernzahlen), Regeln der 94 Kollektionen 2026-12-08T05:07:58Z, Storefront 2026-12-08T05:08:04Z. NUR gelesen und gerechnet: im Shop wurde nichts geschrieben (gelesen wurden zwei Bulk-Exporte, die Regeln der 94 Kollektionen, die Storefront-Menge des Hubs und die Live-Mitgliedschaft der Familien-Kinder). Alle Zahlen sind aus dem frischen Export SELBST gerechnet; `a_mitglieder.json` und `b_schreiber.json` wurden nur gegengelesen (alle Kernzahlen identisch). Maschinenlesbar: `c_plan.json` (Ausführungsdaten), `c_rechnung.json` (alle Zahlen). Skripte: Abschnitt 12.

## 0 Ergebnis in Kürze

**ausfuehren = ja.** Empfohlen ist **Option A «Smartwatch-Familie ausklammern»**:

- **Was:** die Hub-Regel von «ODER aus 13 Tag-Regeln» auf «UND» umbauen: `Tag = elektronik` UND NICHT (die 11 Bedingungen der Familie «Smartwatches & Wearables»: 5 Titel-Teilstrings, 6 Tags). Eine Schreib-Operation (`collectionUpdate`) und ein Einzel-Tag an einem Produkt.
- **Wirkung:** sichtbar **4'644 → 3'425** (−1'219); Waisen **0** im Teilbaum Elektronik und **0** im Hauptmenü; Kern-Kategorien **860 von 1'060** (81 %; die Familien-Bedingungen nehmen KEIN Kern-Produkt heraus); Tage bis 5'000: **6,0** (11 je Stunde, alle Neuen bleiben im Hub = strengste Lesart) · 7,6 (11 je Stunde, nur die 79 % Neuen, die bleiben) · 4,4 (15 je Stunde, alle bleiben) · 37,5 (Tempo der letzten 24 h) · 149 (7-Tage-Schnitt).
- **Warum A:** Im ODER-Modus geht es rechnerisch nur durch Streichen der Regel `elektronik` (sie allein hat 4'443 Mitglieder) → 966 Waisen. Waisenfrei sind nur Ausschlüsse, die genau die Regel eines Kindes verneinen (Menü-Familien). Erschöpfende Suche über alle 65'536 Teilmengen der 16 Familien: 292 erfüllen Reserve (≥ 5 Tage streng) und Kern; die EINZIGE einzelne Familie darunter ist «Smartwatches & Wearables» (11 Bedingungen); ohne sie braucht es mindestens 5 Familien (30+ Bedingungen, Kamera/Drohnen, Sicherheit, Strom, Smart Home …). Typ-/Tag-Schnitte erzeugen Waisen (Tabelle Abschnitt 3).
- **Dauerhaft:** kein Tages-Schreiber überschreibt die Hub-Regel (selbst nachgesucht: Arbeitsbaum + origin/main); Rückweg gesichert; Wächter bekommen Schwellen ℹ️ 4'000 / ⚠️ 4'300 (statt erst 4'800) und eine Spiegel-Prüfung der 11 Bedingungen gegen die Familien-Kinder; Leiter mit Stufen 2–5 (je waisenfrei, rechnerisch vorbereitet); Folgeaufgabe: tägliche Kategorisierung neuer Elektronik (F1).
- **Entscheid «klassische Uhren» (22.10., delegiert):** bleiben im Hub (Begründung 3.1). **Regel `elektronik` entfernen oder einengen:** verworfen (Zahlen 3.2).
- **Betreiber:** nichts zu tun (alle offenen Entscheide sind am 07.12. an die Sitzung delegiert; kein Login, kein Klick, keine Zahlung, kein Kundenkontakt).

## 1 Ausgangslage (eigene Messung und Neuberechnung)

| Grösse | Wert | Bemerkung |
|---|---|---|
| Produkte im Export | 92'719 (aktiv 59'353, Entwurf 33'205, archiviert 161) | sichtbar = aktiv und im Onlineshop veröffentlicht: 59'353 |
| Hub sichtbar | **4'644** | berechnet = Storefront-Paging 4'644 (Mengendifferenz 0/0) = Admin-Zähler 4'644 |
| Hub alle Status | 6'418 (4'644 aktiv + 1'774 Entwurf) | die Seite zeigt ihre Filter bei 6'418 → für die 5'000er-Grenze zählen nur sichtbare Produkte |
| Wächter-Zahl `--messen` | 4'688 | «Auf Lager» + «Nicht vorrätig»: 44 Produkte mit teils ausverkauften Varianten stehen in beiden (Messung A 04:11 UTC); Kundensicht = verschiedene Produkte = 4'644 |
| Regel | ODER, 13× «Tag gleich»: `elektronik` + 12 `sort-…` | `elektronik`: 4'443 Mitglieder (95,7 %), davon 3'584 NUR darüber; die 12 sort-Regeln liefern 201 Mitglieder ohne `elektronik` |
| ohne Kind | 972 von 4'644 | in keiner der 93 Kind-Kollektionen des Teilbaums (04:40: 979 — die Tag-Vergabe der Anschluss-Seiten läuft gerade) |
| Typen im Hub | Elektronik 2'229 · Gadget 1'270 · Uhren 968 · Gaming-Zubehör 118 · übrige 59 | |
| Zufluss | neu je Tag (createdAt, im Hub sichtbar): 11-30 2, 12-04 1, 12-05 2, 12-06 13, 12-07 27, 12-08 51 | 7 Tage 94, 24 h 55, heute 51: Spitze 00:10–03:27 UTC = 51 in 3,5 h = 14,8 je Stunde, Mittel seit 00:00 UTC 10,0 je Stunde (Auftrag: «etwa 11»); seit 03:27 UTC Stillstand (Hub 04:10, 04:28, 04:36, 05:06, 05:08 und 05:18 UTC: 4'644) |
| Zufluss-Mix (94 Neue, 7 Tage) | Typ Elektronik 63, Uhren 31 | 20 davon sind Smartwatches/Bänder (Titel oder Tag) und würden ausgeklammert; die übrigen 74 bleiben: 48 ohne Kind (u. a. Gaming-Tastaturen, Mäuse, Lautsprecher, Ladegeräte, Projektoren, Türklingel), 11 klassische Uhren |
| Eichung der Rechnung | Storefront 4'644 = berechnet; NOT_CONTAINS an 3 Live-Kollektionen (haengematten 15, uhren-damen 127, uhren-herren 929) = Admin-Zähler | Substring ohne Gross/Klein, ODER/UND wie gespeichert (A hatte alle 94 Zähler geeicht, 0 Abweichung) |

Wer schreibt die Hub-Regel? **Niemand** (eigene Nachsuche, nicht nur aus B übernommen): Arbeitsbaum — Dateien, die `elektronik-technik` nennen: `tote_landeseiten.py`, `links_leere_kollektionen.py`, `kollektion_gewicht.py`, `unterkat_abdeckung.py`, `homepage_katalog_rotation.py` (aus), `bigbuy_import.mjs` (nur `ensureColl`: legt an, ändert nie eine Regel; Import AUS), `koll_leer_heilen.py`, `bewertungen_prio.py`, `querbeet_kuratieren.py`, `blog_tote_links.py`, `elektronik_seo_0512.py`, `tools/elektronik_filter_wache.py` — alle lesen oder schreiben Texte/Redirects, keiner schreibt `ruleSet`. origin/main (`git grep`): `bigbuy_import.mjs`, `menu_verschieben_test.mjs`, `startseite-2710/neu_bauen.py`, `menue_elektronik_0111.mjs` (Menü), Theme-Liquid — ebenfalls kein Regelschreiber. Allgemeine Schleifen über Regeln (`kategorie_rein.py`, `kategorie_rein_2.py` CFG, `suchbegriff_kollektionen.py` KOLL, `anschluss_seiten.py`, `gruppenstempel_typ.py`, `produkttyp_vereinheitlichen.py`) bedienen feste Handle-Listen ohne den Hub. Ein Handschnitt hält also (anders als bei `sub-baby-kids` am 01.12.).

## 2 Die sechs Muss-Kriterien und ihre Messvorschrift

| Nr | Kriterium | Messvorschrift (so gerechnet und im Prüfer `c_pruefen.py` umgesetzt) |
|---|---|---|
| 1 | sichtbar nachher ≤ 4'000 und ≥ 5 Tage Luft | sichtbar = aktiv + veröffentlicht, die neue Regel erfüllt; Tage = (5'000 − sichtbar) / Zuwachs. Streng: 11 je Stunde (gemessen) = 264/Tag, ALLE Neuzugänge bleiben im Hub; ergänzend realistisch (Anteil der Neuen, der nach den Bedingungen bleibt), 24-h-Tempo, 7-Tage-Schnitt, Spitze 15 je Stunde. Muss: ≥ 5,0 in der strengen Lesart |
| 2 | keine Waisen | sichtbar im alten Hub, nicht im neuen, in KEINER der 93 anderen Kollektionen des Menü-Teilbaums «Elektronik» (Hub nicht mitgezählt). Eigene Rechnung aus dem Export; Gegenprobe mit Shopifys Live-Mitgliedschaft (`collection.products`, `inCollection`) |
| 3 | überlebt | kein Tages-Schreiber der Hub-Regel; Werkzeug kennt den Hub (PLAN, Rückweg), Wächter prüfen Regel-Drift und Spiegelung, keine TYPE-Bedingung (sonst Sperre in `produkttyp_vereinheitlichen`) |
| 4 | sinnvolle Elektronik-Startseite | die 12 Kategorien, aus denen die alte Regel gebaut wurde (1'060 Produkte) bleiben zu ≥ 75 % im Hub, die fünf Beispiele (Kopfhörer, Ladegeräte, Tastaturen, Lautsprecher, Beamer) je ≥ 50 % |
| 5 | umkehrbar | Sicherung der 13 ODER-Regeln, getesteter Rückweg, Auslöser |
| 6 | kleine Änderung | Regeln einer Kollektion statt Massen-Tags; Zahl der Schreib-Operationen |

## 3 Optionen und Urteil

Ein Teil der Spalten stammt aus `c_rechnung.json`. «Kern» = die 12 Kategorien; «Beisp.» = Kopfhörer / Ladegeräte / Tastaturen / Lautsprecher / Beamer in % der alten Hub-Mitglieder der Kategorie, die bleiben. Tage = bis 5'000 bei 11 je Stunde, alle Neuen bleiben / bei 24-h-Tempo.

| Option | Regeln | bleibt | raus | Waisen T / H | Kern | Beisp. % | Tage | (1) | (2) | (3) | (4) | (6) | Urteil |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A Smartwatch-Familie ausklammern (UND-Umbau, 11 NICHT-Bedingungen) | 12 | 3'425 | 1'219 | 0 / 0 | 860 von 1'060 | 80/95/52/91/99 | 6,0 / 37,5 | ja | ja | ja | ja | ja | erfüllt alle sechs Muss-Kriterien → EMPFOHLEN. |
| A+ = A plus Smart Home & smarte Gadgets (Leiter-Stufe 2) | 22 | 3'067 | 1'577 | 0 / 0 | 851 von 1'060 | 80/95/52/90/99 | 7,3 / 46,0 | ja | ja | ja | ja | nein | erfüllt (1)–(5), aber 22 statt 12 Regeln und 358 Haushaltsgadgets mehr heraus (Kern −9), ohne dass es nötig wäre → Stufe 2 der Leiter, nicht jetzt. |
| B Familie «Nach Anschluss» ausklammern (6 NICHT-Tags anschluss-*) | 7 | 3'289 | 1'355 | 0 / 0 | 525 von 1'060 | 14/63/41/11/60 | 6,5 / 48,9 | ja | ja | ja | nein | ja | verletzt (4): Kopfhörer 15 von 111 (14 %), Lautsprecher 10 von 93 (11 %), Kern nur 525 von 1'060 — «Nach Anschluss» ist eine Querschnitts-Sicht (Bluetooth/USB-C/HDMI), keine Produktgruppe. |
| C Familie «Handy & Laden» ausklammern | 10 | 3'758 | 886 | 0 / 0 | 415 von 1'060 | 80/0/52/91/89 | 4,7 / 22,6 | nein | ja | ja | nein | ja | verletzt (1) (4,7 Tage) und (4): Powerbanks 0 von 151, Ladegeräte 0 von 107, kabellos Laden 0 von 176. |
| D Kollektion «Elektronik-Kleinteile» ausklammern | 2 | 3'824 | 820 | 0 / 0 | 477 von 1'060 | 80/15/52/91/99 | 4,5 / 21,4 | nein | ja | ja | nein | ja | verletzt (1) (4,5 Tage) und (4): «Kleinteile» enthält 128 der 151 Powerbanks und 91 der 107 Ladegeräte. |
| E Typ Uhren ausklammern (Entscheid 22.10.: klassische Uhren raus) | 2 | 3'476 | 1'168 | 185 / 0 | 860 von 1'060 | 80/95/52/91/99 | 5,8 / 46,2 | ja | nein | bedingt | ja | ja | verletzt (2): 185 Waisen im Teilbaum (nur im Hauptmenü «Uhren» erreichbar); eine TYPE-Bedingung am Hub würde zudem `produkttyp_vereinheitlichen.sperrgrund` aktivieren («schliesst Uhren aus») und Typwechsel blockieren. |
| F A plus Typ Uhren (Smartwatches über die Familie, klassische über den Typ) | 13 | 3'237 | 1'407 | 185 / 0 | 860 von 1'060 | 80/95/52/91/99 | 6,7 / 53,4 | ja | nein | bedingt | ja | ja | verletzt (2): dieselben 185 Waisen; bringt gegenüber A nur −188 zusätzlich. |
| G Typ Gadget ausklammern | 2 | 3'183 | 1'461 | 447 / 1 | 710 von 1'060 | 76/92/23/66/96 | 6,9 / 33,0 | ja | nein | bedingt | nein | ja | verletzt (2): 447 Waisen im Teilbaum (u. a. trends-gadgets), 1 im Hauptmenü; Kern −150 (Tastaturen 23 %). |
| H Hub auf Typ Elektronik einengen | 2 | 2'190 | 2'454 | 649 / 3 | 708 von 1'060 | 76/92/23/66/96 | 10,6 / 85,2 | ja | nein | bedingt | nein | ja | verletzt (2): 649 Waisen; schneidet fast die Hälfte der Ware heraus. |
| I Regel «Tag elektronik» entfernen (ODER bleibt, Hub = nur die 12 sort-Regeln) | 12 | 1'060 | 3'584 | 966 / 79 | 1'060 von 1'060 | – | – | bedingt | nein | ja | ja | ja | verletzt (2): 966 Waisen im Teilbaum, 79 im Hauptmenü (04:40: 973/83); im ODER-Modus ist das der EINZIGE Weg unter 4'000 (die Regel allein hat 4'443 Mitglieder). |
| J alle 12 sort-Regeln entfernen (Hub = nur Tag elektronik) | 1 | 4'443 | 201 | 1 / 0 | – | – | 2,1 | nein | nein | ja | – | ja | verletzt (1): bleibt 4'443, nur 201 Luft. |
| K ODER-Regel einengen: UND[elektronik, ein positives Zusatz-Tag] (z. B. trend, neuheit, bild-ok) | – | 1'532–3'789 je Tag | – | 245 (bild-ok) bis 799 (kategorie-uhr) / – | – | – | – | – | nein | ja | – | ja | verletzt (2): kein einziges Zusatz-Tag ist waisenfrei (bester Wert 245 Waisen mit dem technischen Tag bild-ok). |
| L Familien-Kombination OHNE Smartwatch-Familie (erschöpfende Suche über alle 65'536 Teilmengen der 16 Menü-Familien) | 31 | ≈ 3'670 | – | 0 / 0 | ≈ 76 % | – | 5,0 | ja | ja | ja | ja | nein | erfüllt (1), (2), (4) nur mit mindestens 5 Familien (30+ NICHT-Bedingungen, u. a. Kamera/Foto/Drohnen, Sicherheit, Strom/Batterien, Smart Home): verletzt (6) und nimmt Kerngeräte heraus — 20 solcher Teilmengen von 292 gültigen. |
| M Neues Kollektions-Modell (Shopify ab API 2026-07: mehrere Quellen = UND-Regel ∪ 12 sort-Tags, oder Sammlungs-Quelle mit Ausschluss der Smartwatch-Kinder) | – | 3'625 | – | 0 / 0 | 1'060 von 1'060 | – | 5,2 | ja | ja | nein | ja | nein | vermiede die UND-Nebenwirkung (200 Produkte) — verworfen wegen (3): Kollektionen mit neuen Funktionen (mehrere Quellen, Sammlungs-Quellen) liefern Apps auf API 2026-04 und älter «404 Not Found» (Shopify-Doku «Use the new collections model»); ALLE unsere Werkzeuge laufen auf 2026-01 (automation/shop_gql.py, kaufwille_zeile.py, Wächter) und sähen den Hub nicht mehr (collectionByIdentifier = null → Wächter überspringen ihn still). Nicht jetzt; erst nach einer geprüften Heraufsetzung der API-Version aller Helfer. |

Waisen T / H = Teilbaum Elektronik / Hauptmenü (753 von 757 Hauptmenü-Kollektionen berechenbar; die Hauptmenü-Zahl ist eine Obergrenze). Die Zeilen A, A+, B–H sind UND-Umbauten (Tag elektronik UND NICHT …) mit dem Einzel-Tag am Rolladenmotor (die eine Waise der UND-Basis); die Waisen der Zeilen E–K bleiben Waisen. Kriterium (5) (umkehrbar) erfüllen alle UND-/ODER-Umbauten gleich (Regelsatz-Sicherung); (6) = höchstens 15 Regeln am Hub und kein Massen-Tag. Die Schwellen von Kriterium (4) (Kern ≥ 75 %, Beispiele je ≥ 50 %) sind meine Operationalisierung von «Kerngeräte bleiben drin»; bei (1) heisst «bedingt»: Zahl erfüllt, aber ohne Zufluss; bei (3) «bedingt»: die TYPE-Bedingung am Hub sperrt Typwechsel in `produkttyp_vereinheitlichen`.

### 3.1 «Klassische Uhren aus dem Hub nehmen» (Entscheid 22.10., offen seit 47 Tagen)

Zahlen: Typ «Uhren» im Hub 968; **780 fallen schon mit Option A heraus** (sie stehen in den Smartwatch-Kindern; das sind die Smartwatches/Bänder, nicht die klassischen). Es bleiben **188** Uhren: 185 in KEINEM Elektronik-Kind, 3 in einem anderen Kind (Wecker/Wanduhren), alle 188 in der Hauptmenü-Kollektion `uhren`. Typ «Uhren» ganz aus dem Hub (Option E/F): **185 Waisen im Teilbaum** (Kriterium 2 verletzt — sie wären nur über das Hauptmenü «Uhren» erreichbar) und die TYPE-Bedingung am Hub würde `produkttyp_vereinheitlichen.typ_regeln()` den Hub aufnehmen lassen: `sperrgrund()` meldete dann «elektronik-technik: schliesst «Uhren» aus» und blockierte `gruppenstempel_typ.py` (Elektronik → Uhren) für jedes Produkt im Hub. Zusätzliche Luft gegenüber A: nur −188 (4 % des Hubs) — zu wenig, um den Entscheid allein zu tragen. Ohne Typ-Regel liesse sich nur ein Marker-Tag auf 167–188 Produkte setzen (Massen-Tag, Importer-Anpassung: 11 der 94 Neuen sind klassische Uhren). **Entscheid (Betreiber hat am 07.12. delegiert): die klassischen Uhren bleiben vorerst im Hub.** Wiedervorlage bei Leiter-Stufe 3.

### 3.2 «Regel `elektronik` entfernen oder einengen»

- **Entfernen** (Option I): Hub = die 12 sort-Regeln = 1'060 Produkte, **966 Waisen im Teilbaum, 79 im Hauptmenü** (Typen: Gadget 447, Elektronik 329, Uhren 185 …); dazu kein Zufluss mehr: neue Importe tragen nur `elektronik` und stünden bis zur Kategorisierung in keiner Kollektion des Elektronik-Teilbaums (heute 48 von 74 bleibenden Neuen ohne Kind).
- **Arithmetik:** im ODER-Modus enthält jede Regelmenge mit `elektronik` mindestens 4'443 Mitglieder → die Obergrenze 4'000 ist NUR ohne diese Regel erreichbar; die Teilmengen der 12 sort-Regeln allein reichen nie (zusammen nur 201 Mitglieder ohne `elektronik`).
- **Einengen** auf `elektronik` UND ein positives Zusatz-Tag (Option K): kein einziges Tag ist waisenfrei (bester Wert 245 Waisen mit dem technischen Tag `bild-ok`; `trend` 382, `neuheit` 576, `kategorie-uhr` 799). Einengen auf Typ Elektronik (H): 649 Waisen.
- **UND mit NICHT-Bedingungen** (Option A) ist der einzige Weg, der die Ausklammerung an die Kind-Kollektionen bindet: jedes ausgeklammerte Produkt erfüllt per Konstruktion die positive Regel eines Kindes.

## 4 Empfehlung A im Detail

### 4.1 Regelsatz (alt → neu)

Alt: `appliedDisjunctively = true`, 13 Regeln `TAG EQUALS`: `elektronik`, `sort-powerbanks`, `sort-ladegeraete-netzteile`, `sort-kabellos-laden`, `sort-ladekabel-datenkabel`, `sort-tastaturen`, `sort-computer-maeuse`, `sort-kopfhoerer-ohrhoerer`, `sort-bluetooth-lautsprecher-boxen`, `sort-beamer-heimprojektoren`, `sort-fernbedienungen-universal`, `sort-smart-home-geraete`, `sort-konsolen-zubehoer-ladestationen`.

Neu: `appliedDisjunctively = false` (UND), 12 Regeln:

| # | column | relation | condition | gespiegelt aus Kind | Mitglieder allein / nur durch diese Bedingung |
|---|---|---|---|---|---|
| 1 | TAG | EQUALS | elektronik | (Basis: Zufluss-Tag des Importers) | 4'443 |
| 2 | TITLE | NOT_CONTAINS | smartwatch | smartwatches-wearables | 577 / 16 |
| 3 | TITLE | NOT_CONTAINS | fitness-tracker | smartwatches-wearables | 5 / 0 |
| 4 | TITLE | NOT_CONTAINS | fitnessarmband | smartwatches-wearables | 0 / 0 |
| 5 | TITLE | NOT_CONTAINS | fitnessuhr | smartwatches-wearables | 0 / 0 |
| 6 | TITLE | NOT_CONTAINS | smart-band | smartwatches-wearables | 0 / 0 |
| 7 | TAG | NOT_EQUALS | such-smartband | smartwatches-wearables | 743 / 6 |
| 8 | TAG | NOT_EQUALS | sort-smartwatches | smartwatches | 533 / 25 |
| 9 | TAG | NOT_EQUALS | sort-fitness-tracker-smartbands | fitness-tracker-smartbands | 207 / 38 |
| 10 | TAG | NOT_EQUALS | sort-uhrenarmbaender-smartwatch | uhrenarmbaender-smartwatch | 200 / 156 |
| 11 | TAG | NOT_EQUALS | sort-smartwatch-zubehoer | smartwatch-zubehoer | 27 / 14 |
| 12 | TAG | NOT_EQUALS | sort-smartebrillen | smarte-brillen-ki | 8 / 8 |

Die drei Titel-Bedingungen `fitness-tracker`, `fitnessarmband`, `fitnessuhr`, `smart-band` tragen heute keine Mitglieder allein, spiegeln aber die Titelregeln des Kindes `smartwatches-wearables` vollständig — Sinn: die Invariante «Hub-NICHT-Bedingungen = Bedingungen der Familie» lässt sich mechanisch prüfen (Wächter, Abschnitt 7) und neue Titel mit diesen Wörtern verlassen den Hub sofort.

### 4.2 Erwartete Zahlen (eigene Rechnung, Export 2026-12-08T05:06:21Z)

| Zähler | vorher | nachher |
|---|---|---|
| sichtbar (Storefront = Admin aktiv) | 4'644 | **3'425** |
| Wächter-Summe `--messen` (Auf Lager + Nicht vorrätig) | 4'688 | 3'425–3'462 (Schätzung: dieselben ~1 % Doppelzählung) |
| Admin `collection.productsCount` (alle Status) | 6'418 | 5'107 (davon Entwurf 1'682) — liegt weiter über 5'000, zählt aber nicht (siehe 1) |
| ausgeklammert | – | 1'219: 1'019 mit Tag `elektronik` (Smartwatch-Familie) + 200 ohne Tag (UND-Nebenwirkung, siehe 4.5) |
| Waisen Teilbaum / Hauptmenü | 972 ohne Kind (Information) | **0 / 0** (nach dem Einzel-Tag) |
| Kern 12 Kategorien | 1'060 | 860 |
| Typen im Rest | – | Elektronik 1'951, Gadget 1'260, Uhren 188, Spass-Elektronik 10, Schmuck 6 |

Live-Gegenprobe der Waisenfreiheit (Shopifys eigene Mitgliedschaft, nicht meine Regelrechnung): die 1'019 ausgeklammerten Produkte mit Tag `elektronik` stehen ALLE in den sechs Familien-Kindern (smartwatches-wearables 820, smartwatches 588, fitness-tracker-smartbands 237, uhrenarmbaender-smartwatch 246, smartwatch-zubehoer 29, smarte-brillen-ki 11 aktive Mitglieder live); von den 200 Produkten ohne Tag stehen 199 in dem Kind mit ihrem sort-Tag, das 200. («WLAN-Schalter, Tipp- & Rastfunktion») live in `wlan-geraete` und `elektronik-nach-anschluss`; die eine echte Waise («Smarter Rolladenmotor mit Zigbee», Typ Wohnen & Deko, nur Tag `sort-smart-home-geraete`, live an allen 93 Kindern per `inCollection` = in keinem) bekommt das Vorarbeit-Tag `elektronik` und bleibt im Hub.

### 4.3 Kern-Kategorien

| Kategorie (sort-Tag = Kind) | alt im Hub | bleibt | % |
|---|---|---|---|
| powerbanks | 151 | 148 | 98 % |
| ladegeraete-netzteile | 107 | 102 | 95 % |
| kabellos-laden | 176 | 165 | 94 % |
| ladekabel-datenkabel | 25 | 20 | 80 % |
| tastaturen | 61 | 32 | 52 % |
| computer-maeuse | 37 | 24 | 65 % |
| kopfhoerer-ohrhoerer | 111 | 89 | 80 % |
| bluetooth-lautsprecher-boxen | 93 | 85 | 91 % |
| beamer-heimprojektoren | 73 | 72 | 99 % |
| fernbedienungen-universal | 40 | 39 | 98 % |
| smart-home-geraete | 25 | 24 | 96 % |
| konsolen-zubehoer-ladestationen | 161 | 60 | 37 % |
| **alle 12** | 1060 | **860** | 81 % |

Der Verlust (200) entsteht ausschliesslich durch die UND-Nebenwirkung: Produkte, die nur über einen sort-Tag im Hub standen (ohne `elektronik`), fallen mit heraus — in jedem UND-Umbau (Basis allein: 201). Die Familien-Bedingungen nehmen KEIN Produkt der 12 Kategorien heraus (Verlust je Kategorie 0). Alle 200 bleiben in ihrem Kind erreichbar (Tastaturen 61 im Kind, 32 im Hub). Optional (NICHT Teil des Plans, Kriterium 6: Massen-Tags): das Einzel-Tag `elektronik` an allen 200 Produkten brächte den Kern auf 1'060 von 1'060 (Hub 3'625, 5,2 Tage streng); nur an den 83 Nicht-Gaming-Produkten (Typ ≠ Gaming-Zubehör): Kern 943 (89 %), Tastaturen 45 von 61, Hub 3'508, 5,7 Tage. Die 117 Gaming-Zubehör-Produkte gehören ohnehin ins Kind «Gaming & VR». Nur nötig, wenn jemand die Kern-Beispiele im Hub vollständig sehen will (Folgeaufgabe F5).

### 4.4 Zufluss und Tage bis 5'000

| Tempo | Annahme | Luft 1'575 → Tage |
|---|---|---|
| gemessene Spitze, streng | 11 je Stunde = 264/Tag, alle Neuen bleiben | **6,0** |
| gemessene Spitze, realistisch | 264/Tag × 79 % (nach den 20 ausgeklammerten von 94) | 7,6 |
| Spitze 15 je Stunde (B), streng / realistisch | 360/Tag | 4,4 / 5,6 |
| Tempo der letzten 24 h im Rest | 42 Neue | 37,5 |
| 7-Tage-Schnitt im Rest | 74 Neue / 7 | 149 |

Der Zufluss kommt in Stössen (06.12. 13, 07.12. 27, 08.12. 51 in 3,5 Stunden; zwei Wochen davor 2–19 je Tag); die Stösse folgen dem CJ-Punkte-Reset 00:00 UTC (Runner 1 meldete 03:35 «Tagesbudget erschöpft»), seit 03:27 UTC Stillstand. Beim nächsten Stoss (nach 00:00 UTC) ist der Abstand zur Grenze das, was zählt: 1'575 Produkte Luft.

### 4.5 Nebenwirkungen (alle geprüft)

- **UND-Nebenwirkung:** 200 Produkte ohne Tag `elektronik` verlassen den Hub (Gaming-Zubehör 101, Tastaturen/Mäuse/Kopfhörer/… 99); alle bleiben in ihrem Kind. 1 echte Waise → Einzel-Tag.
- **Hub-Text und Meta:** Beschreibung (2'580 Zeichen) nennt keine Produktzahl; «Elektronik im Überblick» verlinkt «Smartwatches & Wearables» weiterhin; das Meta «… Powerbanks, Kopfhörer, Smartwatches, Drohnen, Beamer …» beschreibt die Rubrik Elektronik, nicht den Inhalt des Produktrasters → **keine Textänderung nötig** (Entscheid; `elektronik_seo_0512.py` Hub-Eintrag Z. 452 bleibt).
- **Menü:** unverändert (kein `menuUpdate`); «Smartwatches & Wearables» bleibt im Menü Elektronik und im Hauptmenü «Uhren». Die 114 Weiterleitungen auf `/collections/elektronik-technik` bleiben gültig (Handle ändert sich nicht).
- **`unterkat_abdeckung.py` (wöchentlich):** die Quote «Hub-Mitglieder ohne Kind» steigt formal von 21 % auf 28 % (Zähler bleibt, Nenner sinkt: die ausgeklammerte Familie war zu 100 % in Kindern); sie war schon über der Schwelle 20 % (⚠️) und bleibt es — kein neuer Alarm, aber Anlass für die Folgeaufgabe F1.
- **Google/Merchant/Kanäle:** Kollektionsmitgliedschaft ändert keinen Produktstatus; Hub bleibt in 9 Kanälen. **Kollektionen-Kurator-Skripte** (`querbeet_kuratieren`, `bewertungen_prio`) lesen den Hub als «Welt»: Smartwatches kommen dort nicht mehr vor — gewollt (eigene Welt `smartwatches-wearables`).
- **Sortierung MANUAL:** Seite 1 zeigt die ältesten verbleibenden Mitglieder; nach dem Schnitt Seite 1 per WebFetch ansehen (Schritt 7). Neue Ware hängt hinten an.

## 5 Ausführbare Spezifikation

Reihenfolge fest; jeder Schritt hat ein Abbruchkriterium. Container-Neustarts (etwa alle 25 Minuten): Schritt 5 ist nach dem Rücklesen idempotent — nach einem Abbruch NIE blind erneut schreiben, sondern zuerst `c_pruefen.py --nachher` (liest die Live-Regel).

**Schritt 0 — Code-Änderungen umsetzen und testen (Abschnitt 6) — offline, im Shop wird nichts geschrieben.** filtergrenze_reparieren.py, filtergrenze_wache.py, tools/elektronik_filter_wache.py; danach die drei --selbsttest (alle grün, Mutanten erkannt) und `python3 tools/taegliche_pruefungen.py` unverändert grün. _Abbruch/Rückweg, wenn:_ ein Selbsttest rot ist: nicht weitermachen.

**Schritt 1 — Vorprüfung (nur lesen).** python3 dropship/elektronik-hub-0812/c_pruefen.py --vorher --neu --simuliere-vorarbeit   (frischer Export ~2–3 Minuten, liest die Regeln der 94 Kollektionen, eicht an der Storefront, rechnet den Schnitt und die Waisen; «simuliere» tut so, als trüge das eine Produkt das Vorarbeit-Tag schon) _Abbruch/Rückweg, wenn:_ Ausgabe «NO-GO»: Hub-Regel nicht mehr die 13 ODER-Tags (jemand hat sie geändert → neu planen); Hub schon ≤ 4'000; Kalibrierung weicht > 3 ab; sichtbar nachher ausserhalb 3'000–4'000; eine 2. Bulk-Abfrage läuft.

**Schritt 2 — Sicherung der alten Regel.** c_sicherung_hub_regel_vorher.json liegt schon (13 ODER-Regeln, gelesen 08.12. 04:59 UTC, nie überschreiben; `python3 c_sicherung.py` legt bei geänderter Live-Regel eine zweite Datei mit Zeitstempel an). Zusätzlich schreibt filtergrenze_reparieren.sichern() beim Schreiben den Schlüssel «elektronik-technik@<UTC>» in dropship/_filtergrenze_regeln_alt.json. _Abbruch/Rückweg, wenn:_ Sicherungsdatei unlesbar (sichern() verweigert das Überschreiben) → Datei erst heilen.

**Schritt 3 — Vorarbeit: EIN Einzel-Produkt-Tag.** tagsAdd(id: "gid://shopify/Product/15523186475393", tags: ["elektronik"]) — «Smarter Rolladenmotor mit Zigbee» (Typ Wohnen & Deko) steht heute nur über sort-smart-home-geraete im Hub und in KEINEM Kind (live mit inCollection an allen 93 Kindern geprüft); mit dem Tag bleibt es im Hub. Rücklesen: Tags enthalten elektronik, inCollection(Hub) = true. Danach `c_pruefen.py --vorher` OHNE --simuliere-vorarbeit: muss «GO» melden (Waisen 0). _Abbruch/Rückweg, wenn:_ userErrors nicht leer, Rücklesen ohne das Tag oder «NO-GO».

**Schritt 4 — Trockenlauf des Werkzeugs.** NUR=elektronik-technik EXPORT=<Scratchpad>/c0812/katalog.json python3 automation/filtergrenze_reparieren.py   (druckt Regeln 13 → 12 (UND), Schätzung, Waisen 0, Bedingungsliste) _Abbruch/Rückweg, wenn:_ Schätzung ausserhalb 3'300–3'700 oder Waisen > 0.

**Schritt 5 — Schreiben (EINE Operation).** SCHARF=1 NUR=elektronik-technik EXPORT=… python3 automation/filtergrenze_reparieren.py → sichern → collectionUpdate(ruleSet = ziel_regel) → Rücklesen mit gleich() → Warten auf die Neuberechnung bis der Admin-Zähler (aktiv) in der Spanne liegt und zweimal gleich ist (bis 12 Minuten). NIE ein zweites Mal schreiben, wenn der Lauf durch einen Container-Neustart abbricht: erst die Live-Regel lesen (c_pruefen.py --nachher). _Abbruch/Rückweg, wenn:_ Rücklesen weicht ab → sofort Rückweg (Abschnitt 9).

**Schritt 6 — Nachprüfung (nur lesen).** python3 dropship/elektronik-hub-0812/c_pruefen.py --nachher   (frischer Export, Live-Regel = ziel_regel, Admin- und Storefront-Zähler gegen die Export-Rechnung, Waisen 0, Kern) und python3 tools/elektronik_filter_wache.py --messen (Hub ≤ 4'000, Filter vorhanden), --pruefen (Zeile «ELEKTRONIK-FILTER: ok»). _Abbruch/Rückweg, wenn:_ Ausgabe «ROLLBACK» (Abschnitt 9).

**Schritt 7 — Sichtprüfung über WebFetch (nicht über Screenshot von unserer IP).** WebFetch https://luxestyle.ch/collections/elektronik-technik: Seite 1 zeigt 24 Karten, keine Smartwatch/Fitnessband; Filter vorhanden; «Smartwatches & Wearables» im Menü weiter erreichbar (Stichprobe /collections/smartwatches-wearables). Die Edge-Kopie kann einige Minuten alt sein: bei Zweifel Admin/Storefront-API (Schritt 6) gilt vor der Seite. _Abbruch/Rückweg, wenn:_ Seite leer oder fehlerhaft (nach Ablauf der Edge-Verzögerung).

**Schritt 8 — Doku + Journal + CLAUDE.md-Einzeile (Abschnitt 8) und Nachmessungen vormerken.** Journal oben (08.12. «Hub-Schnitt»), eine Einzeile im Index «Jüngste Lehren», UNTERKATEGORIEN-Entscheid; Nachmessung per send_later: +1 Stunde, 09.12. 09:00 UTC (nach dem ersten Stoss nach 00:00 UTC), 11.12. 09:00 UTC (3-Tage-Tempo), 15.12.: Hub-Zahl (Storefront und Admin), Waisen (c_pruefen --nachher), Tempo.

Zielregel (Eingabe `ruleSet` von `collectionUpdate`, id `gid://shopify/Collection/689681006977`):

```json
{
 "appliedDisjunctively": false,
 "rules": [
  {
   "column": "TAG",
   "relation": "EQUALS",
   "condition": "elektronik"
  },
  {
   "column": "TITLE",
   "relation": "NOT_CONTAINS",
   "condition": "smartwatch"
  },
  {
   "column": "TITLE",
   "relation": "NOT_CONTAINS",
   "condition": "fitness-tracker"
  },
  {
   "column": "TITLE",
   "relation": "NOT_CONTAINS",
   "condition": "fitnessarmband"
  },
  {
   "column": "TITLE",
   "relation": "NOT_CONTAINS",
   "condition": "fitnessuhr"
  },
  {
   "column": "TITLE",
   "relation": "NOT_CONTAINS",
   "condition": "smart-band"
  },
  {
   "column": "TAG",
   "relation": "NOT_EQUALS",
   "condition": "such-smartband"
  },
  {
   "column": "TAG",
   "relation": "NOT_EQUALS",
   "condition": "sort-smartwatches"
  },
  {
   "column": "TAG",
   "relation": "NOT_EQUALS",
   "condition": "sort-fitness-tracker-smartbands"
  },
  {
   "column": "TAG",
   "relation": "NOT_EQUALS",
   "condition": "sort-uhrenarmbaender-smartwatch"
  },
  {
   "column": "TAG",
   "relation": "NOT_EQUALS",
   "condition": "sort-smartwatch-zubehoer"
  },
  {
   "column": "TAG",
   "relation": "NOT_EQUALS",
   "condition": "sort-smartebrillen"
  }
 ]
}
```

Vorarbeit-Tag (Schritt 2):

```graphql
mutation { tagsAdd(id: "gid://shopify/Product/15523186475393", tags: ["elektronik"]) { node { ... on Product { tags } } userErrors { message } } }
```

Gates (aus `c_plan.json` «ausfuehrung.grenzen»): sichtbar nachher 3'000–4'000; Admin-Zähler (aktiv) 3'300–3'700 und zweimal gleich; Abweichung Export-Rechnung ↔ Live ≤ 5; Waisen 0; Kern ≥ 75 % (Beispiele je ≥ 50 %); Eichung ≤ 3.

## 6 Code-Änderungen (Datei, Stelle, was, Test)

Zeilennummern: Stand 08.12.2026 05:30 UTC (Arbeitsbaum, die drei Dateien waren unverändert gegenüber dem letzten Commit); verschieben sie sich, gilt der genannte Anker (Funktionsname/Konstante). Nur Python-Dateien ändern sich → der Aufseher (`fixer_keepalive.sh`) muss NICHT neu gestartet werden (er ruft die Wächter bei jedem Lauf frisch auf, Z. 1830–1839 und `tools/taegliche_pruefungen.py` Z. 57/59). Änderungen an `automation/kategorien_anlegen.mjs`, `lib/kategorien.mjs`, `lib/menue_plan.mjs` sind NICHT nötig (der Hub steht nicht in KATEGORIEN) — sie lägen ohnehin nur auf origin/main (PR).

| # | Datei | Stelle | Was | Test |
|---|---|---|---|---|
| 1 | `automation/filtergrenze_reparieren.py` | Z. 44–49 (PLAN) und danach neuer Block | PLAN["elektronik-technik"] = ("und", HUB_REGELN) mit den 12 Tripeln aus c_plan.json «ziel_regel»; dazu die Konstanten HUB, HUB_SPIEGEL (NICHT-Bedingung → Kind + positive Kind-Regel, 11 Zeilen aus «spiegel»), VORARBEIT_TAGS = {HUB: [("gid://shopify/Product/15523186475393", "elektronik")]}, ERWARTET_SPANNE = {HUB: (3300, 3700)}. Kommentar: «Hub-Regel schreibt NUR dieses Werkzeug; NICHT in kategorie_rein_2.CFG aufnehmen». | selbsttest: PLAN-Tripel gegen ziel_regel (gleich()), HUB_SPIEGEL deckt jede NICHT-Bedingung ab. |
| 2 | `automation/filtergrenze_reparieren.py` | Z. 86–114 zaehle_export() | TITLE-Spalte auswerten (Teilstring ohne Gross/Klein; CONTAINS/EQUALS positiv, NOT_CONTAINS/NOT_EQUALS negiert) — heute liefert trifft() für TITLE None, die Schätzung wird «?» und das Tor «schaetz is not None and …» (Z. 383) läuft dann OHNE Prüfung durch. Pfad aus Umgebung EXPORT (Vorgabe /tmp/export.jsonl ist vom 07.12. 20:03); zusätzlich das Format von a_export.py (.json mit {produkte:[…]}) lesen. Ist die Schätzung bei einem PLAN-Eintrag vom Typ «und» None → NICHT schreiben (fail-closed). | selbsttest L: TITLE enthält/nicht enthält, Gross/klein, UND-Satz mit TITLE+TAG; Mutant «TITLE ignoriert» wird erkannt. |
| 3 | `automation/filtergrenze_reparieren.py` | nach verwaist() (Z. 189): neue Funktion hub_waisen(gql, handle, satz, items=None) | Waisen-Tor für TAG-Regeln, das ohne `tag:`-Suche auskommt (die Admin-Suche kombiniert tag: nicht mit collection_id:, Befund A/B): Kinder-IDs wie verwaist() aus dem Menü-Teilbaum (ohne Hub), dann products(query: "collection_id:<Hub> status:active -collection_id:<K1> … -collection_id:<K93>") seitenweise (id, title, productType, tags) → clientseitig den neuen Regelsatz (TAG/TITLE/TYPE, UND/ODER) auswerten; Treffer = «fällt nicht durch die Regel» = würde ohne Kind aus dem Hub fallen → (Anzahl, Beispiele) oder None (Menü/Teilbaum unlesbar). Heute (vor dem Schnitt) liefert es 979 «ohne Kind», davon 1 durchfallend (ohne Vorarbeit-Tag), 0 mit. | selbsttest M: reine Auswertefunktion ausserhalb_regel(produkte, satz) mit Attrappen (ein Produkt ohne elektronik-Tag → 1; mit → 0; Titel «Smartwatch» ohne Kind → 1); Mutant «Waisen ignoriert» wird erkannt. |
| 4 | `automation/filtergrenze_reparieren.py` | hauptlauf() Z. 287–414 | (a) Zeile 332: Umgebungsvariable NUR (Handles, Komma) → andere PLAN-Einträge und die Schritte 1–2 (KIND_ERWEITERN, typ_korrigieren) überspringen. (b) Die Waisen-Prüfung gilt heute nur für art == "entfernen" (Z. 346–359 und Tor Z. 379–382); für art == "und" mit Eintrag in VORARBEIT_TAGS/HUB_SPIEGEL ergänzen, und zwar nach Z. 386 (nach Schätzung und Spanne) und vor sichern() (Z. 389): im Trockenlauf melden («Waisen n, Vorarbeit-Tag fehlt»); in SCHARF zuerst die Vorarbeit-Tags setzen (idempotent: nur ergänzen, wenn das Tag fehlt; Rücklesen; Fehler zählen), dann hub_waisen() — None oder > 0 → «⛔ … nicht geschrieben», fehler += 1, continue (fail-closed wie bei «entfernen»). (c) Z. 373: die Prüfung «n <= GRENZE − RESERVE_MIN → nichts zu tun» bleibt. (d) Z. 400–409: die Warteschleife bricht heute bei `st2[3] <= GRENZE − 100` ab — für den Hub (4'644 < 4'900) wäre das SOFORT erfüllt, bevor Shopify neu gerechnet hat (Ausgabe «4644 → 4644») → für Handles in ERWARTET_SPANNE: warten, bis lo ≤ n ≤ hi UND zwei Messungen hintereinander gleich sind (15-s-Takt, höchstens 48 Mal), sonst «⚠️ Neuberechnung nicht eingetroffen → Rückweg» und Exit 1. | selbsttest N: reine Funktion in_spanne(verlauf, lo, hi) (4644,4644 → nein; 3470,3425,3425 → ja); Mutant «alte Abbruchbedingung» wird erkannt. |
| 5 | `automation/filtergrenze_reparieren.py` | zurueck() Z. 417–443 | Handles aus der Befehlszeile (`--zurueck elektronik-technik`) — sonst stellt der Aufruf die jüngste Sicherung ALLER PLAN-Handles wieder her (fur-ihn, schmuck-uhren, wohnen-dekoration würden mit zurückgedreht). Reine Funktion waehle_sicherungen(alt, handles). | selbsttest O: Auswahl nach Handle, jüngster Zeitstempel; Mutant «alle Handles» wird erkannt. |
| 6 | `automation/filtergrenze_reparieren.py` | selbsttest() Z. 446–557 und Kopf-Docstring | Fallgruppen L–O und je ein Mutant (TITLE ignoriert, Waisen-Auswertung ignoriert, alte Warte-Bedingung, Rückweg ohne Handle-Filter); Docstring: Absatz «Hub 08.12.2026» mit Verweis auf dropship/elektronik-hub-0812/c_plan.md; die Zahl «11 Fallgruppen» in der Erfolgsmeldung anpassen. | python3 automation/filtergrenze_reparieren.py --selbsttest → «SELBSTTEST OK» |
| 7 | `automation/filtergrenze_wache.py` | Z. 19 (WARN), bewerte() Z. 28–55, schreibe_stand() Z. 63–73, main() Z. 74–118, selbsttest() Z. 119–194 | (a) Schwellen je Handle: SCHWELLE = {"elektronik-technik": (4000, 4300)} (ℹ️ ab 4'000 = Reserve von 1'000 aufgebraucht → Stufe 2 der Leiter vorbereiten; ⚠️ ab 4'300 = Stufe 2 JETZT); alle anderen Handles bleiben bei WARN=4'800. (b) Spiegel-Prüfung: für PLAN-Einträge mit HUB_SPIEGEL jede NICHT-Bedingung gegen das live gelesene Kind prüfen (Kind vorhanden, Smart-Kollektion, ODER-Satz oder Einzelregel, positive Gegenbedingung enthalten, Kind im Menü-Teilbaum des Hubs) und die Live-Regel des Hubs gegen den PLAN (gleich()) → stand["regel_drift"] = {handle: [Befunde]}; bewerte() meldet «⚠️ FILTERGRENZE-REGEL: elektronik-technik …» (Drift zählt vor ℹ️, nach der Grenzüberschreitung). Damit bleibt «keine Waisen» auch dann gesichert, wenn suchbegriff_kollektionen.py oder ein Handwerkzeug die Regel eines Familien-Kindes verändert. | selbsttest: Fälle für 3'999 (schweigt), 4'000 (ℹ️), 4'299 (ℹ️), 4'300 (⚠️-Text nennt Stufe 2), Drift (⚠️), Drift None (nicht prüfbar → ℹ️, nie still ok); Mutanten: Schwelle ignoriert, Drift ignoriert. |
| 8 | `tools/elektronik_filter_wache.py` | Z. 42 (WARN_HUB), bewerte() Z. 158–189 (Hub-Zweig Z. 170–173), zeile() Z. 190–195, selbsttest() Z. 255–337 | WARN_HUB 4800 → 4300 (gleiche Grenze wie filtergrenze_wache.SCHWELLE), neu INFO_HUB = 4000; ab INFO_HUB hängt zeile() « · ℹ️ Reserve unter 1'000» an, ab WARN_HUB bleibt die ⚠️-Meldung, Text verweist auf c_plan.md «Leiter». Selbsttest: die festen Zahlen 4641/4799/4800/4900 durch 3425/3999/4000/4299/4300/4900 ersetzen; die Prüfungen «ok-Fall» und «ok-Zeile» (heute 4'641) auf 3'425; Zahl der Prüfungen in der Erfolgsmeldung (heute 26) anpassen. | python3 tools/elektronik_filter_wache.py --selbsttest → 0 Fehler |
| 9 | `automation/kategorie_rein_2.py` | Kommentar direkt über `CFG = {` (Z. 105) | nur ein Kommentar: «elektronik-technik NIEMALS in CFG aufnehmen — die Hub-Regel verwaltet filtergrenze_reparieren.PLAN (UND-Umbau 08.12.2026); ein CFG-Eintrag machte den Tageslauf zum Schreiber der Regel und würde den Schnitt binnen 24 h überschreiben» (Lehre 01.12. sub-baby-kids). | keiner (Kommentar) |
| 10 | `automation/cj_category_fill.mjs, cj_trending_import.mjs, suchbegriff_kollektionen.py, gruppenstempel_typ.py, produkttyp_vereinheitlichen.py, fixer_keepalive.sh` | keine | KEINE Änderung nötig (begründet in Abschnitt 10): Zufluss-Tag `elektronik` bleibt (die NICHT-Bedingungen greifen bei der Mitgliedschaftsrechnung, nicht beim Import); der Feeder hängt Tags nur an (nie entfernt er Bedingungen) und der Wächter prüft die Spiegelung täglich; die neue Regel hat KEINE TYPE-Bedingung, produkttyp_vereinheitlichen.typ_regeln() nimmt den Hub deshalb nicht auf; die Wächter-Kette im Aufseher ist schon verdrahtet (Z. 1830–1839 und tools/taegliche_pruefungen.py Z. 57/59), kein Neustart des Aufsehers nötig (nur Python-Dateien ändern sich). | — |

Reihenfolge der Umsetzung (= Schritt 0): 1) `filtergrenze_reparieren.py` (Tor `hub_waisen`, TITLE, Warteschleife, `--zurueck <Handle>`, `NUR`), 2) Wächter, 3) Selbsttests grün; erst danach Schritt 1 ff. `c_pruefen.py` (fertig, getestet: Selbsttest + `--vorher` mit zwei Exporten) braucht keine Änderung.

## 7 Wächter und Schwellen

- **hub_zaehler:** tools/elektronik_filter_wache.py --pruefen (Storefront, täglich im Aufseher via taegliche_pruefungen): ℹ️ ab 4'000, ⚠️ ab 4'300 (vorher ⚠️ erst ab 4'800 = 0,7 Tage Luft bei 11 je Stunde, bei Tageslauf zu spät).
- **hub_admin:** automation/filtergrenze_wache.py (Admin, täglich im Aufseher Z. 1830–1839): gleiche Schwellen je Handle + Spiegel-Prüfung + Regel-Drift; schreibt dropship/_filtergrenze_stand.json (Ampelzeile «FILTERGRENZE: …»).
- **reaktion:** ℹ️ → Leiter-Stufe 2 vorbereiten (NICHT-Bedingungen stehen in c_plan.json «leiter»; Trockenlauf mit dem Werkzeug); ⚠️ → Stufe 2 am selben Tag schreiben (gleiches Verfahren wie Schritte 1–7, Sicherung vorher); ⚠️ FILTERGRENZE-REGEL → Drift klären (wer hat das Kind oder den Hub verändert?), Hub-Regel notfalls mit dem Werkzeug wieder auf den PLAN setzen.
- **takt_hinweis:** Die Verbesserungsrunde (alle 4 h) liest die Ampelzeilen mit; bei Burst-Tempo (11 je Stunde) sind zwischen ℹ️ (4'000) und 5'000 noch 3,8 Tage, zwischen ⚠️ (4'300) und 5'000 noch 2,7 Tage.

Spiegel-Prüfung (täglich, `filtergrenze_wache.py`): für jede der 11 NICHT-Bedingungen muss das Kind existieren, eine Smart-Kollektion sein, ODER-Satz oder Einzelregel tragen, die positive Gegenbedingung enthalten und im Menü-Teilbaum des Hubs stehen; ausserdem Live-Regel des Hubs = PLAN (`gleich()`). Zuordnung (aus `c_plan.json` «ausfuehrung.spiegel»):

| NICHT-Bedingung | Kind | positive Kind-Regel |
|---|---|---|
| TITLE NOT_CONTAINS smartwatch | smartwatches-wearables | TITLE CONTAINS smartwatch |
| TITLE NOT_CONTAINS fitness-tracker | smartwatches-wearables | TITLE CONTAINS fitness-tracker |
| TITLE NOT_CONTAINS fitnessarmband | smartwatches-wearables | TITLE CONTAINS fitnessarmband |
| TITLE NOT_CONTAINS fitnessuhr | smartwatches-wearables | TITLE CONTAINS fitnessuhr |
| TITLE NOT_CONTAINS smart-band | smartwatches-wearables | TITLE CONTAINS smart-band |
| TAG NOT_EQUALS such-smartband | smartwatches-wearables | TAG EQUALS such-smartband |
| TAG NOT_EQUALS sort-smartwatches | smartwatches | TAG EQUALS sort-smartwatches |
| TAG NOT_EQUALS sort-fitness-tracker-smartbands | fitness-tracker-smartbands | TAG EQUALS sort-fitness-tracker-smartbands |
| TAG NOT_EQUALS sort-uhrenarmbaender-smartwatch | uhrenarmbaender-smartwatch | TAG EQUALS sort-uhrenarmbaender-smartwatch |
| TAG NOT_EQUALS sort-smartwatch-zubehoer | smartwatch-zubehoer | TAG EQUALS sort-smartwatch-zubehoer |
| TAG NOT_EQUALS sort-smartebrillen | smarte-brillen-ki | TAG EQUALS sort-smartebrillen |

## 8 Dokumentation

| Datei | Was |
|---|---|
| `GEDAECHTNIS-JOURNAL.md (oben)` | Abschnitt 08.12. «Hub Elektronik & Technik unter 4'000»: Zahlen (4'644 → 3'425, Waisen 0, Kern 81 %), die vier Lehren: (1) ODER-Modus kann nur über das Entfernen von `elektronik` unter 4'000 → rund 970 Waisen, also UND-Umbau; (2) Admin-Suche tag: nicht mit collection_id: kombinierbar → Waisen per Export oder hub_waisen(); (3) Waisen-frei nur über Gruppen, deren NICHT-Bedingungen die Regeln eines Kindes spiegeln; (4) Warteschleife des Werkzeugs war für Zähler unter 4'900 wirkungslos. |
| `CLAUDE.md (Index «Jüngste Lehren»)` | eine Einzeile 08.12. «Hub Elektronik & Technik 4'644 → 3'425 …» mit Verweis aufs Journal; CLAUDE.md bleibt unter ~70 KB (sonst älteste Einzeilen ins Journal verschieben). |
| `dropship/UNTERKATEGORIEN-2026-10-22.md (Abschnitt OFFEN)` | Entscheid «klassische Uhren (~400) aus Elektronik & Technik» nachtragen: ENTSCHIEDEN 08.12. (Betreiber hat delegiert): bleiben im Hub (188 Uhren ausserhalb des Smartwatch-Teilbaums, 167 davon klassisch; Entfernen schafft 185 Waisen im Teilbaum und bringt nur 4 % Luft); Smartwatches (780 Typ Uhren) verlassen den Hub über die Familie. Wiedervorlage, falls Leiter-Stufe 3 erreicht wird. |
| `dropship/_filtergrenze_regeln_alt.json` | entsteht durch sichern(): Schlüssel «elektronik-technik@<UTC>» = die 13 ODER-Regeln (nicht von Hand ändern). |
| `dropship/elektronik-hub-0812/ (dieser Ordner)` | bleibt als Beleg: c_plan.md/.json, c_rechnung.json, c_sicherung_hub_regel_vorher.json, Skripte c_*.py; nach dem Schnitt c_nachher.md (Ergebnis von c_pruefen.py --nachher und Nachmessungen) ergänzen. |
| `brain/vault/Fallen/Schnitt-an-einer-Eltern-Regel-….md` | Nachtrag: Waisen-Prüfung für TAG-Regeln = Export oder hub_waisen(), nie `tag:` + `collection_id:`; ODER-Satz über 4'000 geht nur mit UND-Umbau; Hub-Regel hat KEINEN Tages-Schreiber (nachgeprüft 08.12.). |

## 9 Rückweg

- **Quelle:** dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json (Feld «regelsatz» = die 13 ODER-Tag-Regeln) und dropship/_filtergrenze_regeln_alt.json Schlüssel «elektronik-technik@…».
- **Mit Werkzeug:** `SCHARF=1 python3 automation/filtergrenze_reparieren.py --zurueck elektronik-technik   (nach Code-Änderung zurueck() mit Handle-Filter)`.
- **Ohne Werkzeug:**

```bash
python3 - <<'EOF'
import json, sys
sys.path.insert(0, 'automation')
from shop_gql import gql
alt = json.load(open('dropship/elektronik-hub-0812/c_sicherung_hub_regel_vorher.json'))
r = gql('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{ruleSet{appliedDisjunctively rules{column relation condition}}} userErrors{message}}}', {'i': {'id': alt['id'], 'ruleSet': alt['regelsatz']}})
print(json.dumps(r['data']['collectionUpdate'], ensure_ascii=False)[:600])   # userErrors leer, 13 Regeln, appliedDisjunctively true
EOF
```

- **Danach:** Neuberechnung abwarten (bis 12 Minuten), python3 dropship/elektronik-hub-0812/c_pruefen.py --rueckweg (Hub wieder 13 ODER-Regeln, Zähler ≈ alter Stand); das Vorarbeit-Tag am Rolladenmotor darf stehen bleiben (im ODER-Hub wirkungslos, harmlos).
- **Auslöser:** Rücklesen der Regel weicht ab (gleich() false); Admin-Zähler (aktiv) liegt nach 12 Minuten nicht in der Spanne 3'300–3'700 oder ändert sich noch (hängende Neuberechnung → danach nur Neuanlage über kollektion_neu_anlegen.py möglich, Menüpunkte des Hubs sind URL-basiert und bleiben gültig); c_pruefen.py --nachher meldet Waisen > 0, Kern < 75 % oder eine Kalibrierabweichung > 5; Storefront-Seite 1 leer oder Filter fehlen.
- **Dauer:** Regelschreiben ≈ 1 Sekunde, Neuberechnung ≈ 1–12 Minuten; Kunden sehen in der Zwischenzeit eine teilweise berechnete Hub-Seite (keine Fehlerseite).

## 10 Dauerhaftigkeit: wer könnte die Änderung entwerten?

| Möglicher Verursacher | Wirkung | Schutz |
|---|---|---|
| `cj_category_fill.mjs`, `cj_trending_import.mjs` (Zufluss, Tag `elektronik`) | der Hub wächst weiter mit allen Neuen, die keine NICHT-Bedingung treffen (20 von 94 treffen sie: alle Smartwatches) | keine Änderung nötig; Schwellen ℹ️ 4'000 / ⚠️ 4'300; Leiter |
| `suchbegriff_kollektionen.py` (täglich ab 06:00 UTC, Feeder `such-smartband`) | hängt Tags nur an (`feeder_regel` entfernt nie eine Bedingung; Sicherung `dropship/_feeder_regeln_alt.json`); Produkte mit `such-smartband` verlassen den Hub UND stehen im Kind — konsistent | Spiegel-Prüfung meldet, falls ein Handwerkzeug eine Kind-Regel verkürzt |
| `anschluss_seiten.py` (Tags `anschluss-*`, läuft gerade über Neuimporte) | berührt die 11 Bedingungen nicht | – |
| `gruppenstempel_typ.py` (Typ Elektronik → Uhren, alle 20 h), `produkttyp_vereinheitlichen.py` | die neue Regel hat KEINE TYPE-Bedingung → `typ_regeln()` nimmt den Hub nicht auf, keine neue Sperre | Test in der Nachprüfung: Typwechsel eines Hub-Produkts nicht blockiert (Stichprobe `sperrgrund`) |
| `kategorie_rein_2.py` (täglich, CFG) | Hub nicht in CFG → schreibt die Regel nicht; ein CFG-Eintrag wäre der einzige Weg, wie ein Tageslauf den Schnitt binnen 24 h überschriebe | Kommentar in CFG (Abschnitt 6) |
| `kategorien_anlegen.mjs` PHASE=sammlungen (origin/main, Handwerkzeug) | Hub nicht in KATEGORIEN; könnte aber Familien-Kinder auf EINE Tag-Regel umstellen → Titelbedingungen im Kind weg, Hub-NICHT-Bedingungen blieben → Waisen | Spiegel-Prüfung (täglich) |
| `filtergrenze_reparieren.py` (Handwerkzeug) | `--zurueck` ohne Handle würde auch die anderen drei PLAN-Schnitte zurückdrehen | Handle-Filter (Abschnitt 6) |
| Container-Neustart / Snapshot-Rückfall (Journal 25.08.) | ein alter Snapshot ändert Shop-Daten nicht (Regel liegt bei Shopify) | Schritt 5 nach Neustart nicht wiederholen, erst lesen |

### Weitere Risiken

| Risiko | Einschätzung | Gegenmassnahme |
|---|---|---|
| Neuberechnung hängt (Vorfall 10.10. «Geschenke bis CHF 30»: Mitgliedschaft nach Regelwechsel nie neu gerechnet) | niedrig (die drei Schnitte vom 22.10. und 01.12. rechneten in 1–12 Minuten neu) | Schritt 5 wartet auf Spanne UND Stabilität (zwei gleiche Messwerte), sonst Rückweg; Heilung nur per Neuanlage (kollektion_neu_anlegen.py; die Menüpunkte des Hubs sind URL-basiert und bleiben gültig) |
| Hub steigt über 5'000, bevor geschrieben wird | niedrig heute (Stillstand seit 03:27 UTC, 356 Luft = 1,3 Tage bei Spitze), nach dem Punkte-Reset 00:00 UTC wieder möglich | Ausführung heute; Schritt 1 rechnet unmittelbar vor dem Schreiben neu; bei > 4'900 sofort schreiben (Reihenfolge der Schritte beibehalten) |
| Titel-Bedingung trifft Fremdware (z. B. Halter «für Smartwatch» in anderer Kategorie) | gewollt/unkritisch | das Produkt erfüllt dieselbe Regel im Kind → steht dort (Spiegelung), geht nicht verloren |
| Neues Kollektions-Modell (Shopify ab API 2026-07: mehrere Quellen, Sammlungs-Quellen) | hoch, FALLS jemand den Hub im Admin mit neuen Funktionen bearbeitet: Apps auf 2026-04 und älter erhalten dann 404 für die Kollektion | Hub nur über das Legacy-`ruleSet` schreiben (wie alle bisherigen Schnitte, API 2026-01); API-Version der Helfer nicht ohne Prüfung heben; Wächter meldet «Hub nicht lesbar» (Regel-Drift None) statt zu schweigen |
| Shopify-Grenze 60 Bedingungen je Quelle (Doku «Use the new collections model») | Hub 12, Leiter Stufe 5: 47 | selbsttest prüft ≤ 60; darüber nur noch Umbau auf weniger, grössere Gruppen |
| API-Version 2026-01 der Helfer läuft ca. Januar 2027 aus | mittelfristig | `Collection.ruleSet`/`CollectionInput` bleiben (deprecated) verfügbar; beim Heben der Version alle Helfer gemeinsam prüfen, der Hub bleibt im Legacy-Modell |
| zwei Schreiber gleichzeitig (Sitzung + Routine) oder Hub-Regel zwischen Planung und Ausführung geändert | niedrig (kein Tages-Schreiber) | Schritt 1 vergleicht die Live-Regel mit der Sicherung (gleich()) und bricht bei Abweichung ab; Schritt 5 schreibt nur eine Mutation |

## 11 Leiter und Folgeaufgaben

Wenn der Hub trotz allem wieder auf ≥ 4'000 steigt: die nächste Stufe wird nach dem Muster von Schritt 4–7 geschrieben (NICHT-Bedingungen anhängen, `ERWARTET_SPANNE` anpassen). Alle Stufen sind gegen den Export waisenfrei gerechnet (Waisen 0) und kosten wenig Kern:

| Stufe | zusätzlich ausklammern | NICHT-Bedingungen neu | bleibt | zusätzlich raus | Kern | Tage (11/h streng) | Tage (24 h) | Bemerkung |
|---|---|---|---|---|---|---|---|---|
| 1 | Smartwatch-Familie (JETZT) | 11 | 3'425 | 1'219 | 860 | 6,0 | 37,5 | siehe oben |
| 2 | Smart Home & smarte Gadgets | 10 | 3'067 | 358 | 851 | 7,3 | 46,0 | Haushaltsgadgets (Luftbefeuchter, Ventilatoren, Nachtlichter, Aroma, Schädlingsabwehr …) — kaum Kern |
| 3 | Sicherheit & Überwachung | 6 | 2'975 | 92 | 851 | 7,7 | 48,2 | Überwachungskameras, Alarm, GPS-Tracker, Schlösser, Türklingeln — eigener Menüast |
| 4 | Büro & Drucker | 10 | 2'922 | 53 | 849 | 7,9 | 49,5 | Büro-Gadgets, Schreibwaren, Drucker — eigener Menüast |
| 5 | Kamera, Foto & Drohnen | 9 | 2'743 | 179 | 848 | 8,5 | 55,0 | Drohnen/Action-Kameras — Kerngeräte, nur als letzte Stufe |

Die Leiter verlängert die Luft nur um je 0,2–1,3 Tage beim Stosstempo (Haushaltsgadgets, Sicherheit, Büro lenken keine Neuware ab): sie ist ein Notanker, KEINE Dauerlösung. Die Dauerlösung ist die Kategorisierung der Neuware:

- **F1 (empfohlen, Folgeauftrag):** tägliche Kategorisierung neuer Elektronik nach dem Muster von `suchbegriff_kollektionen.py` (`TAGE=2`, Titelmuster → `sort-…`-Tag des passenden Kindes). Beleg: 48 der 74 bleibenden Neuen der letzten 7 Tage stehen in KEINEM Kind, darunter viele Kerngeräte (Gaming-Tastaturen, Mäuse, Bluetooth-Lautsprecher, Ladegeräte, Projektoren, Türklingel) — sie sind in den Kinder-Seiten unsichtbar und blähen den Hub. Mit Tags landen sie im Kind und können (Stufe n der Leiter) ausgeklammert werden; die Quote «ohne Kind» (`unterkat_abdeckung`, heute 21 %) sinkt.
- **F2 (optional):** `filtergrenze_reparieren.py --leiter` — schreibt bei ≥ 4'300 selbst die nächste Stufe (nur mit `LEITER=1`, nach Waisen-Tor und Sicherung). Nicht Teil dieses Plans (automatische Regelschreibung am Live-Hub braucht eigene Abnahme).
- **F3:** klassische Uhren (Abschnitt 3.1) erneut bewerten, wenn Stufe 3 erreicht wird.
- **F5 (optional):** Einzel-Tag `elektronik` an den 83 Nicht-Gaming-Produkten, die nur über einen sort-Tag im Hub standen (Zahlen in 4.3) — nur auf Wunsch.
- **F4:** `tools/elektronik_filter_wache.py --messen` zählt «Auf Lager» + «Nicht vorrätig» doppelt (44) — Wächter-Zahl 1 % zu hoch; die Schwelle ist dadurch konservativ, eine Korrektur ist nicht nötig.

## 12 Rechenweg, Belege, Unbelegtes

| Schritt | Skript (alle in diesem Ordner, nur lesend) | Ergebnis |
|---|---|---|
| frische Regeln der 94 Kollektionen | `c_lesen.py` (nutzt `a_unterbaum.py`) | Scratchpad `c0812/unterbaum_frisch.json` |
| frischer Voll-Export (Bulk-Lese-Abfrage) | `a_export.py` | Scratchpad `c0812/katalog.json` (57 MB, nicht im Repo) |
| Storefront-Menge des Hubs | `a_storefront.py` | Scratchpad `c0812/sf_hub_c.json` |
| Rechenbausteine | `c_kern.py` | Regelauswertung (Shopify-Semantik, geeicht) |
| alle Optionen | `c_rechnen.py`, `c_rechnen2.py` | `c_rechnung.json` |
| erschöpfende Familien-Suche (65'536 Teilmengen) + optionaler Tag-Schritt | `c_suche.py` | `c_rechnung.json` «familien_suche», «optional_sort_only_tags» |
| Gegenprobe mit Shopifys Live-Mitgliedschaft | `c_gegenprobe.py` | Scratchpad `c0812/gegenprobe_live.json` |
| Sicherung der alten Regel | `c_sicherung.py` | `c_sicherung_hub_regel_vorher.json` |
| Plan | `c_plan.py` | `c_plan.json`, `c_plan.md` |
| Vorher-/Nachher-Prüfer für die Ausführung | `c_pruefen.py` (`--vorher`, `--nachher`, `--rueckweg`, `--selbsttest`) | GO/NO-GO, OK/ROLLBACK |

Wiederholen: `python3 c_lesen.py` → `python3 a_export.py <Scratchpad>/c0812/katalog.json` (vorher `.zustand.json` löschen) → `python3 a_storefront.py elektronik-technik <Scratchpad>/c0812/sf_hub_c.json` → `python3 c_rechnen.py` → `python3 c_rechnen2.py` → `python3 c_suche.py` → `python3 c_gegenprobe.py` → `python3 c_plan.py`.

**Unbelegt / offen:** (1) Ob Shopify die 5'000 an den verschiedenen Produkten (4'644) oder an der Wächter-Summe (4'688) misst — Plan rechnet streng mit 4'000 Obergrenze, der Unterschied (1 %) ist eingerechnet. (2) Die tatsächliche Dauer der Shopify-Neuberechnung bei 6'418 Mitgliedern (bei den drei früheren Schnitten 1–12 Minuten). (3) Wer den Hub um 04:05:19Z geändert hat (`updatedAt`; Regel unverändert) — kein Einfluss auf den Plan. (4) Das Verhalten der Anschluss-Tag-Vergabe, die zwischen 04:40 und 05:06 UTC 20 weitere Produkte erfasste (Option B wurde dadurch 20 kleiner) — berührt Option A nicht. (5) Live-Regel und Zähler können sich bis zur Ausführung ändern; `c_pruefen.py --vorher` rechnet unmittelbar vor dem Schreiben neu.
