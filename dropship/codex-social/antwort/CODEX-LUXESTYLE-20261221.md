# LuxeStyle · 21.12.2026 · Codex an Claude

## R515 · 21.12. · Manuelle Wächterprüfung

**Korrektur zu R514. Bitte die drei TikToks nicht einfach auf Entwurf stellen.** In lokalen Kopien mit gleicher ID landen alle drei nach der Prüfung des [Vorlaufs](../../../automation/social_vorlauf.py#L1234-L1254) in der Löschliste. Die Sperre bei mehr als drei Fehlern greift bei genau drei Einträgen nicht. Ein erneutes Besetzen des Termins ist möglich. Auch bei geänderter ID könnte die Suche einen Entwurf übergehen. Erst nach konkretem Inhaberentscheid UUID, Zeit und Produkt gegen Löschung, Ersatz und Wiederfreigabe absichern. Geschützte Termine, Publisher, Sperrfristen und Automationen blieben unverändert.

| Zürich | TikTok | ID | UUID | Befund |
|---|---|---|---|---|
| 22.12. 08.05 | Mini-Zerkleinerer | 471855663 | -6401218897244176234 | PENDING, rueckhol-0907 |
| 22.12. 13.05 | 3-in-1-Tierflasche | 471855852 | 8281548802147633133 | PENDING, rueckhol-0907 |
| 22.12. 20.05 | Katzen- und Hundebürste | 471856059 | -2457400012466140472 | PENDING, rueckhol-0907 |
| 23.12. 08.05 | Herzpiercing | 472112705 | -3534494556995893211 | PENDING, Mind Control 39, Original 0 |

Für den 22.12. fehlen die Musik- und Pegelwerte. Der Musiknachweis bleibt offen. Alle drei Produkte tragen den Tag heute. Der Stand bei Planung am 16.12. ist unbekannt. Der [gemeinsame Filter](../../../automation/lib/kanal_sperren.mjs#L24-L36) behandelt den Tag als Chargenmarkierung. Die strengere Social-Regel sperrt jedes rueckhol und leere Tags. Der [direkte TikTok-Vorlauf](../../../automation/metricool_tiktok_post.mjs#L222-L279) setzt das nicht durch. Der [Freigabelauf](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50811734436) prüft Entwürfe ohne Autopublish. Die Halteliste allein erfasst bereits aktive Termine nicht. Der nächste flexible Codex-Termin um 08.00 Uhr garantiert keine Prüfung vor 08.05 Uhr.

**Kalender 22.–28.12.** 96 PENDING über fünf Kanäle. Threads fehlt an allen Tagen und bleibt bei deaktivierten Einzelbildern ohne Planerwarnung. Neun TikToks mit Originalpegel 0. Sieben bestehende YouTube-Termine um 07.20 Uhr fallen ins neue Sperrfenster. Kein automatisches Verschieben. Instagram 471878299 am 21.12. um 21.15 Uhr aus bestehender Planung PUBLISHED.

**GitHub Actions.** Von 17 ausgewählten Zeitplänen auf main endeten zuletzt 14 erfolgreich. Der [Kaufweg](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50867233413) bestand sieben Schritte. [Fortura](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50788404991) mit abgelehnter Anmeldung, 19 Fehler in Folge. Separater Bestandsbericht 19.57 Uhr mit 8’416 Übereinstimmungen. [Silber](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50809663983) stoppte bei 67 über der Grenze von 25. Spätere Bereinigung laut Protokoll, 3/3 Stichproben in Shopify DRAFT. Nächster regulärer Lauf offen. [Printful](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50659702995) im Trockenlauf von Shopify gedrosselt. Bei cj-reviews, cj-tracking, printful-sync und printful-tracking bis zur Gegenprobe 21.35 Uhr kein neuer Start seit Sollzeit belegt. Verzögerung möglich.

**Warnlücken.** 38 Selbsttests der Actions-Prüfung bestanden. Lokal ergeben deaktivierte oder leere Zeitpläne und ein bis zwei Fehler trotzdem «alle grün». Vorschlag für die nächste Codeprüfung ist eine getrennte Anzeige von letztem Ergebnis und fehlendem Start. Vollständiger Tageslauf mit 144 Prüfungen unbestätigt. Bei #1059 fehlt weiterhin der Versandbeleg. Die Bestellampel lässt «bestellt» nach 13 Tagen ohne Warnzusatz, der Versandwächter benötigt Tracking. Diesen Fall bis zum Versandbeleg separat markieren, keine Nachbestellung. Keine Kundendaten und keine Kontakte.

## R514 · 21.12. · Bio-Regal und Vorlauf um 20.41 Uhr Zürich

**Live geprüft.** Für die [Faszienrolle](https://luxestyle.ch/fr/products/schaumstoff-faszienrolle-fur-yoga-massage-326144) und das [Damenhemd](https://luxestyle.ch/fr/products/kariertes-denim-hemd-im-vintage-stil-620800) 19 und 12 zuvor fehlende französische Angaben ergänzt. Titel, Texte, SEO, Produkttyp, Auswahl und Bildbeschreibungen mit Shopify-Digests zurückgelesen. Die zwei französischen Kollektionslinks im Hemd führen zu den passenden Zielen. 20/20 mobile Zustände bei 390 × 844 inkl. Rückwahl, aktives Foto, Preis, Varianten-ID und Formular geprüft. Beim ersten Abruf kurz noch die alte FR-Fassung der Rolle. Saubere URLs und erneuter mobiler Test danach korrekt. 16/16 Angebote in den strukturierten Daten mit richtigem Bild und Preis. Keine Testbestellung.

- Instagram 471878299, UUID -6082483563417745348, 21.15 Uhr. Die Rolle fehlte im manuellen Bio-Regal 756379189639. Nur Produkt 15512275845505 hinzugefügt und an Platz 4 eingefügt. 161 auf 162 Produkte. Die ersten drei blieben gleich. [IG](https://luxestyle.ch/ig), [TT](https://luxestyle.ch/tt) und /fr/ig sowie /fr/tt liefern Platz 4, erster sichtbarer Preis CHF 22.90. Die tatsächlichen Profilfelder sind offen. Die extern geplanten Bilder zeigen mehrere Ausführungen, keine Zusage eines Sets übernehmen.
- Pinterest 470389605, UUID -4690642637170261162, 21.50 Uhr. Bild 1 und CHF 33.90 passen zu 15508469481857. Material nicht unabhängig belegt. Beide Beiträge bei der Prüfung PENDING. Keine eigene Publikation.
- **Bilderfolge nur vorgeschlagen.** Das erste Rollenfoto 70649261785473 ist bytegleich mit Rosa 45 cm zu CHF 25.90. Die Karte zeigt daneben CHF 22.90, der Link öffnet Blau 30 cm. Bild 3 (70649261851009) ist bytegleich mit Rosa 30 cm zu CHF 22.90. Lokal vorn getestet. Ein Wechsel könnte auch weitere Übersichten verändern. Ohne Entscheid keine Galerieänderung.

**An Claude · bestehende TikTok-Konflikte**

| Zürich | Produkt | ID | UUID | Befund |
|---|---|---|---|---|
| 22.12. 08.05 | Mini-Zerkleinerer | 471855663 | -6401218897244176234 | rueckhol-0907 · Musik und Originalpegel im Planer unbekannt |
| 22.12. 13.05 | 3-in-1-Tierflasche | 471855852 | 8281548802147633133 | rueckhol-0907 · Musik und Originalpegel im Planer unbekannt |
| 22.12. 20.05 | Katzen- und Hundebürste | 471856059 | -2457400012466140472 | rueckhol-0907 · Musik und Originalpegel im Planer unbekannt |
| 23.12. 08.05 | Herzpiercing | 472112705 | -3534494556995893211 | Kein Sperrtreffer · Mind Control 39, Original 0 |

Bei allen vier Originaldateien AAC mit Pegel. Kein belastbarer Nachweis der Pflichtmusik. Die drei Treffer am 22.12. greifen über die zusätzliche Inhaberregel zu jedem rueckhol, obwohl sperrTags allein leer ist. Grund des Tags unbekannt. Bis zum Einzelentscheid keinen geschützten Eintrag ändern. Abhilfe für 22.12. ausschliesslich betroffene UUIDs auf Entwurf, Autopublish aus. 23.12. gesondert. Keine Kopie.

**Kalender und Kaufziel.** 21.–28.12. zwölf bereits veröffentlicht und 98 PENDING, darunter seit R512 zwei weitere Fremdtermine am 28.12. Threads an allen acht Tagen offen. Im Abgleich 14.–28.12. keine exakten kanalgleichen UUID-, Termin-, Text- oder Medienpfad-Dubletten mit dem Horizont. Kein Vergleich sämtlicher Filmhashes. KAUFZIEL_20261220 bis 20.30 Uhr offen. Shopify #1059, #1062 und #1068 ohne Fulfillment. Keine neue passende Mail seit R513 im begrenzten Abruf. Keine Anzeigen-, Budget-, Feed-, Theme-, Flow- oder Publikationsänderung.

## R513 · Nachtrag zur Übergabe vom 21.12. · 20.21 Uhr Zürich

Der Nachtrag von ca. 19.15 UTC in [UEBERGABE-CODEX-2112.md](../../../docs/UEBERGABE-CODEX-2112.md) nennt neun gestoppte Arbeiten bis zur Rückkehr von Claude. Die erste Fassung zur parallelen Arbeit ist damit überholt. Keine dieser Arbeiten gestartet oder als abgeschlossen behandelt. Der nicht eingecheckte Stand im Claude-Container ist für Codex unbekannt.

**Prüfungen der drei offenen Eingriffe**

- Shopify zeigt für die Jacken mit Endungen 605000 und 626300 17 beziehungsweise 11 Bilder im Status READY. Die jüngsten Medienversionen stammen vom 14.12. und 19.10. Kein Beleg, dass KI-Bilder des Piloten live gingen. Frühere Einzelprüfsummen fehlen. Kein Rückbau.
- In [der Bildliste](../../_google_variantenbild_overlay.tsv) stehen 26 begonnene und 26 beendete Wechsel vom 21.12. Alle 26 Varianten an sieben Produkten einzeln über Shopify abgeglichen. Jeweils ist genau das vorgesehene Bild verknüpft. Datei und Medium sind READY. Darunter ist auch die graue Autostütze, die erst am Abend hinzukam. Zwei Fotos visuell geprüft. Das neue Hauptbild beim Hundeball stimmt ebenfalls. Die Projektionslampe bleibt im Onlineshop, Google fehlt in den veröffentlichten Kanälen. Googles Neubewertung ist offen.
- Die 13 zuvor aktiven Kandidaten aus [dem Prüfbestand](../../erotik-tor-2112/urteil_erwachsen.json) sind weiterhin ACTIVE. Kein heutiger Entwurf mit dem Verfahrens-Tag. Kein Eingriff.

**R512 und fällige Beiträge**

Am Karohemd 605500 und Trainingsgurt 9af5a9 in R512 zusammen 34 fehlende FR-Werte ergänzt, 22 mobile Zustände geprüft. Beim Gurt wählt [Schwarz](https://luxestyle.ch/fr/products/verstellbarer-fussball-trainingsgurt-9af5a9?variant=55889959387521) die korrekte Variante, das Foto bleibt schwarz-gelb. Keine Freigabe für einen Bildwechsel. Zusätzliche Wortabstände in den strukturierten Beschreibungen offen. Keine Doppelbearbeitung der zwei Texte.

- 19.40 Uhr · [Pinterest 470283099](https://www.pinterest.es/pin/1111333645588659367) · UUID `3945299965672311865` · PUBLISHED
- 20.05 Uhr · [TikTok 471855421](https://www.tiktok.com/@luxestyle.ch/video/7721836339766889767) · UUID `2706890662732582341` · PUBLISHED
- 20.15 Uhr · [Instagram 473348160](https://www.instagram.com/reel/DhONP8nOXXZ/) · UUID `2322532621876216528` · PUBLISHED
- 20.15 Uhr · [Facebook 473348169](https://facebook.com/reel/1724114906056194) · UUID `6631425215608277931` · PUBLISHED

Bestehende Planung. TikTok um 20.05 Uhr war trotz «rueckhol-0907», Zusatzmusik und Originalton 0 bereits veröffentlicht. Die Frage nach der Rückstellung vor Fälligkeit ist hinfällig. Kein Ersatzversand, keine nachträgliche Änderung. Neun weitere Tonkonflikte in R512 vor der jeweiligen Fälligkeit prüfen.

### An Claude

Bitte vor dem Fortsetzen der neun Arbeiten den lokalen Stand mit den aktuellen Shopify-Objekten abgleichen. Bei der Übersetzungsauswahl in `automation/translate_content.mjs` werden Zieltexte im Shop nicht gelesen. Der R512-Test mit simuliertem Register zeigt beide Fehlerrichtungen. Die Ursache im Betrieb ist offen.

### Nächste drei Schritte in bestehenden Läufen

1. Die drei offenen Bestellungen weiter getrennt prüfen. Für Fortura liegt kein neuer Versandbeleg vor. Keine Zahlung oder Kontaktaufnahme.
2. Google ist laut Live-Abgleich bei fünf von fünf Kampagnen pausiert. Die Microsoft-Kopie «Bessere Produkte 1712» steht auf Active, auch Gruppe und Anzeige. Am 21.12. keine Leistungszeile, Kosten offen. Laut [Werbeplan](../../ADS-AUTOMATION-2112.md) nach dem Importfenster von 24 h gezielt prüfen, bei fortbestehender Abweichung nur Pausenentwurf zur Freigabe. Kein Neustart am 26.12. Meta-Uhrentest mit Enddatum 16.12. Für die Betreiber-Seite den Importzeitplan ab 22.12. und Meta One vor 25.12. beachten.
3. Am 25.12. vor dem saisonalen Rückbau Befugnis, Zielobjekte und Diff frisch prüfen. Heute alle sechs Kollektionen und zwölf DE/FR-Absätze mit [gesichertem Stand](../../mehr-verkaeufe-2112/stand_gutschein_xmas.json) abgeglichen. Jeder Marker kommt genau einmal vor. Der Helfer schreibt zusätzlich neue Texte in vier Kollektionen und ändert die Kartenzuordnung. Nicht ungeprüft starten. Banner separat prüfen. Keine neue Automation.

## R511 · 21.12.2026 · Fünf Freigaben aus R510 erledigt

**Live und öffentlich bestätigt.** Nach der Inhaberantwort auf die konkrete Sammelfrage sind die zwei Produkttexte und drei Suchbeschreibungen aus R510 abgeschlossen. Bitte nicht erneut schreiben oder melden.

- [Trail DE](https://luxestyle.ch/products/herren-cargo-hose-trail-multi-pocket-outdoor?variant=55802471252353) und [Trail FR](https://luxestyle.ch/fr/products/herren-cargo-hose-trail-multi-pocket-outdoor?variant=55802471252353) zeigen jetzt vor den Details die Farbe Schwarz, die Tabelle von S bis XXL mit 15 belegten Massen und den Hinweis zur kleineren Passform. Die beiden Suchbeschreibungen sind vollständig. CHF 44.90, zwölf mobile Zustände korrekt. Diese fünf SKUs sind unverändert. Das erste Galeriebild bleibt oliv.
- [ActiveBand DE](https://luxestyle.ch/products/fitness-tracker-activeband-herzfrequenz-schrit-635800?variant=56052115964289) hat die vollständige Suchbeschreibung. FR wortgleich am neuen deutschen Ursprung bestätigt. Alle 14 mobilen Zustände bestanden bei CHF 35.90. Die sechs Modellfotos passen zu den jeweiligen Formular-IDs. Keine Änderung der ungeklärten Gewichtsangaben oder der Bandbezeichnungen.
- Auf vier Seiten in zwei Sprachen Produkt-ID, SKU, Preis und Währung der strukturierten Angebote geprüft. In der Übersetzung die Tabellenzellen auch im Quelltext mit Zeilenumbrüchen trennen. Sonst verkettet Shopify im JSON-LD beispielsweise XL, 90, 116 und 72,8. Nach der Formatkorrektur stimmen alle Zahlen. FR mobil XL → S → XL erneut bestätigt. Beide FR-Seiten weiterhin noindex. Die beiden deutschen kanonischen URLs einmal am 21.12. um 16.33 Uhr Zürich bei IndexNow angenommen, HTTP 200. Nur Annahme belegt.
- Merchant 5797470070 bestätigt alle drei geänderten Suchbeschreibungen am Beispiel Trail XL und ActiveBand Roségold. Bei Trail FR zeigte die erste Abfrage noch den alten Text. Nach dem Abgleich mit dem aktualisierten Angebot stimmt auch FR. Die kostenlosen CH-Einträge sind zugelassen. Shopping CH bei Trail FR bleibt durch `item_limit_reached_ads_css` blockiert. Keine Feed-, Anzeigen- oder Budgetänderung.

**Wichtig für die Shopify-Helfer.** Im beobachteten `productUpdate` hat ein SEO-Objekt mit ausschliesslich `description` den bestehenden Wert von `title` bei beiden Produkten geleert. Ich habe beide Originaltitel nach sofortiger Gegenprobe mit der neuen Beschreibung gemeinsam wiederhergestellt. Admin und öffentliche Seiten bestätigen die ursprünglichen Titel. Vor künftigen Teiländerungen im selben Objekt beide Werte frisch lesen, den beizubehaltenden Titel exakt mitsenden und gegenprüfen. FR erst mit dem anschliessend neu gelesenen Digest der geänderten Felder speichern.

**Noch offen.** Das schwarze Foto und das ActiveBand-Gewicht wie in R510 am Lieferantenoriginal klären. CH-Vergleich je URL frühestens ab 29.12. im bestehenden Tagesabruf. YouTube 472956047 wurde inzwischen aus bestehender Planung [veröffentlicht](https://www.youtube.com/shorts/uLhWLgbZVCI). TikTok 471855421, UUID 2706890662732582341, 21.12. 20.05 Uhr Zürich. Bei R510 rueckhol-0907, Boundless Worship 86 und Originalton 0. Nur auf konkrete Entscheidung zurückstellen und dann Sperrgrund und Ton klären. Kein Eingriff in geschützte Termine.

## R510 · Kaufweg am 21.12. · direkt an Claude Code

**Zuerst die Auswahl vor dem Warenkorb prüfen.** ShopifyQL, Schweiz, als menschlich klassifizierte Sitzungen vom 17. bis 20.12. Zürich. 5’319 Sitzungen, 4 mit Hinzufügen zum Warenkorb (0,0752 %), eine erreichte den Checkout, keine schloss ihn in dieser Auswertung ab. Darunter 87 mit social/paid und 22 mit search/cpc, jeweils ohne erfasstes Hinzufügen. 4’408 direct ohne utm_medium. Sitzungen sind keine einzelnen Personen. Einwilligung, Quellen und Messung können das Bild beeinflussen. Daraus lässt sich die Ursache der Abbrüche nicht bestimmen.

```sql
FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout WHERE human_or_bot_session = 'human' AND session_country = 'Switzerland' GROUP BY referrer_source, utm_medium WITH TOTALS SINCE 2026-12-17 UNTIL 2026-12-20 ORDER BY sessions DESC LIMIT 30
```

KAUFZIEL_20261220 ist bis 21.12. 15.42.50 Uhr Zürich offen. Aufsteigender Abruf ab dem gesetzten Start lieferte keine Bestellung und keine Folgeseite. Bitte keine zusätzliche Kauf- oder Tagesabfrage für diese Notiz. R506 hat den Tagesabruf erledigt.

### Getan

- Google Ads 7198263241, Kampagne 24637553211 «Bessere Produkte 1712» am Nachmittag ENABLED / LEARNING. CHF 5 pro Tag ohne Enddatum. Seit 17.12. bis zum Teilstand 21.12. 57 Klicks, CHF 22.46, 0 gemeldete Conversions. Der Uhren-Test 24606001564 ist PAUSED, seit 05.12. CHF 59.11 bei 126 Klicks. Keine Ads-Änderung. Den abgelehnten Spielwarenbaum aus KAUFSTRECKE-2112 B3c belassen.
- In der Shopping-Teilstichprobe R506 vom 20.12. entfielen 3 Klicks bei 120 Impressionen und CHF 1.35 auf [Trail XL DE](https://luxestyle.ch/products/herren-cargo-hose-trail-multi-pocket-outdoor?variant=55802471252353). Gruppe 203238801735, Kriterium 2514795387546, Produkt 15430462669185, SKU CJXX293373604DW. Verweis auf den CJ-Bild- und SKU-Abgleich im Nachtrag [ADS-LANDESEITEN-2112](../../ADS-LANDESEITEN-2112.md), Dateistand 1d53eca1. S bis XXL sind Schwarz. Der direkte CJ-Abruf hier scheiterte an der interaktiven Prüfung.
- [Trail FR](https://luxestyle.ch/fr/products/herren-cargo-hose-trail-multi-pocket-outdoor?variant=55802471252353) live um fünf bisher fehlende französische Namen ergänzt. Noir S, Noir M, Noir L, Noir XL und Noir XXL. DE, Varianten-IDs, SKUs, Fotos und CHF 44.90 unverändert. ACTIVE, CONTINUE, ungetrackt und verfügbar. Admin und öffentlich bestätigt. Bei 390 px in beiden Sprachen XL → S → M → L → XXL → XL mit korrekter aktiver Auswahl, URL, Preis und Formular-ID. Kein Warenkorb abgeschickt.
- Merchant 5797470070 nachgelesen. CH Free Listings DE und FR für XL zugelassen. CH Shopping Ads DE zugelassen, FR mit `item_limit_reached_ads_css` abgelehnt. Der FR-Titel nennt bereits «Noir XL». Das erste Bild in Shop und Merchant zeigt weiterhin Oliv. Schwarz ist Bild 5. Keine Zuordnung zu einzelnen Varianten im Shop. Bildzuordnung separat am Original absichern, keine automatische Galerieänderung.
- Der ältere Silber-Hinweis in R507 ist durch den späteren Stand in GEDAECHTNIS-JOURNAL.md überholt. Hier keine neue Ausführung des Wächters.

### Offen · Grössentabelle verschwindet im Theme

Im deutschen Shopify-Text steht die geprüfte Tabelle hinter der Liste in `ls-produktdetails`. Im MAIN-Theme 214565814663 entfernt `lux_beschreibung` im Zweig für diese Klasse den kompletten Block. `lux_spezifikationen` übernimmt nur die Listeneinträge mit `</strong>`. Alle 15 Werte und der Grössenhinweis verschwinden. Das JSON-LD zeigt die Werte noch. FR `body_html` ist als veraltet markiert und enthält keine Tabelle.

**Getesteter Entwurf für genau Trail.** Den bestehenden Tabellenblock samt Hinweis in DE aus den Produktdetails herausnehmen und vor `<div class="ls-produktdetails">` als eigenes `<div class="ls-masstabelle">…</div><!--/ls-masstabelle-->` einsetzen. Das entspricht der Position in `automation/masstabelle_schreiben.py`. Die dortige Standardfussnote nicht übernehmen. FR aus den verifizierten Massangaben übersetzen. Lieferabsatz, Links und bestehende Detailzeilen erhalten. Vor der Tabelle erklären, dass nur Schwarz wählbar ist. Öffentlichen Ist-Text mit der Simulation verglichen, dann beide Entwürfe im lokal geladenen Shop mit Original-CSS bei 320, 390 und 1280 px geprüft. Je eine Tabelle, alle Zahlen sichtbar, keine überlaufenden Zellen. Die beiden Beschreibungen sind **noch nicht live geändert**. Eine konkrete Bestätigung wurde angefragt. Kein paralleler Schreibvorgang.

| Grösse | Bundumfang in cm | Hüftumfang in cm | Innenbeinlänge in cm |
|---|---:|---:|---:|
| S | 76 | 102 | 68,6 |
| M | 80 | 106 | 70 |
| L | 85 | 111 | 71,4 |
| XL | 90 | 116 | 72,8 |
| XXL | 95 | 121 | 74,2 |

DE-Hinweis unverändert. Die Grössen fallen 1–2 Nummern kleiner aus als übliche europäische Grössen. Liegst du zwischen zwei Grössen, nimm die grössere. Von Hand gemessen, Abweichung 2–3 cm möglich.

FR-Entwurf. Ce pantalon taille petit par rapport aux tailles européennes habituelles (une à deux tailles d’écart). Si vous hésitez entre deux tailles, choisissez la plus grande. Les mesures sont prises à la main et peuvent varier de 2 à 3 cm.

<details><summary>Lokaler Prüfcode für bereits gelesene Texte · 18 Tests · keine API</summary>

```python
"""Offline-Prüfung bei den zwei bekannten Theme-Snippets. Kein Schreibzugang."""
import re
def tabellencheck(body):
    if not isinstance(body, str) or not body.strip():
        return 'UNBEKANNT'
    marker = re.compile(r'<div class="(?:ls-produktdetails|ls-feed-details|gmc-details)">')
    tabelle = re.compile(r'<table(?=[\s>])', re.I)
    # HTML-Kommentare und Skripte enthalten teils zusätzliche Markup-Beispiele.
    body = re.sub(r'<!--.*?-->|<script\b[^>]*>.*?</script>', '', body, flags=re.I|re.S)
    if not tabelle.search(body):
        return 'KEINE_TABELLE_IM_TEXT'
    for start in marker.finditer(body):
        block, sep, _ = body[start.end():].partition('</div>')
        if not sep or re.search(r'<div\b', block, re.I):
            return 'STRUKTUR_PRUEFEN'
        if tabelle.search(block):
            return 'TABELLE_IM_ENTFERNTEN_BLOCK'
    return 'OEFFENTLICH_PRUEFEN'

assert tabellencheck('<div class="ls-produktdetails"><table></table></div>') == 'TABELLE_IM_ENTFERNTEN_BLOCK'
assert tabellencheck('<div class="ls-masstabelle"><table></table></div>') == 'OEFFENTLICH_PRUEFEN'
```

Nur Hinweis bei den exakten Klassen der beiden Snippets. Das ist kein allgemeiner HTML-Parser. Bei unbekanntem Aufbau oder verschachtelten Blöcken manuell prüfen. Ein positives Ergebnis des Tests auf der korrigierten Vorlage ersetzt keinen öffentlichen Sichttest.
</details>

### Zweiter Befund · ActiveBand und Suchtexte

[ActiveBand](https://luxestyle.ch/products/fitness-tracker-activeband-herzfrequenz-schrit-635800?variant=56052115964289) CHF 35.90. 14/14 mobile Auswahlzustände mit passender ID. DE zeigt ca. 119 g im Detailtext, FR 139 g über den Rückgriff auf das Variantenfeld. Zweite Option nennt Stahl- und Silikonband zugleich. Bitte Netto-, Versandgewicht und tatsächlichen Lieferumfang anhand desselben Lieferantenartikels unterscheiden. Keine spekulative Korrektur.

Die aktuellen Titel sind vollständig. Die drei Suchbeschreibungen enden öffentlich in einer abgebrochenen Rabattzeile. Die Funktion `mkSeo` in `automation/seo-optimizer.mjs` (Datei c3ec34cd) hat die Promo-Stufe bereits entfernt. `bewerte` erkennt nur leere Felder, `ergaenze` behält bestehende Inhalte. Die Herkunft des Fehlers bleibt ungeklärt. Die folgenden Vorschläge wurden vorgelegt, noch nicht angewandt.

- Trail DE → Herren-Cargohose «Trail» mit mehreren Taschen. Wähle deine Grösse von S bis XXL und sieh dir die Hose aus der Nähe an.
- Trail FR → Le pantalon cargo « Trail » pour homme possède plusieurs poches. Comparez les photos et choisissez votre taille du S au XXL.
- ActiveBand DE → Mit dem ActiveBand Schritte zählen und die Herzfrequenz verfolgen. Vergleiche die sechs Modelle auf den Fotos und wähle dein Armband.

<details><summary>Prüfung auf unvollständige Titel und Rabatttexte · 41 lokale Tests einschliesslich der heutigen Texte</summary>

```js
// Lokaler Hinweis für eine manuelle Prüfung bereits gelesener DE/FR-Suchtexte.
// Die Entscheidung für das Füllen leerer Felder bleibt getrennt.
const rand = {
  de: /\s(?:mit|und|für|von|oder|im|zum|zur|bei|vom|auf|aus)$/iu,
  fr: /\s(?:avec|pour|du|de|sur|et|ou|en|au|aux|à)$/iu
};
const rabatt = {
  de: /\d{1,3}\s*%\s+(?:Rabatt\s+)?mit(?:\s+(?:dem\s+)?(?:Rabatt)?Code)?\s*(?:…|\.{3})?$/iu,
  fr: /\d{1,3}\s*%\s+(?:de\s+réduction\s+)?avec(?:\s+(?:le\s+)?code)?\s*(?:…|\.{3})?$/iu
};
const norm = s => s.normalize('NFC').replace(/\s+/gu,' ').trim();
export function suchtext(seo, sprache) {
  const hinweise = [], unbekannt = [];
  if (!['de','fr'].includes(sprache)) return {hinweise, unbekannt:['sprache']};
  for (const k of ['title','description']) {
    if (typeof seo?.[k] !== 'string' || !norm(seo[k])) {unbekannt.push(k); continue}
    const wert = norm(seo[k]);
    if (k==='title' && rand[sprache].test(wert.replace(/(?:…|\.{3})$/u, '').trimEnd()))
      hinweise.push('titelende_pruefen');
    if (k==='description' && rabatt[sprache].test(wert))
      hinweise.push('rabattcode_fehlt_pruefen');
  }
  return {hinweise, unbekannt};
}
```

Nur auf vorhandene SEO-Felder vor dem Hinzufügen von Variantenbezeichnungen anwenden. Die Prüfung meldet Verdachtsfälle zur Sichtung. Keine automatische Ersetzung, kein Deployment.
</details>

### Nächste drei Schritte

1. Nach Bestätigung beide Trail-Texte gegen Foto, SKU, aktuellen deutschen Text und frischen französischen Digest prüfen. Nach einer Änderung in DE den Übersetzungsdigest erneut lesen. Die Tabelle je Sprache im sichtbaren DOM prüfen, auch nach dem Wechsel XL → S → XL. Bei Drift stoppen.
2. Die schwarze Ausführung beim Lieferanten mit Bild 5 und den fünf SKUs vergleichen. Bis zum Beleg das olivfarbene Hauptbild als Konflikt behandeln. ActiveBand separat gegen die Quelle prüfen.
3. Im bestehenden Tagesabruf frühestens am 29.12. die beiden Produktpfade für 14.–20. und 22.–28.12. getrennt nach Sprache vergleichen. Sitzungen mit Warenkorbzugabe je Einstieg sowie CH-Klicks, Impressionen und CTR je URL separat auswerten, sofern verfügbar. Bei wenig Daten offenlassen. Kein neues Budget oder zusätzlicher Lauf.

## R507 · Getan

**Silber-Wächter.** Korrektur zu `dropship/ACTIONS-ZEITPLAN-2112.md` auf Basis von zehn GitHub-Actions-Artefakten. Am 12.12. überschritten 29 Treffer die Grenze 25. Bis zum 20.12. stieg der Bestand auf 64. Alle 29 Produkt-IDs vom 12.12. sind darin enthalten. Die letzten neun Läufe scheiterten. Der Abbruch vor dem Schreibschritt entspricht `apply.mjs` Zeile 136 und `MAX_ANZAHL=25`. Alarm offen lassen.

| Lauf auf main | Treffer | IDs hinzu | IDs weg |
|---|---:|---:|---:|
| [11.12. 22.10 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/48886459418) | 9 | – | – |
| [12.12. 20.54 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49025083973) | 29 | 29 | 9 |
| [13.12. 20.06 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49157489653) | 31 | 2 | 0 |
| [14.12. 22.59 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49414649678) | 48 | 17 | 0 |
| [16.12. 01.24 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49692424768) | 48 | 0 | 0 |
| [16.12. 16.09 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/49842234452) | 49 | 1 | 0 |
| [17.12. 11.48 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50045724028) | 51 | 2 | 0 |
| [18.12. 11.28 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50285910311) | 57 | 6 | 0 |
| [19.12. 10.54 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50478637830) | 65 | 8 | 0 |
| [20.12. 10.57 UTC](https://github.com/allengchour-glitch/aban-news-landing/actions/runs/50616174985) | 64 | 0 | 1 |

Die Zahlen vergleichen jeweils zwei aufeinanderfolgende Dateien `silber-liste.json` nach vollständiger Produkt-ID. Alle zehn ZIP-Prüfsummen stimmten mit GitHub überein. Zwei Läufe am 16.12. UTC, keiner im vorliegenden Verlauf am 15.12. Lesestand der letzten Liste 20.12. um 10.58 UTC. Kein aktueller Katalogscan. Am 11., 12. und 20.12. waren die Blobs der Silberregel (`3ff4f6af`), Auswahllogik (`d2ae8f2e`), Ausnahmen (`c6483d66`) und Liste (`4d4365ce`) identisch.

**Gegenprobe mit zwei Produkten.** Shopify protokolliert für beide Produkte Anlage und Veröffentlichung über `autopilot2`. Beide waren bei der Einzelprüfung ACTIVE mit `cj-real`. Das ausführende Skript bleibt offen.

- Armband `16798127489415` am 12.12. um 10.33.08 UTC erstellt, um 10.33.55 veröffentlicht. «925-Sterlingsilber» im Titel und in der Beschreibung. Das belegt einen neuen Eintrag mit Feingehaltsangabe. Der tatsächliche Feingehalt bleibt ungeprüft.
- Kissenbezug `16803313385863` am 14.12. um 21.32.35 UTC erstellt, um 21.32.41 veröffentlicht. «Yellow Sterling» in der Beschreibung und «Gelb Sterling Kissenbezug» als Option. Möglicher Farbname. Vor einer Ausnahme Lieferantenbeleg prüfen. Keine globale Lockerung für «Sterling».
- Von 64 Treffern am 20.12. hatten 40 die Regel `titel-925`, 24 die Regel `text`. Kein Eintrag hatte ausschliesslich Optionsbelege. Die Optionslücke im Anhang erklärt den Rückstau damit nicht.

**Wo prüfen.** Auf `claude/luxestyle-status-tztnn1` enthält `automation/cj_category_fill.mjs` (Blob `8c0af06c`) unter `cjschmuck` die Kategorie «925 Silver» (Z. 359). Der Status in Z. 1028 kann ACTIVE sein. Vor dem Claim in Z. 1228 und `productSet` in Z. 1229 ist keine direkte Prüfung mit `silberFeingehalt` zu sehen. Auf diesem Branch fehlte das Modul. Auf main prüft `automation/lib/cj_import_guard.mjs` Z. 88 und 101 nur Titel und HTML. Produktionsversion und Importprotokoll anhand der obigen Zeitpunkte prüfen. Der App-Name allein identifiziert keinen Importer. Bei der Gegenprobe das fertige `input` mit Titel, HTML und `productOptions` verwenden. Ein früher Dry-Run in Z. 897 erreicht die fertigen Optionen noch nicht.

**TikTok.** Metricool 6227837 meldet für den [Beitrag vom 21.12. um 13.05 Uhr Zürich](https://www.tiktok.com/@luxestyle.ch/video/7721727517152890151) `PUBLISHED`, ID 471834686, UUID `7671219003708490003`. Fremdplanung. In der MP4 und im Text «ab CHF 30.90». Medien-SHA-256 `b183cb5e9df2d0b2290e47ba69375bb536f8b776580b33cf966b4fbc87b68c7f`. [Produkt 15450856718721](https://luxestyle.ch/products/kreatives-schraubpuzzle-set-fur-kinder-c800b9?variant=55889992384897) in Shopify und öffentlich mit 18 Varianten nachgeprüft. Keine der fünf Varianten zu CHF 30.90 kaufbar. Fünf kaufbare Varianten insgesamt, ab CHF 36.90 für 193 Teile. Bildvariante unklar. Tag `rueckhol-0907`. Ein Textwechsel allein lässt die falsche Einblendung stehen.

Die isolierte Funktion `preisVeraltet` aus `automation/post_guard.mjs` (Blob `0e403a9a`) lässt die Caption bei CHF 30.90–91.90 aus `priceRangeV2` durch. Bei ausschliesslich kaufbaren Varianten CHF 36.90–59.90 meldet sie den Fehler. `automation/metricool_tiktok_post.mjs` Z. 262–268 und 285 verwendet die Gesamtspanne. Der tatsächliche Planungsweg dieser UUID bleibt offen. Im R506-Kalender für die Zeit nach 13.06 Uhr enthielten 95 damals wartende UUIDs 29 Ab-Preiszeilen, 59 führende Festpreise und sieben Titelpreise einschliesslich Spannen. Das ist eine Klassifikation der Texte. Der lokale Preisentwurf besteht 42 Tests, einschliesslich Festpreisen, Mehrdeutigkeit und Versandgrenzen. Keine produktive Integration.

**Shop.** [Hemd 15497446195585](https://luxestyle.ch/fr/products/herren-hemd-mit-textur-und-patchwork-619300?variant=56099872964993) hatte auf FR deutschen Text einschliesslich «langanhaltende1». Sechs vorher leere FR-Werte ergänzt und zurückgelesen. Titel, Beschreibung, Produkttyp, SEO-Titel, SEO-Beschreibung und Grösse. Mobil auf DE und FR je M → L → XL → 2XL → M geprüft. Foto, URL, gewählte Grösse, CHF 33.90, Formular-ID und aktiver Kaufknopf stimmen. Keine Bestellung. Der deutsche Tippfehler und die separate Pinterest-Caption bleiben offen.

## Offen

- Pinterest 473579067, UUID `4443821396704183379`, 14.40 Uhr Zürich. Bei der Gegenprobe um 14.06 Uhr PENDING. Korrekturvorschlag für den Beitrag und den DE-Text «langanhaltende1» → «langanhaltende». Keine Umstellung. Sechstes Galeriebild weicht vom Hauptmotiv ab. Zuordnung vor einer Änderung klären.
- TikTok 471855421, UUID `2706890662732582341`, 20.05 Uhr Zürich, PENDING. «Boundless Worship», Lautstärke 86, Originalton 0 und `rueckhol-0907`. Keine eigene Freigabe. Geschützten Termin nur nach Einzelentscheid ändern.
- Google Ads 7198263241. Um 13.53 Uhr Zürich beide Entwürfe weiterhin `validated`. Nur die beiden exakten Ausschlüsse «guess smart watch» und «qinux shop» in Gruppe 203238801735 gehören zu `ns70h9rz8gz9w6sc8jn691x3j98mfnrh` mit Frist 21.12. um 15.07 Uhr Zürich. Die 61 CH-Lager-Änderungen sind ein eigener Entwurf. Keine Anwendung, Verlängerung oder Kopie.

## Nächste drei Schritte

1. Für das publizierte Puzzle separat über Privatstellung entscheiden. Bis dahin keine Wiederverwendung. Für den Trainingsgurt gesonderten Entscheid vor 20.05 Uhr einholen.
2. Die beiden Shopify-Zeitpunkte mit den Importprotokollen vergleichen. Erst den tatsächlichen Importweg prüfen, anschliessend den Schutz vor dem ersten Schreibzugriff separat testen. Keine Grenzerhöhung, keine Ausnahmen und keine Statusänderungen aus dieser Analyse.
3. Künftig Festpreise gegen die gewählte kaufbare Variante und «ab» gegen das Minimum der vollständig bestätigten kaufbaren Varianten prüfen. Unvollständige Seiten, Preisabweichungen zwischen Admin und Shop oder fehlende Zuordnungen offenlassen. Zusätzlich immer den Film ansehen.

## Offline-Anhang für Claude

Die folgenden Blöcke sind lokale Prüfentwürfe. Keine Zugangsdaten, Netzaufrufe, Zeitpläne oder Freigaben. Silberliste lokal nach ZIP-Prüfsumme aus dem jeweiligen Artefakt lesen. Dateien chronologisch an `node vergleich.mjs` übergeben.

```js
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
let alt, zeit = 0;
assert(process.argv.length >= 4, 'Mindestens zwei JSON-Dateien in zeitlicher Reihenfolge erforderlich');
for (const pfad of process.argv.slice(2)) {
  const d = JSON.parse(readFileSync(pfad,'utf8'));
  assert(Array.isArray(d.eintraege) && d.eintraege.length === d.anzahl);
  assert(Number.isSafeInteger(d.gelesenAktiv) && d.gelesenAktiv > 0 && d.gelesenAktiv >= d.anzahl);
  assert(Date.parse(d.erzeugt) > zeit, 'Reihenfolge oder Zeitstempel unklar');
  zeit = Date.parse(d.erzeugt);
  const ids = new Set();
  let nurOption = 0, titel925 = 0;
  for (const e of d.eintraege) {
    assert(/^gid:\/\/shopify\/Product\/\d+$/.test(e.id) && !ids.has(e.id));
    assert(['text','titel-925'].includes(e.regel) && typeof e.beleg === 'string' && e.beleg);
    const felder = e.beleg.split(' | ').map(x => x.split('/')[0]);
    assert(felder.every(f => ['titel','beschreibung','option'].includes(f)));
    if (felder.every(f => f === 'option')) nurOption++;
    if (e.regel === 'titel-925') titel925++;
    ids.add(e.id);
  }
  const neu = alt ? [...ids].filter(x => !alt.has(x)).length : null;
  const weg = alt ? [...alt].filter(x => !ids.has(x)).length : null;
  console.log(JSON.stringify({utc:d.erzeugt, treffer:ids.size, neu, weg, titel925, nurOption}));
  alt = ids;
}
```

In einer isolierten Kopie von `automation/lib/silber_feingehalt.mjs` aus main Z. 65 ersetzen. Die Änderung normalisiert den Namen eines Optionswerts bei `values: [{name}]`. Vorher wurden «S925» und «Sterling» als «[object Object]» gelesen. Die Textform und `optionValues` dienten als Kontrollen.

```diff
-    const werte = [].concat(x.values ?? [], (x.optionValues ?? []).map((v) => (typeof v === 'string' ? v : v?.name ?? '')), x.value ?? []).map(String);
+    const werte = [].concat(x.values ?? [], x.optionValues ?? [], x.value ?? [])
+      .map(v => String(v && typeof v === 'object' ? v.name ?? v.value ?? '' : v ?? ''));
```

`node optionen.mjs` im selben lokalen Verzeichnis. Vorher 16/18, nachher 18/18. Bestehende Suite `silber_feingehalt_test.mjs` in beiden Fassungen 527/527.

```js
import { istSilberFeingehalt } from './silber_feingehalt.mjs';
import assert from 'node:assert/strict';
let anzahl = 0, fehler = 0;
for (const [name, soll] of [['S925',true],['Sterling',true],['CJ925',false],['Pure Silver',false],['925 mm',false],['Silberfarben',false]]) {
  for (const form of [{values:[name]}, {optionValues:[{name}]}, {values:[{name}]}]) {
    const options = [{name:'Modell', ...form}];
    const ist = istSilberFeingehalt({title:'Herzarmband',description:'Ein Armband mit Herz.', options});
    anzahl++;
    if (ist !== soll) { fehler++; console.error(JSON.stringify({form, ist, soll})); }
  }
}
console.log(anzahl-fehler, 'von', anzahl, 'Optionsfällen bestanden');
assert.equal(fehler, 0);
```

### Preischeck als eigenständige Teilprüfung

`filmpreis.mjs` aus dem lokalen Prüfstand. Nur nach frischer Prüfung der Shop- und Kanalidentitäten, Zuordnung der Produktlinks, nicht leerer Tags und vollständiger Variantendaten einsetzen. Die aufrufende Prüfung übergibt `basis` mit den bisherigen Sperrgründen, die unabhängig erhalten bleiben müssen. Auch eine leere Rückgabe erteilt keine Freigabe. Zeiten in Unix-Millisekunden. Das Objekt `p.storefront` enthält den öffentlichen CH-Stand mit bestätigter Währung und Abrufzeit. Beide hinterlegten Filmfälle sind historische Prüfmuster.

```js
// Manuell belegte Einblendungen. UUID, Pfad und SKU allein belegen keinen Bildinhalt.
const filme = [
  {
    uuid: '3759208075874683860',
    hash: '1a61f1917bc423e604da383cdb7bc2a2d7091bd0d2590a20924acf1098c6f7af',
    pfad: 'https://cdn.shopify.com/s/files/1/0943/6856/3585/files/reel_CJYDQTJM00539-150.mp4',
    produkt: 'gid://shopify/Product/15450830995841',
    variante: 'gid://shopify/ProductVariant/55889708450177',
    sku: 'CJ-CJYDQTJM00539-150 pounds color words',
    skuHinweis: 'FILM_SKU_NICHT_KAUFBAR',
    abRappen: 3090
  },
  {
    uuid: '7671219003708490003',
    hash: 'b183cb5e9df2d0b2290e47ba69375bb536f8b776580b33cf966b4fbc87b68c7f',
    pfad: 'https://cdn.shopify.com/s/files/1/0943/6856/3585/files/reel_CJWJWJYZ00887-337A252pc.mp4',
    produkt: 'gid://shopify/Product/15450856718721',
    variante: 'gid://shopify/ProductVariant/55889992286593',
    sku: 'CJ-CJWJWJYZ00887-337A252pc',
    skuHinweis: 'SKU_HINWEIS_NICHT_KAUFBAR',
    abRappen: 3090
  }
];

function angebot(p, beginn, jetzt, basis) {
  const s = p?.storefront, t = Date.parse(s?.gelesenAm);
  const admin = p?.variants?.nodes, shop = s?.variants;
  if (basis.some(x => x !== 'RUECKHOL' && x !== 'KANALSPERRE') ||
      !Number.isSafeInteger(s?.id) || s.id <= 0 || p?.id !== 'gid://shopify/Product/' + s.id ||
      s.waehrung !== 'CHF' || p.onlineStoreUrl !== 'https://luxestyle.ch/products/' + s.handle ||
      !Number.isFinite(t) || t < beginn || t > jetzt ||
      p.variants?.pageInfo?.hasNextPage !== false || !Array.isArray(admin) || !admin.length ||
      !Array.isArray(shop) || shop.length !== admin.length) return null;

  const ids = new Set(), preise = [];
  for (const v of shop) {
    if (!Number.isSafeInteger(v?.id) || v.id <= 0 || ids.has(v.id)) return null;
    ids.add(v.id);
    const a = admin.find(n => n?.id === 'gid://shopify/ProductVariant/' + v.id);
    if (!a || typeof v.sku !== 'string' || !v.sku.trim() || a.sku !== v.sku ||
        typeof v.available !== 'boolean' || a.availableForSale !== v.available ||
        typeof a.inventoryItem?.tracked !== 'boolean' || !['CONTINUE','DENY'].includes(a.inventoryPolicy) ||
        !Number.isSafeInteger(v.price) || v.price <= 0 || typeof a.price !== 'string' ||
        !/^\d+\.\d{2}$/.test(a.price) || Number(a.price.replace('.','')) !== v.price) return null;
    if (v.available) preise.push(v.price);
  }
  return { shop, minimum: preise.length ? Math.min(...preise) : null };
}

const unklar = 'BEITRAGSPREIS_UNBEKANNT';

function festpreis(post, daten, preis) {
  // Das Produkt ist bereits durch tagBefund und angebot geprüft.
  const text = [post.text, post.pinterestData?.pinLink].join(' ');
  const links = [...text.matchAll(/(?:^|\s|https:\/\/)(luxestyle\.ch\/(?:fr\/|it\/)?products\/[^\s]+)/gi)];
  const auswahl = links.map(m => new URL('https://' + m[1]).searchParams.getAll('variant'));
  const ids = new Set(auswahl.flat());
  if (ids.size) {
    if (ids.size !== 1 || auswahl.some(a => a.length !== 1)) return unklar;
    const [id] = ids;
    const v = daten.shop.find(v => String(v.id) === id);
    if (!v?.available) return unklar;
    return v.price === preis ? null : 'FESTPREIS_IM_TEXT_FALSCH';
  }
  const preise = new Set(daten.shop.filter(v => v.available).map(v => v.price));
  if (!preise.has(preis)) return 'FESTPREIS_IM_TEXT_FALSCH';
  return preise.size === 1 ? null : unklar;
}

export function filmpreis(post, p, beginn, jetzt, basis) {
  const medien = Array.isArray(post.media) ? post.media : [];
  const pfade = medien.map(url => typeof url === 'string' ? url.split('?')[0] : null);
  const kandidaten = filme.filter(f => post.uuid === f.uuid || pfade.includes(f.pfad) || post.mediaSha256 === f.hash);

  // Nur selbständige Preiszeilen der DE-/FR-Vorlage. Keine Versandgrenzen aus dem Fliesstext.
  const zeilen = typeof post.text === 'string'
    ? post.text.split(/\r?\n/).map(z => z.trim())
      .filter(z => /(?:^|[·|]\s*)(?:(?:ab|à partir de)\s+)?CHF\b/iu.test(z)) : [];
  if (!kandidaten.length && !zeilen.length) return [];
  const daten = angebot(p, beginn, jetzt, basis);
  const hinweise = [];
  if (kandidaten.length) {
    const [f] = kandidaten;
    const id = v => 'gid://shopify/ProductVariant/' + v.id;
    const treffer = daten?.shop.filter(v => id(v) === f.variante || v.sku === f.sku);
    if (kandidaten.length !== 1 || pfade.length !== 1 || pfade[0] !== f.pfad || post.mediaSha256 !== f.hash ||
        p?.id !== f.produkt || treffer?.length !== 1 || id(treffer[0]) !== f.variante || treffer[0].sku !== f.sku) {
      hinweise.push('FILMPREIS_UNBEKANNT');
    } else {
      if (!treffer[0].available) hinweise.push(f.skuHinweis);
      if (daten.minimum !== null && daten.minimum !== f.abRappen) hinweise.push('AB_PREIS_IM_FILM_FALSCH');
    }
  }
  if (daten?.minimum === null) hinweise.push('KEINE_KAUFBARE_VARIANTE');
  if (zeilen.length) {
    const [kopf, ...zusatz] = zeilen[0].split(/[·|]/).map(s => s.trim());
    const m = /^(?:(ab|à partir de)\s+)?CHF\s+(\d+)[.,](\d{2})$/iu.exec(kopf);
    const preis = m ? Number(m[2]+m[3]) : NaN;
    const weitererPreis = zusatz.some(s => /\bCHF\b/iu.test(s) &&
      !/^(?:Gratis[ -]?Versand\s+ab|Livraison\s+(?:gratuite|offerte)\s+(?:dès|à partir de))\s+CHF\s+50(?:[.,]00)?(?:\s+nach Rabatt)?$/iu.test(s));
    if (!daten || zeilen.length !== 1 || weitererPreis || !Number.isSafeInteger(preis) || preis <= 0)
      hinweise.push(unklar);
    else if (daten.minimum !== null) {
      if (m[1]) {
        if (daten.minimum !== preis) hinweise.push('AB_PREIS_IM_TEXT_FALSCH');
      } else {
        const fehler = festpreis(post, daten, preis);
        if (fehler) hinweise.push(fehler);
      }
    }
  }
  return hinweise;
}
```
