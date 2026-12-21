# Werbung selbst steuern: Regeln, Budget-Deckel, Schreibwege, Protokoll (ab 21.12.2026)

## 1. Auftrag
Betreiber 21.12.2026 (nach 15:21 UTC), wörtlich: «ads gebe ich dir frei für ganze automation abstellen neu machen etc».
Zugesagt wurde ihm: Kampagnen abstellen, neu aufbauen und umstellen ohne Rückfrage, **im Tagesbudget vom 21.12.**, ohne Guthaben nachzuladen; mehr Budget nur auf sein Wort. Meldung danach in 1–3 Zeilen.

## 2. Feste Grenzen
1. **Budget-Deckel:** Summe der Tagesbudgets aller EINGESCHALTETEN Kampagnen über alle Plattformen höchstens **CHF 10** (Stand 21.12. vor der Pause: Google «Bessere Produkte 1712» CHF 5 + Microsoft-Kopie CHF 5). Neustarts beginnen mit CHF 5/Tag auf Google.
2. Kein Guthaben nachladen, keine Zahlungsdaten, kein Abo für ein Werkzeug (Betreiber-Entscheid).
3. **Nie beworben:** CH-Lager-Ware (Tags `profil-ch-lager`, `ch-lager`, `fortura`: Plüsch, Bruder-Spielzeug, Kostüme; Betreiber 21.12. «ch lager sind doofe produkten»), Sperrklassen (Klingen, Rauchzubehör, Erotik, Kostüme, Heil- und Messversprechen, Silber über der Obergrenze, Lizenzware) und alles, was nicht im Google-Kanal steht. Durchgesetzt in der Auswahl: `CH_LAGER_TAGS` in `tools/ads_kandidaten.py` (Grund `ch_lager_nicht_bewerben`), Selbsttest täglich als ADS-KANDIDATEN-TEST, am 21.12. gegen 4 Mutanten rot.
4. Zielgebiet nur CH und LI. Deutschland erst, wenn `dropship/tore/de-start.md` erfüllt ist.
5. Jede Änderung: vorher messen, danach über einen ZWEITEN Weg zurücklesen, eine Zeile in §7.

## 3. Schreibwege (gemessen 21.12.2026 ~15:35 UTC)
| Weg | Stand | Folge |
|---|---|---|
| HYPD | Lesen frei (GAQL, Merchant, Microsoft, Meta). Schreiben = Entwurf → `approve_change_draft` → anwenden. Die Freigabe verlangt das wörtliche Ja des Betreibers zum GEZEIGTEN Entwurf («Never approve on the User's behalf or infer approval from the original request»); ein Einschalten wird einzeln freigegeben. | Die Pauschalfreigabe genügt hier NICHT. Nur mit seinem «ja» zum genauen Entwurf. |
| Adspirer | Google Ads 7198263241 verbunden; Microsoft, Meta, TikTok nicht. Gratis-Tarif 15 Aufrufe je Monat, am 21.12. 15/15 verbraucht, neu ab **04.01.2027**. `search_tools`, `get_tool_schema`, Verbindungs- und Verbrauchsstatus kosten nichts. Sammelwerkzeuge (`bulk_update_campaign_status`) zählen als EIN Aufruf. | Einziger Schreibweg ohne Rückfrage für Google. Nur fürs Schreiben verwenden, lesen über HYPD. |
| Opus Growth | Gesperrt: Testphase abgelaufen, Abo nötig. | Nicht aufrufen. |
| TikTok Ads (direkt) | Lesen und Schreiben möglich (Konto 7691398659300179974). | Frei innerhalb des Deckels. |
| Meta | Lesen über HYPD. Schreiben über HYPD nur mit Ja. | Im Moment kein eigener Schreibweg. |
| Microsoft | Lesen über HYPD. Schreiben über HYPD nur mit Ja; Adspirer ist nicht verbunden. | Im Moment kein eigener Schreibweg. |

Ohne bezahltes Werkzeug bleibt damit: Google-Änderungen ab 04.01. wieder selbst (15 je Monat), davor und für Microsoft/Meta ein «ja» zum fertigen Entwurf.

## 4. Stand am 21.12.2026 (gemessen)
**Google Ads 7198263241** (vor der Pause):
- «Bessere Produkte 1712» 24637553211, Shopping, CHF 5/Tag, eingeschaltet. 17.–21.12.: **CHF 22.85 · 59 Klicks · 5'291 Einblendungen · 0 Käufe**.
  Je Produkt: Fitness-Tracker 6.87 (16 Klicks) · Senioren-Smartwatch 5.34 (13) · Herren-Cargohose 3.74 (10) · Damen-Smartwatch 2.83 (7) · **Plüsch Berner Sennenhund 2.61 (9), CH-Lager** · Katzengeschirr 1.46 (4). Die Auswahl läuft über Artikel-IDs (Gruppe «Auswahl 9», 9 Produkte, Gebote 0.20–0.37).
- «Schmuck 1712» 24648692050 pausiert (CHF 1.78). «Uhren-Test 1205» 24606001564 pausiert (CHF 59.11, 126 Klicks, 0 Käufe). Weihnachtspyjama-Suche und «Sales-Shopping-1» pausiert.
- Summe Google in 14 Tagen rund CHF 86, 0 Käufe. Sitzungen `google / cpc` in 14 Tagen: 97, davon 3 mit Warenkorb, 0 Käufe.

**Microsoft Ads 189309385:** «Bessere Produkte 1712» 572639574 steht auf aktiv mit CHF 5/Tag, liefert aber nichts aus (15.–21.12. keine Zeile im Leistungsbericht). «Uhren CH - Test 1205» 572585615 pausiert (15.–19.12. CHF 7.00, 24 Klicks, 0 Käufe). Übrige pausiert.

**TikTok 7691398659300179974:** «Test 1812 Schmuck-Uhren CH» abgeschaltet. 19.–20.12.: CHF 30.47 · 315 Klicks · 0 Warenkörbe · 0 Käufe.

**Meta act_1009159934884793:** «Uhren-Test Meta 1205» aktiv, aber ohne Anzeige (Identitätsprüfung), keine Ausgaben.

## 5. Entscheid 21.12.2026: Google pausiert bis nach Weihnachten
«Bessere Produkte 1712» pausiert (Adspirer `pause_campaign`, ENABLED → PAUSED, letzter Gratis-Aufruf des Monats). Zurückgelesen über HYPD-GAQL: alle fünf Kampagnen des Kontos stehen auf PAUSED.
Gründe:
1. 59 Klicks ohne Kauf, und die Produktseite verspricht Lieferung erst 7.–21. Januar. Wer bis 24.12. ein Geschenk sucht, kann bei uns nicht kaufen.
2. In der Auswahl stand ein CH-Lager-Plüschtier, das nach dem Wort des Betreibers nicht beworben wird.
3. Das Guthaben ist endlich. Dieselben rund CHF 22 bringen nach Weihnachten mehr (Eigenbedarf, Vorsätze, Geschenkgeld).
Nicht geändert: Microsoft-Kopie (liefert nichts aus, Pause ginge nur mit «ja»), Meta (ohne Anzeige), TikTok (schon aus).

## 6. Neustart nach Weihnachten
- **Wann:** ab 26.12.2026.
- **Aufbau:** EINE Shopping-Kampagne, CHF 5/Tag, Klicks maximieren mit Gebotsdeckel, nur CH.
- **Auswahl neu, ohne CH-Lager:** Kandidaten aus `tools/ads_kandidaten.py` (Marge der schlechtesten Variante, belegte Nachfrage, keine Sperrklasse), dazu Preis höchstens knapp über dem Google-Vergleichspreis und ein Bezug zum Januar (Fitness, Ordnung, Winter). Die drei Produkte mit den meisten Klicks ohne Warenkorb werden nicht blind übernommen.
- **Weg:** am 26.12. liegt ein fertiger Entwurf vor (HYPD). Mit einem «ja» des Betreibers startet er am selben Tag. Ohne Antwort startet die Sitzung am 04.01.2027 selbst über Adspirer.
- **Messfehler beheben (Pflicht vor dem Einschalten):** «Bessere Produkte 1712» und «Schmuck 1712» haben kein Tracking-Template. Ihre Klicks kamen deshalb mit den Feed-Parametern an (`utm_medium=product_sync`, `utm_campaign=sag_organic`) und sahen aus wie Gratis-Klicks: 18.–20.12. 49 solche Sitzungen, alle auf Anzeigenprodukten, 0 Warenkörbe. Vor dem Neustart das Template setzen wie beim Uhren-Test: `{lpurl}&utm_source=google&utm_medium=cpc&utm_campaign=bessere-produkte` (gehört in denselben Entwurf).
- **Was über Google wirklich gekauft wurde (Gratis-Einträge und Suche, 13 Wochen):** Rizinusöl-Wickel (35 Gratis-Klicks, CTR 5,3 %, Käufe über die Suche), Herren-Quarzuhr (#1053), Kinder-Telefonuhr (#1062), eine Bestellung über CHF 79.02 (#1052, Sitzung von Shopify als «bot» markiert), GPS-Haustier-Tracker (4 Klicks, 1 Warenkorb). Bezahlte Google-Sitzungen 23.11.–20.12.: rund 203, 5 Warenkörbe, 0 Käufe bei rund CHF 103. Folge: Auswahl aus den belegten Käufern und ihren nächsten Verwandten bilden, nicht aus «schönen» Produkten. Der Rizinusöl-Wickel ist im heutigen Baum ausgeschlossen (Risiko Heilversprechen), das bleibt so, solange der Titel Körperstellen nennt.
- **Vergleichspreis:** nur 462 von rund 67'000 Angeboten haben bei Google überhaupt einen Vergleichspreis; CJ-Ware liegt dort im Median bei 0,90, Fortura bei 1,48. Der Preis ist damit selten der Engpass; wo es einen Vergleichspreis gibt, muss die Auswahl darunter oder gleich liegen.
- **Menschen-Filter:** `human_or_bot_session = 'human'` versteckt echte Käufe (#1052). Käufe immer über die Bestellungen zählen, nicht über den Sitzungsfilter.
- **Stopp-Regeln wie bisher:** Kampagne CHF 30 neue Kosten ohne Kauf, Produkt CHF 8 ohne Warenkorb (`tools/ads_wache.md`).

## 7. Protokoll
| Zeit UTC | Plattform | Änderung | Weg | Zurückgelesen |
|---|---|---|---|---|
| 21.12. ~15:35 | Google | «Bessere Produkte 1712» 24637553211 ENABLED → PAUSED | Adspirer `pause_campaign` | HYPD-GAQL: 5 von 5 Kampagnen PAUSED |

## 8. Tägliche Werbe-Wache bis zum Neustart
Einmal täglich lesen (nur HYPD und TikTok direkt, kein Schreibaufruf): Google alle Kampagnen pausiert? Microsoft 572639574 weiter ohne Einblendungen? TikTok und Meta ohne Ausgaben? Bei Abweichung: Entwurf zur Pause und EINE Zeile an den Betreiber.
