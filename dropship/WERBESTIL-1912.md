# WERBESTIL-1912 — Stil, Farben, Textschnitt für LuxeStyle-Videos und -Karussells (19.12.2026)

Auftrag Betreiber 19.12.: «lerne alles stil farben und text schnitt» (AdScale- und AdCreative.ai-Interesse: deren Werbung sieht besser aus als unsere).
**Nur gelesen, nichts generiert, gekauft oder umgesetzt.** Änderungen an `make_reel.sh`/`overlay.py` stehen unten NUR als Liste.

## 0. Wie belastbar ist das? (alles BEHAUPTUNG, nichts gemessen)

- **Quelle A (BEHAUPTUNG):** Meta Ad Library via HYPD, DE/AT, aktiv, 19.12.2026, je ein Vorschaubild (270–480 px) und Textfelder. Das sind aktuelle DACH-Shop-Anzeigen (Schmuck, Gadgets, Wohnen), NICHT als AdScale-Kunden belegt. Hex-Werte der Anzeigen: nicht gemessen, nur grobe Tendenz. Spend/Performance: nicht veröffentlicht, Laufzeit 1–2 Tage = kein Gewinner-Beleg. Keine CH-Anzeigen mit CHF gesehen.
- **Quelle B (BEHAUPTUNG):** Anbieter-Blogs (Dream Aspect, Versely, Descript, SG Media, ThumbCrafted, SendShort, Pod2Reels) und Instagram-Beitragstexte. Teils Hersteller von Schnitt-Software, Zahlen aus zweiter Hand (Meta/Nielsen, TikTok 2020). Haltequote 65–75 % und +12 % Sehdauer nicht unabhängig geprüft. Keine Videos gesehen; vidIQ-Outlier nicht abgefragt (4 Credits, Aufruf kostet 5).
- **Quelle C (GEMESSEN am eigenen Bestand, aber klein):** Repo gelesen (`make_reel.sh`, `overlay.py`, `schnitt.py`, Skill `videoschnitt`, `SOCIAL-LERNEN.md`, Ads-Pakete); 3 von 274 Reels als Frames bei 0,04 / 1,0 / 7,0 s angesehen, alle im make_reel/overlay-Stil. Ob ein Reel durch `schnitt.py` lief, ist an der Datei nicht erkennbar. Wirkung auf Verkäufe NICHT gemessen (TikTok Sehdauer zu Aufrufen nur rho 0,255).
- AdScale-Marke (#1C2A68 usw.) ist deren Marke, kein Vorbild für unsere Farben. AdScale-Blogzahlen (4–6 Creatives je Ad-Set = +22 % CTR) sind Selbstaussagen.

## 1. Zehn Stilregeln für Produktvideos und Karussells

Jede Regel: Regel, Beleg (Quelle A/B/C), Umsetzung. Nichts 1:1 kopiert, nur Prinzipien.

**R1 · Produkt oder Ergebnis im ersten Bild, vor Marke und Preis.** Beleg B (Dream Aspect, Versely: erster Frame = interessantester, kein Logo, keine Totale) + C (bei 0,04 s stehen im Bestand Marke, Hook, Titel, Preis und Fusszeile gleichzeitig, Uhr-Reel zeigt den Gehäuseboden). Umsetzung: Bild 0 = Produkt in Benutzung, nur Hook-Text; Marke/Preis erst ab ca. 1,5 s. ACHTUNG Abweichung: Skill `videoschnitt` Regel 3 verlangt Bild 0 = Marke + Hook und Titel/Preis ab ca. 2 s; diese Regel ändert das (Entscheid Betreiber, vorher am Kontaktbogen testen).

**R2 · Hook höchstens 24 Zeichen (hart 40), ein ganzer Satz, auch ohne Ton lesbar.** Die Grenze 24/40 Zeichen gilt schon im Skill `videoschnitt` (Regel 3, Exit 1 über 40). Die «7 Wörter» der Quelle B meinen GESPROCHENE Wörter in 3 s, auf eingebrannten Text nur übertragen. Beleg B (Versely: 3 s ≈ 7 Wörter; TikTok-Richtlinie Hook in 6 s, Produktversprechen in 3 s) + C (bester Hook im Bestand: «Endlich Ruhe beim Gassi?», Gewicht 1,85, n=8; schwach: «Halterung», «10 Minuten, jeden Tag» bei einer Uhr). Umsetzung: Hook muss zum sichtbaren Produkt passen, Frage mit Szene schlägt Produktname.

**R3 · Sechs Hook-Formeln auf Deutsch (Schweizer ss), pro Produkt drei testen.** Beleg B (mehrere Quellen: Frage, Ergebnis zuerst, Produkt in Benutzung, Problem benennen, mitten in der Handlung, Musterbruch) + A (MagicHolz testet 5 Hooks je Produkt) + B (AdScale: 4–6 Creatives). Formeln, eigene Beispiele, kein Versprechen darin:
- Frage mit Szene: «Endlich Ruhe beim Gassi?» / «Wohin mit dem Handy im Auto?»
- Problem benennen: «Kabelsalat auf dem Pult?»
- Ergebnis zuerst: «Ordnung im Regal.» (nur mit echtem Vorher/Nachher-Bild; keine erfundene Zeit- oder Mengenangabe)
- Produkt in Benutzung: «Dein Look fürs Apéro.» (keine Trendbehauptung)
- Anlass (ehrlich): «Geschenk-Idee unter CHF 30». Keine Bestell-Stichtage nennen, solange wir die Lieferung nicht halten können (Direktversand 10–20 Werktage).
- Zahl: «3 Ideen für kalte Hände» (nur wenn drei Produkte wirklich gezeigt werden).
Umsetzung: ein Videokörper, drei Hooks aus verschiedenen Familien, Auswertung über `social_lernen.mjs` (Haltequote/Vollansicht statt Aufrufe).

**R4 · Text gross, fett, hoher Kontrast, in der Safe Zone des Repos.** KONFLIKT aufgelöst: Die Quelle B (SG Media: unten 35 % frei, also kein Text unter y 1250) widerspricht der im Repo aus Betreiber-Screenshots gemessenen Zone (200–1470, Fussfeld bewusst bei 1170–1440). Es gilt die gemessene Repo-Zone; die Quelle B dient nur als Warnung, den untersten Rand frei zu lassen. Beleg B (SG Media: oben 14 % ≈ 270 px und unten 35 % ≈ 670 px frei bei 1080×1920; ThumbCrafted: Anzeigen mittlere 45–50 %, rechts ca. 80 px frei; Pod2Reels) + C (Fusszeile nur 26 px Regular = ca. 1,4 % der Höhe, unlesbar; Titel 46 px kleiner als Preis 68 px). Umsetzung: kein wichtiger Text ausserhalb 200–1470, rechts 80 px Rand, Fusszeile mindestens 36–40 px Bold, dafür kürzen oder umbrechen (Textzone links der Knopfleiste ist nur ca. 940 px breit).

**R5 · Untertitel eingebrannt, höchstens etwa 3 Wörter pro Sekunde, kein Voiceover.** Die Quellenangabe «5–10 Wörter/s» (Dream Aspect, zweite Hand) halte ich für nicht lesbar und übernehme sie NICHT; Lesetempo ca. 3 Wörter/s, vor Übernahme am Kontaktbogen testen. Beleg B (Descript Pflicht burned-in; Dream Aspect nennt 5–10 Wörter/s, unplausibel; Video muss ohne Ton verstanden werden) + A (Wort-für-Wort-Untertitel bei Essentialbag, Karaoke-Box bei Oriania). Hausregel kein Voiceover: Bild und Text tragen allein. Umsetzung: Nutzenzeilen als Text, Wortweise Einblendung erlaubt, aber Hook bleibt stehen.

**R6 · Bild, Text, Ton sagen drei verschiedene Dinge.** Beleg B (Versely). Umsetzung: Bild zeigt das Produkt, Text die Behauptung, Musik gibt Einsatz. Musik muss zur Ware passen: im Bestand laufen epische Trailer-Stücke (luxe-epic-trailer, Gewicht 1,5) unter Rückspiegel-Halter und Hundespielzeug (Quelle C, Stilbruch). Alltagsware bekommt leichte, warme Stücke, Trend-Sound wie in der Hausregel.

**R7 · Schnitt schnell, tote Luft raus, Zoom als Betonung, Szenenwechsel etwa alle 2–3 Sekunden.** Beleg B (Descript, SendShort; die Zahl 2–3 s ist Faustregel des Lesers, keine Quelle nennt sie) + C (`schnitt.py`: Stücke 0,6–2,5 s, Schnitte auf den Kick). Nicht überpolieren, halbrohe Ästhetik passt zur Plattform. Gesamtlänge 15–30 s als Ausgangswert (A: Oriania 21 s, ICRUSH 48 s, Essentialbag 63 s; nur Längen, keine Leistung belegt). Messlage C: TikTok Median-Sehdauer 1,83 s, Instagram 2,97 s, die Hälfte sieht nur Hook und erstes Schnittbild.

**R8 · Nutzungssituation statt Packshot, Produkt gross.** Beleg A (MagicHolz im Regal, Essentialbag Küche, ICRUSH am Hals) + B (Produkt gross und nah in Bildmitte) + C (Band-Layout mit Unschärfe-Flächen oben/unten, Quelle quer, Video nur ca. ein Viertel des Bildes; nur 9:16-Quellen füllen das Bild). Umsetzung: Quellen unter 9:16 nicht ins Band zwingen, lieber anderes Video oder beschneiden; Spiegelbild-Unschärfe sparsam, weil alle Reels dieser Art es nutzen.

**R9 · Ehrlicher Preis-, CHF- und Lieferhinweis, eine Zeile, am Ende.** Beleg A (alle Beispiele schliessen mit Vertrauens-Block: Gratisversand-Schwelle, Rückgabe, Zahlart) + C (Google-Anzeigen nennen Lieferhinweis nur als zweite Beschreibung, ohne Preisanker). Unsere Wahrheit: «CHF 18.90 · Gratis ab CHF 50 · Lieferung 10–20 Werktage · Klarna & TWINT». Preis in CHF, Preisanker «ab CHF X» nur wenn wahr, Lieferzeit nie weglassen (Direktversand aus Asien, vor Weihnachten nicht garantiert). Die feste Zeile «Lieferung 10–20 Werktage» gilt NUR für Direktversandware; Ware ab Schweizer Lager (Tag `profil-ch-lager`, schneller und gratis) bekommt den echten Hinweis «2–3 Werktage», nicht die Vorlage. Konkreter Stichtag schlägt «nur heute»; nur nennen, wenn wir ihn halten können.

**R10 · Farbe: wenige, warme Töne, ein Signalton.** Beleg A (Schmuck = warme Neutraltöne Rosé/Beige/Kraft + ein Signal Rot/Bordeaux oder Gelb; Gadgets = dunkle gesättigte Fläche mit hellem Text; Overlay weiss auf dunkel oder schwarz in weisser Box) + B (nur «hoher Kontrast», «bold colors», keine Paletten) + C (Bestand: Gold #F5D67A, Weiss, Hellgrau, dunkelgraue Balken #141414 bei Alpha 140–168, DejaVu-Systemschrift = kein Wiedererkennungswert).
Vorschlag Palette Marke LuxeStyle CH (VORSCHLAG, anhand des Bestands abgeleitet, vor Umsetzung gegen Theme-Farben und Logo prüfen, nicht gemessen am Shop):

| Rolle | Hex | Verwendung |
|---|---|---|
| Tinte (Balken, Textbox) | #141414 | halbtransparent Alpha 0,55–0,65 hinter Text |
| Weiss | #FFFFFF | Hook, Titel, Untertitel |
| Gold (Marke, Preis) | #F5D67A | Preis, Markenstrich (Bestandswert 245/214/122) |
| Sand (Fläche, Karussell) | #EFE6D8 | helle Karussell-Karten, Kontrast zu Gold bei dunkler Schrift #141414 |
| Signal Bordeaux | #8E1B2D | ein Akzent je Beitrag (Aktion, Schlusskarte, Rabatt nur wenn echt) |
| Hellgrau (Fusszeile) | #EBEBEB | Fusszeile, mindestens auf Balken mit Alpha 0,65 |

Regel: pro Bild höchstens drei dieser Töne, Signalton nur ein Element. Schrift: eine fette Sans für Hook/Preis, eine Serif nur für die Marke (Bestand DejaVu Serif Bold ist Systemschrift; Markenfont erst nach Betreiber-Entscheid wählen, nicht in dieser Runde).

Karussell-Ergänzung (Quelle A, Backpack Atelier als Aufbau-Beispiel, nur Prinzip): Hierarchie Logo > Hook > Preis > ein Vorteil > Aufruf; Folie 1 = Hook-Bild, letzte Folie = Preis + Lieferhinweis, dazwischen Nutzensituationen.

## 2. Vorher/Nachher zu unseren heutigen Anzeigen

«Vorher» = Bestand am 19.12. (Quelle C, drei Reels und Ads-Pakete 05.12./Läufe bis 19.12.). «Nachher» = Soll nach den Regeln, noch NICHT umgesetzt und nicht getestet.

| Punkt | Vorher (gemessen/gesehen) | Nachher (Soll) |
|---|---|---|
| Bild 0 | Marke + Hook + Titel + Preis + Fusszeile bei 0,04 s (vier Textebenen); Uhr-Reel zeigt Gehäuseboden | Produkt in Benutzung + nur Hook; Rest ab ca. 1,5 s |
| Hook | «Halterung», «10 Minuten, jeden Tag» (Uhr), 3,2 s lang, kleine Vorlagenliste | höchstens 7 Wörter, passt zum Bild, aus sechs Familien, drei Varianten je Produkt |
| Marke | 130-px-Balken mit LUXESTYLE in jedem Frame, vor dem Produkt | Marke klein, erst nach dem Hook, Schlusskarte gross |
| Fusszeile | 26 px Regular, hellgrau auf halbdunkel | mindestens 40 px Bold, innerhalb Safe Zone |
| Titel | Lieferantenname («Silbergrüne Sportuhr»), 46 px, kleiner als Preis | Nutzen oder Anlass in Worten des Kunden |
| Fremdtext | Hunde-Reel: englischer Quelltext «Improve dog intelligence» sichtbar und unscharf im Hintergrund doppelt | Quellen mit Fremdtext aussortieren (Regel 5 im Skill), Hintergrund ohne Spiegelung solcher Quellen |
| Übergang | Ghosting bei 1,0 s (Doppelbild Hund) | harter Schnitt auf dem Kick |
| Fläche | Quer/Quadrat-Video im Mittelband, grosse Unschärfeflächen | nur 9:16 oder sauber auf 9:16 beschnitten |
| Ton | epische Trailer-Musik unter Alltagsware | passende, leichte Stücke, Trend-Sound laut Hausregel |
| Farbe | Gold + Weiss + dunkelgraue Balken, DejaVu, kein Wiedererkennungswert | Palette oben, Signalton nur ein Element |
| Google-Anzeigentext (RSA) | sachlich, austauschbar («Familien-Sets ansehen», «Direktversand aus Asien»), Lieferhinweis nur zweite Beschreibung; Messung bis 19.12.: Uhren-Test CHF 12.15, 26 Klicks, 0 Conversions | erster Satz mit Anlass oder Nutzen, Preisanker wahrheitsgemäss, Lieferzeit 10–20 Werktage ehrlich in einer Zeile; nur Text. Bezahlte Ads sind Betreiber-Sache, hier keine Änderung |
| Messung | Wirkung nicht belegt | Pro Produkt drei Hooks, Bewertung nach Haltequote und Vollansicht über `social_lernen.mjs` |

## 3. Hausregeln, die gelten (und was NICHT übernommen wird)

- Nur Videos und Karussells (Regeldatei `dropship/_social_formate_aus.txt`); die Statisch-Bild-Anzeigen aus Quelle A dienen nur als Textvorbild, nicht als Format.
- Kein Voiceover; Text trägt.
- Keine erfundenen Aussagen: keine Gesundheits-/Heilversprechen (Koanna «weniger Schmerzen», HWG), keine erfundene Verknappung oder Zahlen («nur heute», «100.000 Haushalte»), keine erfundenen Ärzte-/Kundenzitate, keine Rabatt-Behauptungen ohne echten Vorpreis (CH: UWG/PBV).
- Keine fremden Markenlogos oder Marken-Look (Pandora-Bild bei Backpack Atelier = Markenrechts-Risiko).
- KI-generierte Bilder nicht als echte Nutzung ausgeben (Essentialbag kennzeichnet «contains ai content»).
- Nichts 1:1 kopiert: keine Texte, Bilder, Anordnungen der Quell-Anzeigen. Übernommen sind nur Prinzipien (Hook zuerst, Safe Zone, Vertrauenszeile, Nutzungssituation).
- Aussagen zu Schweizer Ton (CHF, «Gratisversand ab CHF 50») sind unsere eigene Wahrheit; kein DE/AT-Beispiel belegt sie.

## 4. Änderungsvorschläge für `automation/reel/make_reel.sh` und `overlay.py` (NUR LISTE, NICHT UMGESETZT)

1. `overlay.py` (Kopf, KOPF_Y=250, 130 px): Marken-Kopfbalken nur nach dem Hook einblenden (ab ca. 1,5 s) und verkleinern; im Frame 0 nur Hook.
2. `make_reel.sh` Zeile 40/81 (`overlay ... enable='lt(t,3.2)'`): VORAUSSETZUNG: `overlay.py` erzeugt heute EINE statische Ebene (`static.png`) mit Marke, Titel, Preis und Fusszeile; sie muss zuerst in Hook-Ebene und Info-Ebene geteilt werden. Erst dann Info-Feld per `enable='gte(t,1.5)'` verzögern, Hook-Ebene stehen lassen. Reihenfolge der Overlays prüfen.
3. `overlay.py` Fusszeile 26 px Regular auf 36–40 px Bold, innerhalb der gemessenen Zone 200–1470, rechts 80 px Rand. Mit «Lieferung 10–20 Werktage» wird der Text ca. 1300 px breit, die Textzone ist nur ca. 940 px (`CX_FUSS=470`): Zeile kürzen oder umbrechen (zwei Zeilen), sonst läuft sie über.
4. `overlay.py` Titel 46 px vs. Preis 68 px: Titel mindestens gleich gross wie Preis oder Titel = Nutzen statt Lieferantenname (Titelquelle in `cj_video_reel_engine.mjs` prüfen).
5. `overlay.py` Farben aus Tabelle R10 als Konstanten bündeln (eine Stelle); Balken-Alpha 140/168/165 auf einheitlich ca. 0,6 (≈ 153) prüfen, Signal-Bordeaux nur für die Schlusskarte.
6. `overlay.py` Schrift: DejaVu durch eine eigene fette Sans (und Serif nur für die Marke) ersetzen, nach Betreiber-Entscheid zur Schriftwahl; Lizenz klären.
7. `make_reel.sh` Zeile 36 (boxblur 24, brightness): Spiegel-Hintergrund bei Quellen mit Fremdtext/Logo nicht verwenden (verdoppelt den Quelltext); Fremdtext-Tor (Skill `videoschnitt` Regel 5) auch im Bestandspfad `make_reel.sh` anwenden.
8. Ghosting bei 1,0 s (Doppelbild Hund): in `make_reel.sh` gibt es KEINEN Crossfade (kein `xfade`/`blend`); Ursache vermutlich `schnitt.py` (0,4 s `xfade` auf dem Kopfbild) oder die Quelle selbst. Dort prüfen, harten Schnitt auf dem Kick erwägen, erst nach Messung am Kontaktbogen.
9. Eingangssekunde: `make_reel.sh` kennt schon `-ss "${START:-0}"`. Den Mechanismus nutzen: `START` je Produkt setzen (Lösung liegt laut Kommentar in `schnitt.py`), Start nie bei Quellsekunde 0; erste Szene mit klarem Produktbild wählen (Uhr: Zifferblatt, nicht Gehäuseboden); Tor «Produkt sichtbar» am Kontaktbogen (Frame 0,04 s und 1,0 s).
10. Hook-Quelle (Vorlagenliste in der Engine): Hook-Familien aus R3 als Vorlagen, Prüfung «Hook passt zur Warenkategorie» (Uhr nicht Fitness); drei Varianten je Produkt, Ledger wie bisher gegen Doppelposts.
11. Untertitel: optionale Wort-für-Wort-Ebene (5–10 Wörter/s) aus der Nutzenzeile, kein Voiceover.
12. Musikwahl: Kategorie → Stimmung (Alltag leicht, Schmuck/Uhren elegant, kein Trailer unter Haushalt); Gewicht aus `SOCIAL-LERNEN.md` nur nutzen, wenn n gross genug.
13. Letzter Frame/Schlusskarte: Preis in CHF + «Gratis ab CHF 50 · Lieferung 10–20 Werktage · Klarna & TWINT» in einer Zeile, ehrlich, ohne «nur heute».
14. Karussell (`ig_karussell_post.mjs`, `tiktok_karussell.py`): Folie 1 Hook, Folie N Preis + Lieferhinweis, gleiche Palette; Sand-Karten mit Tinte-Schrift testen.
15. Messgerät zuerst (Skill `messgeraet-zuerst`): vor jeder Änderung Kontaktbogen von 10 Bestands-Reels bei 0,04/1,0/7,0 s, nach der Änderung dieselben Quellen neu rendern und Kontaktbogen vergleichen; Tor: Produkt im Frame 0,04 s sichtbar, nicht mehr als zwei Textebenen im Frame 0,04 s.

Zusatz (Betreiber 19.12. «halt nur 1 gutes Bild ist auch so gut wie Karussell»): Das gilt für BEZAHLTE Anzeigen (Google Shopping, Meta, Microsoft: ein gutes Einzelbild kann reichen). Für ORGANISCHE Beiträge bleibt die Regel vom 01.12. (`_social_formate_aus.txt`: keine Bild-Beiträge/Bild-Storys), bis der Betreiber sie ausdrücklich aufhebt.
AdCreative.ai: nicht inhaltlich untersucht (nur Preise: Starter $39 nur Bilder, Video ab $249). Der Stil-Lauf stützt sich nur auf Quellen A–C.

Offen/nicht belegt: Wirkung auf Verkäufe, Haltequoten je Kategorie, Farbwerte der Fremdanzeigen, vidIQ-Outliers (Credits nach 24.12. oder mit Betreiber-Wort), CH-Anzeigen mit CHF.
