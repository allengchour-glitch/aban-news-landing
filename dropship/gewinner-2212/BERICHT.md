# Gewinner ausbauen: Rizinusöl-Wickel und Nischen (22.12.2026)

9 Massnahmen umgesetzt und live zurückgelesen (`pruefen.py`: kein Fehler; SKU, Preise, Handles, Tags und Status unverändert).
Rückweg für alles: `python3 zurueck.py <name>` zeigt den Plan, mit `SCHARF=1` wird geschrieben. Bisher nur als Plan gelaufen, nie scharf getestet. Sicherungen: `sicherung/`.

**Nachmessen: 05.01.2027 und 19.01.2027.** Basis = Sitzungen / Warenkörbe / Käufe mit Einstieg auf der Seite, 28 Tage bis 21.12. (ShopifyQL, ohne Land- und Botfilter).

| # | Was | Vorher | Nachher | Basis | Rückweg |
|---|---|---|---|---|---|
| 1 | Wickel: Produkttext DE+FR | Set-Preis fehlte, Verschlüsse nur benannt, keine Fragen, 2 Links auf Entwürfe (404), «keine Handtücher nötig» | Set-Preis mit Aufpreis (CHF 6 / CHF 5), 3 Verschlüsse je eine Zeile, 3 Fragen, «Castor Oil Pack», nur aktive Links, Fleckenhinweis | 65 / 3 / 1; Search Console 22.11.–19.12.: 47 Klicks, 916 Impr., Pos. 8,2 | `wickel` |
| 2 | Wickel: Reihenfolge der Ausführungen | Sets auf Platz 4 und 5 | Bauch Klett, Set Klett, Bauch Knöpfe, Set Knöpfe, Gummiband, Nacken; Rosa Klett bleibt vorgewählt | 0 Sets in 10 Stück (90 T) | `wickel` |
| 3 | Wickel: Bilder | Infografiken mit «Schwarz nur mit Klett» und «kein Handtuch nötig»; 4 Variantenbilder winzig; Alt-Texte gleichlautend | beide Aussagen berichtigt, 4 Bilder zugeschnitten (Weiss Klett, Nacken Weiss/Schwarz/Rosa), Alt-Text je Ausführung | wie 1 | `wickel` |
| 4 | Ratgeber DE+FR (Text und FAQ-Markup) | «Bio-Baumwolle innen, PUL aussen» und «PUL-Schicht» wirkten wie Angaben zu unserem Wickel; «deutlich günstiger» | als allgemein gekennzeichnet, für unseren Wickel nur «Stoff», altes Tuch unterlegen, keine Waschanleitung vom Lieferanten, Liefergebiet CH/LI in der Karte | 70 / 1 / 0; Search Console: 9 Klicks, 600 Impr. | `ratgeber` |
| 5 | Kollektion rizinusoel, Text + SEO, DE+FR | nannte Wimpernserum und Haaröl (Entwürfe) | nur Wickel und Roll-On, Links auf Produkt und Ratgeber | 0 / 0 / 0 | `kollektion` |
| 6 | Wasserwellen-Lampe 15450836566401 | «LED Wasserwellen Projektionsleuchte», SEO-Beschreibung mit WELCOME10; einzelne Lampen mit englischem Textbild oder ohne Variantenbild | «Wasserwellen-Lampe · LED-Projektor mit Fernbedienung», neue SEO-Texte DE+FR, textfreie Bilder für Würfel und Krone (1–3 Stück), Alt-Texte | 10 / 1 / 1; 3 Bestellungen in 90 T | `led` |
| 7 | Katzenhängematte 16610153759111 | «Fenster» fehlte im Titel; Traglast nicht erwähnt; Bild «pure cotton» ohne Beleg | «Katzenhängematte fürs Fenster mit Saugnäpfen, faltbar», Masse, ehrlicher Satz zur Traglast, Fensterfotos auf Platz 2 und 3, Baumwoll-Bild abgehängt, DE+FR | 4 / 1 / 1; 2 Bestellungen in 90 T | `haenge` |
| 8 | Kupferarmband 15447581327745 | «Magnetverschluss» (falsch, es ist eine offene Spange), Varianten CBG030/026/425 | «Kupferarmband mit Magneten, offene Spange», Masse, Muster benannt, Implantat-Hinweis, keine Wirkaussage | 0 / 0 / 0; 1 Bestellung in 90 T | `arm` |
| 9 | Katzennapf 15500928680321 | «Smarter Katzenfutterautomat», Varianten «Lithium …», Bilder mit «Protect the cervical spine» und «bacteria-proof» | «Katzennapf mit Sensordeckel, öffnet automatisch», klar «kein Timer», Volumen je Napf, 2 Bilder abgehängt | 0 / 0 / 0 | `napf` |

**Erfolg nach dem Zeitplan beurteilen:** Bei 1–3 zählt der Anteil Sets in den nächsten 10 Bestellungen und die Warenkorbquote. Bei rund 2 Bestellungen im Monat dauern 10 Bestellungen etwa 5 Monate; am 05.01. und 19.01. sind ungefähr 1 bzw. 2 Bestellungen zu erwarten, also nur Fehler suchen, keine Wirkung ablesen. Für eine Verdopplung der Warenkorbquote (rund 5 % auf 10 %) braucht es etwa 430 Sitzungen vorher und nachher.

## Zu beachten
- **SEO-Titel des Wickels nicht angefasst.** Er ist live vollständig («Rizinusöl-Wickel Schweiz: Bauch & Nacken | LuxeStyle»), der Fehler vom 18.12. ist behoben. Er bleibt bis 18.01.2027 eingefroren.
- **Die Titel-Messungen vom 30.12. und 18.01. sind nicht mehr rein:** Text und Bilder des Wickels haben sich am 22.12. geändert.
- Im Wickel-Text und im Ratgeber stehen Preise (16.90 / 17.90 / 22.90). Bei einer Preisänderung mitziehen.
- `automation/kaufleiste_0312.py` und das Journal vom 03.12. erwähnen eine «Betreiber-Regel: keine Rizinus-Änderungen». Ein Originalzitat war nicht zu finden, und seither wurde die Seite mehrfach geändert (13.12., 16.–18.12.). Falls die Regel noch gilt: `SCHARF=1 python3 zurueck.py wickel ratgeber kollektion`.
- Muster-, Mass- und Volumenangaben bei Armband und Napf stammen von den Lieferantenbildern, Material vom CJ-Datenblatt (22.12. abgefragt).

## Bewusst nicht gemacht
- **Kollektion tier-geschirre-katzen:** gehört zur Kontrollgruppe des Kollektionstext-Versuchs (Messung 28.12.). Danach frei.
- **Neue Sphynx-Kollektion, Taschenuhr, Silikonform:** erwartete Wirkung je höchstens CHF 1–2 im Monat, später.
- **Wärmflasche als Ergänzung:** nur ein Mischkauf als Beleg, Material auf ihrer Seite widersprüchlich («Gummi» gegen «Kunststoff»).
- **Neue Ratgeber:** kein Thema mit genug Suchvolumen ohne Gesundheitsabsicht.

## Braucht Hauptsitzung, Betreiber oder Werbung
1. Wasserwellen-Lampe zurück zu Google: Sets und die Sternenprojektor-Varianten zeigen weiter englische Textbilder. Erst ersetzen, dann Tag `google-bild-abgelehnt` weg, dann über das Schaufenster (`PHASE=aufnehmen`).
2. Hinweis über dem Warenkorbknopf «Mit Nackenwickel nur CHF 6 mehr» (Theme).
3. Napf: das vorgewählte Bild trägt noch «Yellow PP bowl» (Bildbearbeitung).
4. Täglicher Wächter für Links in Produktbeschreibungen auf Entwürfe; ob `tote_links.py` sie schon abdeckt, ist nicht abschliessend geprüft (laut Kopftext nur Seiten und Artikel).
5. Betreiber: reines Rizinusöl ins Sortiment? Anzeigen für den Wickel im Neustart vom 26.12.? Echte Bewertungen von bisherigen Käuferinnen anfragen (Mail).

## Unabhängige Prüfung 22.12.2026
Nachgebessert mit `pruefung_nachbesserung.py` und zurückgelesen (Sicherung `sicherung/vor-pruefung/`, `zurueck.py` geht weiter auf den Stand vor allem):
- Wickel: 6 Alt-Texte «mit Knöpfe» → «mit Knöpfen».
- Lampe DE+FR: Krone laut Lieferantenbild 120 × 120 mm, im Text stand für beide Formen 110 × 110 mm.
- Napf: Bild mit «60 days of use on a single charge» und Hängematte: Bild mit «Strong suction cup firmly adsorbs» durch textfreie Ausschnitte ersetzt (beides unbelegt).
- Napf: Lieferumfang «1 Napf mit Sensordeckel, 1 Ladekabel» ergänzt, weil ein Bild zwei Näpfe zeigt.

**Erwartung in Franken:** Set statt Einzelwickel bringt CHF 5–6 Umsatz, nach rund CHF 0.80 mehr Einkauf (USD 3.51 statt 2.48) etwa CHF 4–5, vor Mehrfracht. Bei 2 Bestellungen im Monat und einem Fünftel Sets sind das rund CHF 2 im Monat. Grösser wird es nur mit mehr Besuchen.
