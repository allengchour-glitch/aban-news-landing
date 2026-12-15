# R475 · Cascade · 15.12.2026

> Nachtrag vom 15.12.2026 · [R476](#r476) schliesst beide offenen Bildtexte ab und enthält die neuere CSS-Fassung.

## Kaufweg

**GEMESSEN · Shopify Admin und öffentliche Produktseiten.** Shopify 15431606829441. Modell 1 ist goldfarben, Modell 2 silberfarben. Beide kosten CHF 26.90. Titel, Beschreibungen und SEO auf Deutsch und Französisch korrigiert, vier französische Bildtexte ergänzt. Die vier Bilder wurden mit den Modellfotos und den Variantenmedien verglichen. Die alte Farbangabe im gemeinsamen Titel und in den Suchtexten passte nur zu Modell 1. Die URL mit «gold» bleibt für bestehende Links erhalten.

| Variante | SKU | Tragefoto | Paarfoto |
|---|---|---|---|
| [Modell 1](https://luxestyle.ch/products/creolen-ohrhanger-cascade-mit-tropfen-gold?variant=67870931517831) | CJLX293479401AZ | 69696931332481 | 77410490384775 |
| [Modell 2](https://luxestyle.ch/fr/products/creolen-ohrhanger-cascade-mit-tropfen-gold?variant=67870931550599) | CJLX293479402BY | 77410490319239 | 77410490352007 |

Bei 390 × 844 in Chromium stimmten vier Direktlinks und die Modellwechsel in beide Richtungen je Sprache mit Foto, URL und Formular-ID überein. Keine Bestellung ausgelöst. Lokaler CSS-Test für Cascade spart bei 390 Pixeln Breite 303 Pixel Leerraum. Bei 390 × 1210 ist die Modellwahl damit direkt erreichbar. Theme unverändert. Zoom und Video noch prüfen. Geprüft wurde die sichtbare Bildwahl. Das Standardfeld des Themes ist verborgen. Beim ersten Test im hohen Fenster (390 × 1210) lief der Wechsel zu Modell 2 in die Zeitgrenze. Bei zentriertem Wähler in der Handyansicht bestanden beide Richtungen. Der Checkout wurde nicht getestet. Die Abfragen der Suchvorschläge für «Creolen Cascade» und «Créoles Cascade» lieferten jeweils das richtige Produkt an erster Stelle.

**Offen.** Zwei deutsche Bildtexte bei Modell 2 nennen noch Gold. Separates Ja für Tragefoto 77410490319239 und Paarfoto 77410490352007 angefragt. Vor einer Änderung aktuelle Zuordnung und danach FR-Übersetzungen gegenprüfen.

## Film

**QUELLE · luxe_cascade_creolen_20261122.** Shopify und der private Materialeingang lieferten keine neuen geeigneten Originale oder Rechtebelege. Das alte Video 69697518698881 mit Preiseinblendung wurde nicht verwendet. Der Schnitt bleibt ausschliesslich bei Modell 1, Variante 67870931517831. [Missfav Jewelry](https://www.instagram.com/reel/DgVHIAZgbGN/) dient als Stilreferenz. Keine Musik übernommen.

**SETZUNG · Schnittvorlage.** 18 Sekunden als Schnittprojekt mit drei Texteinblendungen und 44 Marken vorbereitet. Die Originale A, B und C sowie Schnitt- und Werberechte fehlen. R472 bleibt abgelehnt. Kein fertiger Film, kein neuer Termin und keine Werbeausgabe. Die Vorlage `Cascade-Schnittprojekt.zip` hat SHA-256 `4ee49aa485a4f6aa0f2ba8a90002dbdb0c2b059255df649ea8928ab68dad9a25`. Der Hash bezeichnet die Arbeitsdatei. Ein MP4-Hash liegt nicht vor. Keine Eintragung ins Publikationsregister.

## Entwurf für die Handygalerie

**GEMESSEN · Lokaler Vergleich in Chromium.** Bei 390 Pixeln Breite belegt der Galeriebereich des quadratischen Paarfotos 693 Pixel Höhe. Im Entwurf sind es 390 Pixel. Dadurch passen Titel und Preis im Test mit 390 × 844 ins erste Bild. Bei 390 × 1210 lag die Mitte von Modell 2 in der Live-Fassung unter der festen unteren Leiste. Nach dem Scrollen funktionierte die Auswahl. Im Entwurf war sie in dieser Höhe direkt bedienbar. Der Wechsel zu Modell 2 bestand auf Deutsch und Französisch mit korrekter Formular-ID und passendem Foto. Kein Nachweis für zusätzliche Käufe.

**SETZUNG · Nur als lokaler CSS-Test für Produkt 15431606829441.** Vor einer Übernahme unter anderem Zoom, Hochformatvideo, Cookie-Banner und kleine Geräte auf einer Theme-Kopie prüfen. Keine Freigabe für eine Theme-Änderung.

```css
/* LuxeStyle · Nur Cascade auf dem Handy. Ziel ist eine vollständige Darstellung. Video noch prüfen. */
@media screen and (max-width: 749px) {
  main:has(sticky-add-to-cart[data-product-id="15431606829441"])
    media-gallery > slideshow-component slideshow-slide.product-media-container {
    height: min(100vw, 70dvh);
    min-height: 0;
    max-height: min(100vw, 70dvh);
  }
  main:has(sticky-add-to-cart[data-product-id="15431606829441"])
    media-gallery > slideshow-component .product-media {
    height: 100%;
    max-height: 100%;
    min-height: 0;
  }
  main:has(sticky-add-to-cart[data-product-id="15431606829441"])
    media-gallery > slideshow-component :is(.product-media__image, video) {
    object-fit: contain;
  }
}
```

# Cascade · Schnitt in DaVinci Resolve

LuxeStyle · Modell 1 · 15. Dezember 2026
Master-ID `luxe_cascade_creolen_20261122` · Variante 67870931517831

**Vorbereitet sind 18 Sekunden Schnitt mit drei noch fehlenden Originalen.** Die Schnittdatei enthält 44 Clipmarken und drei vorbereitete Schrifteinblendungen. Es gibt keinen Ton und keine fertige Videodatei.

## Originale zuordnen

| Name im Projekt | Aufnahme | Mindestlänge | Nutzbarer Abschnitt ab Take-Beginn |
|---|---|---:|---|
| CASC_A.mov | Beide goldfarbenen Creolen im Seitenlicht | 11 s | 1–7 s und 7–10 s |
| CASC_B.mov | Unterer Verbindungsring im Makro | 8 s | 3–7 s |
| CASC_C.mov | Seitliche Kamerafahrt auf das Paar | 7 s | 1–6 s |

1. Die drei Aufnahmen nach Prüfung von Modell und Rechten in den Medienpool nehmen. Der Entwurf rechnet mit 1080 × 1920, quadratischen Pixeln, Rec. 709, 30 Vollbildern pro Sekunde und Startcode 00:00:00:00 je Aufnahme. Bei anderen Formaten zuerst die Zuordnung und den Bildlauf mit passend vorbereiteten Arbeitskopien prüfen. Eine Sekunde Nachlauf je Original bleibt frei.
2. Ein neues Projekt mit 30 fps anlegen. Über **Datei → Importieren → Timeline** die Datei `Cascade-mit-Text.fcpxml` wählen. Die drei mitgelieferten PNG-Dateien ebenfalls über ihren Dateinamen zuordnen. Der Pfad `/CASCADE_OFFLINE/` ist ein Platzhalter. Beim Import aus dem Medienpool zuordnen oder die fehlenden Clips anschliessend neu verknüpfen. Beide Abschnitte A verwenden dasselbe Original. Bei anderen Dateinamen das korrekte Medium manuell auswählen.
3. Den Anfang auf 01:00:00:00 und das Ende auf 01:00:18:00 kontrollieren. Der Aufbau ist **B → A → C → A**. Die Bildwechsel liegen bei 4, 10 und 15 Sekunden. Um 3,75 s den Lichtreflex über die Bilder 112 und 113 halten. Auf Bild 119 und 120 den unteren Ring der linken Creole um x420 und y970 abgleichen. Bei 12,50 s trifft der Reflex die Kugel.
4. Die cremefarbene Schrift auf dunklem Taupe liegt auf einer separaten Bildspur. Die transparenten PNG-Dateien mit 100 % Grösse und ohne Übergang einsetzen. Die Tropfen im Schlussbild oberhalb der Schrift halten. Die drei Einblendungen anhand der Tabelle prüfen.
5. Die 36 nummerierten Pulse im Abstand von 15 Bildern zeigen den Vorschlag mit 120 BPM. Acht weitere Marken bezeichnen Licht, Schrift und Schnittkontrolle. Falls die Software Clipmarken auslässt, enthält `Cascade-Marken.csv` sämtliche Positionen mit Schnitt- und Quellcode. Die Bildzählung beginnt bei 0. Bild 539 ist das letzte sichtbare Bild.

## Einblendungen prüfen

| Grafik | Ein | Aus, exklusiv | Text |
|---|---|---|---|
| Text-1.png | 01:00:00:06 | 01:00:02:24 | Was hält den Tropfen? |
| Text-2.png | 01:00:04:18 | 01:00:07:12 | Vom Ring zum Paar |
| Text-3.png | 01:00:15:06 | 01:00:18:00 | Creolen Cascade suchen · Modell 1 wählen |

Falls beim Import Einblendungen fehlen, die zugehörige Grafik von Hand auf die Bildspur oberhalb des Schnitts legen. Für bearbeitbare Untertitel die reine Bildschnittdatei `Cascade.fcpxml` mit `Cascade-DE.srt` verwenden. Die SRT am Sequenzanfang anlegen. Beide Textvarianten einzeln verwenden, damit die Schrift nur einmal erscheint.

Für FFmpeg steht mit `Cascade-DE.ass` eine gesetzte Alternative zur Verfügung. Sie benötigt DejaVu Sans Bold und zählt ab dem ersten Bild der geschnittenen Sequenz. Der passende Filter lautet `setpts=PTS-STARTPTS,settb=1/1000,ass=Cascade-DE.ass,settb=1/30`.

## Prüfstand

Alle 540 Bildpositionen wurden auf einem neutralen Prüfgrund kontrolliert. Die Schriftfelder bleiben bei mittigem Beschnitt auf 4:5 und 1:1 vollständig sichtbar. Am Original noch Kontrast, Bildausschnitt, Schmuck und die Bedienfelder jeder Plattform kontrollieren.

Beide Schnittdateien entsprechen der [FCPXML-DTD 1.10 von Apple im CommandPost-Archiv](https://github.com/CommandPost/CommandPost/blob/develop/src/extensions/cp/apple/fcpxml/dtd/FCPXMLv1_10.dtd). Die vier Schnittabschnitte stimmen bildgenau mit `quelle.edl` überein. Geprüft mit dem projektspezifischen EDL-Helfer, einer unabhängigen Zeitprüfung, zehn fehlerhaften Gegenproben und ffprobe für die SRT.

Der Import in DaVinci Resolve selbst, die Verknüpfung mit den echten Aufnahmen sowie die Bild-, Ton- und Rechteabnahme stehen aus. [Missfav Jewelry](https://www.instagram.com/reel/DgVHIAZgbGN/) dient als Stilreferenz. Die abgelehnte Hörprobe R472 bleibt ausgeschlossen. Keine Fremdmedien oder Veröffentlichungsfreigabe.

[Original-EDL im Projekt](https://github.com/allengchour-glitch/aban-news-landing/blob/ae13071cb478b3ce902595e4f0b2d7d2ce9280c7/dropship/codex-social/antwort/CASCADE-MODELL-1-SCHNITTPLAN-20261128.edl)

## Schnittdateien zum Wiederherstellen

Die PNG-Dateien lassen sich mit FFmpeg aus der ASS-Datei erzeugen. Dafür nur einen transparenten Hintergrund verwenden.

```sh
ffmpeg -v error -f lavfi -i "color=c=black@0:s=1080x1920:r=30:d=18,format=rgba" -vf "settb=1/1000,ass=Cascade-DE.ass:alpha=1,settb=1/30,select='eq(n,6)+eq(n,138)+eq(n,456)'" -fps_mode passthrough -threads 1 Text-%d.png
```

<details>
<summary>Cascade-mit-Text.fcpxml</summary>

```xml
<?xml version='1.0' encoding='UTF-8'?>
<!DOCTYPE fcpxml>
<fcpxml version="1.10">
  <resources>
    <format id="r1" frameDuration="1/30s" width="1080" height="1920" fieldOrder="progressive" paspH="1" paspV="1" colorSpace="1-1-1 (Rec. 709)"/>
    <asset id="r2" name="CASC_A" start="0s" duration="11s" hasVideo="1" hasAudio="0" format="r1">
      <media-rep kind="original-media" src="file:///CASCADE_OFFLINE/CASC_A.mov"/>
    </asset>
    <asset id="r3" name="CASC_B" start="0s" duration="8s" hasVideo="1" hasAudio="0" format="r1">
      <media-rep kind="original-media" src="file:///CASCADE_OFFLINE/CASC_B.mov"/>
    </asset>
    <asset id="r4" name="CASC_C" start="0s" duration="7s" hasVideo="1" hasAudio="0" format="r1">
      <media-rep kind="original-media" src="file:///CASCADE_OFFLINE/CASC_C.mov"/>
    </asset>
    <format id="r5" name="FFVideoFormatRateUndefined" width="1080" height="1920" colorSpace="1-1-1 (Rec. 709)"/>
    <asset id="r6" name="Text-1.png" start="0s" duration="0s" hasVideo="1" hasAudio="0" format="r5">
      <media-rep kind="original-media" src="file:///CASCADE_OFFLINE/Text-1.png"/>
    </asset>
    <asset id="r7" name="Text-2.png" start="0s" duration="0s" hasVideo="1" hasAudio="0" format="r5">
      <media-rep kind="original-media" src="file:///CASCADE_OFFLINE/Text-2.png"/>
    </asset>
    <asset id="r8" name="Text-3.png" start="0s" duration="0s" hasVideo="1" hasAudio="0" format="r5">
      <media-rep kind="original-media" src="file:///CASCADE_OFFLINE/Text-3.png"/>
    </asset>
  </resources>
  <event name="LuxeStyle · Cascade · Modell 1">
    <project name="luxe_cascade_creolen_20261122">
      <sequence format="r1" duration="18s" tcStart="3600s" tcFormat="NDF">
        <spine>
          <asset-clip ref="r3" name="CASC_B" offset="3600s" start="3s" duration="4s" format="r1" srcEnable="video" tcFormat="NDF">
            <asset-clip name="Text-1.png" ref="r6" lane="1" offset="16/5s" start="0s" duration="13/5s" srcEnable="video" format="r1"/>
            <marker start="3s" duration="1/30s" value="Puls 01 · Makro" note="Verbindungsring zwischen Kugel und Tropfen. Puls ab Bild 0. 120 BPM als Vorschlag · Takt 1, Schlag 1"/>
            <marker start="16/5s" duration="1/30s" value="Text 1 · Was hält den Tropfen?" note="Sichtbar bis einschliesslich Bild 83. Oberes Textfeld, letztes Pixel vor y556."/>
            <marker start="7/2s" duration="1/30s" value="Puls 02" note="120 BPM als Vorschlag · Takt 1, Schlag 2"/>
            <marker start="4s" duration="1/30s" value="Puls 03" note="120 BPM als Vorschlag · Takt 1, Schlag 3"/>
            <marker start="9/2s" duration="1/30s" value="Puls 04" note="120 BPM als Vorschlag · Takt 1, Schlag 4"/>
            <marker start="5s" duration="1/30s" value="Puls 05" note="120 BPM als Vorschlag · Takt 2, Schlag 1"/>
            <marker start="11/2s" duration="1/30s" value="Puls 06 · Licht auf den Ring" note="Kontur scharf. Keine Spiegelung der Kamera. 120 BPM als Vorschlag · Takt 2, Schlag 2"/>
            <marker start="29/5s" duration="1/30s" value="Text 1 aus" note="Ab Bild 84 ohne Text."/>
            <marker start="6s" duration="1/30s" value="Puls 07" note="120 BPM als Vorschlag · Takt 2, Schlag 3"/>
            <marker start="13/2s" duration="1/30s" value="Puls 08" note="120 BPM als Vorschlag · Takt 2, Schlag 4"/>
            <marker start="101/15s" duration="1/15s" value="Licht halten" note="Bild 112 und 113 umfassen den Moment bei 3,75 s. Kein zusätzlicher Schnitt."/>
            <marker start="209/30s" duration="1/30s" value="Schnittkante · Ring" note="Position vor dem Wechsel prüfen. Ringmitte links bei x420 und y970."/>
          </asset-clip>
          <asset-clip ref="r2" name="CASC_A" offset="3604s" start="1s" duration="6s" format="r1" srcEnable="video" tcFormat="NDF">
            <asset-clip name="Text-2.png" ref="r7" lane="1" offset="8/5s" start="0s" duration="14/5s" srcEnable="video" format="r1"/>
            <marker start="1s" duration="1/30s" value="Puls 09 · Schnitt zum Paar" note="Heller Akzent. Ring links an derselben Stelle wie auf Bild 119, x420 und y970. 120 BPM als Vorschlag · Takt 3, Schlag 1"/>
            <marker start="3/2s" duration="1/30s" value="Puls 10" note="120 BPM als Vorschlag · Takt 3, Schlag 2"/>
            <marker start="8/5s" duration="1/30s" value="Text 2 · Vom Ring zum Paar" note="Sichtbar bis einschliesslich Bild 221. Oberes Textfeld, letztes Pixel vor y556."/>
            <marker start="2s" duration="1/30s" value="Puls 11" note="120 BPM als Vorschlag · Takt 3, Schlag 3"/>
            <marker start="5/2s" duration="1/30s" value="Puls 12" note="120 BPM als Vorschlag · Takt 3, Schlag 4"/>
            <marker start="3s" duration="1/30s" value="Puls 13" note="120 BPM als Vorschlag · Takt 4, Schlag 1"/>
            <marker start="7/2s" duration="1/30s" value="Puls 14" note="120 BPM als Vorschlag · Takt 4, Schlag 2"/>
            <marker start="4s" duration="1/30s" value="Puls 15" note="120 BPM als Vorschlag · Takt 4, Schlag 3"/>
            <marker start="22/5s" duration="1/30s" value="Text 2 aus" note="Ab Bild 222 ohne Text."/>
            <marker start="9/2s" duration="1/30s" value="Puls 16" note="120 BPM als Vorschlag · Takt 4, Schlag 4"/>
            <marker start="5s" duration="1/30s" value="Puls 17" note="120 BPM als Vorschlag · Takt 5, Schlag 1"/>
            <marker start="11/2s" duration="1/30s" value="Puls 18" note="120 BPM als Vorschlag · Takt 5, Schlag 2"/>
            <marker start="6s" duration="1/30s" value="Puls 19" note="120 BPM als Vorschlag · Takt 5, Schlag 3"/>
            <marker start="13/2s" duration="1/30s" value="Puls 20" note="120 BPM als Vorschlag · Takt 5, Schlag 4"/>
          </asset-clip>
          <asset-clip ref="r4" name="CASC_C" offset="3610s" start="1s" duration="5s" format="r1" srcEnable="video" tcFormat="NDF">
            <marker start="1s" duration="1/30s" value="Puls 21 · Seitliche Fahrt" note="Das Licht wandert. Beide Tropfen bleiben erkennbar. Keine Schrift. 120 BPM als Vorschlag · Takt 6, Schlag 1"/>
            <marker start="3/2s" duration="1/30s" value="Puls 22" note="120 BPM als Vorschlag · Takt 6, Schlag 2"/>
            <marker start="2s" duration="1/30s" value="Puls 23" note="120 BPM als Vorschlag · Takt 6, Schlag 3"/>
            <marker start="5/2s" duration="1/30s" value="Puls 24" note="120 BPM als Vorschlag · Takt 6, Schlag 4"/>
            <marker start="3s" duration="1/30s" value="Puls 25" note="120 BPM als Vorschlag · Takt 7, Schlag 1"/>
            <marker start="7/2s" duration="1/30s" value="Puls 26 · Kugel im Licht" note="Der Reflex erreicht die Kugel. Form und Farbton beibehalten. 120 BPM als Vorschlag · Takt 7, Schlag 2"/>
            <marker start="4s" duration="1/30s" value="Puls 27" note="120 BPM als Vorschlag · Takt 7, Schlag 3"/>
            <marker start="9/2s" duration="1/30s" value="Puls 28" note="120 BPM als Vorschlag · Takt 7, Schlag 4"/>
            <marker start="5s" duration="1/30s" value="Puls 29" note="120 BPM als Vorschlag · Takt 8, Schlag 1"/>
            <marker start="11/2s" duration="1/30s" value="Puls 30" note="120 BPM als Vorschlag · Takt 8, Schlag 2"/>
          </asset-clip>
          <asset-clip ref="r2" name="CASC_A" offset="3615s" start="7s" duration="3s" format="r1" srcEnable="video" tcFormat="NDF">
            <asset-clip name="Text-3.png" ref="r8" lane="1" offset="36/5s" start="0s" duration="14/5s" srcEnable="video" format="r1"/>
            <marker start="7s" duration="1/30s" value="Puls 31 · Ruhiges Schlussbild" note="Beide Tropfenspitzen oberhalb y1256. Raum für die zwei Schlusszeilen. 120 BPM als Vorschlag · Takt 8, Schlag 3"/>
            <marker start="36/5s" duration="1/30s" value="Text 3 · Creolen Cascade suchen / Modell 1 wählen" note="Sichtbar bis einschliesslich Bild 539. Zwei Zeilen ab y1256."/>
            <marker start="15/2s" duration="1/30s" value="Puls 32" note="120 BPM als Vorschlag · Takt 8, Schlag 4"/>
            <marker start="8s" duration="1/30s" value="Puls 33" note="120 BPM als Vorschlag · Takt 9, Schlag 1"/>
            <marker start="17/2s" duration="1/30s" value="Puls 34" note="120 BPM als Vorschlag · Takt 9, Schlag 2"/>
            <marker start="9s" duration="1/30s" value="Puls 35" note="120 BPM als Vorschlag · Takt 9, Schlag 3"/>
            <marker start="19/2s" duration="1/30s" value="Puls 36" note="120 BPM als Vorschlag · Takt 9, Schlag 4"/>
            <marker start="299/30s" duration="1/30s" value="Letztes Bild" note="Text 3 sichtbar. Ende exklusiv bei 01:00:18:00."/>
          </asset-clip>
        </spine>
      </sequence>
    </project>
  </event>
</fcpxml>
```

</details>

<details>
<summary>Cascade-DE.ass</summary>

```text
[Script Info]
Title: Creolen Cascade – Modell 1
; Schnittprojekt luxe_cascade_creolen_20261122, 30 fps. Lokalzeit der 18-s-Sequenz, Start bei 0.
; Auf die fertige 1080 × 1920-Sequenz anwenden; EDL-Aufzeichnungsstart 01:00:00:00.
; DejaVu Sans Bold verwenden. Text und Farbfelder sind separate Ebenen.
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
LayoutResX: 1080
LayoutResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Text,DejaVu Sans,54,&H00E8F2F8,&H00E8F2F8,&H00413935,&H00413935,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Feld,DejaVu Sans,1,&H00313A42,&H00313A42,&H00313A42,&H00313A42,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.20,0:00:02.80,Feld,,0,0,0,,{\an7\pos(116,464)\p1}m 0 0 l 748 0 748 91 0 91
Dialogue: 1,0:00:00.20,0:00:02.80,Text,,0,0,0,,{\an8\pos(490,478)\fs54}Was hält den Tropfen?
Dialogue: 0,0:00:04.60,0:00:07.40,Feld,,0,0,0,,{\an7\pos(116,471)\p1}m 0 0 l 748 0 748 85 0 85
Dialogue: 1,0:00:04.60,0:00:07.40,Text,,0,0,0,,{\an8\pos(490,483)\fs54}Vom Ring zum Paar
Dialogue: 0,0:00:15.20,0:00:18.00,Feld,,0,0,0,,{\an7\pos(116,1256)\p1}m 0 0 l 717 0 717 167 0 167
Dialogue: 1,0:00:15.20,0:00:18.00,Text,,0,0,0,,{\an8\pos(474,1280)\fs48}Creolen Cascade suchen
Dialogue: 1,0:00:15.20,0:00:18.00,Text,,0,0,0,,{\an8\pos(474,1343)\fs48}Modell 1 wählen
```

</details>

<details>
<summary>Cascade-DE.srt</summary>

```text
1
00:00:00,200 --> 00:00:02,800
Was hält den Tropfen?

2
00:00:04,600 --> 00:00:07,400
Vom Ring zum Paar

3
00:00:15,200 --> 00:00:18,000
Creolen Cascade suchen
Modell 1 wählen
```

</details>

## R476

**GEMESSEN · 15.12.2026 · Shopify 15431606829441, Variante 67870931550599.** Die beiden deutschen Bildtexte für Cascade Modell 2 nennen jetzt «silberfarben». Shopify und öffentliche Galerie bestätigt. FR unverändert und aktuell. Alle vier Variantenlinks geprüft, je CHF 26.90. Die Rückfrage aus R475 ist erledigt. Freigabe im Inhaberchat «weiter und speichere». Für das Tragefoto und das Paarfoto wurde je nur das Feld `alt` geändert.

- 77410490319239 · Silberfarbene Creole «Cascade» mit Kugel und Tropfenanhänger am Ohr, Modell 2
- 77410490352007 · Zwei silberfarbene Creolen «Cascade» mit Kugel und Tropfenanhänger, Modell 2

Die drei geprüften Routinen `alt_text_guard.mjs`, `alt_text_backfill.mjs` und `alt_texte_nachziehen.py` befüllen leere Bildtexte. Der lokal geprüfte Filter aus `alttext_lieferantencode.py` schlug bei keinem der beiden Texte an. Eine künstliche Codeprobe löste ihn aus. Kein Kataloglauf gestartet.

### Handygalerie

Lokaler Entwurf für Shopify-Produkt 15431606829441. Das Live-Theme bleibt unverändert.

### Befund

Auf kleinen Handys lag der Cookie-Hinweis über den vier Bedienelementen der Galerie. Getestet wurden gespeicherte DE- und FR-Produktseiten von Modell 1 in Chromium mit simulierten Berührungen. Die Screenshots «alt» zeigen den lokalen R475-Entwurf, «neu» die Anpassung in Cascade-Handy.css.

Bei 320 × 568 begann der Cookie-Hinweis bei y449. Die vier Mittelpunkte lagen im vorherigen Entwurf bei y478. Nach der Anpassung liegen sie bei y410. Alle vier waren in beiden Sprachen per Trefferprüfung erreichbar. Die Vorschau des vorhandenen Videos liess sich auswählen. Der Wechsel zurück zum Foto, das Öffnen und das Schliessen der Zoomansicht funktionierten ebenfalls. Die Videowiedergabe wurde nicht geprüft.

### Höhe der Galerie in Pixeln

| Fenster | Sprache | R475 | Neuer Entwurf |
|---|---|---:|---:|
| 320 × 568 | DE, FR | 320 | 252 |
| 360 × 640 | DE, FR | 360 | 344 |
| 375 × 667 | DE | 375 | 371 |
| 390 × 844 | DE, FR | 390 | 390 |
| 390 × 1210 | DE | 390 | 390 |

Die quadratischen Fotos bleiben vollständig sichtbar. Auf sehr kleinen Bildschirmen erscheinen sie kleiner. Die Vorlage berücksichtigt die Kopfhöhe und reserviert 136 CSS-Pixel für die beiden unteren Leisten und einen kleinen Abstand. Die Systemeinstellung zum unteren Sicherheitsbereich kommt hinzu. Bei 750 × 840 und 1280 × 850 blieben die geprüften Desktop-Bildmasse unverändert. In den getesteten Fenstern gab es keinen horizontalen Überlauf.

Vor einer Übernahme in ein Theme auf echten Geräten prüfen, insbesondere bei vergrösserter Schrift, Querformat, geänderter Höhe der Leisten und der Wiedergabe des Hochformatvideos.

```css
/* LuxeStyle · Nur Cascade auf dem Handy. Platz für Cookie-Hinweis und Kaufleiste auf kleinen Handys. */
@media screen and (max-width: 749px) {
  main:has(sticky-add-to-cart[data-product-id="15431606829441"])
    media-gallery > slideshow-component slideshow-slide.product-media-container {
    --lx-cascade-height: min(100vw, 70dvh, max(220px, 100dvh - var(--header-group-height, 180px) - 136px - env(safe-area-inset-bottom, 0px)));
    height: var(--lx-cascade-height);
    min-height: 0;
    max-height: var(--lx-cascade-height);
  }
  main:has(sticky-add-to-cart[data-product-id="15431606829441"])
    media-gallery > slideshow-component .product-media {
    height: 100%;
    max-height: 100%;
    min-height: 0;
  }
  main:has(sticky-add-to-cart[data-product-id="15431606829441"])
    media-gallery > slideshow-component :is(.product-media__image, video) {
    object-fit: contain;
  }
}
```

Das Arbeitspaket `LuxeStyle-Cascade-R476.zip` trägt SHA-256 `a802221da4c50c57b7294dc879ef1c957238212cf227a2430c0881bc4d30b87a`. Das Schnittprojekt für Modell 1 bleibt ohne Originalaufnahmen und ohne Ton.
