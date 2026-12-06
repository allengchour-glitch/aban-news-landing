# Ozon-/UV-C-Geräte: Sicherheitshinweis + letzte Wirkaussagen (06.12.2026, Aufgabe #85, Betreiber «mache alles weiter»)

## GEMESSEN (06.12. 10:10–10:45 UTC, live am Shop)

- 14 aktive Produkte nennen «Ozon» im Titel oder Text; dazu UV-C-Lampen, -Boxen, -Stifte, Zahnbürstenhalter und Geräte mit «UV-Sterilisation» nur im Text.
  **Keines der 44 Klassen-Geräte trug einen Warnhinweis** (die Treffer auf «Sicherheit» im Original waren Funktionswörter: «Fallsicherheit», «Sicherheitsschalter»,
  «zusätzliche Sicherheit durch Schutzdeckel»; gemessen am Original in `dropship/ozon-sicherheit-0612/vorher.json`). Ozon reizt Atemwege und Augen, UV-C schädigt Augen und Haut.
- «Ozon-Maschine zur Luftreinigung»: 5–58 g Ozon/Stunde, ausgelegt für 600–1300 m³; «Ozon Luftreiniger gegen Formaldehyd»: 5–7 g/h, bis 500 m².
- Klasse (Tag `google-kanal-desinfektion`, Regel `data/desinfektion_regel.json`, entscheidet am Titel): 71 Ziele + 1 Ausnahme `uv-lampe-e17-3w-2781c3`. Davon bekamen 44 den Hinweis
  (32 nur UV, 8 nur Ozon, 4 beides). 27 nennen weder Ozon noch UV im Text (Sprays, Dampf, «Violettlicht», Kühlschrank-Sterilisatoren …) und blieben unverändert.
- **Grundgesamtheit ausserhalb der Klasse** (14 Suchbegriffe, 665 Produkte gesehen, strenge Wortregel): 9 weitere Geräte ohne Hinweis — Milbenentferner, Saugroboter, Luftbefeuchter,
  Mattenreiniger, Pinselbox (UV + Ozon), Zahnspangen-Reinigungsgerät, Becher mit UV-Funktion, Auto-Luftreiniger mit UV-C, UV-Desinfektionstasche für Babyflaschen (254 + 185 nm).
  Die Klassen-Regel schliesst Babyflaschen-Sterilisatoren bewusst aus (`baby` in «nicht»); der Hinweis gilt der Gefahr, nicht dem Kanal-Etikett.

## GETAN

- `automation/ozon_sicherheit_0612.py` (Selbsttest 53/53 mit Köder JA/NEIN und Mutationsprobe je Schutzbedingung, auch auf einer Kopie an anderem Pfad): Hinweis mit Marke `<!-- ls-gefahr-v1 -->`
  VOR dem Vertrauensblock, Rest des Textes byte-gleich, Sicherung `dropship/ozon-sicherheit-0612/vorher.json`, Rücklesen je Produkt, Rückweg `--zurueck`, Wache `--wache`.
- **53 Produkte geschrieben und zurückgelesen, 0 Fehler** (44 Klasse am 06.12. 10:25 UTC, 9 weitere 10:34 UTC); Zweitlauf 0 Schreibungen; `--wache`: 0 Geräte ohne Hinweis, 53 mit.
- Vier Wirkaussagen entfernt (exakte Textstellen, Ersatz ohne Wirk-/Keimwort):

| Produkt | Alt | Neu |
|---|---|---|
| `ozon-generator-zur-sterilisation-geruchsentfer-618700` | «Er wurde entwickelt, um Gerüche zu neutralisieren und eine desinfizierende Wirkung zu erzielen.» | «Er wurde entwickelt, um Gerüche zu neutralisieren.» |
| `ozon-luftreiniger-gegen-formaldehyd-52f957` | «Dieser Ozongenerator ist ein leistungsstarkes Gerät zur effektiven Luftreinigung auf bis zu 500 Quadratmetern.» | «Dieser Ozongenerator ist für Flächen bis zu 500 Quadratmetern ausgelegt (Angabe » |
| `ozon-luftreiniger-gegen-formaldehyd-52f957` | «sorgt das Gerät für eine schnelle und gründliche Reinigung der Raumluft.» | «arbeitet das Gerät in grossen Räumen.» |
| `ozon-luftreiniger-gegen-formaldehyd-52f957` | «<li>Effiziente Formaldehydentfernung</li>» | (entfernt) |
| `ozon-maschine-zur-luftreinigung-625100` | «Zeitsteuerung, Geruchsbeseitigung und Formaldehyd-Entfernung</li>» | «Zeitsteuerung und Geruchsbeseitigung</li>» |
| `uv-desinfektionslampe-e27-a1877f` | «Für die Desinfektion von Räumen bis zu 20 Quadratmetern verwendest du diese UV-Lampe mit E27-Fassung.» | «Diese UV-Lampe mit E27-Fassung ist für Räume bis zu 20 Quadratmetern ausgelegt (» |

- Hinweistexte (du-Form, kein ß, kein «!»):
  - Ozon: «Dieses Gerät erzeugt Ozon. Ozon reizt Atemwege und Augen. Betreibe es nur, wenn sich keine Menschen und keine Tiere in der Nähe aufhalten, lüfte danach gründlich, bevor du Räume wieder betrittst oder das Gerät öffnest, und halte es von Kindern fern.»
  - UV-C: «UV-C-Licht schädigt Augen und Haut. Schaue nie direkt in das UV-Licht, richte es nie auf Menschen oder Tiere und halte das Gerät von Kindern fern. Nutze es nur wie vom Lieferanten beschrieben.»
  - nur bei «Lampe» im Titel zusätzlich: «Schalte eine UV-Lampe nur ein, wenn sich keine Menschen und keine Tiere im Raum befinden.»
- **Zweite Hälfte von #85, 06.12. 10:39 UTC:** ehrlicher Kaufberatungs-Text für `luftreiniger-klimageraete` als Eintrag in `automation/elektronik_seo_0512.py` (Generator-Regeln im Selbsttest: 1464 Prüfungen, 85 Seiten;
  neu: Luft-Regel gegen Gesundheits-/Wirkversprechen mit Köder aus dem alten Kopftext, Mutationsprobe «saubere Luft» / «Ozon» / «Sie» schlägt an). 647 → 2715 Zeichen, 277 Wörter, SEO-Titel 57, Meta 153, rückgelesen,
  Zweitlauf «schon im Zielzustand», Generator-Wache 85/85 Abschnitte, 0 Befunde. Alter Kopf («gesundes Raumklima … saubere Luft … HEPA-Filter gegen Staub & Pollen») ersetzt; der Text nennt Filter/Ionisator,
  Raumgrösse, Filterwechsel, Entfeuchter, Heizlüfter-Sicherheit, «Ergänzung zum Lüften, nicht Ersatz» und den Sicherheitssatz zu UV-C und Gasabgabe. Altwert: `dropship/elektronik-seo-0512/vorher.json`.
- Tageskette `automation/versprechen_kette.sh`: Schritt `ozon_sich` (unter dem Text-Schloss `/tmp/lock_produkttext.lock`; Test durch die echte `schritt()`-Funktion mit Testnamen: Rückgabe 0).
  Neue Ware der Klasse bekommt den Hinweis dort; der erste echte Lauf folgt beim nächsten Kettenstart.

## Grenzen und OFFEN

1. 27 Klassen-Produkte ohne Ozon-/UV-Wort bekommen keinen Hinweis (z. B. «3-in-1 Luftbefeuchter mit Violettlicht-Desinfektion»: «Violettlicht» ist nicht als UV-C belegt — Datenblatt bei CJ prüfen,
   dann Wort ergänzen).
2. Kanäle unverändert: Die 9 Geräte mit der Aussage nur im Text stehen weiter in den Kanälen (Klasse = Titel-Treffer, Betreiber «kaufbar lassen», Rest 3 in `DESINFEKTION-KLASSE-0512.md`).
   Ob sie in die Klasse gehören, ist eine Betreiber-Linie, kein Fund dieser Sitzung.
3. Der Kollektionstitel «Luftreiniger & Klimageräte» verspricht ein Sortiment, das es nicht gibt (GEMESSEN: 55 aktive Produkte, kein Klimagerät); der SEO-Titel heisst jetzt ehrlich «Luftreiniger, Heizlüfter &
   Entfeuchter kaufen». Den Kollektionstitel selbst (Navigation, Menü) hat diese Sitzung nicht angefasst — Entscheid des Betreibers.
4. Rückweg: `SCHARF=1 python3 automation/ozon_sicherheit_0612.py --zurueck` (nur wo der Text seit dem Schreiben unverändert ist).
