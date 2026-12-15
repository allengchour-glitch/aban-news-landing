# Auftrag an Codex: Lebenspfad weiter verbessern (Stand 15.12.2026)

Der Besitzer will Lebenspfad als «sehr gutes Spiel» (15.12.: «mache alles besser neu mit codex sonst», «mach lebenspfad sehr gutes spiel»). Claude hat am 15.12. das Figuren-Studio, die Figur Fassung 2 und den menschlichen Gang gebaut (`FIGUR-V2.md`). Dieser Auftrag nennt, was offen ist. Eine Cloud-Sitzung kann Codex nicht starten: der Besitzer gibt diesen Text an Codex.

## Zuerst lesen

1. `spiele-dev/RUNBOOK-SPIELE.md` (Arbeitsweise, Rauchtest, Fallen).
2. `spiele-dev/lebenspfad/FIGUR-V2.md` (Stand der Figur, Messungen, Grenzen).
3. `spiele-dev/lebenspfad/VERBESSERUNGEN.md` (ältere Liste).

## Feste Regeln

- Koop läuft im Lockstep: jeder Zufall, der den Spielstand ändert, geht über `srand()` an fester Stelle. Optik darf `Math.random` nutzen. Nach jeder Änderung `lockstep-qa.cjs` fahren.
- Die Figur bleibt deterministisch (keine Zufallswerte in `character-art.js`), sonst weichen Koop-Looks ab.
- Sohle der Figur liegt lokal bei −0,54; `layout-qa.cjs` und `figur-neu-qa.cjs` prüfen den Bodenkontakt.
- Nach einer CSS-Änderung den Anhang `?v=` in `lebenspfad.html` auf die ersten 12 Zeichen der SHA-256 der Datei setzen; ebenso bei `character-art.js`.
- Keine Nacktansicht der Figuren.
- Nichts als «gemessen» melden, was nur im Container mit Software-WebGL lief: Bildraten vom Handy fehlen.

## Aufgaben, nach Nutzen geordnet

1. **Echtes Handy prüfen (nur mit dem Besitzer möglich).** Figuren-Studio, Karten bei vier Spielern, Laufen im Spiel, Bildrate. Befunde mit Gerät und Bildschirmfoto notieren.
2. **Männerfrisuren.** Heute eine Frisur (Tolle). Vorschlag: drei bis vier weitere (kurz, Seitenscheitel, Locken, längeres Haar) über dasselbe Feld `hstyle`; das Studio zeigt «Frisur» dann auch bei Männern (`openCharStudio`, Reiter «Haare»). `sanCfg` und alte Speicherstände beachten.
3. **Gesichtsausdruck.** Mund und Brauen reagieren auf Ereignisse (Freude, Pech, Staunen). `userData.mouth` ist eine eigene Gruppe; Brauen liegen heute im Kopf-Mesh und müssten eigene Gruppen werden. Rein optisch, kein Spielzustand.
4. **Sitzen im Auto.** Die Beine werden heute ausgeblendet. Mit Knie und Hüfte ist eine Sitzhaltung möglich (`syncCarSeats`, `enableCar`).
5. **Gang verfeinern.** Anlaufen und Abbremsen am Zuganfang und Zugende, Kurvenlage, Treppen bei Höhenwechsel der Felder. Werkzeug: `gang-bogen.cjs` (Winkel und tiefste Sohle je Bild).
6. **`solo-qa.cjs` lokal lauffähig machen.** Sie verlangt eine CSP-Kopfzeile; der einfache Testserver sendet keine. Entweder einen Testserver mit den Kopfzeilen aus `_headers` beilegen oder die Prüfung per Umgebungsvariable abschaltbar machen.
7. **`charakter-qa.cjs`: 8 Fehler «Alter 0–3».** Auf `origin/main` vor dem 15.12. genauso rot. Ursache suchen: Prüfung veraltet oder echter Fehler der Spezial-Figuren.
8. **Online-Lobby: Rest.** Erledigt am 15.12. durch Claude (`LOBBY.md`): Platzliste, Name ändern, Entfernen, QR-Einladung, Link-Bereinigung. Offen: Raumwertung über mehrere Runden (Eingriff in `showEnd`, nur Anzeige, kein Spielzustand) und eine Frist für stumme Gäste in der Lobby. Vorher mit zwei echten Geräten prüfen, ob Entfernen und Nachrücken zuverlässig sind.

## Abgabe

Je Aufgabe ein kleiner PR nach `main`, mit: was geändert wurde, welche Prüfungen mit welchem Ergebnis liefen, was nicht gemessen ist. Danach `docs/CODEX-CLAUDE-UEBERGABE.md` nachführen.
