# CJ-Queue aufgefüllt — 16.12.2026

Anlass: Ampel «⚠️ CJ-QUEUE: 0 offene Suchaufträge (898 erledigt)». 4 Runner hatten keine Begriffe mehr.

**Vorher 0 offen → nachher 49 offen** (zurückgelesen mit `queue_auffuellen.py --zeile`). Liste: `dropship/_cj_queue_1612.json`. Trockenlauf 51/51 angenommen, 0 Sperr-/Dubletten-Treffer.

| Block | n | Frist | Grund |
|---|---:|---|---|
| Ski/Wintersport | 10 | 10.01. | Skibrille 6, Snowboard 1, Schlitten 1 aktiv (gemessen) |
| Valentinstag | 10 | 20.01. | Vorlauf 14.02. |
| Fasnacht ohne Kostüm | 6 | 25.01. | nur Zubehör (Konfetti 1 aktiv) |
| Winter zuhause | 7 | – | Thermoskanne 1, Wärmflasche 3, Eiskratzer 2 aktiv |
| Neujahrsvorsätze/Trend | 9 | – | Hype 16.12. (Springseil mit Zähler, Faltschirm, LED-Laterne), Tagebuch/Planer 0 aktiv |
| Party ganzjährig | 5 | – | Silvester-Lieferung CN→CH 10–20 T zu knapp → ohne Frist |
| Drohne generisch | 2 | – | Rest macht anderer Agent |

Gemessen (`productsCount title:*wort* status:active`, 16.12.): Skibrille 6 · Schlitten 1 · Snowboard 1 · Schneeschuh 2 · Thermoskanne 1 · Wärmflasche 3 · Ohrenschützer 1 · Eiskratzer 2 · Konfetti 1 · Tagebuch 0 · Planer 0 · Strumpfhose 9 · Regenschirm 12.

Vorab verworfen (nie in die Liste): Schlittschuhe (Kufe = Klingenklasse), Skihelm (Schutzausrüstung/Haftung), beheizte Einlegesohlen (Akku), Reiswasser-Haarspray (topische Kosmetik), Federboa/Regenbogenperücke (Kostüm-Nähe), rote Dessous (Erotik-Nähe), Wunderkerzen/Feuerwerk (Pyro), Gesichts-Glitzer (Kosmetik), Kurzhantel-Set (Fracht), «happy new year cake topper» + «new year table confetti» (nach 31.12. wertlos, Lieferzeit).

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~20:45 UTC)
- Offene Zeilen gezählt: 49 (wie gemeldet), Gruppen-Tabelle stimmt in der Summe, die Aufteilung Fasnacht/Party nicht ganz (4 Fasnacht + 7 Party statt 6 + 5).
- Sperrklassen (Klinge/Messer/Erotik/Kostüm/Lizenz/Supplement/Waffe/Vape/Tabak/Pyro) per Wortliste + Durchsicht: 0 Treffer. Exakte Dubletten: 0. Nahe Dubletten zu erledigten Aufträgen (nur Hinweis, der Importer prüft Titel/Bild): «snowboard gloves waterproof» ~ «waterproof ski gloves» (06.12.), «couple puzzle keychain» ~ «couple keychain set» (08.12.).
- **Gestrichen:** «new year photo backdrop» — Silvester-Ware, kommt nach dem 31.12. an; derselbe Grund, mit dem der Bauer Tortenaufsatz/Tischkonfetti gestrichen hat (Zeile auskommentiert `#gestrichen-pruefer`). Offen jetzt **48**.
- Hinweis: «collapsible led lantern» und «heated lunch box electric» enthalten oft Akku/Netzteil — die CH-Linien-Prüfung des Importers entscheidet; nicht gestrichen.
