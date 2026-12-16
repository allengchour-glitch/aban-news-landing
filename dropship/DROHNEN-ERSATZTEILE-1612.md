# Drohnen-Ersatzteile 16.12.2026

Auftrag Betreiber: «ersatzteile in shop und so aber halt nicht von mir» → Ersatzteile/Zubehör als normale CJ-Dropship-Ware.
CJ-Abfragen nur über Zusatzkonto 2 (rund 120 Aufrufe: Produktsuche v1 + listV2, Details, freightCalculate).

## Ergebnis

| Shop-ID | Titel | Handle | CJ-pid | Varianten (CJ-SKU) | Preis CHF | EK CHF (Formel) | Linie CN→CH (billigste) | Passt zu |
|---|---|---|---|---|---|---|---|---|
| 16807928398215 | Dreiblatt-Propeller 5,1 Zoll für FPV-Drohnen · 4 Stück | propeller-set-r36-2-2-mit-5-1-lange-625500 | 2504110623201625500 | Grau CJYD235139401AZ, Gelb …402BY, Blau-Weiss …403CX | 16.90 | 6.90 | CJPacket Sensitive USD 4.82 (5–10 T) | 5-Zoll-FPV mit 5-mm-Welle |
| 16807928562055 | Propellerschutz für 5-Zoll-FPV-Drohnen · 4 Stück | propeller-schutzring-5-zoll-4-stuck-633100 | 2605110350551633100 | Schwarz CJYD287696201AZ, Rot …202BY, Hellgrün …203CX | 16.90 | 6.39 | CJPacket Sensitive USD 5.59 (5–10 T) | 5-Zoll-Propeller (Lochbild vom Lieferanten nicht genannt, steht im Text) |
| 16807928725895 | 5-Zoll-FPV-Rahmen für Racing-Drohnen | 5-zoll-rack-racing-crossing-maschine-hd-613100 | 2503031202111613100 | Nur Rahmen CJYD231414701AZ, mit 3D-Druckteilen …702BY | 39.90 / 45.90 | 31.46 / 36.25 | YunExpress Ordinary USD 7.29 (8–15 T) | 5-Zoll-Propeller |

Alle drei: ACTIVE, 6 Kanäle, Typ «Drohnen-Zubehör», Tags drohnen-zubehoer/ersatzteil/elektronik/passt-5-zoll-fpv + sort-drohnen-zubehoer-fpv/sort-drohnen-fpv,
Google-Kategorie «Remote Control Toy Accessories», echte Varianten mit CJ-Varianten-SKU, EK, Gewicht und Variantenbild (Skript `automation/drohnen_zubehoer_1612.py`).
Kollektion: bestehende SMART-Kollektion **Drohnen-Zubehör & FPV-Teile** (`drohnen-zubehoer-fpv`, Tag sort-drohnen-zubehoer-fpv, 47 → 50, in allen Kanälen) — keine neue angelegt.
Drohnenseite ergänzt: «Tiger Power FPV Racing Drohne» (15481842729345, CJ-Name «… 5-Inch Race Quadcopter») mit Absatz «Ersatzteile & Zubehör» (Marke `<!--lx-ersatzteile-1612-->`, Sicherung `_drohnen_zubehoer_vor_1612.jsonl`; keine FR-Übersetzung des Textes vorhanden, also nur DE).

## Bewusst NICHT importiert
- **Teile für die Kamera-Drohnen** (8K F8/F10, GPS 4K, YT150, K900 MAX, M22, E99 Pro2, E58, LF606 …): CJ führt dafür KEINE modellbezogenen Teile. 31 Suchbegriffe (Modellname + propeller/blade/battery/guard, Kategorie-Suche Camera Drones/RC Helicopters, listV2) lieferten nur DJI-/Tello-/Mavic-Teile oder Fremdware. Darum auch kein «Ersatzteile»-Absatz auf diesen Drohnenseiten.
- **Akkus**: «Drone Battery» (2506030245561609500) → freightCalculate CN→CH = leere Liste (keine Linie). Dazu sperrt `cj_sku_import` Einzel-Akkus seit 07.12. (`lib/akku_einzeln.mjs`, UN3480). Keine Akkus.
- DJI-Teile (Schutzring Air 2/2S, Mavic-3-Achsen, Avata-Koffer, Mini-4-Landebeine): wir verkaufen keine DJI-Drohnen.
- 3-Zoll- und 8-Zoll-Propeller (Gemfan 3052, Dalprop T3056C, HQProp 8050): keine passende Drohne im Sortiment.
- 2207-Motor (iFlight XING-E Pro): Markenware, Fälschungsrisiko.
- Schnellwechsel-Propeller 4 Paar (CJGZ1043259), 40-mm-Vierblatt: kein Modell/Wellenmass angegeben.

## Falle (neu)
`cj_sku_import.mjs` liest `dropship/_text_vorgaben.json` und schreibt `dropship/cj_niche_done.txt` RELATIV zum Arbeitsverzeichnis. Aus `automation/` gestartet
wird die Sitzungs-Vorgabe ignoriert (Groq schrieb «Für den sicheren Umgang mit Propellern in Spielzeugen», Typ «Schmuck», Tags damen/schmuck) und das Ledger landet in
`automation/dropship/`. Immer aus dem Repo-Wurzelverzeichnis starten: `node automation/cj_sku_import.mjs`. Hier nachträglich behoben (Texte/Tags/Typ neu, Ledger-Zeilen ins richtige Ledger).

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~21:00 UTC)

**Ergebnis: bestanden mit zwei Korrekturen.** Gemessen über Admin-API und CJ (nur Konto 2, ~5 Aufrufe).

**Live ok (alle 3 Teile):** ACTIVE, 6 Publikationen, Typ «Drohnen-Zubehör», Bilder HTTP 200 und passend zum Titel.
- Varianten-SKUs = echte CJ-Varianten-SKUs (CJYD2351394xx, CJYD2876962xx, CJYD2314147xx), unitCost gesetzt, Preis > EK.
- Rahmen: CJ USD 28.03 / 33.00 + Fracht, EK 31.46 / 36.25 → Marge rund CHF 8–10.
- Keine Lieferanten-Leaks in Titel/Text. SEO- und Google-Felder gesetzt.
- Kollektion `drohnen-zubehoer-fpv`: 50 Produkte, die 3 neuen vorne, 7 Publikationen.
- Keine Dubletten: SKU- und Titelsuche finden jedes Teil genau einmal. «Propellerschutzring-Set für DJI FPV» ist ein anderes Teil.
- Kompatibilitätsangaben decken sich mit CJ: Propeller R36 5,1×3,6×3, Welle 5 mm, PC, 4,1 g; Schutzring 5 Zoll, 4 Stück; Rahmen 5 Zoll DC.

**Korrigiert:**
1. **Schutzring, Variante «Schwarz»:** Das CJ-Variantenbild zeigte ROTE Ringe mit der Aufschrift «Black».
   - Die Variante zeigt jetzt das Bild mit schwarzem, rotem und grünem Ring.
   - Das irreführende Bild ist aus der Galerie gelöscht (5 statt 6 Bilder).
2. **«Tiger Power FPV Racing Drohne» (15481842729345) ist KEINE Drohne.**
   - Bilder und CJ-Name zeigen eine T-Motor-F7-Mini-Flugsteuerung (Platine, 5,1 g, MPU6000/BMI270).
   - Verkauft wurde sie für CHF 113.90 als «Quadcopter … inklusive Akku, sofort einsatzbereit».
   - Der Fehler bestand schon vorher. Der Ersatzteil-Absatz hätte ihn aber verstärkt.
   - Massnahme: Beschreibung auf die Sicherung zurückgesetzt (Absatz `lx-ersatzteile-1612` entfernt). Produkt auf **DRAFT** gesetzt, Tags `kompatibilitaet-unklar` und `falsch-beschrieben-flugsteuerung`.
   - Damit verweist im Shop keine Drohnenseite mehr auf die 3 Teile. Sie bleiben als FPV-Zubehör in der Kollektion.

Sicherung der Prüfer-Änderungen: `dropship/_drohnen_ersatzteile_pruefung_vor_1612.jsonl`.

**Hinweise (nicht geändert):**
- Der Propeller heisst bei CJ «HQProp 5136R36», ein Bild trägt ein fremdes Logo. Der Titel nennt keine Marke. Fälschungsrisiko wie beim abgelehnten iFlight-Motor, nur kleiner (Kunststoffteil, USD 2.11).
- Auf den Bildern stehen englische Aufschriften («R36 (5.1X3.6X3)», «5inch DC frame+3D print parts»).
- Rahmen-Material: CJ sagt «Metal», die Bilder zeigen Carbon. Der Text sagt das offen.
