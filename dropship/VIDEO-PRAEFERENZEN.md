# 🎬 Video-Präferenzen — LuxeStyle (Inhabervorgaben, zuletzt 11.12.2026)

> Diese Regeln gelten für ALLE Marken-/Marketing-Videos (Reels, TikTok, FB/IG). Bei jeder neuen
> Session ZUERST lesen und befolgen. Geändert nur auf ausdrücklichen User-Wunsch.

## Alle zukünftigen Videos: Aufnahmequalität und Musik · 11.12.2026

Besitzer zum gezeigten Produkt-Reel: «das siet aus wie ein 1990 video und musik auch, sonst gut 😅😂»;
danach «ich meine alle zukünftige videos moderner machen» und konkret
**«ich meine so aufnahme mässig, kein 60 fps und auflösung und musik»**.
Gemeint sind Aufnahme, Bildschärfe/Auflösung, flüssige Bewegung und Musik für alle künftig
neu gebauten Marken-, Produkt- und Marketingvideos in diesem Ablauf, einschließlich Reels und Shorts.

Die erste Auslegung von Codex als neue Pflicht für Schriftart, Textbalken und Schnittdauer
war zu weitgehend. Daraus keine neue Inhabervorgabe zur Gestaltung ableiten.
Die einzelne Foto-Stilprobe ist keine Abnahme eines neuen Formats.

- **Aufnahme zuerst prüfen:** das beste vorhandene rechtlich nutzbare Original verwenden.
  Schärfe, Licht, stabile Kameraführung, natürliche Bewegung und sichtbare Kompressionsfehler prüfen.
  Bei eigenen neuen Aufnahmen auf saubere Optik, ruhiges Licht und klar erkennbare Produktdetails achten.
- **Auflösung erhalten:** Quelle und Export getrennt messen. Das bestehende vertikale Exportformat
  ist 1080×1920; diese Pixelzahl beweist keine Full-HD-Aufnahme. Eine höhere echte Quellauflösung
  nutzen, wenn vorhanden und für den Zuschnitt sinnvoll. Hochskalierung schafft keine Originaldetails.
  Unnötige mehrfache Kompression und bereits stark komprimierte Kopien vermeiden.
- **Flüssige Bewegung:** Quellbildrate und Zeitverlauf prüfen, unnötige Bildwiederholungen oder
  ausgelassene Bilder vermeiden und das Ergebnis abspielen. Ein Dateietikett allein reicht nicht.
  **60-fps-Ziel noch offen:** Es wurde gefragt, ob der Besitzer echte 60 fps wünscht oder bewusst
  keine 60 fps. Bis zu seiner Antwort weder 60 fps als Pflicht noch ein 60-fps-Verbot eintragen.
  Eine vorhandene 25-/30-fps-Quelle nicht durch Verdopplung oder Interpolation als echte
  60-fps-Aufnahme ausgeben; technische Einstellungen dafür erst nach Klärung ändern.
- **Musik moderner auswählen:** bei einer neuen Auswahl einen passenden zeitgemäßen Titel
  am tatsächlichen Clip beurteilen, statt alte Stücke blind zu rotieren. Klangpassung und
  kommerzielle Nutzungsrechte der konkreten Datei prüfen. Ein Titel oder Veröffentlichungsjahr
  beweist keine Klangpassung. Die konkrete Stückfreigabe nach Regel 2 bleibt erforderlich.
- **Ehrlich abnehmen:** technische Quell- und Exportwerte etwa mit FFprobe erfassen und Anfang,
  Mitte und Ende ansehen. FFprobe beweist codierte Eigenschaften, nicht Aufnahmeherkunft,
  echte Bewegungsdetails oder Schärfe. Vorhandenen Ton tatsächlich abhören, soweit möglich.
  Ein Screenshot enthält weder eine prüfbare Videobildrate noch Ton.

Produkt und Ausführung müssen weiterhin stimmen. Bestehende Marken-, Rechte- und
Veröffentlichungsregeln gelten weiter. Ohne besseres Original oder neue eigene Aufnahme keine
höhere echte Aufnahmequalität versprechen. Ein gespeicherter Wunsch ist kein ausgeführter
Videobau; daraus keine gemessene Verkaufssteigerung ableiten. Keine Planer-, Frequenz-,
Budget- oder Kontoänderung aus dieser Vorgabe.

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
