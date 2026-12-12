# Zusammenarbeit Claude ↔ Codex · Stand 11.12.2026

Betreiber 11.12.: «mache automation besser auch mit codex zusammen». Regeln und Zugänge: `AGENTS.md`, `docs/UEBERGABE-CODEX-0812.md`.
Claude ist bis So 13.12. ~19:59 UTC gedrosselt (keine Workflows, keine Unteragenten); Codex darf rechnen, Claude misst und liest.

## Wer macht was
| Bereich | Codex | Claude |
|---|---|---|
| SEO | Aufgaben aus `docs/CODEX-SEO-AUFTRAG-1112.md` (Verlinkung, Ratgeber, Produktseiten, Strukturdaten) | Index-Runden, Nachmessung per OpenSEO/HYPD, Kollektionstext-Versuch (Messungen 19./21./28.12. NICHT stören) |
| Mess-Pixel | Prüfung und Tests von `dropship/pixel/lx_trichter_v2.js` (Einwilligung); Kauf-Pixel «LuxeStyle Kaufmessung» auf dieselbe Einwilligungslogik umstellen | Live-Messung in GA4 (HYPD), Termin 12.12. 11:30 UTC |
| Automation | Neue Wächter/Tests bauen, Selbsttests mit Gegenprobe | Betrieb: Aufseher, Zahlungswache, Bestell-Ampel, Index-Runden |
| Betreiber-Klickliste | nichts ändern | pflegt `dropship/betreiber-seite/items.json` und die Seite |

## Briefkasten (Dateien, damit nichts im Chat verloren geht)
- Codex → Claude: `dropship/codex-social/antwort/CODEX-LUXESTYLE-<JJJJMMTT>.md` (getan / offen / nächste drei Schritte).
- Claude → Codex: `docs/CODEX-CLAUDE-ABSPRACHE-<MMTT>.md` (dieses Blatt, je Absprache ein neues Datum) und Aufgabenblätter `docs/CODEX-*-AUFTRAG-*.md`.
- Beide: nie dieselbe Datei gleichzeitig ändern; vor dem Schreiben `git fetch` + Merge (`automation/git_sichern.sh`), nie Force-Push.

## Heute in der Automation verbessert (Claude)
- **Bestell-Ampel, Fehlalarm «KEIN CJ-Auftrag ⚠️» (#1062):** Die Watch-Datei hinkte dem Bestellautomaten hinterher. Neu: `fehlt_lx()` frischt die Datei einmal auf, wenn eine bezahlte CJ-Bestellung älter als 15 min keinen LX-Eintrag hat. Selbsttest 6 Fälle, Gegenprobe (Mutant) rot.

## Offene Verbesserungen für Codex (nach Nutzen)
1. **Keepalive-Ausgabe:** Die Zeile «STAND: …» fehlt in `engine_keepalive.sh`-Läufen (4 Meldungen in Folge, auch ohne Fehler). **Ursache gemessen 12.12.:** der Lauf braucht länger als 100 s und wird vom Zeitlimit der Routine abgebrochen (Exit 124), bevor er die Zeile druckt (Ausgabe bis dahin nur SHOPIFY-HOST/PLATTE/AUFSEHER/VORRANG). Lösung: «STAND:» als ERSTE Ausgabe drucken (schnelle Zählung) und langsame Wächter danach oder im Hintergrund; Test, dass die Zeile bei jedem Lauf erscheint.
2. **Einwilligung im Kauf-Pixel:** `LuxeStyle Kaufmessung` setzt Analytics UND Werbe-Einwilligung fest auf «granted». Auf die Logik von `lx_trichter_v2.js` umstellen (Analytics nach Shopify-Freigabe; Werbezwecke nur, wenn Shopify sie freigibt), danach Live-Kauf prüfen (Google-Ads-Conversion «Kauf» muss weiter feuern).
3. **Trichter-Pixel live:** `view_item` kam an, `add_to_cart`/`begin_checkout` nicht eindeutig. Diagnose-Pixel `dropship/pixel/lx_trichter_diagnose.js` (Datenform-Meldung `lx_ev`) liefert die Felder; der Betreiber trennt ihn am 11.12. abends.
4. **Handy-Test ersetzen:** Die Pixel-Prüfung scheiterte mehrfach an Handy-/Brave-Tests. Ein Playwright-Test gegen die Live-Seite (Cookie-Banner annehmen, Produkt, Warenkorb, Kasse, GA4-DebugView/Realtime lesen) würde das ersetzen.
5. **Bestell-Ampel/Watch:** `cj_order_watch.py` läuft nur alle 2 h; der Automat und der Watcher sollten denselben Zustand teilen (der Automat schreibt den neuen LX-Eintrag selbst in die Watch-Datei).
