# Folgeaufgaben aus «mach du alle aufgaben für mich» (06./07.12.2026)

Sammelstelle für das, was die 20 Agenten der Wellen 1 und 2 NICHT erledigt, sondern gemessen und weitergereicht haben. Die Verbesserungsrunde (alle 4 h) nimmt sich
je Lauf einen Punkt von oben, misst vorher/nachher und streicht ihn hier. Nichts davon braucht den Betreiber, ausser wo «Betreiber-Ja» steht.
Belege stehen im Journal (Abschnitte «🧰 Welle 2» und «🧰 Welle 1», 07.12.) und in den Ordnern unter `dropship/alle-aufgaben-0612/<punkt>/`.

## Zuerst (messbar, klein)
1. **PageSpeed-Echtwert der Startseite** (API sperrt bis 08:00 UTC, HTTP 429): Befehl steht in `dropship/CLARITY-BEFUNDE-2026-10-05.md` unter «Zeile 2 — Ladezeit»; danach «⏳» auf ✅ und den Wert eintragen.
2. **`ratgeber_article_ld_streichen.py --pruefen` in den Aufseher** (schweigt bei 0, sonst eine Zeile + Exit 1; liest 357 Artikel, 1× täglich genügt).
3. **Aufseher-Zeile «UHREN-DATENBLATT: n % ohne Block, Vorrang aktiv ja/nein»** (Quelle `python3 automation/uhren_specs_vorn.py --fortschritt`; Zähler 13.12. und 20.12.).
4. **Selbstgestalten-Seiten ohne Kaufleiste** (/products/shirt-zum-selbstgestalten, Rang 7 der Landeseiten: bei 390×844 weder Preis noch Knopf im ersten Bildschirm): nur per `apply.mjs` mit Sicherung, danach `automation/pod_editor_qa.mjs` (0 Befunde Pflicht).
5. **Knopf-Beschriftung auf Kristall-Set und Rizinusöl-Wickel** (Top-1-Landeseite, 31 Sitzungen/14 T): beide zeigen nur das Symbol, weil der Titel lang ist.

## SEO / Struktur
6. **SEO-Texte Batch 10** (Muster `eintrag(...)` in `automation/elektronik_seo_0512.py`, danach `--wache`, Mutationsprobe, IndexNow `automation/indexnow_melden.py --urls …`): neu-eingetroffen (Tag `neuheit`, Sortierung MANUAL, Text ohne «täglich»-Zusage), dann nach Produktzahl konsolen-zubehoer 182, smartwatches-anruf 177, konsolen-zubehoer-ladestationen 165, usb-lade-rucksaecke 139, tisch-nachttischlampen 110, elektronik-handy 99, drohnen-mit-kamera-4k 93, nagellampen-fraeser 89. Rest: 733 Kollektionen mit ≥ 30 Produkten und Text < 300 Zeichen.
7. **Neue Such-Kollektionen für Uhren** (Lücke ohne Unterkollektion 31 % → unter 25 %): Quarzuhren ~342, Armbanduhren ~313, Sportuhren ~186, wasserdichte ~153 (Wasseraussagen nur mit Beleg!), mechanische ~77, digitale ~63, Taschenuhren ~36 — über `automation/data/suchbegriff_kollektionen.json` (ja/nein-Regex, Kanarien, `--export`, `--kollektionen --scharf`), danach als 2. Ebene unter «Uhren» ins Menü (`automation/menue_unterkat_ordnen.py`). `herrenuhren-schmuck` ist ein Beinahe-Zwilling.
8. **Hunde «zu grob»** (1'997 Produkte = 52 % ohne Chip): Schnitt `kat-hunde` ∩ `sort-tier-*` (Leinen 404, Halsbänder 291, Geschirre 183, Sets 164, Kleidung 269, Spielzeug 227, Näpfe 104, Technik 127); **Auto:** 20 Kinder-/Baby-Artikel und 14 Lendenkissen ohne `sort-auto` (Lendenkissen nur per Hand-Lauf `SCHARF=1`). Vollmessung `bash automation/unterkat_lauf.sh` (die Datei UNTERKATEGORIEN-ABDECKUNG.md stand auf 02.12.).
9. **`hautpflege-tools` ≈ `hautpflege-skincare`** (641 von 648 aktiven sind normale Hautpflege, nur ~70 Geräte): zusammenlegen oder Regel trennen; 13 Atemschutz- und 3 Kostümmasken tragen den Tag `hautpflege` und stehen dort — Tag entfernen oder Regel schärfen.
10. **Tag `video-hit` ≠ Video** (3 von 100 aktiven haben ein VIDEO-Medium): die Annahme «tag:video-hit mit echtem VIDEO-media» in CLAUDE.md und `automation/cj_video_reel_engine.mjs` prüfen.
11. **Doppelte Titel (K1)**: frischer Export mit options + Hauptbild, dann `DRY=1 node automation/dup_title_fix.mjs` (47 Gruppen/99 Produkte nach der Norm des Werkzeugs; 186/380 erst mit Umlaut-/Satzzeichen-Faltung).

## Französisch
12. **FR-Reste**: `luxe_home.help.answer_design` (Hilfetext der Startseite duzt noch), in weihnachtspyjama-familie das Textstück «Zur Übersicht: Geschenke & Weihnachten» → «Vue d'ensemble : Cadeaux & Noël» vor jedem weiteren `--live`, `aus-tiktok-und-instagram` (body_html, meta_description) auf «vous», 4 veraltete FR-Texte der Batch-9-Seiten (viral-hits zuerst), Shopify-Systemtext `shopify.notices.cart.too_many_line_items_error` («ne peux pas» → «ne peut pas»). 93 veraltete FR-Übersetzungen insgesamt: erst nach dem Text-KI-Entscheid (Groq «Developer» / Gemini-Schlüssel).
13. **Theme (nur mit Live-Datei, Sicherung und Betreiber-Ja):** `snippets/mega-menu-list.liquid` Z. 15 trägt «Alles in «X» ansehen →» fest deutsch (19× auf /fr/); Vorschlag `{% if request.locale.iso_code == 'fr' %}Tout voir dans «{{ parent_link.title }}»{% else %}Alles in «{{ parent_link.title }}» ansehen →{% endif %}`.

## Wächter und Technik
14. **Eimer-Etikette**: Nachmessung im nächsten Neustart-Burst (zehn Proben im 10-s-Takt); neue Kandidaten auswahl_nachruesten (13 Mutationsstellen), bild_werbetext_rueckholer, textbild_fix, verkauf_gewinn_wache, cj_publish.mjs, preis_verlustschutz, cj_fulfill_runner.sh, website_hygiene_runner.sh, kosten_neu_runner.sh; die Sonde `eimer_probe.SCHREIBER` kennt 17 der 18 untersuchten Schreiber nicht.
15. **`image-audit.yml`** (Zeitplan auf main) steht seit 17.11. auf failure (Schritt «Vision-Audit»); `fortura-bestand` und `tages-update` scheiterten im jüngsten Zeitplanlauf (06.12.). Änderungen an Workflows nur per PR nach main (der Betreiber merged).
16. **Selbsttest-Lücke** `menue_unterkat_ordnen.py`: `main()`/`pruefe_ziel` ungedeckt (5 Mutanten unentdeckt, heute der latente Fehler in `menue_regale_0612.py:152`); `pruefe_ziel` liefert 3 Werte.
17. **Reviews-Altbestand:** Judge.me-Wache meldet «Altbestand sichtbar» (119 Importer-Bewertungen nach dem Stopp veröffentlicht, 1'191 ausgeblendet) — Ausblenden (`automation/judgeme_nach_stopp_ausblenden.py`, Trockenlauf zuerst) ist eine Betreiber-Entscheidung.

## Betreiber-Antworten, die nichts auslösen, wenn er schweigt
- «Theme-Satz Alles-in-ansehen ja» → Punkt 13. «Elektronik-Filter ja» → Farbe/Grösse/Produkttyp als zusätzliche Filter (Shopify-Admin → Apps → Search & Discovery). «Kostüme raus» → sonst bleiben sie (Standard).
- Optional: bei den ~180 klassischen Uhren den Tag `elektronik` entfernen (Elektronik-Lücke 20 → ~17 %).
- Die Uhren-Datenblatt-Geschwindigkeit: `SPECS_ANTEIL_S=30` würde die Uhren in ~4 statt ~19 Tagen füllen und kostet ~7–8k CJ-Punkte mehr je Tag (nicht empfohlen).
