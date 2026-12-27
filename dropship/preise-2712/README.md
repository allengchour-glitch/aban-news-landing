# Falsche Import-Preise gesenkt (27.12.2026)

**Auftrag:** Besitzer mit «ja» auf die Frage, ob die falschen Preise von 179 Ausführungen bei 43 Artikeln gesenkt werden sollen (Beispiel Holz-Bilderrahmen CHF 1784.90 → 21.90 bis 39.90). Beim Import war Mengen- oder Sammelfracht als Preis eines einzelnen Stücks gelandet.

**Hier stehen nie Einkaufspreise:** Das Repo ist öffentlich. Die geprüfte Liste liegt im Drive-Postfach (`CLAUDE_…_preisliste-179`), die Messwerte liegen im privaten Shop-Metafeld `luxestyle.fracht_messung`.

## Ergebnis, zurückgelesen am 27.12.2026 um 23:05 UTC (GEMESSEN, alle 451 Ausführungen der 43 Artikel)

| Gruppe | Ausführungen | Stand |
| --- | --- | --- |
| Preis wie in der Liste | 142 | live (2 davon hatte die andere Shop-Sitzung schon gesetzt) |
| Weniger stark gesenkt als in der Liste | 7 | live, weil der echte Versand teurer ist (siehe unten) |
| Zubehör und Ersatzteile | 30 | bewusst unverändert, Entscheid offen |
| Übrige Ausführungen derselben Artikel | 272 | unverändert, 0 Abweichungen |

## Echte Fracht statt Formel

Der Einstand im Shop rechnet den Versand mit einer Formel, die nur bis 1.25 kg gemessen war. Neu fragt `automation/cj_fracht_messen.mjs` den Lieferanten nach dem echten Versand China → Schweiz und urteilt je Ausführung:
`ok` (trägt auch 15 % Rabatt), `knapp` (nur ohne Rabatt), `verlust`, `nicht_lieferbar`, `unbekannt` (gilt nie als ok).

- Start: Actions → «CJ-Fracht messen», oder `auftrag.json` auf einem `claude/`-Zweig ändern. Inhalt nur Variantennummer und geplanter Verkaufspreis, andere Felder lehnt das Werkzeug ab.
- Schreibt nur das Metafeld, nie Preise. Im öffentlichen Protokoll stehen nur Verhältnisse, keine Beträge.
- **Befund:** Normale Ware ist im Versand meist günstiger als hinterlegt (Verhältnis 0.73 bis 0.92). **Teurer** sind Ware mit Magneten (1.09 bis 1.35), Bausätze mit Elektronik (1.18), Akkugeräte (1.00 bis 1.03), sperrige Ketten (1.14) und Hanteln ab 15 kg (1.08 bis 1.11, nur noch per Express).

## Die sieben Ausnahmen

Mit dem Listenpreis hätten sie mit Rabattcode oder sogar ohne Verlust gemacht. Gesetzt ist der Preis nach derselben Regel mit der gemessenen Fracht, immer unter dem alten Preis:

| Artikel | Ausführung | alt | jetzt |
| --- | --- | --- | --- |
| Magnetische Bausteine | 60 / 100 / 120 Teile | 115.90 / 221.90 / 260.90 | 76.90 / 107.90 / 122.90 |
| Elektrische Bausteine | 203 Teile | 87.90 | 43.90 |
| Regenkette | Eicheln, Kupfer, gealtert | 198.90 | 96.90 |
| Sechskant-Hantel | 15 / 17.5 kg | 976.90 / 979.90 | 363.90 / 413.90 |

## Texte, die zum Preis passen mussten

Zehn Artikel versprachen etwas anderes, als geliefert wird. Titel, Beschreibung, Suchtext und Auswahlnamen sind berichtigt: Fotorahmen (ein Foto statt sechs, Masse in cm statt «6» oder «Eckig 12»), Wandrahmen im Antik-Look (Kunstharz statt Holz, nicht nur oval), Fernsteuerung (allein oder mit Helikopter), Transferpapier (rot liniert für helle, blau liniert für dunkle Stoffe), Autositz-Kissen (einzelne Teile statt ganzes Set), Magnetbausteine (60 bis 120), Buddha (drei Grössen), Wandbild (kein Ölgemälde), Sofabezug (acht Grössen), Holzrahmen (Schwarznuss oder Teak).

## Warum 30 Zubehörteile stehen blieben

Schuhfolie, Filter, Ersatzflaschen, Etikettenrollen, Schneidmesser, Schwimmmatte: Mit CHF 15.90 bis 30 stünde beim Bild des Hauptgeräts «Ab CHF 15.90». Das wäre ein Lockpreis. Sauber ist ein eigener Artikel je Zubehör. Das braucht das Ja des Besitzers.

Nicht angefasst bleibt auch die Ausführung «Schwarznuss 29.7 × 42 cm» des Holzrahmens (CHF 3379.90): Ihr Einstand beim Lieferanten ist unglaubwürdig hoch, ohne Beleg wird sie nicht billiger.

## Aufgefallen, nicht geändert

- **Regenkette:** «Used» heisst beim Lieferanten vermutlich «gealtert», nicht gebraucht (Hypothese). Bei «Lotus» zeigt das Foto dazu die dunkle Kette, bei «Eicheln» die blanke: Dort sind die zwei Kupferfotos wahrscheinlich vertauscht. Vor einer Umbenennung beim Lieferanten nachsehen. Der Artikel steht ausserdem fälschlich in «Berufseinstieg & Abschluss» (Schlagwörter `schule`, `buero`).
- **Geschwister ausserhalb der Liste** stehen noch beim Doppelten bis Dreifachen des Einstands, zum Beispiel Bratpfannen ab 24 cm, Brustpresse ab 90 kg, Rucksack in L und XL, Fernbedienungs-Griffe. Kein Auftrag.

## Zurücknehmen

Alte Preise und alte Texte liegen im privaten Arbeitsordner der Sitzung (`sicherung-alt.json`, `texte_vorher.json`). Einzelne Preise stehen auch in der Preisänderungs-Ansicht des Shopify-Admins je Ausführung.

## Lehren

1. **Eine freigegebene Liste ist noch keine geprüfte Liste.** Erst der Blick, wer zwei Preise schon geändert hatte, zeigte, dass die andere Sitzung Zubehör und schwere Ware absichtlich ausgelassen hatte.
2. **Gewicht allein sagt den Versand nicht voraus.** Magnete, Akkus und sperrige Form entscheiden, welcher Dienst fährt.
3. Der Preis und die Beschreibung gehören zusammen: Zu einem Rahmen für CHF 18.90 darf nicht «Platz für sechs Bilder» stehen.
4. Die Tagespunkte beim Lieferanten waren am Abend fast aufgebraucht. Heikle Ware zuerst messen, dann den Rest.
