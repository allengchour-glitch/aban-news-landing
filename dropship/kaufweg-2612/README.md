# Kaufweg verbessert (26.12.2026, Besitzer «mache weiter alles bis verkauf»)

**Woher Käufe kommen (GEMESSEN, Dezember, nur `human_or_bot_session = 'human'`):** Google 337 Sitzungen, 14 Warenkörbe, 3 Käufe; ChatGPT 64 / 4 / 1; TikTok 90 / 0 / 0; Instagram 9 / 0 / 0. Meta-Werbung vom 25.12.: praktisch keine Besuche. Google-Einstiege: Rizinusöl-Wickel, Weihnachtspyjama-Sammlung, danach vor allem Uhren.

Alles LIVE im MAIN-Theme `217034654087` und an den Produkten:
- **Abgeschnittene Google-Titel:** rund 1 770 aktive Produkte endeten auf «… mit | LuxeStyle CH» oder ähnlich. Neu voller Produktname (plus « | LuxeStyle», wenn höchstens 58 Zeichen). Alter und neuer Titel je Produkt in `titel_plan.json` (Rückweg: `alt` zurückschreiben), Werkzeug `titel.mjs`.
- **Rückgabe-Klappe** auf der Produktseite geschlossen (`templates/product.json`, `open_by_default` false): Beschreibung steht am Handy rund 210 px höher.
- **Verschwundene Vorteile-Liste:** Muses Textlauf setzte bei rund 1 % der Texte (4 von 360) den Rahmen `ls-produktdetails` um «Deine Vorteile»; das Theme hielt sie für Fakten und nahm sie aus dem Text. Neu wird der Rahmen zur Laufzeit neutral gemacht (Blöcke `lux_beschreibung` und `lux_spezifikationen`, `fx.py`).
- **12 meistbesuchte Seiten:** Muses Block «Details auf einen Blick» entfernt, wo er nur Sätze von oben wiederholte (`texte_sicherung.json`, `tx.mjs`).

**Lehre:** `lux_spezifikationen` beginnt mit einzelnen Tags, nicht mit einem `{%- liquid`-Block: Zeilen im liquid-Stil erscheinen dort als sichtbarer Text (rund zwei Minuten live, dann behoben). Nach jeder Theme-Änderung nach dem eigenen Code im sichtbaren Text suchen.
**Ungemessen:** Wirkung auf Klicks und Käufe; frühestens am 09.01.2027 mit denselben Abfragen vergleichen.
