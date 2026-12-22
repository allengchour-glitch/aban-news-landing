# Neuimporte: Titel gegen Bild und Optionen (22.12.2026)

## Gemessen
- Aktive CJ-Produkte seit 14.12. (bis 22.12. ~10:45 UTC): 5'721, davon 5'675 nicht unter den 201 vom Vormittag. Am 19.–21.12. waren es 553 bis 754 je Tag.
- 150 jüngste ungeprüfte Produkte selbst angesehen (Titel, Optionen, 2 Bilder; Zweifelsfälle und alle Änderungen mit bis zu 10 Bildern): **39 Titel klar falsch (26 %)**, 6 weitere ungenau.
- Gratis-Bildmodelle (Probe mit den vorhandenen Schlüsseln): `gemini-flash-lite-latest` antwortet in 2–3 s; am 22.12. rund 560 Bildanfragen ohne Tageslimit (Obergrenze nicht gemessen).
  `gemini-flash-latest` antwortet, gehört aber den Importern. `gemini-3-flash-preview` ist langsam (11–24 s) und bricht ab. `gemini-2.5-flash` und `-lite`: HTTP 404.
  Groq `qwen3.8-27b`: 100 Anfragen je Tag und Organisation, 8'000 Tokens je Minute → bleibt Social-Prüfung und Bestellungen.

## Werkzeug `automation/neuimport_bildabgleich.py` (meldet nur)
Stufe 1 ohne Modell: Farbe, Stückzahl, Mass, Grösse im Titel gegen Optionen, abgeschnittene Titel. Stufe 2 mit Gemini gratis, 2 Bilder, zwei Durchgänge: A fragt Ja/Nein mit Titel;
B beschreibt blind (ohne Titel), der Code vergleicht. Fällt das Modell aus: «bild-offen» und Kontaktbögen (`--boegen`).

| Probe | falsche Titel gefunden | richtige Titel fälschlich gemeldet |
|---|---|---|
| 150 selbst gesichtete (daran eingestellt) | 23 von 39 (59 %) | 1 von 98 (13 Grenzfälle nicht gezählt) |
| 42 echte Fälle vom Vormittag (nicht daran eingestellt) | 19 von 42 (45 %) | 1 von 42 |
| 36 Meldungen aus dem ersten Tageslauf, nachgesehen | – | 8 von 36 unberechtigt (als erledigt verbucht) |

**Das Werkzeug findet also nur rund die Hälfte.** Bei Kleidung ist es gut, schwach bei Schmuck, Schuhform, Motiv und Zubehör. Ein «ok» im Ledger beweist keinen richtigen Titel.
Erster Lauf: 700 Produkte in 3 Minuten, 431 mit Urteil, 75 Meldungen. Der Lauf war mit dem Deckel von `text_ki_ausweich.py` verbunden und hat ihn geleert; jetzt eigener Deckel 260 Anfragen je Tag
(rund 780 Produkte), der gemeinsame Zähler ist auf den echten Verbrauch der Textwächter (36) zurückgesetzt.
Selbsttest 170/170, Mutation 52/52. In `tools/taegliche_pruefungen.py`: NEUIMPORT-BILD, -TEST, -MUTATION (Selbsttest der Liste: 565 Prüfungen grün).
Der Vorläufer `titel_bild_wache.py` (04.10.) schreibt selbst, braucht bezahlte Modelle und hat kein Ledger, lief also nie scharf.

## Geändert (alles zurückgelesen, 47 von 47 Produkten stimmen; Status, Handle, Preis, Kanäle unverändert)
45 Titel mit Suchtitel und Alt-Texten, 39 Verkaufstexte mit Suchbeschreibung neu, 3 Texte in einzelnen Wörtern, 10 Produkte Kategorie/Tags/Google-Kategoriefelder.
Aus den Texten entfernt, weil unbelegt oder falsch: «Kaninchenfell» (College-Jacke), «Wildfell» (Kleid), «Hanfmischgewebe» (Kleid), Wunschgravur beim Siegelring (im Shop nicht wählbar).

| Produkt | alt | neu | Text |
|---|---|---|---|
| 16822778724743 | Sommerröckchen mit Rüschen und Taschen | Langes Sommerkleid mit Rüschen und Taschen | ganz neu |
| 16822778691975 | Schwarzes Wickelkleid mit hohem Kragen | Enges Minikleid mit hohem Kragen und Raffung | ganz neu |
| 16822778593671 | Printkleid mit Muster in Weiss-Schwarz | Kurzärmliges Kleid mit grossen Farbblöcken | ganz neu |
| 16822778462599 | Schlank geschnittenes Langkleid, einfarbig | One-Shoulder-Midikleid mit Volantsaum | ganz neu |
| 16822778397063 | Rüschen-Top mit V-Ausschnitt, Schwarz | Langärmliges Minikleid mit V-Ausschnitt und Volantsaum | ganz neu |
| 16822778298759 | Schwarzes Hohlmuster-Butterfly-Kleid | Schwarzes Minikleid mit Schmetterling am Rücken | ganz neu |
| 16822752543111 | Herrenlangarm-Denim-T-Shirt mit Streifen | Gestreiftes Jeanshemd für Herren, langärmlig | ganz neu |
| 16822751887751 | Langärmliges Kordelshirt in Schwarzrot | Kariertes Herrenhemd mit Brusttaschen, langärmlig | ganz neu |
| 16822750642567 | Weihnachtsserie 3D-gedrucktes Shirt | Kurzärmliges Weihnachtshemd für Herren mit 3D-Druck | ganz neu |
| 16822749725063 | Langarmshirt Dunkelblau aus Baumwolle | Kurzarmhemd für Herren aus Baumwolle, mit Brusttaschen | ganz neu |
| 16822625927559 | Sandalen aus Lackleder mit spitzer Zehenpartie | Spitze Pantoletten mit Riemen und Absatz | ganz neu |
| 16822621438343 | Fleecegefütterte Herrenchemise Cardigan | Gefüttertes Herrenhemd mit Karomuster | ganz neu |
| 16822621405575 | Gestreiftes Kurzarm-Cardigan-Hemd für Herren | Weites Karo-Kurzarmhemd mit Brusttasche | ganz neu |
| 16822621372807 | Herren Denim Langarmjacke aus Baumwolle | Jeanshemd für Herren aus Baumwolle, langärmlig | ganz neu |
| 16822621340039 | Patchwork-Checkhemd aus Chenille, blau | Weites Karohemd in Blau, langärmlig | ganz neu |
| 16822621274503 | Floral Shirt mit 3D-Muster, kurzärmlig, Plus-Size | Kurzarmhemd für Herren mit 3D-Blumen, leicht transparent | ganz neu |
| 16822621241735 | Herrenhemd mit schmalen Taschen, lange Ärmel | Herrenhemd mit Brusttasche, langärmlig | ganz neu |
| 16822621176199 | Business-Casual Long-Sleeve Herren-Shirt | Langärmliges Herrenhemd in Wickeloptik | ganz neu |
| 16822621110663 | Sommerlapel-Button-Strandshirt | Ärmelloses Herrenhemd mit Kragen | ganz neu |
| 16822584213895 | Kapuzenjacke mit Reissverschluss in Braun | Lockere Kapuzenjacke mit Reissverschluss | – |
| 16822581133703 | Perlenarmband aus Edelstahl | Perlenarmband mit rundem Anhänger | ganz neu |
| 16822579790215 | Wikinger-Armband mit Piratentotenkopf aus Edelstahl | Wikinger-Armband mit Rabenschädel | ganz neu |
| 16822572319111 | Geflochtenes Armband aus Kupfer | Offener Armreif mit Gittermuster | ganz neu |
| 16822570549639 | Weisse Damenbluse mit bunten Knöpfen | Damenbluse mit bunten Knöpfen und schrägem Saum | ganz neu |
| 16822570484103 | Herren-Jacke mit Kapuze im Baseball-Stil | College-Jacke für Herren mit Stickerei, Rot-Weiss | ganz neu |
| 16822563930503 | Gefütterte Herren-Weste | Gefütterte Herrenjacke oder Weste mit Stehkragen | ganz neu |
| 16822561571207 | Spitzenkleid im Cardigan-Stil aus Chiffon | Kurzes Kleid mit Lochspitze und weiten Ärmeln | ganz neu |
| 16822561440135 | Klassisches Herrenhemd aus Baumwollmischung | Herrenhemd mit Stehkragen und doppelter Knopfreihe | – |
| 16822558687623 | Kurzärmliges Hemdblusenkleid mit Gürtel | Kurzes T-Shirt-Kleid mit Gürtel | ganz neu |
| 16822558327175 | Mehrzweck-Saftkännchen | Zitruspresse mit Messbecher und Deckel | ganz neu |
| 16822558228871 | Latzkleid mit Puffärmel und quadratischem Ausschnitt | Weisses Puffärmelkleid mit Schnürung und Schleifen | ganz neu |
| 16822554427783 | Herren-Freizeithemden mit Bus-Muster | Kurzarmhemd für Herren mit buntem Motivdruck | ganz neu |
| 16822554001799 | Ventilkappe aus Aluminium in Bowlingkugel-Form | Ventilkappe aus Aluminium in Bowlingkegel-Form | einzelne Wörter |
| 16822553018759 | Langes Kleid mit geometrischem Muster | Langes Kleid mit V-Ausschnitt und Blättermuster | einzelne Wörter |
| 16822551544199 | Schwarzes Trägerkleid mit hohem B | Schwarzes Neckholder-Kleid mit Netzeinsatz | ganz neu |
| 16822548267399 | Chiffonkleid mit Schlitz in Weiss | Schulterfreies Chiffonkleid mit Blumenmuster, lang | ganz neu |
| 16822547415431 | Dekofigur aus Keramik für den Wohnbereich | Pferd-Dekofigur aus Keramik, goldfarben | – |
| 16822547382663 | Kurzes Trägerkleid mit Spaghettiträgern | Kurzes Etuikleid mit breiten Trägern | einzelne Wörter |
| 16822547218823 | Damenkleid mit Schnürung und Taschen | Langes Damenkleid mit Bindegürtel und Taschen | ganz neu |
| 16822547186055 | Baby-Kleiderset mit Streifenmuster | Zweiteiliges Baby-Set in Rippoptik | ganz neu |
| 16822547054983 | Schwarzes Bandage-Kleid mit Rüschensaum | Schwarzes Bandage-Kleid mit Beinschlitz | ganz neu |
| 16822544040327 | Kaffeebecher aus Harz und Edelstahl | Kelch mit Ritter-Motiv aus Harz und Edelstahl | ganz neu |
| 16822534996359 | Herrenring aus Titanstahl mit Gravur | Siegelring für Herren aus Titanstahl | ganz neu |
| 16822530965895 | Goldplattierte Messing-Ohrstecker – Thread, Bambus, Twist | Kleine Messing-Creolen, vergoldet | ganz neu |
| 16822530212231 | Nail-Patch mit Schleifen-Motiv – ABS-Film | Künstliche Nägel in Schwarz-Grau mit Steinen | ganz neu |

Nur Kategorie geändert: 16822554722695 Haarfärbepinsel, 16822540960135 Holzfigur Hund.

## Rückweg
`python3 dropship/neuimport-bild-2212/korrektur.py zurueck` (Trockenlauf, geprüft: 10 Kategorien, 3 Wortkorrekturen, 39 Texte, 45 Titel), dann mit `--scharf`.

## Offen — Entscheid oder Beleg nötig (nichts davon geändert)
- **16816108667271 «USB-Konferenzaufzeichnungsstift»: das Bild beschriftet «Camera Recording Lens» und «Hidden Mic»** = Stift mit versteckter Kamera und Mikrofon, aktiv in 6 Kanälen. Vorschlag: auf Entwurf
  (heimliches Aufnehmen, Art. 179bis ff. StGB; Statusänderung war mir nicht erlaubt).
- Eine Variante, aber mehrere Ausführungen auf den Bildern, unklar was geliefert wird: 16822541812103 Halskette «Kristallblumen» (7 verschiedene), 16822540960135 Holzfigur Hund (Hund, Hase oder Katze), 16822581133703 Perlenarmband, 16822572319111 Armreif, 16822530965895 Messing-Creolen.
- Graues/schwarzes Minikleid (16822778691975): Farbe nicht wählbar, Bilder zeigen beide.
- 16822566650247 Damenbluse mit Stehkragen: Variante «Weiss» zeigt eine hellblaue Bluse. 16822554722695 Haarfärbepinsel: 1 Stück oder Set mit 6 nicht belegt.
- Materialangaben stammen aus dem bisherigen Text, das CJ-Datenblatt wurde nicht abgerufen.
- `gemini_jury.py` fragt weiter `gemini-2.5-flash` (404 beim Gratis-Schlüssel) → Social-Prüfung nutzt den Gratisweg nicht; Abhilfe: `JURY_MODELL` auf ein antwortendes Modell.
- Seit 14.12. sind rund 5'100 Neuimporte noch ohne Bildurteil; der Tageslauf nimmt nur die letzten 3 Tage. Wirksamer wäre die Bildfrage im Importer VOR dem Anlegen (Importer waren für diesen Lauf gesperrt).

### Offene Meldungen aus dem Tageslauf (67, noch nicht berichtigt)
| Produkt | Titel | Meldung |
|---|---|---|
| 16815929131399 | Weihnachtsgewebte Baumfussschale | bild-a ware: Weihnachtsbaum-Teppich |
| 16815929459079 | Elektrische Sitz- und Rückenauflage mit Heizung | bild-a merkmal: Sitz- und Rückenauflage ohne Heizung |
| 16816028877191 | Kompakter faltbarer Desktop-Kühler | bild-a ware: Klappbarer Laptop-Ständer aus Metall |
| 16816029008263 | Gelstift Luminous Mushroom | bild-a unverstaendlich: ohne Grund |
| 16816082780551 | Feather Pen mit Retro Goldverzierung | bild-a unverstaendlich: ohne Grund |
| 16816082977159 | Woll- und Schaffell-Kissenbezug 100×50 cm | mass: Titel 100×50, Optionen haben 6 Masse · bild-a ware: Ein Schaffell bzw. Teppich, kein Kissenbezug. |
| 16816083206535 | Silicon Touch-Stift Set mit Aufbewahrungshülle | bild-a merkmal: Silikonhüllen für Stifte, keine Stifte. |
| 16816083304839 | Strickdecke mit Quasten 130 x 160 cm | mass: Titel 130 x 160, Optionen haben 2 Masse |
| 16816102769031 | Flanellsofa-Bezug mit Blattmuster – 180x130 cm | mass: Titel 180x130, Optionen haben 12 Masse |
| 16816156311943 | Transparente Mesh-Stiftetasche – einfarbig | bild-a merkmal: Zweifarbige Mesh-Stiftetischen statt einfarbig |
| 16816199893383 | Schreibwaren-Set 31-Teilig Geschenkbeutel | stueck: Titel 31, Optionen 29/31 |
| 16816284565895 | Weihnachtskissenbezug mit Elch- und Schneeflockenmuster | bild-a merkmal: Kissenbezug mit Häusern und Tannenbäumen statt Elchen. |
| 16816416096647 | Kissenbezug 60x90 cm aus Imitationswolle | mass: Titel 60x90, Optionen haben 5 Masse · bild-a ware: Fell-Stuhlbezug |
| 16816418193799 | Sitzkissen aus Corduroy – feste Nadel, einfarbig | bild-b muster: Bild zeigt gestreift |
| 16816566337927 | Nordisches Herringbone Chenille Kissenbezug | bild-a unverstaendlich: Zwei Kissenbezüge |
| 16816664478087 | Hundemantel Anti-Biss-Armor aus Polyester | bild-a unverstaendlich: Hundemantel mit Nieten |
| 16816664543623 | Kuscheliges Kaninchenohren-Top für Hunde | bild-b ware: Bild zeigt Jacke |
| 16816769696135 | Magnetischer Stift für iPad 2018+ | abgeschnitten: Titel endet mitten im Satz |
| 16816770646407 | Alarmschalter mit Cartoon-Design | bild-a ware: Digitaler Wecker mit Display und Nachtlicht |
| 16816771694983 | Umwandlungshaken für 100° Winkelschleifer – Bohrschrauber | bild-a ware: Bohrfutter mit Spannschlüssel |
| 16816774152583 | Transparentes Stiftetuch mit grosser Kapazität | bild-a ware: Kameratasche beziehungsweise Stifte-Organizer |
| 16816774873479 | Handfeile für Bleistifte – ABS-Schärfer | bild-a ware: Mehrfach-Anspitzer für Bleistifte |
| 16816960471431 | Standard-Stiftbeutel CTL471 | bild-a ware: Digitaler Eingabestift für Grafiktablets |
| 16816960602503 | Sitzorthese für Aufrechte Haltung | bild-a ware: Haltungskorrektur-Stütze für Schulkinder am Tisch |
| 16816961323399 | Griffschlauch 6er-Pack – 10 mm bis 20 mm | stueck: Titel 6, Optionen 6/9; mass: Titel 10 mm, Optionen haben 2 Werte in mm |
| 16816978329991 | Entfernbbarer Schreibtafel-Wandaufkleber 45x200 cm | mass: Titel 45x200, Optionen haben 9 Masse |
| 16816980590983 | Rechteckkissen aus Pektin | bild-a merkmal: Rechteckiges Kissen |
| 16817057464711 | Auto-Dumb-Maschine für Android-System | bild-a unverstaendlich: Externes Laufwerk |
| 16817067000199 | Digitales Messschieber – 78 mm, 0,01 mm Auflösung | mass: Titel 78 mm, Optionen haben 3 Werte in mm |
| 16817109172615 | Post-it-Notizzettel gross rot 12 cm × 8 cm | bild-a merkmal: Mehrfarbige Notizzettel in verschiedenen Pastelltönen, keine roten. |
| 16817216815495 | Neutrale Kugelschreiber – Schwarzer Signatur-Stift | farbe: Titel nennt schwarz, wählbar sind 3 Farben |
| 16817220878727 | Mosaik-Puzzle-Set 17 × 8 × 8 cm | bild-a ware: Klemmbaustein-Modell eines Autos |
| 16817220977031 | Hundeleine im Denim-Design, klein | bild-a ware: Hundegeschirr |
| 16817345003911 | Schreibfeder mit Metallverpackung – Blau/Schwarz | bild-a ware: Kugelschreiber mit Etui |
| 16817346642311 | 12-Farb-Set Outline Hand-Account-Highlighter | bild-a unverstaendlich: ohne Grund |
| 16817348936071 | Thermisches Etikettpapier 50 mm × 40 mm | bild-a merkmal: Thermisches Etikettierpapier in verschiedenen Maßen |
| 16817350279559 | Herzförmiger Schlüsselanhänger in Schwarz-Eis | farbe: Titel nennt schwarz, wählbar sind 8 Farben · bild-a merkmal: Auto-Schlüsselanhänger aus Metall |
| 16817355686279 | Retro-Backpack aus PU mit Öl- und Wachsfinish | bild-a unverstaendlich: Brauner Rucksack aus PU-Leder |
| 16817355882887 | Canvas Stiftetui Large Capacity A1 White Dots | bild-a unverstaendlich: Stiftetui aus Canvas mit Reißverschluss und Motiven |
| 16817358045575 | Bluetooth-Mechanisches Zahlenpad – rot | farbe: Titel nennt rot, wählbar sind 3 Farben |
| 16817377214855 | Uhrarmband für iWatch – Transparent Braun | farbe: Titel nennt braun, wählbar sind 6 Farben |
| 16817379737991 | Buntes Perlenhalsband für kleine Hunde | bild-a merkmal: Hundehalsband mit Metallanhänger und Steinen, keine Perlen |
| 16817386127751 | Nackenstützkissen 2. Generation – blau | farbe: Titel nennt blau, wählbar sind 2 Farben |
| 16817412669831 | Malset mit Zeichenbrett für Kinder | bild-a ware: Malset mit Farben, Pinseln und Malvorlagen ohne Zeichenbrett. |
| 16817542627719 | Deko-Rückenkissen mit Blumenmuster | bild-a merkmal: Dekokissen mit geometrischem oder Muschelmuster statt Blumenmuster |
| 16817542693255 | Kugelschreiber aus Metall mit Relief | bild-a merkmal: Füllfederhalter mit Relief statt Kugelschreiber |
| 16817542758791 | Ärmelloses langes Kleid aus Organza in Blau | farbe: Titel nennt blau, wählbar sind 3 Farben |
| 16817565303175 | Beach Bluse Slub Baumwolle Strandrock | bild-a unverstaendlich: Ein weißes langes Strandkleid bzw. eine Strandbluse. · bild-b ware: Bild zeigt Kleid |
| 16817566187911 | Spitze-Top-Ärmelkleid in Weiss/Schwarz | bild-b ware: Bild zeigt nur Kleid |
| 16817620451719 | Muslimischer Cardigan in Royalblau | bild-a merkmal: Lange, beige und graue Cardigans, nicht in Royalblau |
| 16817621926279 | Trägerloses langes Kleid in Blau | farbe: Titel nennt blau, wählbar sind 2 Farben |
| 16817632608647 | Auto-Luftreiniger aus ABS | bild-a ware: Ein kleiner Duftbehälter mit Nachfülldose statt eines Luftreinigers. |
| 16817636999559 | Spitzen-Cardigan für Damen mit Stickerei | bild-b ware: Bild zeigt Kleid |
| 16817638932871 | Rückenfreies Abendkleid in Weiss | farbe: Titel nennt weiss, wählbar sind 2 Farben |
| 16817639195015 | Wasserdichte Reisetasche 30 L | mass: Titel 30 L, Optionen haben 3 Werte in L |
| 16817642832263 | Duschvorhang aus Polyester mit Mandala-Sternenhimmel | bild-a merkmal: Duschvorhang mit Dinosaurier-Motiv |
| 16817724916103 | Sprachrekorder A1 – Metallgehäuse, 4 GB bis 32 GB | mass: Titel 4 GB, Optionen haben 4 Werte in GB |
| 16817726947719 | Druckbleistift aus Metall · 142 mm | mass: Titel 142 mm, Optionen haben 2 Werte in mm |
| 16817759420807 | Kissenbezug im Bohemian-Muster 45 x 45 cm | mass: Titel 45 x 45, Optionen haben 2 Masse |
| 16817759781255 | Leder-Notizbuch im Vintage-Braun | farbe: Titel nennt braun, wählbar sind 2 Farben |
| 16817765712263 | Drehbares Kosmetikregal zum Herausziehen · 2 Stück | stueck: Titel 2, Optionen 1/2 |
| 16817779343751 | Laptoptasche aus Rindsleder 13 Zoll | mass: Titel 13 Zoll, Optionen haben 3 Werte in Zoll |
| 16817810833799 | Wasserfeste Notfalltasche fürs Auto · 6 Stück | stueck: Titel 6, Optionen 5 |
| 16817818501511 | Tragbarer Standmixer in Rosa | farbe: Titel nennt rosa, wählbar sind 2 Farben |
| 16818470683015 | Halter-Kleid ohne Rücken in Schwarz, Rosa, Orange | farbe: Titel nennt orange/rosa/schwarz, wählbar sind 5 Farben |
| 16818472780167 | Schwarzer-weisser Langarmrock in US-Grössen | farbe: Titel nennt schwarz/weiss, wählbar sind 6 Farben |
| 16818538742151 | Kurzes schwarzes Bodycon-Kleid | farbe: Titel nennt schwarz, wählbar sind 2 Farben |
