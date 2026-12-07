# 00 · Synthese — Kunden-Hebel-Lauf 07.12.2026

Stand 07.12.2026 ca. 09:30–10:40 UTC, **nur gelesen**. Grundlage: die acht Berichte `01_trichter` … `08_sortiment` (Google-Nachlauf = `03_google`), die Nachträge der Orchestrierung
(Fortura, Meta-Identität, «Betreiber liest höchstens drei Zeilen», PageSpeed 429, Rizinus-Regel) und eigene Nachmessungen (Abschnitt 3). Im Shop, Theme, Klaviyo, in Werbekonten, Metricool
und Merchant Center wurde nichts geändert; einzige Schreibstelle ist diese Datei. Das Repo ist öffentlich: keine Namen, Adressen, Zugänge; Kunden nur als Zahl.
Marken: **GEMESSEN** = heute selbst abgefragt, **RECHNUNG** = aus gemessenen Zahlen, **SETZUNG** = Annahme.

## 1. Kurzfassung

1. **Der Engpass ist der Verkehr.** GEMESSEN (ShopifyQL, nur echte Besucher, 07.12. ~09:30 UTC): 30 T 1'327 Sitzungen → 75 Warenkörbe → 40 Kassen → 11 Käufe (0,83 %); 7 T 350/19/13/4. Heute 08:37 UTC kam #1055 (14 Bestellungen seit 15.11., 2 voll erstattet).
2. **Alle Gratis-Hebel der Spähtrupps zusammen: höchstens +0,3 bis +0,8 Kunden/Woche**, die meisten ≤ 0,1. Sie sind unten gestrichen, zusammengefasst oder als «Schutz/Vorarbeit» gekennzeichnet.
3. **Gekaufte Klicks kaufen hier nicht.** GEMESSEN (CH, 180 T): TikTok-Anzeigen 624 Sitzungen → 4 Warenkörbe, 0 Käufe (obere 95-%-Grenze der Kaufquote 0,48 %); Google-Anzeigen 57 Sitzungen → 0 Käufe; Google-Gratis-Einträge 129 → 4 Käufe (3,1 %). Ein zusätzlicher Kunde kostet netto etwa CHF 22–95 (Google Shopping) bzw. 30–330 (Meta, wahrscheinlich ≈ 100). Der einzige Kanal, der je Kunde statt je Klick bezahlt, ist die Shop-Kampagne; ihr Break-even liegt bei CAC ≈ 14 (nicht 16).
4. **Ehrliche Summe:** +0,5 bis +2,0 Kunden/Woche (Mitte ≈ +1,2) solange die vorbezahlten Tests laufen (bis ≈ 16.–19.12.), danach +0,3 bis +0,5; ohne Klick-Budget +0,3 bis +0,8. Heute ≈ 3 Bestellungen/Woche.
5. **Vier Korrekturen an den Spähtrupps** (Abschnitt 4): Rizinus-Massnahmen widersprechen der Betreiber-Linie; «CAC 6.99 gemessen» ist nicht der Preis bei CAC 16; «1'807 Fasnacht-Produkte» sind 909 aktive; trichter-1 (ChatGPT-Kasse prüfen) hat der Betreiber am 26.11. schon erledigt.

## 2. Rangliste (höchstens acht Sitzungs-Massnahmen; Formel: Kunden/Woche × Sicherheit ÷ Sitzungs-Stunden)

| Rang | Massnahme | wer | Kunden/Woche (Mitte) | Sicherheit | h | Score |
|---:|---|---|---|---|---:|---:|
| 1 | Google-Uhren-Test: Gebot 0.30 → 0.55 oder beenden; Pyjama am 09.12. pausieren | beide | +0,2…+0,9 (0,5), nur bis das Restguthaben (~CHF 40) leer ist | 0,25 | 0,4 | 0,31 |
| 2 | Shop-Kampagne (Autopilot): Region Schweiz, CAC 14, ROAS 2.4, 14 Tage messen | beide | +0,2…+0,6 (0,4) | 0,25 | 0,5 | 0,20 |
| 3 | Meta-Test CHF 100 freischalten (Identität), Karussell aus verkauften Produkten | beide | +0,3…+1,0 in ~1 Woche (0,5) | 0,25 | 1,5 | 0,08 |
| 4 | Lieferzusage nach Messung + Fortura-Mailweg (Schutz) | sitzung | +0,05…+0,15 | 0,5 | 2,0 | 0,03 |
| 5 | Google-Gratis-Kanal absichern + LED-Leuchte zurück + Wächter | sitzung | +0,03…+0,1 | 0,5 | 2,5 | 0,01 |
| 6 | Klaviyo: Erstattete aus der Bewertungsbitte, Puls-Wächter (Beweise vor 24.12.) | sitzung | 0…+0,05 | 0,5 | 1,5 | 0,01 |
| 7 | Fasnacht + Valentinstag: Seiten, FAQ, Anlass-Fenster (Vorarbeit mit Fenster) | sitzung | 0 bis Januar, danach ≈ +0,1 (Median 0,4 / Erwartung 0,9 Kunden bis 10.02.) | 0,3 | 7,5 | 0,00 |

Die Reihenfolge folgt der Formel (Kunden je Sitzungs-Stunde), nicht dem Geld: je Kunde gerechnet ist die Shop-Kampagne die billigere Quelle (netto ≈ 0 statt −22…−95, Abschnitt 5); wer auf den Preis schaut, stellt Rang 2 vor Rang 1. Rang 1 bis 3 sind die drei Betreiber-Schritte (Abschnitt 3), Rang 4 bis 7 macht die Sitzung allein.

## 3. Drei Betreiber-Schritte (nach erwarteten Kunden je Minute seiner Zeit; drei Zeilen reichen)

1. **«Uhren 0.55 ja»** oder **«Uhren aus»** — ein Satz im Chat (0,5 Min.). Gebot CHF 0.30 → 0.55, Budget CHF 5/Tag, Stopp-Regeln bleiben; ohne Wort bleibt der Test bei 26 Impressionen in 35 Stunden und sagt nichts. Erwartung 0,5 Kunden für ≈ CHF 35 (nur Restguthaben).
2. **Autopilot (3 Min.)**: https://admin.shopify.com/store/au3j0y-hq → «Growth» → «Autopilot» → Guardrails → «Bearbeiten»: Region **Schweiz**, CAC **14.00**, Ziel-ROAS **2.4**, Rest unverändert, «Speichern»; in «Pending actions» die SEO-Aktion NICHT genehmigen. Antwort: `Autopilot gesetzt am <TT.MM.>: Region Schweiz, CAC 14.00, ROAS 2.4` + Screenshot.
3. **Meta-Identität (10 Min.)**: https://business.facebook.com/business-support-home → «Identität bestätigen» (Werbekonto «Luxestyle.ch»), absenden (Meta prüft bis 2 Werktage), danach im Chat `Meta verifiziert`. Erwartung nur ≈ 0,5 Kunden für die ohnehin eingezahlten CHF 100 (Kaltverkehr, Abschnitt 4).

## 4. Nachgemessen (selbst, 07.12.) und Korrekturen

| Aussage der Spähtrupps | Ergebnis |
|---|---|
| Trichter 30 T 1'318/74/39/10, 7 T 341/18/12/3; letzte Bestellung 04.12. | Bestätigt, aktueller: 7 T 350/19/13/4, 14 T 685/36/22/5, 28 T 1'243/69/38/9, 30 T 1'327/75/40/11. **Letzte Bestellung ist #1055 (07.12. 08:37 UTC).** |
| Shop-Kampagne 90 T: CHF 41.91, 6 Kunden, ROAS 4,92, CAC 6,99 | Bestätigt (`shop_campaign_insights`). **Korrektur:** Tagesreihe 07.11. 4.21 · 11.11. 4.21 · 25.11. 9.50 · 26./27./30.11. je 8.00 = je Kunde genau das gesetzte CAC. 6,99 ist ein Mischwert; bei CAC 14/16 kostet jeder Kunde 14/16. Alle 6 Shop-App-Bestellungen (#1037, #1040, #1047–#1050) sind diese Kunden (Tag und Betrag je Zeile gleich); #1047 erstattet → 5 behalten, CHF 8.38 je behaltenem. Seit 01.12. 0. |
| Break-even bei CAC 16 (Gewinn CHF 16.24 je Bestellung) | **Teilweise:** je Bestellung aus unitCost (inkl. Fracht, konservativ), echten Zahlgebühren und Versandertrag: die 6 Kampagnenkunden Σ CHF 85.23 vor CAC (Ø 14.2; 5 behaltene Ø 18.64, kleinster 12.63, 1 erstattet −7.98). Break-even-CAC ≈ 14: bei CAC 12 +2.2, 14 ≈ 0, 16 −1.8 je Kunde. |
| Höheres CAC bringt mehr Reichweite | **Unsicher:** `SHOP-APP-KAMPAGNE-2611.md` (02.12.): Guardrails gelten laut Shopify-Hilfe nur für künftige Taktiken. Bei CAC 12 (seit 02.12.) 0 Kunden in 5–7 Tagen, bei CAC 8 vorher 4 in 6 Tagen (Black Week). Region stand am 05.12. auf «Alle Regionen» (Karte offen). |
| Meta-Test: Rizinus kauft 2,6 %, Uhren 0,78 % → 2–15 Kunden | **Widerlegt für Kaltverkehr:** TikTok-Anzeigen CH 624 Sitzungen → 4 Warenkörbe (0,64 %), 3 Kassen, 0 Käufe; Google cpc 57 → 2 Warenkörbe, 0 Käufe; Meta Juni 68 Klicks → 0 Käufe. CHF 100 ≈ 190–480 Klicks × 0–0,48 % → 0–2,3, erwartet 0,4–1,0. |
| Rizinus kauft 5,2 % | Bestätigt: 30 T 59/7/4/3, 90 T 74 Sitzungen → 4 Käufe (5,4 %, Wilson ≈ 2–13 %). Aber letzte Rizinus-Bestellung #1045 (24.11.), seit 30.11. 18 Sitzungen ohne Kauf. **Der Betreiber hat Rizinus am 29.11. aus dem Hero gestrichen** (`hero-produkte-2911/LIESMICH.md`; Journal 02.12.: «nicht anschieben»; Nachtrag 07.12. (5)). → sortiment-1, suche-5, Meta-auf-Rizinus entfallen. |
| Google-Suchanzeige auf Rizinus rechnet sich | **Nein:** Keyword Planner CH/de: «rizinusöl wickel» 720 (Okt), Sprung von 20–70 auf 1'000 im Juli; Gebot oben CHF 0.43–1.33, Ø-CPC 1.59; «… kaufen» 0.62–1.71. Break-even-Klickpreis ≈ 0.26–0.52. |
| Ratgeber-Produktkarte +0,13…0,26 Kunden/Woche | **Zu hoch:** Rizinus-Ratgeber DE 33 + FR 12 Sitzungen/30 T, 0 Warenkörbe; Seitentyp «Blog Article» 61 → 0. Annahme 25–50 % Durchklick unrealistisch; mit 3–10 % 0,01–0,05/Woche (Journal 04.12.: schon bei < 0,1 verworfen). |
| Fasnacht: 1'807 Kostüme, 1'673 ab CH-Lager, 83'670 Suchen Jan+Feb | **Korrektur:** `kostueme-fasnacht` = 909 ACTIVE + 898 DRAFT; `kostueme-ch-lager` 912 ACTIVE (761 DRAFT); `ft-damenkostuem` 155, `ft-kinderkostuem` 169 aktiv; Text 55/70/53/66 Wörter ✓. GSC 3 Mt.: 71 Impr./0 Klicks/Pos 43.5 bzw. 16/0/52.4. Nachfrage ✓ (10 Begriffe Jan+Feb 76'620 ohne Kopfbegriff; fasnachtskostüme 27'100 + 18'100). Wahrscheinlichstes Szenario: Seiten bleiben über Position 35 (17–40 Klicks) → Median ≈ 0,4, Erwartungswert ≈ 0,9 Kunden bis 10.02. bei Gewichten 90/9/1 % statt 40/50/10 % (Spähtrupp: Median 2, Erwartung 4); Google braucht für Neues ~60 Tage, Wettbewerb «HIGH» (Index 95–100). |
| Google-Gratis-Kanal wächst 3→5→13→20 Sitzungen/Woche | Bestätigt (`sag_organic`, 09.11./16.11./23.11./30.11.; Woche 30.11.: 2 Warenkörbe, 1 Kauf); Merchant 7 T 34 Klicks/1'393 Impr./1 Conv., 30 T 59/1'601/1, Rizinus 21 von 59 Klicks. Kaufquote 1,9 % (13 Wochen) bis 3,1 % (180 T). |
| Meta: Gruppe ACTIVE ohne Anzeige, Konto leer | Bestätigt: Konto ACTIVE, Limit CHF 100, ausgegeben 0; Gruppe «Neukunden CH 25-60» ACTIVE, Lebensdauerbudget CHF 100, 06.12. 08:00 – 16.12. 23:59; keine Anzeige. Identitätsprüfung nicht erneut versucht (Journal: nicht wiederholen). |
| Google Ads: CHF 29.35 ausgegeben, Uhren-Test 25 Impressionen | Bestätigt: Konto 28.35 (bis 06.12.), 58 Klicks, 0 Conv.; Uhren-Test 25 Impr./0 Klicks/CHF 0.00 nach 34 h; Pyjama 34 Klicks, CPC 0.50, Ende 24.12. Restguthaben ≈ CHF 40 (Rechnung). |
| Abschluss-Delle 20.11.–03.12. (2 Käufe in 623 Sitzungen = 0,32 %, Journal 03.12.) ist ein Kassendefekt | **Eher Rauschen:** 04.–07.12. 163 Sitzungen → 9 Warenkörbe → 7 Kassen → 3 Käufe (1,8 %, Kasse → Kauf 3 von 7); kleine Zahlen, Re-Messung 17.12. (`trig_01YC4T1cLT8T6wZaCdDbToby`) bleibt. |
| Mindestgewinn-Lauf erklärt die Stille | **Nein:** Preise der Gewinner = Bestellpreise (Quarzuhr 28.90–30.90, Taschenuhr 21.90–23.90, Exquisite 23.90–25.90, Mondphase 25.90–26.90, Rizinus 16.90–22.90). |
| Betreiber hakt kaum etwas ab | Bestätigt: Klickliste `klick` = 1 Eintrag (`pr3331`), `antwort` leer → höchstens drei Wörter/Zeilen. |
| trichter-1 «ChatGPT-Kasse am iPhone prüfen» | **Schon erledigt:** `KUNDEN-WEGE-2611.md` («1 geht», TWINT und Apple Pay kehren zur Kasse zurück); Klaviyo-Join 8/15 (53 %). Nachmessung 18.12. (#81) steht. |
| CJ am selben Tag bezahlen (saison-6) | **Sackgasse:** Journal 27.11.: Zahlung kein Engpass (22 von 25 LX-Aufträgen ≤ 1 h), Engpass ist die CJ-Lagerzeit. |
| Fortura: Server ersetzt, nur SFTP, Bestellung per Mail | **Nicht selbst nachgemessen** (Quelle: Nachtrag der Orchestrierung 07.12. 08:45 UTC). Repo: `_fortura_bestellungen.tsv` nur #1027 (storniert) und #1031 (erfüllt, 5 Werktage + DPD). |

## 5. Preis des Wachstums (RECHNUNG; Gewinn je Bestellung ≈ CHF 15,5 für Web-Bestellungen seit 24.11., Break-even-Klickpreis = Kaufquote × 15,5)

| Kanal | Preis je Klick/Kunde | Kaufquote (Basis) | Kosten je Kunde | netto je Kunde |
|---|---|---|---:|---:|
| Shop-Kampagne | CAC 12–14 je Kunde | n/a (zahlt nur bei Erfolg) | 12–14 | +2,2…0 |
| Google Shopping Uhren | CPC 0.55 | 0,5–1,5 % (Gratis 3,1 %; bezahlt 0 von 57) | 37–110 | −22…−95 |
| Meta (Link-Klicks) | CPC 0.21–0.52 | 0,15–0,48 % (TikTok-Anzeigen 0 von 624) | 44–350 | −30…−330 |
| Microsoft | CPC 0.40 | Bing 34 Sitzungen, 0 Warenkörbe | unbestimmt | Konto «Pending» |

Heutige Gesamtquote 0,83 % → ein Klick darf höchstens CHF 0,13 kosten.

## 6. Verworfen (mit Grund)

- **ChatGPT-Kasse prüfen (trichter-1), Kassen-Rauschen aus (Trinkgeld/USDC), Abbruch-Mail umbauen:** schon getestet bzw. Nutzen nicht messbar; alle Kassen-/E-Mail-Hebel zusammen ≤ +0,4/Woche.
- **Rizinus anschieben** (Ratgeber-Karte, Meta, Google-Suche): Betreiber-Linie, Wirkung ≈ 0,03/Woche bzw. unrentabel (Abschnitt 4).
- **Weihnachtsware/CH-Lager-Rest/Kostüme auf Google, Kategorie-Deckel 15 → 20 %:** 0,0024 Klicks je Produkt und Monat; Hausregel Kostüme; CJ-Ware kommt nach dem Kipptag nicht mehr.
- **Social-Aufräumpunkte** (Pinterest-Auto-Publish aus, TikTok-Business-Konto, Lernschleife, FB-Kommentar): 0 Käufe in 4'286 Sitzungen/180 T, zusammen ≈ 0,1 Kunden/Monat; nur als Aufräumen, nicht als Betreiber-Schritt der Top 3.
- **Klaviyo-Kampagne an 18, Nachhol-Mails, Warenkorb-/Browse-/Win-Back-Flows:** 0 Klicks bei 34 Kampagnen-Mails, 0 Empfänger/Ereignisse, Kundenmail braucht Betreiber-Wort.
- **Saison-2/3/4** (Gewinner in Geschenk-Kollektionen, CH-Lager-Kern, Silvester füllen): 46 Saison-/Geschenk-/Lager-Seiten = 125 Sitzungen/30 T, 0 Käufe; «Geschenke für Ihn» 1 Sitzung/90 T; CJ kommt für Silvester nicht mehr.
- **Versand streichen/Schwelle senken/Aufstock-Bündel:** −0,11 (Median-Stückgewinn 6.89 gegen CHF 7 Versand).
- **Klick-Budgets erhöhen, Microsoft aktivieren, TikTok-Ads-Vertrag, Kaufmessung-Pixel:** Abschnitt 5; Pixel bringt +0 Kunden. Microsoft: laut Aufgabe #124 liegen die CHF 100 auf einem anderen Konto als die Kampagne (Konto «Pending»); Bing brachte 34 Sitzungen/90 T, 0 Warenkörbe — Betreiber-Aufräumpunkt, kein Kundenhebel.
- **Rizinus-Muster auf 8–10 weitere Produkte (sortiment-3):** Wirkung frühestens Woche 6, Übertragbarkeit unbelegt; nach den Messungen 19.12./Januar neu bewerten.
- **Index-Runde 10 (4 Geschenk-Seiten), Kaufleiste «zweiter Tipp», Hero-Platz 3:** Wirkung nicht belegt (≤ 0,05/Woche), je 1–10 Min.; Standardvorschlag der offenen Karten bleibt; nicht in den Top 3.

## 7. Termine und Messplan

09.12. 09:07 UTC Autopilot nachmessen (`trig_01Y7my7jdSo4Rs8gDhx2jvKr`) + Pyjama pausieren + Kipptag · 12.12. Google-/Microsoft-Messung · 14.12. Autopilot-Zwischenmessung, Mo 14.12. 12:00 letzter CH-Lager-Bestelltag (erst nach Fortura-Antwort festschreiben) · 16.12. Meta-Gruppe endet · 17.12./18.12./19.12. bestehende Nachmessungen (#70, #81, #84) · 21.12. Autopilot-Entscheid (14 Tage) · 23./24.12. erste Bewertungsbitten T+28 · Fasnacht-Seiten: GSC 21.12., 04.01., 18.01., 01.02.

## 8. Grenzen

n ist klein (11 Käufe/30 T, 6 Kampagnenkunden, 3 Rizinus-Käufe); jede Kundenzahl hier ist eine Richtung mit Spanne, kein Versprechen. Der Autopilot ist über die API nicht lesbar (Screenshot des Betreibers nötig). Fortura-Stand und Merchant-Gesamtzahlen nicht selbst gemessen. Meta-Identität nicht erneut versucht.

## 9. Nach den zwei Skeptikern (07.12.2026 ~11:15 UTC, nur gelesen; Linsen «Regeln und Sicherheit» und «Beleg und Wirkung»)

| Massnahme | Regeln | Beleg | Entscheid der Sitzung |
|---|---|---|---|
| Google-Uhren-Gebot 0.30 → 0.55 | behalten | ändern | **Ein-Wort-Entscheid** (offene Entscheidung seit 05.12., keine neue Idee). Wirkung ehrlich: 4–15 Klicks bis 19.12., 0.02–0.5 Kunden (Mitte ≈ 0.1), Lernkosten rund CHF 2–8, höchstens 35. Die «64 Klicks» der Synthese fallen weg (Sales-Shopping-1: 24 Klicks in 8 Tagen für den ganzen Katalog). Klicktor: bis Sa 12.12. mindestens 100 Impressionen und 3 Klicks, sonst pausieren. Pyjama-Pause am 09.12. bleibt beschlossen, Widerspruch «Pyjama bleibt». |
| Shop-Kampagne / Autopilot | ändern | ändern | **EINE Karte** statt vier Varianten: Region «Schweiz» nur falls «Alle Regionen», Screenshot der ganzen Seite, CAC 12 und ROAS 3 unverändert, den Vorschlag CAC 16 nicht annehmen, SEO-Aktion nicht blind, Autonomie-Stufe ansehen. «Je Kunde genau das gesetzte CAC» ist durch die Tagesreihe widerlegt (30.11. = 8.00 bei Leitplanke 12), Leitplanken gelten laut Shopify-Hilfe nur für künftige Taktiken; 7 Tage ohne Kunde sind bei 1.35 Kunden/Woche normal (P = 26 %). Entscheidungsregel 21.12.: nur behaltene Kunden seit der Änderung und Ausgabe je Kunde; nie auf CAC 16 erhöhen wegen 0 oder 1 Kunde. |
| Meta-Test CHF 100 | behalten | behalten | Erst nach «Meta verifiziert»: vorher Seite am Werbekonto, Zahlungsmethode und Optimierungsziel (Seitenaufrufe statt Link-Klicks) lesend prüfen; Konto 1009159934884793 (nicht das gleichnamige 2753403131698821); Frist Verifizierung Mi 09.12., sonst Test beenden am Fr 11.12.; Erfolgsmass Warenkörbe je Franken, kein Kundenhebel; Text ohne Weihnachts-/Geschenkbezug, ohne «Swiss», ohne «wasserdicht». |
| Lieferzusage ehrlich (Rang 4) | ändern | ändern | **Keine neue Zahl, kein Datum.** Kipptag bleibt Mi 09.12. (nicht auf Do 10.12.). `band_abgleich` stellt am 15.12. den Vor-Text «meist in 2–3 Werktagen» zurück: vor dem Eintragen den Rückbau-Text festlegen (Live-Datei, Sicherung, Rücklesen, Selbsttest mit heute = 15.12.). Produktseite («9.–10. Dez.») und Versandrichtlinie («2–3 Werktage») widersprechen sich, die Gleichschaltung braucht ein Ja des Betreibers. Wartet auf die Fortura-Antwort (Erinnerung 08.12.); Rückfall bis Fr 11.12.: Banner neutral, Bestellmail-Entwurf bereit. |
| Google-Gratis absichern (Rang 5) | ändern | ändern | **Entfällt als Massnahme** (Wirkung 0.01 Kunden/Woche, kein Produkt der 48 steht im Abwahlplan; neuer Wächter doppelt `google_nachfrage_wache.py`/`google_behalten.py`). LED-Leuchte läuft über Aufgabe #86 (08.12.); das Fitness-Armband bekommt kein `gb-manuell` (Hausregel). |
| Klaviyo Bewertungsbitte (Rang 6) | ändern | ändern | **Teil A entfällt** (Erstattete ausnehmen: Betreiber-Stand 26.11. «nicht selektiv», technisch nicht möglich); Puls-Wächter später in `klaviyo_flow_pruefen.py`, vor dem 22.12. |
| Fasnacht/Valentinstag (Rang 7) | behalten | streichen | **Verschoben** auf nach den Messungen #70/#81/#84 (17.–19.12.); GSC-Termine 21.12., 04.01.; Wirkung im Fenster 0. |

Übersehen und aufgenommen: Trustpilot-Einladungsadresse im öffentlichen Journal (**geschwärzt**, Rotation = Betreiber-Karte `trustpilot_adresse`); Autopilot auf «Volle Autonomie» mit Messaging (Screenshot verlangt, Rabattcodes je Runde prüfen); alle neuen Termine hängen an den Erinnerungen der Hauptsitzung; die Geschenkkarte ist das einzige bis 24.12. sicher lieferbare Produkt (0 Verkäufe in 120 Tagen: Prüfauftrag ohne Wirkungszusage); **kein Messplan trägt bei ≈ 3.3 Bestellungen/Woche** (SD 1.8: +1.2 pro Woche bräuchte rund 40 Wochen): Entscheide hängen an Leitindikatoren (Impressionen, Klicks, Warenkörbe je CHF), Zähltermin 21.12.; kein tragender Prior für kalten Verkehr (das «0 von 624» ist zu 98 % aus dem Juli).
**Ehrliche Summe nach den Korrekturen:** +0.1 … +1.6 Kunden/Woche (Mitte ≈ 0.5), ohne Betreiber-Antworten nur 0.1–0.3. Der Aufwand der Sitzung bleibt bei den kleinen, risikolosen Punkten (Rang 3, Rang 1 als Wort, Rang 2 als Screenshot, LED-Leuchte, Fortura-Rückfall).
