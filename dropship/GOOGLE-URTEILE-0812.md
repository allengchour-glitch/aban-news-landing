# Google-Urteile → Sperr-Tags (08.12.2026)

`automation/google_urteil_tags.py` ist die fehlende Brücke zwischen `google_feedback_wache.py` (misst täglich, setzt nichts) und `google_sperrtags_durchsetzen.py` (nimmt Tag-Träger aus dem Google-Kanal). Es setzt NUR das Tag (`tagsAdd`, genau eines; nie Status, nie Veröffentlichung) und nimmt nichts selbst aus dem Kanal. Die Ware bleibt im Onlineshop kaufbar.

## Anlass (GEMESSEN 08.12.2026 ~00:55 UTC, vor jeder Änderung)
- Stand 2026-12-07T13:47Z (vollständig, 58'935 Produkte): vier Urteile mit leerer Zielliste, «Restricted adult content» ×3 (`bauch-und-busen-shaper-294336`, `auto-sticker-mit-30-japanischen-motiven-cf48d9`, `massageol-fur-intimpflege-44-6-g-865216`) und «Adult-oriented content» ×1 (`porenreiniger-mit-vakuum-saugfunktion-5236f9`).
- Live: alle ACTIVE, keiner trägt ein `google-gesperrt`-Tag, zwei stehen im Google-Kanal (Shaper, Porenreiniger). Den Shaper hatte der Bildtausch am 25.11. mit «behalten» beurteilt (Bild neutral); Googles Urteil blieb.

## Was «ziel_leer» belegt — und was nicht (gelesen, nicht geraten)
- BELEGT: `google_feedback_wache.py:52` zählt Meldungen mit « in []»; `:528-530` je Meldung `klassen[k]` und `ziel_leer[k]` (Meldungen, nicht Produkte); `:531-533` ein Handle je Meldung, höchstens `HANDLES_MAX` 300 (`:40`); `:545-548` `vollstaendig`, `stand` (UTC, `%Y-%m-%dT%H:%MZ`); `:143-157` trennt Shopping-Ads-only, Ausland, Personalized, Demand Gen und «under review» vor `klassen` ab.
- UNBELEGT: `:49-51` «Bedeutung unbelegt → nur zählen, nicht umdeuten»; `GEDAECHTNIS-JOURNAL.md:3569-3573` «Was [] bei Google bedeutet, ist nirgends dokumentiert»; `GOOGLE-FEEDBACK.md:27`. Dieselbe leere Liste tragen «Personalized advertising» (nur Targeting) und «Inappropriate image» (Demand Gen, `:53-58`, Journal `:2082-2092`): «[]» allein beweist nicht «alle Ziele gesperrt».
- Darum trägt die Tabelle die Entscheidung; `ziel_leer` ist ein zusätzliches Tor, das nur verengt. Googles eigene Richtlinienklassen trifft schon die Hausregel «aus dem Google-Kanal, Shop bleibt» (`merchant_issue_fix.py:3-11, 27-32`; Präzedenz Journal 29.11. «merchant fix», 22 Fälle). Offen: Status je Ziel im Merchant Center (Betreiber).

## Regel (Tabelle `URTEIL_TAG`)
| Googles Klasse (exakt) | Tag |
|---|---|
| `Restricted adult content` · `Adult-oriented content` | `google-gesperrt-adult` |
| `Illegal drugs` | `google-gesperrt-cbd` |

Namen EXAKT, nicht normalisiert: die Wache leitet sie aus Googles Meldungstext ab; eine andere Schreibweise («restricted adult content») ist eine unbekannte Meldung und wird als UNZUGEORDNET gemeldet statt erraten. Genommen werden nur Handles, deren ALLE Meldungen der Klasse « in []» tragen (`ziel_leer == klassen`; bei gemischten Klassen sind die Handles nicht zuordenbar). Klassen weder in der Tabelle noch in `BEKANNT_HARMLOS` (je Eintrag begründet) zählt das Skript als UNZUGEORDNET und schreibt nichts.

## Tore (Exit 3, Grund auf der Konsole, nichts geschrieben)
Stand-Datei fehlt/kaputt · `vollstaendig` nicht `true` · `stand` fehlt, falsches Format, älter als 36 h oder in der Zukunft · `handles[Klasse]` kürzer als `klassen[Klasse]` · Handle-Format ungültig · Stand widersprüchlich · mehr als 30 Urteile je Lauf (Deckel gegen Massenereignisse, `GUT_MAX` hebt ihn bewusst an) · Ledger unlesbar · kein Token · Shopify beim Lesen nicht erreichbar. Schreiben nur mit `SCHARF=1`; vorher live lesen (`productByHandle`, `publishedOnPublication`); vorhandenes Tag wird nicht erneut geschrieben; danach Rücklesen (sonst Exit 2 mit Handle).

## Wirkung
- Aufseher (Block hinter GOOGLE-BILDTAUSCH in `fixer_keepalive.sh`, auf Schleifenebene = bei jedem Tick im Weg, wirkt ab dem nächsten Neustart): alle 6 h, `SCHARF=1`; die Schlusszeile `GOOGLE-URTEILE: <n> Urteile ohne Ziel · <m> getaggt · <k> schon getaggt · <i> noch im Kanal · <u> unzugeordnet · Stand <Zeit>` kommt in den Tick-Bericht; Exit ≠ 0, fehlende Schlusszeile und u > 0 als ⚠️-Zeile MIT Grund (Exit 3: Verweigerungsgrund, Exit 2: das Handle, Exit 124: Zeitüberschreitung). Fehlendes Skript = `fehlt()` einmal, fehlendes Token = Exit 3 des Skripts; der Aufseher läuft weiter (Selbsttest Gruppe B: Block-Text unter bash gegen gestellte Skripte, V6: Schleifenebene).
- Danach nimmt `google_sperrtags_durchsetzen.py` (Reiniger-Takt 4 h) die Träger aus dem Kanal: `suchtags()` kennt `-adult`/`-cbd` (`:68-71`), `kandidaten()` findet sie, `ausschluss_tag`/`tag_gesperrt` (`google_sperrliste.py:105`, `:248`) sperren sie für alle Python-Publizierer; im Selbsttest mit gestellten Daten belegt.
- Lücke, nur per PR auf `main` zu schliessen: das Schaufenster erkennt Sperrtags nur nach `SPERR_MUSTER` (`origin/main:automation/lib/kanal_sperren.mjs:32`); `adult` trifft `-adult`, `-cbd` und `-notlage` nicht (heute 0 Urteile «Illegal drugs»).

## Ledger und Rückweg
`dropship/_google_urteil_tags.tsv`, nur anhängen: Zeit UTC, Handle, Produkt-ID, Klasse, Tag, Aktion (`getaggt|schon|fehlt|zurueck`), im Kanal vorher (0/1); «schon»/«fehlt» nur beim Wechsel. `SCHARF=1 python3 automation/google_urteil_tags.py --zurueck` entfernt per `tagsRemove` nur Tags mit letzter Ledger-Aktion `getaggt` (ohne `SCHARF` Trockenlauf), setzt nichts in den Kanal zurück (die Rückholer laufen seit 27.11. nur trocken, das Schaufenster nimmt nur Eigenes auf: zurück nur von Hand per `publishablePublish`); ein bleibendes Urteil taggt der nächste Lauf wieder. Das Tag bleibt auch, wenn Google ein Urteil später aufhebt: Freigabe ist eine Entscheidung, kein Automatismus.

## Prüfbefehle
`python3 automation/google_urteil_tags.py` (Trockenlauf live: vier Handles mit Klasse, Tag, Aktion, Kanalstatus) · `… --selbsttest` (Attrappen, Mutationsprobe 56 Mutanten, kein Netz, ~3 s; Wegwerf-Verzeichnisse in `/dev/shm`, weil Löschen auf dem Wirts-Dateisystem 0,1 s kostet; als GOOGLE-URTEILE-TEST in `tools/taegliche_pruefungen.py`) · `bash -n automation/fixer_keepalive.sh`.

## Bewusst NICHT durchgesetzt (je ein Kanarienvogel im Selbsttest)
- «Personalized advertising: …» (76/16/3/3): nur Targeting, Gratis-Einträge laufen weiter (`google_feedback_wache.py:48`, Journal 08.10. `:3556-3573`); `merchant_issue_fix.RICHTLINIE` kennt sie, die Tabelle hier bewusst nicht.
- Bildklassen (Image processing 24, Promotional overlay 2, Unable to show image 1, Image not processed 1; «Image too small» laut `google_sperrliste.py:82-84` nur Anzeigen-Warnung): Bildtausch/Overlay-Werkzeuge. Wartezustände («Item pending processing», «… under review», `:61`) und Demand Gen («Inappropriate image» 302, `:58`): kein Urteil bzw. Werbeform, die wir nicht schalten.
