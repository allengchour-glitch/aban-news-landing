# Codex-Textentwürfe übernehmen (1.1.2027)

Codex (ChatGPT) hat am 30.12.2026 für 81 Modeartikel Textentwürfe geschrieben und als
einzelne Datei in PR #3819 gelegt (`dropship/codex-mode-3012/aus_mode.jsonl`, Zweig
`codex/luxestyle-mode-81-3012`) — **ohne Werkzeug, das sie anwendet, und ohne Doku**.
Die Datei liegt hier als `aus_mode.jsonl` bitgleich portiert (Projektregel: portieren statt
mergen, siehe Gedächtnis `chatgpt-codex-parallelarbeit`).

## Was übernommen wird — und was bewusst nicht

Je Zeile liefert Codex `titel`, `kopf`, `seo_titel`, `seo_text` und `punkte`.

**Übernommen: `titel`, `seo_titel`, `seo_text`.** Das sind die Felder, die Google und
Assistenten lesen, und sie lassen sich gegen den Shop prüfen.

**Nicht übernommen: `kopf` und `punkte`.** Sie behaupten Passform und Sitz («Der Kragen sitzt
dicht am Hals, der Saum fällt weit») — das steht in keiner Quelle des Shops und ist aus Fotos
geschlossen. Dazu sind sie mit rund 150 Zeichen ohnehin zu kurz für die bestehende
Prosa-Prüfung (`automation/lib/text_prosa.mjs` verlangt 450 Zeichen, zwei Absätze, fünf Sätze).
Wer sie doch will, braucht den Weg über `text_eingabe.mjs` → Agenten → `text_anwenden.mjs`,
und der setzt den CJ-Zwischenspeicher `/tmp/cj_fakten_cache` voraus.

## Mechanische Prüfung vor jedem Schreiben

Geprüft wird gegen den **echten Produktstand**, nicht gegen Codex' Angaben (`lib.mjs`):

| Regel | warum |
| --- | --- |
| Produkt existiert und ist `ACTIVE` | ein Entwurf darf nichts reaktivieren |
| Jede Behauptung im Titel (Material, «wasserdicht», «Bluetooth», «Sterling», «bio» …) muss in Titel, Beschreibung, Tags oder Optionswerten belegt sein | Hausregel «Titel-Wahrheit»; nichts erfinden |
| SEO-Titel ≤ 60, SEO-Text ≤ 155 Zeichen | sonst schneidet Google ab |
| kein `ß`, keine chinesischen Zeichen | Schweizer Schreibweise, Reste aus Lieferantentexten |
| keine verbotenen Wörter (`automation/lib/fakten_block.mjs`) | Heilversprechen, «wasserdicht» und Ähnliches |
| «Lieferung 10–20 Werktage» nur ohne CH-Lager- oder Druck-Tag | aus dem Schweizer Lager sind es 2–3 Tage, gedruckt 7–14 |
| SEO-Titel und SEO-Beschreibung immer zusammen senden | `ProductInput.seo` ist ein **Ersetzen**: ein Feld allein löscht das andere |

Ein Entwurf mit einem einzigen Befund wird **ganz übersprungen**, nie halb gesetzt.
Nach dem Schreiben liest das Werkzeug frisch zurück und vergleicht Feld für Feld.

## Ablauf

| Schritt | Befehl |
| --- | --- |
| 1. Lesen und prüfen, nichts ändern | Workflow **«Codex-Textentwuerfe uebernehmen»**, Modus `pruefen` |
| 2. Befunde im Protokoll lesen | Artefakt `codex-uebernahme-0101` → `protokoll.txt` |
| 3. Schreiben | Modus `schreiben` (die Sicherung liegt im selben Artefakt) |
| 4. Rücknahme | Modus `zurueck` mit dem Pfad der Sicherung |

Lokal (mit Zugang): `node dropship/codex-uebernahme-0101/apply.mjs`, Trockenlauf ist Vorgabe.

## Geprüft

- `node dropship/codex-uebernahme-0101/test.mjs` → 27 Prüfgruppen, läuft in `deploy-check`.
- Mutationsprobe von Hand: 8 von 8 erkannt (Behauptungsregel, beide Längen, Status, Lager-Regel,
  ss-Regel, und zweimal die SEO-Paar-Falle).
- Die 81 Entwürfe mechanisch gegen die Hausregeln gelesen: 0 Befunde bei verbotenen Wörtern,
  `ß`, chinesischen Zeichen und Längen. **Ungemessen:** ob die Titel zu den Fotos passen — das
  entscheidet erst der Lauf im Modus `pruefen` gegen die echten Produktdaten.
## Zweites Paket: `paket2/` (aus PR #3685, 48 Dateien)

Codex' zweiter Lauf vom 28.12. liegt hier bitgleich unter `paket2/` — der PR selbst ist
`dirty` und wird nie gemergt. **Gemessen am 1.1.2027:** 4 431 Zeilen, 4 398 eindeutige Produkte,
davon **4 034 mit Titel, Kopf, Stichpunkten und SEO-Text**, 960 mit Vorschlägen für die Auswahl
(`auswahl_neu`), 1 114 mit einer Klärungsfrage (`melden`), 1 195 mit einem Vorschlag fürs
Hauptbild, 481 mit «Bild entfernen». Mechanisch sauber: 0-mal `ß`, 0 chinesische Zeichen,
2 zu lange SEO-Texte, **17 Titel mit einem Markennamen** («für Apple Watch», «für Samsung
AA59-00582A»). Die 17 werden abgelehnt: bei Zubehör ohne Originalware wertet Google den
Markennamen als falsche Marke. 397 Zeilen tragen gar keinen Titel (reine Bild- oder
Meldezeilen) und werden übersprungen.

Die Form unterscheidet sich: das zweite Paket kennt nur `id` statt `handle` und fast nie
einen `seo_titel`. `normalisiere()` gleicht beide Formen an und baut den fehlenden SEO-Titel
mit der erprobten `seoTitel()` aus `automation/lib/seo_titel.mjs`.

**Ebenfalls nicht übernommen und weiterhin offen:** `auswahl_neu` (Optionsnamen und Werte
umbenennen, 960 Artikel — eigener Arbeitsgang, siehe Skill `shop-auswahl-varianten`),
`hauptbild` und `bild_weg` (Bildarbeit), `fakten`, `wissen` und `lassen`. Die Klärungsfragen
aus `melden` schreibt der Lauf ins Protokoll, damit sie nicht verloren gehen.
