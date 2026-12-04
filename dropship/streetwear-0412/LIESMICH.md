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

**Offen / Betreiber:** Menü-Eintrag (nicht angefasst: `menuUpdate` ersetzt den ganzen Baum); weitere Stücke aufnehmen = Tag `look-streetwear` + `start-geprueft-0412` setzen (die Sammlung zieht sie von selbst,
neue Stücke landen hinten); Nachmessen: Besuche/Klicks auf `/collections/streetwear-grafik` und Bestellungen aus dieser Sammlung in 14 Tagen (18.12.).
