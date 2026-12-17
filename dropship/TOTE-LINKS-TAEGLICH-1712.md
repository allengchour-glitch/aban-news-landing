# Tote Produktlinks als Tageswächter (17.12.2026, Folgeaufgabe 39)

**Klasse:** Ein veröffentlichter Ratgeber oder eine Seite verlinkt `/products/<handle>`. Das Produkt ist DRAFT oder gelöscht, und es gibt keine Weiterleitung. Die Besucherin landet auf einer 404-Seite. Am 14.12. wurden dafür 12 Weiterleitungen angelegt (`automation/tote_produktlinks_umleiten.py`). Seither lief der Prüfer nicht täglich, weil er zu langsam war.

## Was geändert wurde
- **Gebündelte Abfragen:** Der Produktstatus wird per GraphQL-Aliase abgefragt, 40 Handles je Anfrage mit `productByIdentifier` (`TOTE_BUENDEL`). Weiterleitungen werden nur noch für die nicht aktiven Handles abgefragt, ebenfalls gebündelt mit `urlRedirects`. Als Weiterleitung zählt nur ein Treffer mit genau diesem Pfad, denn die Pfadsuche liefert auch unscharfe Treffer. Artikel und Seiten werden mit 100 je Seite gelesen.
- **Eimer-Etikette:** Jede Antwort läuft über `kaufwille_zeile.gql` → `eimer_etikette.nachlauf`. Die Bilanz steht in der Ausgabe. Gemessen wurde 0× gewartet.
- **URL-kodierte Handles werden dekodiert** (`%C2%AE` → `®`). Das alte Werkzeug fragte den rohen Handle ab und meldete dadurch einen Fehlalarm.
- **POD-Handles** (`selbst-gestalten`, `zum-selbstgestalten`, `personalisier`) werden nie umgeleitet, sondern nur gemeldet. Das folgt Regel 4 «Editor ist heilig». Die Prüfung läuft vor der Ziel-Tabelle, darum fällt `hardcase-…-selbst-gestalten` nicht mehr auf `handyhuellen`.
- **Neuer Modus `--wache`:** Er liest nur und ignoriert SCHARF. Er druckt die Schlusszeile `TOTE-PRODUKTLINKS: …` und endet mit Exit 0 (sauber), 2 (⚠️ umleitbare Befunde) oder 3 (unklar). POD- und Ohne-Ziel-Fälle erscheinen als Hinweis in der ✅-Zeile, damit die Ampel nicht dauerhaft rot steht.
- Die Standardmodi bleiben gleich: Ohne Schalter läuft ein Trockenlauf. `SCHARF=1` legt Umleitungen an wie bisher, mit Prüfung der Zielkollektion (veröffentlicht, mindestens 5 Produkte).

## Messung vorher/nachher (gleicher Shop, 17.12.2026)
| | Handles | Laufzeit | Befunde |
|---|---|---|---|
| alt (1 Abfrage je Handle) | 743 | **268,6 s** | 1 (Fehlalarm, siehe unten) |
| neu (gebündelt, Trockenlauf) | 743 | **12,8 s** | 0 |
| neu `--wache` (auch mit geerbtem `SCHARF=1`) | 743 / 742 | 13 s / 12 s | 0, Exit 0 |

Der Befund des alten Laufs war «ZIEL UNBRAUCHBAR: `hardcase-iphone%C2%AE-hulle-mit-magsafe%C2%AE-selbst-gestalten` → handyhuellen». Nachgeprüft über die Admin-API: Der rohe Handle liefert `null`. Der dekodierte Handle `hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten` ist **ACTIVE**. Der Link ist also lebendig, und der in Folgeaufgabe 39 genannte «Rest» war kein toter Link. Weil es keine Befunde gab, war kein `SCHARF=1`-Lauf nötig und es gab nichts zurückzulesen.

## Verdrahtung
In `tools/taegliche_pruefungen.py` stehen die Einträge `TOTE-PRODUKTLINKS-TEST` (`--selbsttest`, Art exit) und `TOTE-PRODUKTLINKS` (`--wache`, Art wache). Sie stehen vor der Browser-Prüfung. Die Laufzeit von rund 13 s passt in die Zeitgrenze von 300 s je Prüfung und die 900 s des Aufseher-Blocks. Der Selbsttest des Harnischs prüft jetzt: beide Einträge stehen genau einmal da, Art und Befehl stimmen, ein geerbtes SCHARF fliegt raus, und `bewerte()` behandelt die ⚠️- und die ok-Zeile richtig. Ergebnis: `SELBSTTEST OK (238 Prüfungen)`.

## Prüfungen
- `python3 automation/tote_produktlinks_umleiten.py --selbsttest` meldet OK, inklusive Kanarien: totes Powerbank-Handle → Vorschlag `powerbanks`, fehlendes → Vorschlag mit Status FEHLT, lebendes → nichts, POD `hardcase-iphone…-selbst-gestalten` (roh und kodiert) und `tasse-zum-selbstgestalten` → nur melden, vorhandene Weiterleitung → nichts, unscharfer Suchtreffer → zählt nicht.
- Mutationsprobe 5/5 rot (POD-Tor, ACTIVE-Tor, Weiterleitungs-Tor, Pfadvergleich, Schluss-Exit).
- Unabhängige Prüfung 17.12.: eine vertauschte Alias-Zuordnung in `befunde_messen` (Antwort p/r-Index ↔ Handle) liess den Selbsttest grün. Neu ist eine Kanarie mit Schein-gql, das nach den Variablen antwortet, ungleichen Status je Handle hat und auch mit Bündelgrösse 2 läuft. Drei Mutanten (Status-Zuordnung, Weiterleitungs-Zuordnung, Variablen-Zuordnung) sind jetzt rot. Alt/Neu-Vergleich trocken auf demselben Shop: alt 742 Handles, 1 Befund (der kodierte POD-Fehlalarm), rc 1; neu 742 Handles, 0 Befunde, 11,8 s.

## Rückweg
`git checkout <vorheriger Commit> -- automation/tote_produktlinks_umleiten.py` und die zwei Einträge plus den Selbsttest-Block «TOTE-PRODUKTLINKS» in `tools/taegliche_pruefungen.py` entfernen. Im Shop wurde nichts geschrieben.

## Offen
- Meldet der Wächter ⚠️: `SCHARF=1 python3 automation/tote_produktlinks_umleiten.py` von Hand ausführen. Die Tagesprüfung schreibt bewusst nie.
- Tote Handles ohne passendes Stichwort in `ZIELE` bleiben «KEIN ZIEL». Für sie die Tabelle erweitern oder den Link im Text von Hand ersetzen.
