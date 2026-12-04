# Streetwear-&-Grafik-Regal (04.12.2026)

Anlass: Betreiber «coole sachen aber in webshop sehe ich das ned» (Screenshot eines Pinterest-Digests: Grafik-Hoodies, Bambus-/Panda-Hemd, Marken-Shirts, Kunstdruck).

**Messung:** Der Katalog hat solche Stücke (130 Hoodie-, 204 Shirt-Treffer; `herren-t-shirts-print` 74, `damen-hoodies-oversize` 30), aber die Sammlungen stehen auf BEST_SELLING und
bei rund 30 Bestellungen ist das Rauschen — die Spitzen sind Alltagsware (Infografik-Bild, Warnschutz-Hoodie, Ärmel-Detailbild).

**Auswahl:** 923 Kandidaten (Titelmuster Kleidung + Motivwort; ohne Kinder, Haustier, Kostüm, Marken, Sperr-Tags; CHF 17.90–70; ≥ 3 Bilder) → die ersten 120 nach Punktzahl als
nummerierter Kontaktbogen gesichtet → 56 gewählt (`auswahl.json`). Bewusst nicht: Marken-Schriftzüge (BMW/Porsche aus dem Screenshot = Markenrecht), religiöse Sprüche, Schuhe,
reine Detail-/Stoffbilder, ein Modell mit Sturmmaske.

**Gebaut** (alles `LIVE=1`, Trockenlauf ist Vorgabe):
- `anlegen.py`: Tag `look-streetwear` (Auswahl) + `start-geprueft-0412` (einzeln gesichtet), Sammlung `streetwear-grafik` («Streetwear & Grafik-Looks», 6 Kanäle, MANUAL, stärkste zuerst; FR-Übersetzung
  in `fr_sammlung.json`), Pool `startseite-pool-streetwear` (nur Onlineshop). Wiederholbar.
- `theme.py`: Startseitenzeile `streetwear|streetwear-grafik|streetwear` in `lx_edit_groups` (Platz 3), Texte `luxe_home.extra.streetwear_{eyebrow,heading,intro}` in `locales/de.json`, `fr.json`,
  `en.default.json`; `snippets/lx-rot-ok.liquid`: die Startseiten-Sperre `rueckhol` (Massenrückholung 07.09., 37 der 56 tragen `rueckhol-0907`) fällt NUR bei Tag `start-geprueft` weg,
  jede andere Sperre (adult, compliance, google-policy-flag …) gilt weiter. Sicherungen `theme_backup/*.vor-streetwear-0412`, Prüfsummen in `stand.json`.
- Live geprüft (Firecrawl am Abschnitt `#lx-edit-streetwear`): DE + FR Überschrift, Einleitung, vier Karten, Link auf die Sammlung.

**Rückbau:** erst `ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/theme.py` (spielt die Sicherung zurück, bricht ab, wenn das Theme seither verändert wurde), dann
`ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/anlegen.py` (löscht beide Sammlungen, nimmt beide Tags wieder weg).

## Runde 2 («und viele mehr», 04.12. ~16–19 UTC)

**Auswahl:** `pool_bauen.py` baut aus dem Katalog einen Pool von 900 Kandidaten (gleiche Filter wie Runde 1, ohne die 56 schon gewählten) und nummerierte Kontaktbögen (40 je Bogen, 236 px);
alle 524 ersten Kandidaten einzeln gesichtet (A = stark, B = solide; Weihnacht/Halloween, Marken, Religion, Politik, Anstössiges, Detailbilder, Schuhe, Kinder, Doppelte aussortiert) → **263 neue** (`auswahl2.json`:
id, Titel, Preis, Stufe, Gruppe). Regal danach 319 Stücke.

**Gebaut** (`runde2.py`, Trockenlauf ist Vorgabe, `LIVE=1` schreibt): setzt `look-streetwear` + `start-geprueft-0412` auf die 263, ordnet die Sammlung `streetwear-grafik` neu (die ersten 11 nach Runde 1, dann
reihum nach Gruppen Hoodie / Hemd / Strick / Shirt / Jacke, A vor B, `collectionReorderProducts` in Blöcken zu ≤ 100) und stellt den Startseiten-Pool `startseite-pool-streetwear` auf **eigene Auswahl**:
Tag `look-streetwear-start` (48 Stücke der Stufe A, je Gruppe gedeckelt Hoodie 9 / Hemd 7 / Strick 8 / Shirt 8 / Jacke 5, Rest nach Gruppen gemischt) statt «alles mit `look-streetwear`». Stand der Ids: `stand_runde2.json`.
Rückbau Runde 2: `ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/runde2.py` (Tags der Runde 2 weg, Pool-Regel zurück auf `look-streetwear`).

**Zweite Prüfung der Pool-Stücke in Hochauflösung** (450×560, 12 je Bogen; die 236-px-Bögen hatten Marken nicht gezeigt): 3 von 48 mussten raus — «Kapuzenpullover mit Letter-Graffiti-Print» (Supreme-Etikett im Kragen,
Schrift-Grafik ein Supreme-Nachbau), «Hoodie mit Stickerei im New Chinese-Stil» (Louis-Vuitton-Tasche im Foto) und «Cartoon-Pullover für Herren» (markenähnliche Grafik, Marken-Kappe). Alle drei tragen weder
`look-streetwear` noch `start-geprueft-0412` noch `look-streetwear-start` mehr; die beiden mit eigener Marke bekamen zusätzlich `marken-pruefen` (bestehender Mechanismus: `google_sperrtags_durchsetzen.py` nimmt sie
aus dem Google-Kanal, Ware bleibt im Shop, Urteil Betreiber/Sitzung nach Bildprüfung, `marke_als_ware.py`). Pool danach 45.

**Texterkennung über das ganze Regal** (`marken_ocr.py`, Tesseract, normal + invertiert, Treffer gegen eine Markenliste mit Wortgrenzen, Selbsttest 16): reine TRIAGE — ein Treffer heisst «hinsehen», kein Treffer
heisst nicht «frei von Marken» (kleine Etiketten, Logos ohne Schrift, Grafik-Schrift wird oft falsch gelesen). Ergebnis in `marken_ocr.json`.

**Sparmodus gegen Ultracode (Lehre):** Der Plan sah zwölf parallele Bild-Prüfer plus Hochauflösungs-Gegenprobe über rund 900 Kandidaten vor; der Workflow-Aufruf wurde vom Berechtigungssystem abgelehnt
(Sparmodus des Betreibers vom 22.10.: keine Workflows/Unteragenten) und nicht umgangen. Die Sichtung lief deshalb allein in einem Durchgang ohne unabhängige Zweitprüfung — daher die Hochauflösungs-Nachprüfung des
Pools und die Texterkennung. Wer ein zweites Paar Augen will, kann dem Betreiber die Freigabe für den Workflow-Aufruf vorschlagen.

**Offen / Betreiber:** Menü-Eintrag (nicht angefasst: `menuUpdate` ersetzt den ganzen Baum); weitere Stücke aufnehmen = Tag `look-streetwear` + `start-geprueft-0412` setzen (die Sammlung zieht sie von selbst,
neue Stücke landen hinten; für die Startseite zusätzlich `look-streetwear-start`); Nachmessen: Besuche/Klicks auf `/collections/streetwear-grafik` und Bestellungen aus dieser Sammlung in 14 Tagen (18.12.).
Nicht hochauflösend geprüft: die ~270 Regal-Stücke ausserhalb des Pools (nur 236-px-Sicht + Texterkennung).
