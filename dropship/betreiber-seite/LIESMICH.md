# Betreiber-Seite «Klickliste LuxeStyle» (Artifact)

**Zweck:** EINE Seite mit allem, was nur der Betreiber tun kann — Schritte, Links, Einfüge-Texte, Haken. Er liest keine Details (Betreiber 06.12.: «will keine details lesen»); alles Ausführliche steht in `dropship/BETREIBER-ANLEITUNG-0612.md`.

- Seite: https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe (privat, `db`-Fähigkeit, Sammlung `klick`, Dokument je Punkt-ID: `{done, antwort, notiz, at}`).
- Daten: `dropship/betreiber-seite/items.json` (`gruppen[] → items[]`; Felder siehe Kopf von `automation/betreiber_seite/klickliste_bauen.py`).
- Bauen: `python3 automation/betreiber_seite/klickliste_bauen.py dropship/betreiber-seite/items.json /tmp/klickliste.html`, dann mit dem Artifact-Werkzeug dieselbe Datei erneut veröffentlichen (`url` der Seite angeben, wenn die Datei aus einer anderen Sitzung kommt; `capabilities {"db":{}}` nicht ändern).
- Haken und Antworten des Betreibers lesen: `ArtifactData` `list` auf Sammlung `klick` (Dokument `<id>`; Entscheide stehen als `antwort`). Nach jeder Antwort prüft die Sitzung den Punkt selbst nach (Feld «danach» auf der Karte).
- Regeln: Punkte, die die Sitzung selbst erledigen kann, kommen NICHT auf die Seite. Erledigtes aus `items.json` entfernen (oder Haken stehen lassen), nie still löschen, was der Betreiber nicht abgehakt hat. Meldung an ihn: höchstens 3 kurze Zeilen + dieser Link.

## Stand 07.12.2026 (vereinfacht, Betreiber «machs einfacher für mich»)

- Die Seite hat nur noch 7 Punkte: «Jetzt» (1), «Danach» (4), «Bis 14.12.» (1), «Später» (1 Info-Karte mit Liste). Die frühere Fassung (24 Karten) liegt als Kopie im Journal-Abschnitt «🧹 Klickliste vereinfacht».
- Neue Bauer-Funktionen (`automation/betreiber_seite/klickliste_bauen.py`): `"art": "info"` (nur lesen, ohne Haken, zählt nicht), `"liste": [..]` (unnummerierte Punkte), oberster offener Punkt klappt von selbst auf, erledigter schliesst sich. Probelauf headless: `/tmp/kl_shot/shot.js`-Muster (Playwright, Seite in HTML-Rahmen setzen, Konsole + Aufklappen prüfen).
