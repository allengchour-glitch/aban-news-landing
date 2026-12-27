# Übergabe an Claude – Arcade Layout, Menüs, Eingaben (27.12.2026)

**Nur Review-Branch. Kein PR durch Astra, kein Merge, kein Deployment.** Freigabe des Inhabers vor jeder Spieländerung live. Geprüfter Spielcode: main `5d10e75fb773a658b93a4ebd5ca424ccdc0e3c19`. Branch-Elterncommit: neuer main `650f8afceb28bd03f866721c272471f6b8c92363` (nur zwischenzeitliche, unabhängige Shop-/Dokumentationsänderungen; keine Arcade-Dateien betroffen). Die separate TURN-Abnahme (`codex/arcade-turn-abnahme-2712`) ist nicht Teil dieses Branches und die Cloudflare-Produktion ist noch nicht repariert.

## Auftrag und Grenzen

Live gelesen: `/prisma-rallye.html`, `/neon-jump.html`, `/neon-zusammen.html`. Cloud-Browser: Prisma zeigte ausdrücklich «Kein 3D in diesem Browser», Neon-Titel ohne Figuren-Vorschau, Tempel-Titel war sichtbar. Kein Beweis für einen GPU-Defekt bei echten Besuchern. Die lokale Chromium-Installation hat nur einen Starter, die tatsächliche Browser-Binärdatei fehlt. Playwright konnte keinen Browser starten. Deshalb **keine visuelle Freigabe, kein FPS-/Helligkeits-/Kollisionsbeweis, keine realen Touch-/DataChannel-/Zwei-Spieler-Runden**. Keine Änderung an Physik, Schwierigkeitsgrad, Spielfiguren, visuellen Assets, PeerJS, ICE oder Spiel-Sync.

Aus dem ursprünglichen Bericht: Prisma/Tempel-Signaling und EXPIRE/ID-TAKEN waren bereits grün; diese Pfade nicht umgebaut. Neon Jump Basisversion bleibt lokal (Handy Solo), bereits vorhandene Online-Kampagne `/neon-jump-kampagne.html` ist verlinkt – kein neuer Online-Modus. Kein Wiederbeleben gebaut; Inhaber entscheidet später. Kein abschliessender Beweis, dass niemand zuschauen muss (Wiedereinstieg / Online-Sonderfälle auf echten Geräten prüfen).

## Änderungen und Beweise pro Spiel

### Prisma Rallye
- Zweiter Finger auf Lenkhälfte konnte die erste Lenkeingabe aufheben; verlorene Pointer-Capture konnte Lenken/Drift festhalten; Drift-Anzeige ging bei zwei Fingern zu früh aus. `eingabe.js`: ein Lenkeigentümer, sauberer Capture-Verlust, Referenz auf noch gehaltenen Drift. Tasten-/Gamepad-Belegung und Lenkformel unverändert.
- Solo-Pause und normales Solo-Ergebnis: «Zusammen spielen» öffnet vorhandenen Raum-Dialog über den normalen Renn-Ausstieg; Online-Pause sagt ausdrücklich, dass das Rennen weiterläuft.
- `stil.css`: Titel-/Untermenüs scrollbar, kompaktere Titel- und Koop-Tabellen, HUD und Touch-Schaltflächen für schmale Ansichten. Cacheversionen in `prisma-rallye.html` erhöht. Layout **Code-Änderung, visuell noch nicht bewiesen**.
- Drei ausgeführte Regressionen: Steuerfinger, Capture-Verlust, zwei Drift-Finger.

### Neon Jump (Basis)
- Lokale/Online-Optionen verwechslungsfähig: Titel bezeichnet lokal zu zweit ausdrücklich, Handy Solo mit Touch, vorhandene Online-Kampagne separat; direkter Kampagnen-Link auch Pause/Ende.
- Pause hatte keine Rückkehr zum Startmenü; Touch blieb im Pausenbildschirm aktiv; Space auf fokussiertem Knopf konnte zugleich springen. Menü-Rückkehr, externe Kampagnen-Links, Pause-Sperre für Eingaben/Checkpoint, Fokus, Multipointer-Release. Steuerflächen und WAD/Pfeiltasten/Doppelsprung-Logik bleiben gleich.
- HUD misst tatsächliche Höhe, kleinere Ansichten mit separater HUD-Zeile, Touch-Zonen sichtbar und besser beschriftet, Pause scrollbar. Expliziter WebGL-Fehler mit deaktiviertem nicht spielbarem Start, Navigation bleibt.
- Fünf ausgeführte Regressionen: Pause/Resume, mehrere Finger, Space auf Knopf, Rückkehr, fehlendes WebGL. Mobile/Embedded/Wildnis-Rückwege manuell nachprüfen. Kein Eingriff in Kampagnen-Code.

### Tempel der Zwei (`neon-zusammen.html`)
- Wenn MP.quick/host/join synchron werfen oder ready fehlschlägt, blieb das Menü im Wartezustand; verspäteter Status alter Versuche konnte den neuen überschreiben. Nur Menü-Zustandsrücksetzung/Versuchsidentität; keine Signaling-/Nachrichtenlogik geändert. Abbruch führt zurück, das normale Weiterlaufen allein nach Trennung bleibt.
- Floating-Joystick am Rand konnte teilweise ausserhalb des Displays liegen; Position begrenzt, Axis/Tasten/Spielregeln unverändert.
- Pause hat Lauf-beenden/Rückweg; normales Endbild benennt die bisherige Rückkehr zum Tempel-Menü ehrlich und bietet «Zu zweit spielen (neues Team)» über vorhandene Arcade-Koop-Zentrale. Duo/Station behalten ihre Rückwege. Kompaktere scrollbare Menüs, Mindest-Tapgrösse 44px, Statusmeldung unter gemessener HUD-Leiste. WebGL-Fallback mit Hinweis statt leerem/abgebrochenem Spielstart.
- Sieben ausgeführte Regressionen: drei synchrone Verbindungsfehler, abgelehntes ready, alter Status, Joystick, WebGL.

## Gegenprobe – tatsächlich ausgeführt

Node v24.24.0, `node tools/arcade-layout-2712/regression.cjs`: **15/15 bestanden**, Exit 0. Derselbe Test gegen die extrahierten unveränderten Dateien von main: `node tools/arcade-layout-2712/regression.cjs /pfad/zum/main-checkout`: **0/15 bestanden**, Exit 1. Test liest echte Produktionsfunktionen aus den Dateien, mit minimalen DOM-Doubles und simulierten MP-Fehlern; kein Browser- oder Online-Test. JS-Syntax: alle Inline-JS-Blöcke und zwei geänderte externe JS-Dateien geprüft, JSON-LD separat geparst, alles OK. Kein vollständiger Repo-CI-Lauf (nur relevante Dateien extrahiert). Keine Live-Änderung.

## Abnahme, bevor Claude PR/Freigabe empfiehlt

1. Vollständigen Branch-Checkout lokal mit WebGL-fähigem Chrome/Firefox bzw. Android/iPhone starten. `node tools/arcade-layout-2712/regression.cjs`. Optional Diagnose-Screenshots + Bounding-Box-/Hit-Test-JSON: Python Playwright + installierter Chromium, `python tools/arcade-layout-2712/browser-abnahme.py . /tmp/arcade-abnahme`. Das Script ist syntaktisch geprüft, **in dieser Umgebung nicht ausgeführt**; stubbt externe Requests (kein Broker), title/play/pause/return für Jump und Tempel, title/profile für Prisma; kein automatisches visuelles Urteil. Auf echte Geräte ergänzen.
2. Desktop 1440×900, Handy 390×844 und 320×568, quer 844×390: Titel, Profil/Raum, alle Untermenüs, Start, Pause, Ende, Ergebnis, scrollen bis zum letzten Knopf, Tab/Enter/Esc, Fingersteuerung; Buttons nicht überdeckt; Safe Areas; Figur während Bewegung immer gut sichtbar, nicht blendend, Spielfeld genügend gross. Jede Ansicht Screenshot. Keine Annahme «kein DOM-Fehler = schönes Layout».
3. Prisma: alle Menüknöpfe inkl. Garage, Pokal, Rennen, Ergebnis, Raum verlassen, linkshändige Steuerung, zwei Finger lenken/driften, wiederholen, Endbild; bestehendes Lobby- und Netto-Ergebnis prüfen. Gemessene FPS/Lesbarkeit sowie sichtbares Kart in Sonne/Nacht. 
4. Neon: drei Basislevel wirklich spielen, Checkpoint, Tod, Sprung, Schalter, Ziel, Wiederholen, Teilen, Menü, Figurenauswahl, lokale Tastatur zu zweit, Handy nur Solo; vorhandene Kampagne separat auf Online-Einstieg, echte Zwei-Spieler-Steuerung und Ende prüfen, keine neuen Features ohne Ja.
5. Tempel: Solo-Swap, Aktionsknopf, Ping im Koop, Raum erstellen/join/cancel, falscher Code, zwei echte Spieler, Gegner/Gefahren, Joystick am Rand, Sieg/Endmenü, Abbruch/Wildnis/Duo. Fehler- und Erfolgspfade mit echtem Broker; keine öffentlichen Zufallsräume im automatisierten Test. 
6. Ausstehende TURN-Konfiguration separat durch zuständigen Betreiber; echten Endpoint nach genehmigter Konfig-Änderung abrufen (Kurzzeit-Credentials nicht in Git schreiben), ICE-/Relay-Test mit echten Geräten, Coop-Bot `coop-test/bot/run_tests.py` unverändert auf Netz mit UDP. 
7. Alte offene PR #1585 (`claude/games-qa-fixes`) vor Merge auf Überschneidungen prüfen; damalige Fixes sind zum Teil bereits in main vorhanden und dürfen nicht zurückgerollt werden. GitHub-Actions und Build vollständig prüfen.

**Status: Code-Fix zur Prüfung, nicht live-fertig.** Visuelle Abnahme und echte Online-Runden bleiben Freigabesperren, Schwierigkeit/Helligkeit nicht blind geändert.
