---
tags: [falle, teuer-gelernt]
quelle: Titelbild neu 06.12.2026, dropship/titelbild-neu-0612/apply.mjs
gelernt: 2026-12-06
---
# Section-Schema wird erst beim Speichern geprüft

Shopify prüft das Schema einer Section erst beim Speichern (themeFilesUpsert): ein Etikett einer Einstellung über 70 Zeichen ergibt 'Invalid schema: setting with id=… label is too long (max 70 characters)'. Die Vorschau in theme_bash und eigene Prüfungen sehen das nicht; der erste LIVE-Lauf scheiterte, apply.mjs stellte selbsttätig die Sicherung her. Regel: vor dem Schreiben selbst prüfen (pruefeSchema in apply.mjs: Etiketten höchstens 70 Zeichen, auch in Blöcken, t:-Schlüssel ausgenommen) — gilt für jede Theme-Änderung per themeFilesUpsert.


**Traegt der Skill `shopify-publizieren`** — dort gehoert die Regel hinein, damit sie
sich beim naechsten passenden Auftrag von selbst laedt.

Verwandt: [[Hypothese-mit-Datum]]
