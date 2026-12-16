# Hautpflege-Masken, Nachtrag (16.12.2026): Folgeaufgabe 9

**Ausgangslage:** Teil 1 und 2 vom 15.12. (`dropship/HAUTPFLEGE-MASKEN-1512.md`) hatten 30 bzw. 41 Masken bereinigt, die Tageswache meldete 0.
Heute neu gemessen: 1'022 aktive Produkte mit Tag `hautpflege`. Ich habe alle 136 Titel mit Maske/Schutz/Kostüm-Wörtern gelesen
und die unklaren Fälle mit Bild und Beschreibung geprüft. **Die Wache sah 0, tatsächlich waren es 9.**

| Handle | was es wirklich ist | warum die Regel es nicht fand |
|---|---|---|
| kinder-ski-gesichtsschutz-set-609792 | Ski-Sturmhaube für Kinder | Titel ohne «Maske», Wache filterte auf /mask/ |
| farbwechsel-sturmhaube-fur-outdoor-cycling-608800, sturmhaube-wind-und-wasserfest-45a551 | Sturmhauben | dto. (nur Tag `beauty`/Typ Hautpflege) |
| sport-visier-fur-kinder-444352 | Helmvisier | dto. |
| gesichtsmaske-mit-rand-957e64 | transparentes Gesichtsschild | Wort fehlte in der Regel |
| farbiges-diamant-mask-3f8557 | Strass-Netzmaske (Party-Accessoire) | dto. |
| all-in-one-ersatzmaske-620300 | VR-Gesichtspolster für Meta Quest 3 | dto. (Beschreibung behauptet «Hautpflege») |
| 3d-gesichtsmaske-atmungsaktiv-613300 | Latex-Kopfmaske (Fetisch-Optik), stand auch in `arbeitsschutz-masken` und `neu-eingetroffen` | dto. |
| latex-gesichtsmaske-mit-kopfband-619300 | Latex-Maske (hatte schon `adult-nicht-bewerben`) | nur Tag `beauty` |

**Regel geschärft (Quelle):** `automation/cat_tags.mjs` `MASKE_NICHT_HAUT` + gesichtsschutz (nicht vor Creme/Lotion/Fluid/Spray/Stick/Gel),
gesichtsschild, visier, mundschutz, diamant-/strass-/party-mask, `\blatex\b`, grusel, `\bvr\b`, quest 2/3. Kanarien im `--test`
(direkt auf `istMaskeNichtHaut`, weil die alten Nein-Kanarien gar nie `hautpflege` bekamen): 12 bleiben drin (z. B. «Hyaluron Tuchmaske»,
«LED Gesichtsmaske», «Seidene Schlafmaske», «Gesichtsschutzcreme SPF 50»), 12 raus (z. B. «FFP2 Atemschutzmaske», «Halloween Gruselmaske»,
«Kinder Ski-Gesichtsschutz-Set»). Mutationsprobe auf Kopie: neue Wörter entfernt → 9 FEHLER.
Handliste `dropship/hautpflege_masken_extra.txt` +3 Titel (+2 neue Titel). Wache `automation/hautpflege_masken_wache.mjs`:
Filter jetzt /mask|schutz|schild|visier|balaclava|sturmhaube/ und Sicherung vor SCHARF.

**Bestand:** `SCHARF=1` → Tags `hautpflege`/`beauty` bei 9 entfernt, zurückgelesen 0 übrig. Sicherung (volle Tags, Titel, Typ):
`dropship/_hautpflege_masken_vor_1612.jsonl`, Ledger `dropship/_hautpflege_masken_entfernt.tsv`.
`automation/hautpflege_masken_typ_1612.py`: Typ «Hautpflege» → Sport & Outdoor (5) / Accessoires (2) / Elektronik (1); 2 Titel ohne «Gesichtsmaske»
(die Titelregeln von `hautpflege`/`beauty-hautpflege` zogen sie sonst herein): «Transparentes Gesichtsschild mit Rand», «3D Latex-Kopfmaske Lila»
(SEO-Titel mitgezogen); Latex-Kopfmaske + `adult-nicht-bewerben` (wie die Schwester), − `sort-arbeitsschutz-masken`. 8/8 zurückgelesen.

**Vorher → nachher:** Wache 0 (Lücke) → echte Messung 9 → 0. Aktive mit Tag `hautpflege` 1'022 → 1'016.

**Wächter:** täglich `HAUTPFLEGE-MASKEN` (`node automation/hautpflege_masken_wache.mjs`, ⚠️ bei > 0) + neu `CAT-TAGS-TEST`
(`node automation/cat_tags.mjs --test`, Exit 1 = Regel kaputt) in `tools/taegliche_pruefungen.py` (Selbsttest 199 Prüfungen OK).

**Nebenbefund, nicht angefasst (andere Klasse):** mit Tag `hautpflege` stehen auch `verstellbarer-athletik-handgelenkschutz-609000` (Bandage),
`aufhellende-zahnpasta-mit-kariesschutz-622000` (Mundpflege), `fussschutz-plastikstreifen-611200` (TCM-Fusspflaster). Eigene Runde.
Offen: Latex-Kopfmaske ist eher Erotik-Klasse (`18plus`-Entscheid wie bei den Puppen).

## Vorschlag Zusammenlegung (nur Zahlen, nichts geändert)
- `hautpflege-tools` (Regel TAG = Hautpflege) 1'801 Produkte inkl. Entwürfe, `hautpflege-skincare` (TAG beauty UND hautpflege) 1'796.
- Aktiv mit Tag `hautpflege`: 1'016, davon 1'015 auch mit `beauty` → die beiden Kollektionen sind zu 99.9 % deckungsgleich.
- Geräteartige Titel (LED/Gerät/IPL/EMS/Massage/Roller/Licht/USB …, grobe Zählung): 405 von 1'016.
- Vorschlag: `hautpflege-tools` auf einen eigenen Tag `hautpflege-geraet` umstellen (Regel aus Gerätewörtern im Importer + Bestandslauf mit Kanarien),
  oder als Weiterleitung auf `hautpflege-skincare`. Braucht vorher: Menü-/Link-Verweise auf `hautpflege-tools` zählen, GSC-Klicks der Seite.

## Prüfung (unabhängiger Prüfer, 16.12.2026 ~20:45 UTC)
- **PageSpeed:** kein Wert, in CLARITY-BEFUNDE (Zeile 2) und FOLGEAUFGABEN (Punkt 1) ehrlich als ⏳ mit Grund (429) vermerkt — bestanden als «offen dokumentiert», nicht als «erledigt».
- **Live nachgelesen, alle 9 aus der Sicherung:** ACTIVE, `hautpflege` und `beauty` weg, Typ korrekt (5 Sport & Outdoor, 2 Accessoires, 1 Elektronik, 1 Damenmode). Bildkontrolle Diamant-Mask (Strass-Netzmaske) und 3D Latex-Kopfmaske (Latex-Haube): beide richtig raus. Keine echte Pflegemaske unter den 9.
- **Aktive *maske*-Titel ohne `hautpflege` (57):** LED-/Photon-Masken stehen ohne den Tag, waren aber NICHT in der Sicherung = vorher schon so, nicht durch diesen Lauf entfernt.
- **Eigene Kanarien gegen `MASKE_NICHT_HAUT`:** 2 Altfehler gefunden und behoben: `velo` traf «**Velo**urs Augenmaske» → `\bvelo(?!urs)`; «Latexmaske Pferdekopf» (Kompositum) blieb drin → `latexmask` ergänzt; je 1 Kanarie neu, Test grün. Offen (bewusst nicht geändert): `aktivkohle` würde eine «Peel-off Maske mit Aktivkohle» rauswerfen — im Katalog gibt es keine (nur Sport-/Filtermasken), darum belassen.
- **Nachzügler:** «Rhinestone Maske für besondere Anlässe» (gleiche Klasse wie Diamant-Mask) trug Typ «Hautpflege» + `beauty` → Typ Accessoires, `beauty` entfernt (Sicherung angehängt an `_hautpflege_masken_vor_1612.jsonl`, zurückgelesen), Titel in `hautpflege_masken_extra.txt`.
- **Wächter:** `node automation/hautpflege_masken_wache.mjs` → 0 falsch, Exit 0; `node automation/cat_tags.mjs --test` → OK, Exit 0.
- **Nebenbefund für den Betreiber/später:** Die Beschreibungen von Diamant-Mask («für die Hautpflege konzipiert») und 3D Latex-Kopfmaske («für deine Hautpflege», «Beauty-Rituale») sind falsch (Groq-Text); die Latex-Haube gehört eher in die 18plus-Klasse. Nicht angefasst.
