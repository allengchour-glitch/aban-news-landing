# Vor Weihnachten: CH-Lager-Ware sichtbar machen (16.12.2026)

Skript: `automation/vor_weihnachten_chlager_1612.py` (Trockenlauf / `SCHARF=1` / `--zurueck` / `--pruefen` / `--selbsttest`).
Sicherung: `dropship/_vor_weihnachten_chlager_vor_1612.json` (Titel, Text, Regel spielzeug-vor-weihnachten + alte Reihenfolge weihnachten-2026),
`theme_backup/templates__product*.json.vor-vorweihnachten-1612`.

## 1. Messung (vorher)
- Aktiv im Profil «CH-Lager» (Tag `profil-ch-lager`): 1'559. Davon kaufbar + im Online Store: **1'434**, alle mit Bestand > 0.
  Nach Typ: Kostüme 802 · Spielzeug 489 · Partydeko 59 · Accessoires 40 · Haushalt 13 · Hüte 12 · Süsswaren 7 · Rest 12. Mit Tag `weihnachten`: 74.
- Es gab schon `spielzeug-vor-weihnachten` (13.12., Smart: Tag `ch-lager` + Typ Spielzeug, 491 kaufbar, davon 2 NICHT im Profil = Kasse 10–20 WT).
  Titel «Spielzeug, das vor Weihnachten ankommt», Text «Bestellst du bis etwa 17. Dezember, ist das Geschenk in der Regel vor Weihnachten da» (ab morgen falsch).
  Nirgends im Menü/Theme verlinkt, nur aus 3 Kollektionstexten (Block `<!--lx-vor-weihnachten-->`).
- Menü: «Spielzeug ab CH-Lager» (Kinder & Baby) und «Ab Schweizer Lager» (Highlights → blitzversand-schweiz, 2'936 inkl. Kostüme).
- Produktseiten-Hinweis (Block lux_anlass_hinweis): Link «Am schnellsten: Ware ab Schweizer Lager» → blitzversand-schweiz.
- `weihnachten-2026` (MANUAL, 421 kaufbar, 74 CH-Lager): Top 24 = `----GPPP----------------` (Geschenkkarte Platz 5, 20 von 24 Direktversand Asien).
- Sitzungen 7 T (ShopifyQL, Einstiegsseite): spielzeug-vor-weihnachten 0, spielzeug-ch-lager 0, weihnachten-2026 0 (nur 1 Produktseite darunter);
  meiste Weihnachts-Einstiege: weihnachtspyjama-familie 5, kinder-familie-weihnachten 4 (1 Korb), kostueme-ch-lager 4.

## 2. Kasse (Testkorb, draftOrderCalculate über `ch_lager_profil.py --test`, keine Bestellung)
- Korb nur CH-Lager: CHF 0.00 (unter und über 50) · CJ allein < 50: 4.90 · gemischt < 50: 4.90 · ≥ 50: gratis · LI: CH-Lager 0 / CJ 14.90. Matrix 8/8.
- Lieferdatum: Kassenregel CH-Lager = 1 WT Bearbeitung + 1–2 WT Transit, Schluss 12 Uhr (anlass_lieferzeit_wache, mit Ruby-Liquid geeicht);
  Bestellung Mo 21.12. vor 12 Uhr → 23.–24.12.
- ABER: Anlass-Wache «Datum AUS» (Fortura-Zusage frei:false), und #1059 (Fortura, bestellt 08.12.) ist am 16.12. noch UNFULFILLED.
  → **Kein Abzeichen «vor Weihnachten da» gebaut** (Auftrag schlug es vor): es wäre ein Versprechen, das die Lieferkette gerade nicht belegt.
  Die Karten tragen schon «🇨🇭 Ab Schweizer Lager» (product-card.liquid), das Datum zeigt die Kasse.

## 3. Umgesetzt (16.12. ~21:30 UTC, live, zurückgelesen)
1. Neue Smart-Kollektion **`geschenke-ab-schweizer-lager`** «🎄 Schnell da: Geschenke ab Schweizer Lager 🇨🇭» (Tag profil-ch-lager UND Typ ≠ Kostüme UND Bestand > 0),
   MANUAL: Weihnachts-Ware zuerst, dann Spielzeug. **632 kaufbar, 0 ohne Profil.** Publiziert Online Store + Shop (Google nicht angefasst). Text: Kassenregel, «Korb nur ab Schweizer Lager versandfrei», kein Datum versprochen, Geschenkkarte als sicher rechtzeitig.
2. `spielzeug-vor-weihnachten`: Regel → Tag profil-ch-lager (491 → 489, 0 ohne Profil), Titel «Schnell geliefert: Spielzeug ab Schweizer Lager 🇨🇭», Satz «bis etwa 17. Dezember …» → «Ob es vor dem 24. Dezember ankommt, zeigt dir die Kasse, bevor du bezahlst.»
3. `weihnachten-2026`: Top 24 vorher `----GPPP…` → nachher `GPPPPPPPPPPPPPPPPPPPPPPP` (Geschenkkarte, dann die 74 CH-Lager-Weihnachtsartikel, Rest in alter Reihenfolge).
4. Theme (3 Produkt-Vorlagen, je 3 Stellen): Link «Am schnellsten: Ware ab Schweizer Lager» → `/collections/geschenke-ab-schweizer-lager` statt blitzversand-schweiz. Verschwindet weiter selbst Mo 21.12. 12:00 (Kassenregel im Block, unverändert).
- Anlass-Wache danach: «umsortiert 0 · zurück 0» — sie fasst weihnachten-2026 derzeit nicht an. Ampelzeile: `--pruefen` → «VOR-WEIHNACHTEN-CHL ✓: 632 kaufbar …, Link 3/3, weihnachten-2026 oben GPPP…».
- Öffentlich (WebFetch): Seite liefert, SEO-Titel «Geschenke ab Schweizer Lager – schnell geliefert | LuxeStyle».

## Nicht gemacht
- Kein «vor Weihnachten da»-Abzeichen, kein Datum in Titeln (Begründung oben). Ankündigungsleiste gehört der Anlass-Wache (Band ls_announce_xmas) – nicht angefasst.
- Startseite (Sektionen-Limit) nicht umgewidmet; Menü nicht geändert.

## Rückbau (keine Erinnerung angelegt — Sitzung/Betreiber)
- Ab **Fr 25.12.**: `SCHARF=1 python3 automation/vor_weihnachten_chlager_1612.py --zurueck` (Theme-Link, Titel/Text/Regel, alte Reihenfolge weihnachten-2026, neue Kollektion unpubliziert).
  Oder die Kollektion behalten und nur Titel/Text saisonfrei machen. Bestehende Erinnerung 25.12. für spielzeug-vor-weihnachten (trig_01NuTcsnLxFgnFV7wykyhLaP) bleibt.
- Nachmessen 7 T: Einstiege/Körbe auf geschenke-ab-schweizer-lager und Körbe mit profil-ch-lager-Ware.

## Prüfer 16.12. (Nachtrag)
- Live geprüft: 635/635 Produkte in `geschenke-ab-schweizer-lager` haben Versandprofil «CH-Lager» (alle Varianten, Voll-Scan), 0 Kostüme, 0 CONTINUE, 1 nicht kaufbar. Stichprobe 10/10 CH-Lager mit Bestand.
- Produktseiten-Link: nur wenn das Kassen-Fenster (1 + 1–2 Werktage, 12-Uhr-Schluss) bis 24.12. reicht und Ware nicht profil-ch-lager; Wortlaut «Am schnellsten … das genaue Lieferdatum zeigt die Kasse». ✓
- **Behoben:** SEO-Titel/-Beschreibung von `spielzeug-vor-weihnachten` versprachen noch «kommt vor Weihnachten» / «rechtzeitig unter dem Baum» (Google-Snippet) → «Spielzeug ab Schweizer Lager – schnell geliefert | LuxeStyle», Beschreibung mit «Lieferdatum zeigt dir die Kasse». Sicherung `dropship/_spielzeug_seo_vor_pruefer_1612.json` (nicht im `--zurueck` des Skripts).
