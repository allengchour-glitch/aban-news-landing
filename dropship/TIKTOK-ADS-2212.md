# TikTok-Werbung: Auswertung Test 1812 und Entwurf Test 2612 (22.12.2026, gemessen 00:06–00:16 UTC)

**✅ Eingeschaltet 22.12.2026 ~08:02 UTC auf Wort des Betreibers, läuft am 27.12., höchstens CHF 19.53.** Frühere Empfehlung: lohnt sich nicht. Ein besserer Test liegt fertig und ausgeschaltet im Konto. Er kostet höchstens das Restguthaben (CHF 19.53). Ein Kauf daraus ist unwahrscheinlich.

**Frage an den Betreiber (genau eine):** Soll das Restguthaben von CHF 19.53 am 27.12. einmalig für den Test 2612 laufen? Ohne sein «ja» bleibt alles aus.

## 1. Warum Test 1812 nichts brachte
19./20.12.: CHF 30.47 · 88'583 Einblendungen · 315 Klicks · 0 Warenkörbe · 0 Käufe (TikTok-Bericht).

| Ursache | Messung |
|---|---|
| Falsches Ziel | Ziel «Traffic», optimiert auf Klicks (`CLICK`). TikTok suchte billige Klicks, keine Käufer: CPM CHF 0.34, Klick CHF 0.10. |
| Anzeige und Zielseite passen nicht zusammen | Das Video zeigt eine Damen-Armbanduhr für CHF 19.90. Der Klick führte auf `/collections/premium-schmuck`. Unter den ersten 12 Produkten dort: keine Uhr, sechs ab CHF 77.90. |
| Video hält niemanden | 86'145 Starts, davon 7,6 % über 2 s, 2,3 % über 6 s, 1,0 % bis zum Schluss. Im Schnitt 1,35 s von 9,1 s. |
| Klicks ohne Absicht | Von 315 Klicks luden 200 die Zielseite (63 %). Shopify zählt 392 Sitzungen, Absprung 98 %, im Schnitt 1 s. |
| Kein Pixel an der Anzeige | `tracking_pixel_id` = 0. TikTok konnte nichts über Käufer lernen. |

Nicht die Ursache:
- **Alter und Geschlecht:** Klickrate in allen Gruppen 0,27–0,47 %, Klickpreis überall CHF 0.09–0.11. Keine Gruppe sticht heraus.
- **Platzierung:** 100 % TikTok, nur Schweiz.
- **Region:** alle bekannten Regionen mit mindestens 20 Klicks liegen bei 0,27–0,40 %.
- **Sprache:** 58 % der Einblendungen gingen an deutsch- und französischsprachige Nutzer. 42 % an andere, davon Englisch 24 %. Beim neuen Entwurf eingegrenzt.

Shopify-Zahlen ohne Menschen-Filter. Gegenprobe mit einer erfundenen Kampagne: 0 Sitzungen. Shopify stuft 301 der 392 Sitzungen als «bot» ein; auch die 91 «menschlichen» hatten 0 Warenkörbe.

Zum Vergleich, bezahlte Besuche 20.11.–21.12.: Google 142 Sitzungen, 5 mit Warenkorb. TikTok 395 Sitzungen, 0 mit Warenkorb.

Sekundengenaue Haltekurve: von TikTok leer geliefert, darum nur die Stufen oben.

## 2. Pixel DCIL81RC77U2O33E011G
- **Sendet technisch richtig:** Im echten Browser gingen auf einer Produktseite `Pageview`, `ViewContent`, `LandingPageView` und nach dem Klick auf «In den Warenkorb» `AddToCart` an TikTok raus. Kauf nicht getestet (keine Testbestellung).
- **Bei TikTok kommt fast nichts an:** Diagnose des verbundenen Katalogs, 15.–21.12.: 3 Produktansichten (1 am 18.12., 2 am 20.12.), 0 Warenkörbe, 0 Käufe. Den Pixel gibt es erst seit 18.12. 15:40 UTC.
- **Dazu passend in Shopify, 18.–21.12.:** 26 Sitzungen mit Warenkorb, aber 21 davon aus den USA und als «bot» markiert. Aus der Schweiz waren es 5. Ob davon einzelne im Pixel fehlen, ist offen.
- Einwilligung ist nicht die Bremse: Shopify meldet für CH `consentRequired: false`.
- **Folge:** Eine Kampagne auf «Warenkorb» hat keine Daten zum Lernen. Als Faustregel braucht TikTok rund 50 Ereignisse pro Woche; der ganze Shop hat etwa 5 echte in vier Tagen.
- Die zwei eigenen Seitentests und ein Test-Warenkorb vom 22.12. (`utm_source=pixeltest`) zählen in der Diagnose vom 22.12. mit.

## 3. Entwurf «Test 2612 Katzen CH Warenkorb» (ausgeschaltet)
Zurückgelesen: Kampagne und Gruppe über den zweiten Konnektor (`TikTok_for_Business`), Anzeigen mit neuem Leseaufruf. **Kampagne, Gruppe und alle drei Anzeigen stehen auf DISABLE.** Guthaben unverändert CHF 19.53.

| Ebene | ID | Einstellung |
|---|---|---|
| Kampagne | 1885232872190977 | Ziel Website-Conversions, kein Kampagnenbudget |
| Gruppe | 1885232981420242 | Pixel oben, Ereignis Warenkorb, nur CH, Deutsch + Französisch, ab 25 Jahren, nur TikTok. **Gesamtbudget CHF 20**, 27.12. 00:00 bis 28.12. 00:00 Schweizer Zeit |
| Anzeige A | 1885232841039873 | Schaukelspielzeug für Katzen, CHF 34.90 |
| Anzeige B | 1885233008324721 | Katzenstreumatte, ab CHF 14.90 |
| Anzeige C | 1885233157947394 | Katzen- und Hundebürste, ab CHF 15.90 |

- **Warum Katzen:** Die grösste Bestellung seit Mitte September (#1034, CHF 158.44) und #1056 (CHF 79.80) enthielten vor allem Katzenbedarf (#1034 dazu zwei Hundepullover). Eine klare Zielgruppe statt «alle».
- **Budget:** CHF 19 lehnt TikTok ab («Your budget must be ₣20.00 or more»). CHF 20 ist das Minimum. Das Guthaben begrenzt die Ausgabe auf CHF 19.53, solange niemand nachlädt.
- **Geprüft je Produkt:** aktiv, im Google-Kanal, kein CH-Lager, keine Sperrklasse, Preis im Video = Preis im Shop, Seite DE und FR erreichbar.
- **Zielseite:** direkt das gezeigte Produkt, mit `utm_source=tiktok&utm_medium=paid&utm_campaign=test-2612` und `utm_content` je Anzeige.
- **Videos:** drei eigene Reels, nur als Anzeige sichtbar, kein Post im Profil. Musik aus dem eigenen Bestand.
- **Rohmarge nach Gebühr (schlechteste Variante):** A CHF 19.5 · B CHF 7.0 · C CHF 8.8.

Schwächen, die bleiben:
- TikTok hat «Musik auffrischen» von selbst eingeschaltet und lässt es per Schnittstelle nicht abschalten («Automate Creative cannot be customized»). TikTok darf damit die Musik tauschen. Abschalten ginge nur im Werbeanzeigenmanager.
- In den Videos B und C steht «Link in Bio», obwohl die Anzeige einen eigenen Knopf hat. Bei A ist das Bild klein.
- Alle drei Texte sind zweisprachig, die Videos nur deutsch.
- In allen drei Videos steht «Gratis Versand ab CHF 50» ohne «nach Rabatt». Alle drei Produkte liegen darunter, dazu kommen also CHF 4.90 Versand.

## 4. Rechnung
- TikTok bisher: 0 Warenkörbe aus 315 Klicks. Damit liegt die Quote je Klick mit 95 % Sicherheit unter rund 1 %. (Die 392 Shopify-Sitzungen taugen dafür nicht: 301 davon gelten als «bot».)
- Mit CHF 19.53 und angenommenen CHF 0.10–0.50 je Klick gibt es rund 40–195 Klicks. Bei höchstens 1 % sind das 0–2 Warenkörbe und praktisch kein Kauf. Ein besseres Ziel und die richtige Zielseite können die Quote heben; wie stark, ist nicht gemessen.
- Ein Verkauf bringt CHF 7–20 Marge. Der Test deckt sich nur, wenn aus CHF 19.53 mindestens ein Verkauf von A oder zwei bis drei von B/C kommen.
- CHF 20 an einem Tag liegen über dem Deckel von CHF 10/Tag. Darum nur mit ausdrücklichem «ja».

## 5. Falls «ja»
1. Vorher prüfen: Preise und Status der drei Produkte, Guthaben, dass sonst nichts eingeschaltet ist, Datum der Gruppe noch in der Zukunft.
2. Anzeigen, dann Gruppe, dann Kampagne auf ENABLE. Kampagne 1884929311152193 (Test 1812) bleibt aus.
3. Stopp: nach dem Lauf alles auf DISABLE. Kein Nachladen, kein zweiter Lauf ohne Warenkorb.
4. Erfolg = mindestens 2 Warenkörbe mit `utm_campaign=test-2612` in Shopify, nicht die Zahl von TikTok.

Nie den TikTok-Katalog (727'147 freigegebene Einträge) für Katalog-Anzeigen nutzen: Er enthält auch CH-Lager-Ware (Stichprobe: 5 Einträge «Plüsch Berner Sennenhund»).
