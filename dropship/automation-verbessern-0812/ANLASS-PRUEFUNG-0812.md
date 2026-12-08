# Anlass-Wache (Weihnachts-Band + Lieferfenster): Prüfung vor dem ersten SCHARF-Lauf (08.12.2026)

Workflow `wf_4cb29a16-89e` (drei unabhängige Prüfer: code · kunde · betrieb), Stand ~10:10 UTC: zwei Urteile da, das dritte läuft.
Geprüft wurde Commit `0d9582632d` (`automation/anlass_lieferzeit_wache.py`, `data/anlass_kollektionen.json`). **Noch NICHT scharf gelaufen, Tor zu**
(`dropship/_fortura_probe_ok.json` fehlt = kein Datum auf Seite, Band und Kasse).

## Urteil beider Prüfer: «bedingt»
- **Datumloser Text darf mit geschlossenem Tor live gehen** («🎄 Geschenke ab Schweizer Lager – das Lieferdatum siehst du auf der Produktseite und in der Kasse»): ehrlich, Produktseite und Kasse zeigen dasselbe Datum (Plüsch-Alligator 08.12.: «10.–11. Dez.»).
- **Der Datumstext darf NICHT live** («bis Di, 22. Dez. bestellt, vor Weihnachten da»): Die Kasse (1 Tag Vorlauf + 1–2 Werktage, Schluss 12 Uhr, 25.12. zählt nicht) zeigt für Di 22.12. 10:00 «24.–28. Dez.», für 16:00 «28.–29. Dez.»;
  nur Mo 21.12. vor 12 Uhr endet die Spanne am 24.12. Fortura (Geschäftsleitung, 07.12.) empfiehlt «22.12. bestellt – 24.12. geliefert», die Kasse stützt das nicht → Wettbewerbsrecht (UWG Art. 3 Abs. 1 lit. b) + Hausregel «dasselbe Datum an jeder Stelle».
  Vorgeschlagene Fassung: «Ab Schweizer Lager (CH): bis Mo, 21. Dez., 12 Uhr bestellt – laut Kasse bis 24. Dez. bei dir»; im Code `schnell_bis = min(Zusage, Kassen-Tag)`. Wer den 22.12. will, ändert die Kasse, nicht den Banner.

## Befunde, die VOR dem Scharfschalten behoben werden (Bauer + Prüfer folgen)
| # | Schwere | Befund | Fix |
|---|---|---|---|
| 1 | hoch | Datumstext widerspricht der Kasse (s. o.) | Text + `min(Zusage, Kassen-Tag)`, Uhrzeit «12 Uhr» im Text |
| 2 | mittel | Liechtenstein: «in der Schweiz»/«(CH)» fehlt im Bandtext (CH-Lager-Tarif nach LI 14–44 Tage) | «(CH)» in `text_datum`, Selbsttest-Fall |
| 3 | mittel | FR-Band bleibt alt: nach einer DE-Textänderung zeigt /fr weiter «2–3 jours ouvrés» (outdated wird ausgeliefert; `fr_banner_0312.py` nirgends verdrahtet) | FR nach jedem Schreiben aus der Config registrieren + Rücklesen, oder je Phase ein Block mit fester FR-Fassung |
| 4 | mittel | EIN Tor schaltet vier Flächen (Band, Satz auf 2 Kollektionen, Hinweisbox in 3 Produktvorlagen) mit zwei Bedingungen | eigenes Freigabefeld je Zusage (`frei: true`), Tor nur für Altfälle |
| 5 | mittel | Umstellung nach dem Stichtag unpünktlich (Aufseher startet die Wache nur bei Log > 24 h, ~+50 min je Tag) | Uhrzeit in den Text; Lauf am 22./23.12. zeitgenau |
| 6 | mittel | **Rückbau stürzt bei offenem Tor ab** (vorbestehend): `satz_abgleich` rechnet `text_soll(cfg, {})` unbedingt → `KeyError 'schnell_bis_text'`, täglich ⚠️ «Rückbau gescheitert»; fällt der Lauf am 23./24.12. aus, bleibt der Datums-Satz stehen | `soll_p` nur im Endspurt bilden; Test mit offenem Tor |
| 7 | mittel | Selbsttest deckt die Verdrahtung nicht ab: 4 echte Verdrahtungs-Mutanten grün (main ohne `fest`, alte Rechnung statt `ist_schnell_zu_spaet`, `fest_fehler` gestrichen, `band_abgleich` ohne `danach`) | Stub-gql-Fälle 22./23./25.12. in den Selbsttest |
| 8 | niedrig | `band_soll(…, False, None)` gibt None → «danach» greift ohne Ledger-«vorher» nicht; leeres/fehlendes «danach» lässt «meist in 2–3 Werktagen» ohne Befund zurückkehren | «danach» auch ohne Ledger setzen; leeres «danach» als Befund |
| 9 | niedrig | Nach dem Rückbau (Erinnerung 25.12. 07:00 UTC) meldet `band_abgleich` täglich «Block fehlt» | fehlenden Block nach dem Anlass als erledigt werten |
| 10 | niedrig | `zusage_bis` ohne Plausibilität (Datum 2025 → «Lager zu spät», Exit 0 ohne Warnung; Text statt Objekt → AttributeError) | Datum auf [heute, Anlass) prüfen, Befund je Datum einmal |
| 11 | niedrig | «danach»-Text dupliziert die Folie `ls_announce_gk`, endet nie von selbst | am 23.12. Block aus `block_order` nehmen statt Text tauschen |
| 12 | niedrig | Zwei Schreiber für denselben Block: `weihnachten_banner_0312.py` (TEXT «meist in 2–3 Werktagen») setzt den Wache-Text bei einem Wiederholungslauf zurück | dort abbrechen, wenn die Config «band» den Block führt |
| 13 | niedrig | «Geschenke» weiter als das Linkziel (`/collections/spielzeug-ch-lager` = Plüsch/Spielzeug, 413 aktiv); FR-Beschreibung dort alt («1–2 jours ouvrables») | «Plüsch & Spielzeug ab Schweizer Lager»; FR neu übersetzen |
| 14 | niedrig | Alte Kalibrierung lebt in `lib/hashtags.mjs:53` (`WEIHNACHT_SCHNELL_BIS` 15.12.) weiter | an die Tabelle koppeln oder bewusst notieren |

## Ausserhalb des Diffs (zur Kenntnis)
- Das Kassen-Datum für CH-Lager-Ware ist für XML-Bestellungen nur durch #1031 berührt (4–5 Werktage bis Lieferschein statt 2–3). Das Tor deckt die Kasse nicht ab.
- Die unveröffentlichten Seiten `versand-lieferzeiten` («bestellen bis 05.12.») und `weihnachten-2026` («Liefer-Garantie, Bestellung bis 14. Dezember») widersprechen — sie sind unsichtbar und dürfen so nie veröffentlicht werden.
- Nächster SCHARF-Lauf nach dem Log-Takt frühestens ~13:05 UTC.

## Entscheid (Sitzung, 08.12.)
Nichts scharf, bis Befunde 1–7 behoben und gegengeprüft sind; die Fortura-Zusage (22.12.) bleibt dokumentiert (`schnell_bis_zusage` in `data/anlass_kollektionen.json`), geht aber nur mit dem Kassen-Tag als Obergrenze auf die Seite.
