# 🎬 Video-Präferenzen — LuxeStyle (Inhabervorgaben, zuletzt 11.12.2026)

> Diese Regeln gelten für ALLE Marken-/Marketing-Videos (Reels, TikTok, FB/IG). Bei jeder neuen
> Session ZUERST lesen und befolgen. Geändert nur auf ausdrücklichen User-Wunsch.

## Alle zukünftigen Videos moderner gestalten · 11.12.2026

Besitzer zum gezeigten Produkt-Reel: «das siet aus wie ein 1990 video und musik auch, sonst gut 😅😂».
Danach ausdrücklich: **«ich meine alle zukünftige videos moderner machen»**.
Das ist die dauerhafte Gestaltungsrichtung für alle künftig neu gebauten Marken-,
Produkt- und Marketingvideos in diesem Ablauf, einschließlich Reels, TikToks und Shorts.
Die zuerst gelieferte einzelne Foto-Stilprobe ist keine Abnahme eines bestimmten Formats.

Bei jedem neuen Bau, auch mit einem älteren Skript oder einem externen Videowerkzeug:

- **Produkt sofort zeigen:** echte Vorführung oder passendes eigenes Material ab dem ersten Bild;
  kein mehrsekündiges reines Logo- oder Titelintro. Produktform, Farbe und belegte Funktion erhalten.
- **Klare Schrift und kurze Texte:** serifenlose Schrift, etwa Inter, Open Sans oder DejaVu Sans;
  ein Gedanke je Einblendung, möglichst drei bis sechs Wörter und höchstens zwei Zeilen.
  Kleine Markenkennung; bestehende Markenfarben und Logo passend weiterverwenden.
- **Mehr Platz fürs Produkt:** keine breiten grauen oder schwarzen Vollbreitenbalken,
  keine plakatartige Serifenschrift und keine überladene Preis-/Texttafel.
  Lesbarkeit durch Position, Kontrast und einen dezenten lokalen Texthintergrund sichern.
  Bei 1080×1920 wichtige Texte ungefähr in x=90–930, y=250–1500 halten und am Handy prüfen.
- **Zügiger, verständlicher Schnitt:** meist nach zwei bis drei Sekunden eine sinnvolle neue
  Einstellung; kurze Übergänge, ruhige Kamerabewegung, keine langen Blenden oder Effektfolgen.
  Das tatsächliche Produkt muss erkennbar bleiben. Quellbildrate und flüssige Bewegung prüfen.
- **Musikrichtung modern und passend:** bei einer neuen Musikauswahl einen dezenten aktuellen
  Beat statt Retro-, Fahrstuhl- oder selbst synthetisierter Musik vorschlagen. Die konkrete Datei
  auf Klangpassung und kommerzielle Nutzungsrechte prüfen; ein alter Dateiname oder vorhandener
  Track beweist beides nicht. Die konkrete Stückfreigabe nach Regel 2 bleibt erforderlich.
- **Abschluss mit einem klaren nächsten Schritt:** Produkt ansehen beziehungsweise vorhandenen
  Shop öffnen. Nur belegte Angaben verwenden; keine erfundene Knappheit, Bewertungen oder Wirkung.

Vor der Übergabe Anfang, Mitte und Ende ansehen, Text in der mobilen Vorschau prüfen und
vorhandenen Ton tatsächlich abhören, soweit eine Tonquelle und Hörmöglichkeit vorliegen.
Ein Screenshot enthält keinen Ton. Aus «modern» folgt keine gemessene Verkaufssteigerung.

Diese Vorgabe ändert weder die bestehenden Veröffentlichungsfreigaben noch Planer, Frequenzen,
Budgets oder Konten. Die nächste zuständige Video-Sitzung wendet sie vor dem Rendern an.
Ein gespeicherter Stilwunsch beweist keinen bereits ausgeführten neuen Videobau.

## Standing Rules
1. **Stimme: seit 2.11.2026 erlaubt und erwünscht (Besitzer: «mit Hochdeutsch … gesprochene Stimme»), vorher galt «KEIN Voiceover» (12.6.2026).**
   ⛔ **Keine Schweizer Stimme (Betreiber 23.11.2026: «kein ch stimme in zukunft»)** — keine de-CH-Stimmen (Azure/Edge `de-CH-JanNeural`, `de-CH-LeniNeural`) und keine Mundart; die alten Reel-Skripte auf `claude/luxestyle-status-tztnn1` ersetzen jede de-CH-Stimme jetzt durch `de-DE-FlorianMultilingualNeural`/`de-DE-SeraphinaMultilingualNeural`.
   Hochdeutsch (nicht Mundart), kurze Sätze (≤ 160 Zeichen, ≈ 8 s), keine Preise, Rabatte, Lieferzeiten, Bewertungen oder Versprechen.
   Stimme lokal und gratis mit Piper (`SPRECHER=…` in `dropship/reel-vorlage/reel_karte.sh`, Vorgabe `de_DE-thorsten-high`, Alternative `de_DE-ramona-low`);
   die Musik duckt unter der Stimme. On-screen-Text bleibt zusätzlich. Ältere Marken-Videos (`*-text.mp4`) bleiben stumm.
2. **Musik: AUSGESETZT. Neue Videos laufen ohne Musik (stille Tonspur), bis der Besitzer ein bestimmtes Stück ausdrücklich freigibt.**
   Seit 10.11.2026 ausgesetzt (Besitzer «musik ist scheisse»). Am 16.11.2026 hat der Besitzer auf gezielte Fragen entschieden: «Ton weg, einplanen» für zehn Videos mit Musik,
   TikTok-Bibliotheks-Sound (`autoAddMusic`) bleibt aus, alte Beiträge mit abgelehnter Musik werden ausgeblendet (`dropship/social-aufraeumen-1611/`).
   **Stumme Videos sind gewollt und kein Fehler.** Wer ein stummes Video wegen «fehlender Musik» zurückhält, handelt gegen diesen Entscheid.
   Verlauf: `dropship/REEL-REGELN.md` (Verbesserungs-Log 10.11. und 16.11.).
   *Abgelöst, nur noch zur Geschichte:* Musik rotierte, nie zweimal hintereinander dasselbe Stück, von Mixkit (Besitzer 2.11.2026: «kann man andere Musik nehmen … nie das gleiche»,
   danach «die selbst gemachte ist das Schrecklichste … nimm von irgendwo lieber»; löst die Festlegung auf `luxe-premium.wav` ab). Wahl:
   `dropship/reel-vorlage/musik_waehlen.sh` (fünf Mixkit-Stücke, Lizenz ohne Namensnennung, Log `dropship/reel-vorlage/musik-log.txt`).
   **Keine selbst synthetisierten `luxe-*`-Stücke mehr in Reels.** Kevin-MacLeod-Stücke (CC BY) nur mit Quellenangabe in der Caption.
3. **Text statt `%`** in ffmpeg-`drawtext` → „PROZENT" schreiben (sonst unsichtbar). Keine Emoji in `drawtext`
   (fehlen in DejaVu → leere Kästchen); Emoji nur in Captions.
4. **Render-Outputs IMMER nach `reels/` kopieren**, bevor man sie sendet/postet (sonst hängt der Download).
5. **Captions:** IG = „Link in Bio" (keine klickbaren Links); FB = Link ok. Lieferzeit, Versand und
   Zahlungsangaben vor Verwendung am jeweiligen Angebot frisch belegen; kein unbelegtes „Swiss made".

## Historischer Stand (2026-06-12; keine Vorlage für neue Videos)
- Marken-Video: `reels/luxestyle-brand-{60s,30s}-text.mp4` (kein VO, Premium-Musik) = bevorzugt.
  Die `-mann.mp4`/`*.mp4`-Stimmen-Varianten existieren noch, werden aber NICHT mehr für neue Posts genutzt.
- Schmuck-TikTok: `reels/luxestyle-schmuck-tiktok.mp4` (Text + Hype-Beat) → 13.06. auf IG+FB eingeplant.
