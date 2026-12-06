# Betreiber-Seite «Klickliste LuxeStyle» (Artifact)

**Zweck:** EINE Seite mit allem, was nur der Betreiber tun kann — Schritte, Links, Einfüge-Texte, Haken. Er liest keine Details (Betreiber 06.12.: «will keine details lesen»); alles Ausführliche steht in `dropship/BETREIBER-ANLEITUNG-0612.md`.

- Seite: https://claude.ai/artifact/CuYactH1zoWnBhLJeajYYe (privat, `db`-Fähigkeit, Sammlung `klick`, Dokument je Punkt-ID: `{done, antwort, notiz, at}`).
- Daten: `dropship/betreiber-seite/items.json` (`gruppen[] → items[]`; Felder siehe Kopf von `automation/betreiber_seite/klickliste_bauen.py`).
- Bauen: `python3 automation/betreiber_seite/klickliste_bauen.py dropship/betreiber-seite/items.json /tmp/klickliste.html`, dann mit dem Artifact-Werkzeug dieselbe Datei erneut veröffentlichen (`url` der Seite angeben, wenn die Datei aus einer anderen Sitzung kommt; `capabilities {"db":{}}` nicht ändern).
- Haken und Antworten des Betreibers lesen: `ArtifactData` `list` auf Sammlung `klick` (Dokument `<id>`; Entscheide stehen als `antwort`). Nach jeder Antwort prüft die Sitzung den Punkt selbst nach (Feld «danach» auf der Karte).
- Regeln: Punkte, die die Sitzung selbst erledigen kann, kommen NICHT auf die Seite. Erledigtes aus `items.json` entfernen (oder Haken stehen lassen), nie still löschen, was der Betreiber nicht abgehakt hat. Meldung an ihn: höchstens 3 kurze Zeilen + dieser Link.
