# Gestalter «Selbst gestalten»: Foto verdeckt Text, Schwarz auf Schwarz (22.12.2026)

**Stand:** fertig und getestet, noch nicht live. Einspielen: `SCHARF=1 python3 dropship/theme-2212/editor/einspielen.py`, Rückweg: dasselbe mit `--zurueck`.

## Wo der Code liegt
Der Gestalter liegt nicht im Theme, sondern als `abannews.com/pod/v6/lspod-designer-v6-6.4.0.js`, fest eingetragen mit Prüfsumme in den Beschreibungen der Produkte (DE, FR, IT).
Die Tasse trägt eine eigene Fassung auf Shopify Files. Beide blieben unberührt. Stattdessen lädt der Theme-Kopf die korrigierte Fassung davor; die eingebaute Doppelstart-Sperre macht das alte Skript wirkungslos
(gleiches Muster wie heute schon `lspod-designer-v5-safe.js`). Es greift nur bei genau 6.4.0 bzw. 6.4.0-tasse1; trägt ein Produkt später eine andere Fassung, gilt automatisch diese.

## Geändert (`bauen.py` erzeugt `neu/` aus `alt/`)
1. **Foto unter Text:** Ein neues Foto wird unter dem untersten Text eingereiht, über vorhandenen Fotos. Auch beim Duplizieren eines Fotos. «Vorne/Hinten», ▲▼ unverändert.
2. **Auch am Bildschirm:** Das Original hebt die gewählte Ebene über alle anderen. Das eben eingefügte Foto hätte den Text dort weiter verdeckt, obwohl die Druckdatei stimmt. Texte über dem Foto bleiben jetzt sichtbar.
   **Vom Prüfer nachgebessert (22.12.):** Die Regel gilt nur, wenn ein Foto gewählt ist. In der ersten Fassung lag auch ein gewählter Text unter späteren Texten; bei zwei Texten an derselben Stelle zog der Finger den falschen.
3. **Weiss auf dunklem Stoff:** Ein neuer Text startet weiss, wenn das auf der bekannten Farbe der gewählten Ausführung besser lesbar ist. Trifft heute zu: Shirt Schwarz und Marineblau, Jutebeutel Schwarz.
   Unbekannte Stofffarbe = wie bisher #111111. Gesetzte Texte und gewählte Farben werden nie umgefärbt. (Tasse: nicht nötig, weiss.)

## Beweis (echte Seiten, 390 px, bis in den Warenkorb, danach geleert; Uploads abgefangen, keine Testdateien im Speicher)
Gemessen: Pixel der Druckdatei (verkleinert), die sich durch den Text ändern. 0 = Text unsichtbar.

| Fall | alt | neu |
|---|---|---|
| Shirt Weiss, Text dann Foto | 0 | 2'888, Druckdatei pixelgleich mit «Foto dann Text» |
| Shirt Schwarz, Text dann Foto | 0, Vorgabe #111111 | 3'476, Vorgabe #ffffff |
| Hoodie, Notizbuch, Tasse, Samsung, Mauspad | 0 | alle über 500 |
| Jutebeutel Schwarz | nicht gemessen | 2'529, Vorgabe #ffffff |
| Nur Text, nur Foto, Foto dann Text, zwei Fotos (Shirt Weiss) | Ausgangswert | pixelgleich mit alt |

Dazu am Shirt grün: ↑ Vorne / ↓ Hinten, ▲▼, Rückgängig/Wiederholen, S/W und ↺ Zurücksetzen, Neuladen (Entwurf), Farbwechsel Weiss → Schwarz → Marineblau → Weiss, keine Browserfehler.
Die Datei im Warenkorb ist byte-gross gleich der in «Druckvorschau prüfen». Protokoll und Bilder: `beweis/`.

## Bleibt offen (nur gemeldet)
- Weisser Text auf Schwarz, danach Wechsel auf Weiss: Der Text bleibt weiss (Auftrag: nicht umfärben) und ist dann kaum lesbar; umgekehrt wie bisher mit Schwarz. Der Kontrast-Hinweis erscheint nur in «Vorschau».
- Weisse Schrift trägt im Druck wie bisher einen halbtransparenten schwarzen Schatten; sie kommt jetzt häufiger vor. Wie er gedruckt wirkt, ist nicht gemessen (6.4.1 hat ihn abgeschaltet).
- Das Poster nutzt den alten Gestalter v5; dort nicht geprüft und nicht geändert.
- Shopify nimmt die Assets unverändert an (261'905 und 173'953 Bytes, md5 gleich, vom Prüfer in einem unveröffentlichten Theme gemessen). `einspielen.py` liest sie zurück, bevor es den Kopf ändert.
- Die Seite lädt das alte Skript zusätzlich noch mit (wirkungslos). Sauberer wäre später die neue Fassung direkt in den Beschreibungen.

## Einspielen
Trockenlauf 22.12.: Live-Prüfsumme `10be54bb0556f07f` stimmt. Hat eine andere Arbeit `layout/theme.liquid` inzwischen geändert, bricht das Skript ab (Exit 2); dann mit `--anker` nur den Block einsetzen.
Danach prüfen: `node dropship/theme-2212/editor/test.mjs live kurz shirt-zum-selbstgestalten` (unsere IP sieht evtl. noch einige Zeit die alte Seite), dann `pod_editor_qa.mjs`.
