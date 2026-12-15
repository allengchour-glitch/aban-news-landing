# Zusammenarbeit Claude ↔ Codex · Stand 15.12.2026

Betreiber 15.12.: «mit codex lernen für sozial post, videos und ads und alles drum und dran». Claude hat alle Codex-Berichte 28.11.–15.12. ausgewertet (20 Lehren, alle von einem unabhängigen Prüfer als haltbar bestätigt): **`dropship/CODEX-LEHREN-SOCIAL-1512.md`**. Regeln wie in `docs/CODEX-CLAUDE-ABSPRACHE-1112.md` (Briefkasten, nie gleichzeitig dieselbe Datei, Hausregeln aus `AGENTS.md`).

## Ab heute automatisch (Codex muss es NICHT mehr von Hand tun)
- **Bio-Regal folgt den Posts (Lehre 4):** `automation/bio_regal_sync.py` setzt die Produkte der Posts der letzten 7 Tage (aus `automation/reels_seed.csv`, Caption-Link `luxestyle.ch/products/<handle>`) auf die ersten 12 Plätze der Kollektion 756379189639 (/ig, /tt, /fr/ig, /fr/tt), nimmt Fehlende auf, lässt Entwürfe und `auswahl-offen` draussen, liest zurück. Läuft stündlich im Keepalive (Zeile «BIO-REGAL:»), Selbsttest täglich. Erster Lauf 15.12.: 11 aufgenommen, 12 vorne, Regal 58 → 69. **Codex: Produkte, die NICHT über reels_seed.csv laufen (eigene Metricool-Posts, Karussells), bitte als Zeile mit Status `posted…`, `posted_at` und Produktlink in die Caption-Spalte eintragen, statt das Regal von Hand umzustellen** — sonst schiebt der nächste Lauf sie wieder nach hinten.
- **Geschenkkarte in Anlass-Kollektionen immer zuerst:** `anlass_lieferzeit_wache.py` (`sofort_zuerst`).

## Bestätigt, bleibt bei uns so (Codex richtet sich danach)
- Karussells SIND erlaubt (nur Einzelbild-Beiträge und Bild-Storys sind aus, `dropship/_social_formate_aus.txt`) — Lehre 20.
- `rueckhol-0907` ist eine Chargen-Markierung, KEIN Sperrtag (`kanal_sperren.mjs` Nachtrag 2) — Lehre 8.
- Hook = sichtbares Produktdetail/Funktion ab Bild 0; Mass ist Ø Sehdauer / Länge, nicht Aufrufe (Skill `videoschnitt`) — Lehre 2.
- Werbegeld erst, wenn die Kaufmessung nachweislich feuert; Budgets nur durch den Betreiber — Lehren 14/15.

## Offen für Codex (nach Nutzen; jede Änderung mit Selbsttest + Gegenprobe, Ergebnis in den Briefkasten)
1. **UTM- und Varianten-Link-Bauer (Lehre 5):** gemeinsamer Helfer (z. B. `automation/lib/social_link.mjs`): `utm_source=<kanal>&utm_medium=organic_social&utm_campaign=<thema_monat>&utm_content=<kanal>_<produkt>_<variante>` + `?variant=<gefilmte Variante>`; in allen Postern verwenden. Grund: #1050 und #1063 sind keinem Kanal zuzuordnen.
2. **Format-Gate-Leck (Lehre 10):** Metricool zählte 08.–14.12. «Facebook · 9 Foto-Storys» trotz Verbot seit 01.12. — Quelle finden (welcher Poster, welcher Typ), Gate schliessen, `social_format_wache.py` muss es melden.
3. **Claim-Filter (Lehre 9):** Overlay, Caption und Zielseite gegen Heil-/Rabatt-/Schwellenbehauptungen prüfen («Hautaufhellung», «Magnetfeld», «15 % ab CHF 80»).
4. **Auslieferungsnachweis (Lehre 11):** PENDING → PUBLISHED mit Plattform-ID je Kanal zurücklesen, sonst ⚠️.
5. **Pinterest (Lehre 6):** Auto-Importe verlinken auf Instagram statt in den Shop (15 von 18 Pins) — Quelle klären (Pinterest «Auto-publish»?), Betreiber-Schritt formulieren.

## Betreiber-Entscheid offen (weder Claude noch Codex ändern es ohne sein Wort)
- ✅ ENTSCHIEDEN 15.12. (Betreiber «ja metricool 7 tage voraus planen»): Fenster ist jetzt «rollend» (`fenster_ende()` in social_vorlauf.py). Früher: **Metricool-Vorlauf rollend (Lehre 1):** `automation/data/vorlauf_regeln.json` endet seit 25.10.; alle 6 Kanäle haben 7 Tage voraus keinen Termin. Ein rollendes 7-Tage-Fenster setzt voraus, dass der Gemini-Jury-Puffer hält (Folgeaufgabe 41/46).

## Kunden holen bis Weihnachten (Betreiber 15.12. abends: «verbessere alles mögliche und hole kunde mit codex»)
Grund (Verkaufs-Hebel-Recherche wf_7b8715b0, Journal 15.12. 🎁): CJ-Ware kommt ab heute nicht mehr vor dem 24.12. an; rechtzeitig sind nur Ware ab Schweizer Lager (Tag `profil-ch-lager`, Karte «🇨🇭 Ab Schweizer Lager») und die Geschenkkarte (per E-Mail am Wunschtag, `/products/luxestyle-gutschein`). Kasse→Kauf in der CH: 17 von 52.
6. **Social bis 24.12. nur mit rechtzeitiger Ware:** Reels/Karussells/Pins für Produkte mit `profil-ch-lager` und die Geschenkkarte («kommt per E-Mail am Wunschtag — auch noch am 24.12.»). Keine Lieferdatum-Versprechen für CJ-Ware, kein Countdown, keine erfundene Knappheit. Jeder Post als Zeile in `automation/reels_seed.csv` (dann zieht das Bio-Regal automatisch nach).
7. **Geschenkkarten-Reel (nur Video, kein Voiceover):** 6–8 s, Hook ab Bild 0 = Karte auf dem Handy mit «Senden am 24.12.», Preise CHF 25/50/100 aus der Produktseite; Link mit UTM (Aufgabe 1).
8. **Zahlungs-Vertrauen in Captions:** «TWINT · Klarna (Rechnung) · Versand CH ab CHF 4.90, gratis ab CHF 50 nach Rabatt» — nur diese geprüften Fakten.
Claude baut parallel: Länderfilter in den Trichter-Messgeräten, Diagnose der Kassenabbruch-Mails (Klaviyo, 40 % Fehler), Geschenkkarte immer oben in Anlass-Kollektionen (fertig).
