# Seite-1-Lauf, Spur rizinus (22.12.2026)

Nur Lücken; die Arbeit von `dropship/gewinner-2212/` wurde nicht umgebaut. Produkttitel, SEO-Titel und Meta des Wickels (eingefroren bis 18.01.2027), Preise, Status, Handles und Theme unverändert.

## Geändert (zurückgelesen)
1. Ratgeber DE+FR: neuer Abschnitt «über Nacht» (Anker `#ueber-nacht`) und neue Frage «vor dem ersten Gebrauch waschen?» (Text + FAQ-Markup, jetzt 7 Fragen). Anlass: «über nacht» Position 13–15; «wie castor oil pak reinigen vor gebrauch» ohne Antwort.
2. Ratgeber SEO-Titel: «Rizinusöl-Wickel anwenden: über Nacht, Dauer, Ablauf | LuxeStyle» → «Rizinusöl-Wickel Anleitung: über Nacht, Dauer & Öl» (live hängt das Theme «– LuxeStyle» an). FR-Meta nachgetragen (vorher deutsch; die FR-Seite ist noindex).
3. Produkt DE+FR: ein Satz mit Link in der Frage «über Nacht» zum neuen Abschnitt (Suchabsicht: kaufen = Produkt, über Nacht/Anleitung = Ratgeber).
4. Weiterleitung `/products/tunmate-rizinusol-382081` (Entwurf, live 404, früher bei «rizinusöl wickel kaufen/schweiz/set» gezeigt) → `/collections/rizinusoel`.

Keine neuen Ratgeber: für Nacken (1 Impression «halswickel») und Flecken gibt es keine belegte Nachfrage ohne passende Seite.

Prüfungen: `wickel_kombi_wache.py` ok; `ratgeber_versprechen_wache.py` 0 Befunde zu Rizinus (1 fremder Befund: `magazin/saphirglas-vs-mineralglas-uhrenkauf-guide`, «Wasserdichter»).

Rückweg: `python3 zurueck.py` (Plan), `SCHARF=1 python3 zurueck.py` (schreibt; bisher nur als Plan gelaufen). Sicherung `sicherung.json`.

## Basis Search Console 22.11.–19.12.2026
| Seite | Klicks | Impressionen | Position |
|---|---|---|---|
| Produkt | 47 | 916 | 8,2 |
| Ratgeber | 9 | 600 | 10,1 |

Summen je Seite enthalten anonymisierte Suchbegriffe, die in der Tabelle unten fehlen. K = Klicks, I = Impressionen, P = Position.

| Suchbegriff | Produkt K/I/P | Ratgeber K/I/P |
|---|---|---|
| rizinusöl wickel | 5/368/8,7 | 0/37/14,2 |
| rizinusöl wickel bauch | 3/97/7,3 | 0/2/44,5 |
| rizinusöl wickel kaufen | 2/25/4,4 | – |
| rizinusöl wickel set | 1/10/4,5 | 0/1/13 |
| rizinusöl wickel schweiz | 0/15/1,7 | 0/3/7 |
| rizinusöl bauchwickel | 0/19/9,3 | – |
| rizinusöl-darmwickel set | 0/12/10,9 | – |
| rizinusöl-wickel | 0/12/15 | 0/3/13 |
| rizinusöl wickel über nacht | – | 0/25/13,1 |
| rizinusöl-wickel über nacht | – | 0/9/15,3 |
| rizinusöl wickel bauch über nacht | 0/1/45 | 1/8/9,8 |
| rizinusöl wickel anleitung über nacht | – | 0/4/8 |
| rizinusöl wickel anwendung | – | 0/5/10 |
| rizinusöl wickel bauch anleitung | – | 0/5/9 |
| wie mache ich einen rizinusöl bauchwickel | – | 1/5/9,2 |
| wie castor oil pak reinigen vor gebrauch | – | 0/3/8 |

## Nachmessen
- **05.01.2027** (Fenster 23.12.–05.01., abrufen ab 08.01.) und **19.01.2027** (23.12.–19.01., ab 22.01.): GSC, Dimension query+page, Filter page enthält «rizin».
- Lesen: Ratgeber Position und Klicks bei «über nacht», «anleitung», «anwendung»; taucht das Produkt dort weiterhin kaum und der Ratgeber bei «kaufen/set» nicht auf?
- Bei 9 Klicks in 28 Tagen ist eine Wirkung erst ab einer deutlichen Änderung erkennbar; Positionen sind das bessere Zeichen. Der Vergleich ist nicht rein, weil gewinner-2212 am selben Tag Texte geändert hat.

## Unabhängige Prüfung 22.12.2026
Nachgebessert mit `pruefung_nachbesserung.py`, zurückgelesen (DE+FR, Text = FAQ-Markup, 7 Fragen; `geschrieben.json` nachgeführt, `zurueck.py` geht weiter auf den Stand vor allem):
- Sprungziel `#ueber-nacht`: die Überschrift lag am Handy halb unter dem festen Kopf → Abstand nach oben ergänzt.
- Widerspruch auf derselben Seite: FAQ «gut schliessen, damit er nicht verrutscht» gegen neuen Abschnitt «locker» → überall «locker».
- Rückweg offline gegen einen nachgebildeten Shop durchgespielt: alle Texte, Titel, FR-Meta und Weiterleitung wie in `sicherung.json`.
- Offen (älter, nicht aus dieser Spur): die italienische Fassung des Wickels ist veraltet und nennt «in cotone», «lavabile», «non ti servono … asciugamani» ohne Beleg, dazu Links auf Entwürfe.
