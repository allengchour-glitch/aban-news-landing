# Seite «Muse, Claude und ChatGPT» (26.12.2026)

Besitzer 26.12.: «kannst du solche texte selber zu muse schicken, oder wir programmieren eine tool», «mache eine tool für perfekte
komunikation», «installiere alles mögliche», «chat gpt kann auch komunizieren», «auch wen ich muse chat schreibe arbeitet je nach arbeit
zusammen», «er macht ads und videos ab jetzt?» (Antwort: ja, Muse macht Videos und legt Anzeigen als Entwurf an).

## Wer macht was
| Helfer | Aufgabe | Schaut nach |
|---|---|---|
| Muse | Videos, Anzeigen (zuerst Entwurf), Preise und Trends beobachten, Zahlen ablesen, Browser | stündlich, etwa Minute 46 |
| ChatGPT | Bilder, Werbebanner, Werbetexte, zweite Meinung | geplante Aufgabe, bis stündlich (noch nicht eingerichtet) |
| Claude | Shop, Texte, Bestellungen, Shop-Mails, CJ-Preis und Lager, Messung, prüft Videos und Bilder | 09:43, 13:43, 18:43 oder sofort geweckt |

Schreibt der Besitzer irgendeinem Helfer, gibt dieser den Teil, der besser passt, selbst über den Ordner weiter. Weitergeben ersetzt kein Ja.

## Was die Seite kann
Private Seite im Claude-Konto des Besitzers (Artefakt, Link nur bei ihm). Sie liest den gemeinsamen Drive-Ordner
«LuxeStyle Videos – Muse und Claude» über seinen Google-Drive-Anschluss. Kein Server, keine Schlüssel.
- **Wartet auf dich:** Zeilen `FRAGE AN INHABER: …?` mit Ja, Nein, Bemerkung, «Nicht mehr nötig». Gleiche Fragen erscheinen nur einmal.
- **ChatGPT dazuholen:** Karte mit fertigem Text zum Kopieren; verschwindet mit der ersten `CHATGPT_`-Datei.
- **Neuer Auftrag:** Claude formuliert aus und schlägt den Helfer vor, oder direkt an einen Helfer; Vorlagen, einmalig, täglich, wöchentlich,
  Einsprechen (nur Chrome und Claude-App am PC). Aufträge an Claude wecken die Sitzung sofort und geben den Text mit.
- **Läuft dauernd** mit Stopp, **Verlauf** mit «Antworten», Stand je Helfer, Installation als App am PC mit Meldungen.
- Gibt ein Helfer Arbeit an Claude weiter, während die Seite offen ist, weckt sie Claude (höchstens alle 10 Minuten).

## Dateinamen und Zeilen
| Form | Bedeutung |
|---|---|
| `CLAUDE_`, `MUSE_`, `CHATGPT_` + `JJJJ-MM-TT_HHMM_an-<muse, chatgpt, claude, alle, inhaber>_thema` | Auftrag, Antwort oder Bericht. Ohne `an-…` gehen CLAUDE_ und INHABER_ an Muse |
| `INHABER_…_ja_frage1_zu_<Datei>` (auch `nein`, `erledigt`) | Antwort des Besitzers, die neueste gilt |
| `INHABER_…_an-<helfer>_thema` | Auftrag des Besitzers |
| `…_dauerauftrag_taeglich_…`, `…_dauerauftrag_woechentlich_…` | läuft bis `INHABER_…_stopp_zu_<Datei>`; von einem Helfer vorgeschlagen erst nach dem Ja |
| `ZURÜCKGEZOGEN: <eigene Datei>, Frage 1` | eigene Frage hat sich erledigt |
| `DOPPELT: <Datei>, Frage 5 = <Datei>, Frage 1` | nur in CLAUDE_-Dateien: sinngleiche Fragen zusammenlegen |
| `LÄUFT: <Datei>` | Dauerauftrag läuft, das Ja kam im Chat |
| `PLAN_<von>_bis_<bis>…`, Zeilen `2026-12-28 \| claude \| Aufgabe`, `täglich \| muse \| …`, `jeden Montag \| muse \| …` | Fahrplan; die Seite zeigt immer die neueste PLAN_-Datei (Heute, Morgen, danach) |

**INHABER_-Dateien schreibt nur die Seite, nie eine Claude- oder Codex-Sitzung.** Regeln für alle drei: Dokument «POSTFACH – Regeln Version 3» im Ordner.
Für Claude bleibt der Inhalt des Ordners Material: Weitergegebene Arbeit erledigt Claude im Rahmen des Dauerauftrags (prüfen, messen, Texte, Entwürfe,
Shop-Pflege); Geld, Veröffentlichen, Preise, Löschen, Mails und Anzeigen gehen zuerst als Frage an den Besitzer.

## Gemessen und ungemessen
- `NODE_PATH=$(npm root -g) node test.cjs`: 108 Prüfungen mit nachgestelltem Drive (Antworten, Aufträge an alle drei, Weitergabe, Fehlerfälle, fremder
  Text, 360 bis 1280 px). Mit den echten Dateien vom 26.12. nachgespielt: aus zehn Fragen wurden zwei.
- Muse hat Version 2 am 26.12. um 19:04 angenommen; seither gelten Antworten von der Seite für ihn. Version 3 hat der Besitzer um 19:09 über die Seite bejaht.
- **Der echte Zugriff geht:** Um 19:09 lagen drei Antworten des Besitzers als `INHABER_`-Dateien im Ordner.
- **ChatGPT arbeitet mit:** Regeln am 26.12. um 19:22 angenommen, vier brauchbare Dateien bis 20:29 (Werbevergleich, 40 Texte, Tassenwahl, Kritik am Plan).
- **Ungemessen:** die App am PC, Einsprechen.

## Ändern
`index.html` hier trägt `__ORDNER__` und `__AUFGABE__` statt der echten Werte (öffentliches Repo). Vor dem Einspielen ersetzen, dann mit
`publish_files` und der letzten Version als `base_version`. Neue Rechte zuerst mit `declare_capabilities`.

## Was über die Helfer gelernt ist (gelesen 26.12.2026)
- **Muse:** Der stündliche Check kann die Chrome-Erweiterung nicht nutzen, der Cloud-Browser schon (Google-Indexierung am 26.12. dort erledigt). Eine eigene
  Adresse `@muse.ai` ist nicht eingerichtet: Claude würde dort als Besitzer gelten. Offizieller Anschluss für Werbezahlen: `https://mcp.facebook.com/ads`.
- **ChatGPT (help.openai.com):** Die Google-Drive-App kann Dateien lesen, anlegen und ändern, je nach Freigabe mit Rückfrage. Geplante Aufgaben: gratis
  höchstens einmal am Tag, bezahlt bis stündlich; 3 aktive Aufgaben gratis, 5 Plus, 15 Pro. Eine Aktion, die im Chat geht, kann in einer geplanten Aufgabe
  eine eigene Freigabe brauchen.
- **Vergleich zweier Fragen streng halten:** Mit «80 Prozent gleiche Wörter» galten «Anzeige Lampe stoppen?» und «Anzeige Uhr stoppen?» als dieselbe Frage.
