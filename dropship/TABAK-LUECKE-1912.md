# Tabak-Lücke 19.12.2026 — Kräutermühle und Tabakpfeife im Google-Kanal

Anlass: Merchant meldete `tobacco_policy_violation` für «Tabakpfeife mit Windschutzfunktion» (16774413910407) und «Vierteilige Kräutermühle aus Aluminium» (16815760441735); beide wurden von Hand depubliziert. `ist_heikel('Tabakpfeife …')` war wahr, `ist_heikel('Vierteilige Kräutermühle …')` falsch.

## 1. Gemessen (nur gelesen, 19.12.2026)

| | Tabakpfeife | Kräutermühle |
|---|---|---|
| angelegt | 08.12. 20:28 UTC | 19.12. 08:55 UTC (Batch mit Typ «Büro & Home Office», Tags buero/schreibwaren) |
| Typ / Tags jetzt | Raucherzubehör · raucher, smoke-zubehoer | Büro & Home Office · KEIN Rauch-Tag |
| Kanäle jetzt | Onlineshop, Shop, Headless (Google von Hand raus) | Onlineshop, Shop, TikTok, FB/IG, Pinterest (Google von Hand raus) |
| Merchant (Stand 09:38 UTC) | tobacco_policy_violation | tobacco_policy_violation (+ item_limit_reached_ads_css) |

**Warum kam die Kräutermühle in den Google-Kanal (belegt):** Importer (`cj_sku_import`, `cj_category_fill`, `cj_trending_import`) publizieren über `cj_publish.PUBS` sofort in alle sechs Kanäle inkl. Google. Sie fragen nur Klinge, Schusswaffen-Zubehör, Desinfektion, Medizin, Tierschutz, Essbares — **keine Rauchzubehör-Klasse, weder `ist_heikel` noch `smoke-zubehoer`** (`grep ist_heikel|ausschluss_tag|darf_zu_google` über die drei Importer = 0 Treffer). Der Titel wurde zusätzlich vom Tag-Wächter nicht erfasst, weil kein Rauch-Wort in der Regel stand (`HEIKEL` kannte `tabak|shisha|grinder|…`, nicht «Kräutermühle»; `google_titel_reparatur.RAUCH` war eine zweite, eigene Regex ohne Mühle). Das Netz danach (tägliche Titelreparatur → `google_sperrtags_durchsetzen`) kommt erst nach Stunden, Google/Merchant sieht den Artikel vorher.

**Tabakpfeife — nur teilweise erklärt, ehrlich offen:** Beim Anlegen stand sie NUR in Onlineshop + Shop (nicht in PUBS-Form). Der Tag-Durchsetzer nahm sie am 09.12. 10:06 UTC und am 18.12. 19:18 UTC aus Google/TikTok/FB-IG/Pinterest (`_google_sperrtags_durchgesetzt.txt`), sie muss also zwischen 09.12. und 18.12. wieder in Google gestanden haben, **durch einen nicht identifizierten Publizierer** (die Gate-Funktionen `google_kanal_luecke*/nachziehen` hätten sie über `tabak` abgelehnt). Im Voll-Export von 19.12. 01:47 UTC (nach dem 18.12.-Lauf) war sie `g=false`; dass sie heute Morgen wieder im Kanal stand, ist damit NICHT belegt — Merchant hält Angebote nach dem Depublizieren eine Weile. Der 18.12.-Lauf nahm in einem Zug 226 Produkte aus Google/Werbekanälen (Vortage: 1–8) — Beleg für einen Rückstau, dessen Quelle offen ist.

## 2. Regel (EINE Quelle)

- `automation/data/rauchzubehoer_regel.json` (treffer / nicht / 63 Kanarien). Python `google_sperrliste.ist_rauchzubehoer()` + `rauch_kanarien()`; `ist_heikel` ruft sie mit; `google_titel_reparatur.RAUCH` ist nur noch ein Schalter auf dieselbe Regel; JS-Zwilling `automation/rauchzubehoer.mjs`.
- Ja: Kräutermühle/Kraeutermuehle, Tabakmühle, Herb Grinder/Crusher, alleinstehendes «Grinder», dazu die bisherige RAUCH-Liste (Aschenbecher, Pfeife, Shisha, Bong, Rolling-Papers/Tray, Zigarren-Zubehör, Humidor).
- Nein (`nicht` irgendwo im Titel): Gewürz, Pfeffer, Salz, Kaffee, Küche, Kochen, Mixer, Entsafter, Smoothie, Seife. Gewürzmühle/Pfeffermühle/Kaffeemühle/«Kräuter- und Kaffeemühle»/Kräutertee/Kräutergarten: nein. «Drehmaschine» nur noch als Zigaretten-/Tabak-/Stopfmaschine (sonst Drehbank — bewusste Verengung).
- Annahme, kein Beleg: Eine «Kräutermühle» mit Küchenwort im Titel gilt als Küchenartikel.
- Gegenprobe Korpus (65'710 aktive Titel, Export 19.12. 01:47): alte RAUCH-Regex 58 Treffer, neue Regel 61; **alt ⊆ neu (0 Verluste)**, neu dazu: «Zinc-Alloy-Grinder», «4-Schicht Metall Grinder» (beide bereits Typ Raucherzubehör), «Aluminium-Tabakmühle 4-teilig 50 mm». Im Export-Google-Kanal: 0 Regeltreffer.

**Tests:** `python3 automation/rauchzubehoer_mutationsprobe.py` (63 Kanarien + 39 Mutationen: jede Alternative von `treffer`/`nicht`, jede Wortgrenze einzeln ausgebaut, je ein Kanarienvogel muss kippen; 3 maskierte Alternativen fielen beim ersten Lauf auf und wurden beseitigt; Probe prüft sich selbst mit leerer Trefferregel) · `node automation/rauchzubehoer_gleichlauf_test.mjs` (Kanarien JS, py=js über 65'773 Proben = 0 Abweichungen, Verdrahtung der drei Importer; Gegenprobe: JS ohne `toLowerCase` → 122 Fehler, Importer ohne `...rauchTags` → 1 Fehler) · `google_sperrtags_durchsetzen.py --kanarien` (nimmt die neuen Kanarien mit).

## 3. Gate (im Pfad)

Alles unter `automation/` — kein Schaufenster-Code berührt, nichts nach main:
- `cj_sku_import.mjs`, `cj_category_fill.mjs`, `cj_trending_import.mjs`: Titel Rauchzubehör → Tags `raucher`+`smoke-zubehoer` schon beim Anlegen, **nur Onlineshop + Shop** (`pubsNurLaden`).
- `google_sperrtags_durchsetzen.py`: neuer Schritt `rauch_kandidaten()` (Titelsuche + Voll-Export, live gegengeprüft) taggt Bestand; Rest wie bei Feuerzeug (raus aus Google + allen Werbekanälen).
- Nicht angefasst: GMC-Schaufenster (`origin/main`). Falls dessen Aufnahme-Phase Rauchzubehör zurückholt, braucht es dort denselben Titelfilter — **Entwurf für einen PR nach main:** vor dem Aufnehmen `gs.ist_rauchzubehoer(titel, typ)` (oder `ausschluss_tag`) abfragen und Treffer überspringen. Hier nicht gepusht.

## 4. Bestandsscan (nur lesend, nichts depubliziert)

Live gegen Shopify (DRY-Lauf des Durchsetzers, 19.12. ~12:30 UTC), aktive Produkte mit Rauchzubehör-Titel ohne `smoke-zubehoer` in einem Google-/Werbekanal:

| Produkt | Kanäle |
|---|---|
| Aschenbecher mit Deckel aus Zinklegierung (16815841411463) | **Google**, TikTok, FB/IG, Pinterest |
| Stoneware Gilt Keramik Aschenbecher mit Deckel (16815928803719) | **Google**, TikTok, FB/IG, Pinterest |
| Vierteilige Kräutermühle aus Aluminium (16815760441735) | TikTok, FB/IG, Pinterest (Google von Hand raus) |
| Aluminium-Tabakmühle 4-teilig 50 mm (16767323013511) | TikTok |

Die beiden Aschenbecher stammen aus demselben Import-Batch wie die Kräutermühle (19.12. 08:5x, Typ Büro). Der tägliche scharfe Lauf des Durchsetzers taggt und entfernt sie; bis dahin stehen sie im Kanal.
Weitere gelesene Auffälligkeiten (keine Rauchwaren): Mixer-/Entsafter-«Grinder» (2 Küchenprodukte) und «Leinwandbild Whisky & Zigarre» sind von `HEIKEL` (altes `grinder`/`zigarre`) als heikel gemeint, stehen aber in Google; «Multifunktionale elektrische Mühle», «Manuelle Mühle mit Pilzkopf», «Manuelle Holzmühle «Tierli»» ohne Küchenwort im Titel — Bildprüfung nötig, nicht angefasst. Merchant meldet `tobacco_policy_violation` zusätzlich für 8 offensichtliche Fehlmeldungen (Handyhalterung, Smart-Kaffeetasse, Türschloss, Glättkamm) — kein Rauchzubehör, Einspruch/Beobachtung statt Regel.

## 5. Offen
- Quelle des Rückstaus der Tabakpfeife (09.→18.12.) unbekannt.
- Schaufenster-PR (Entwurf oben) — Betreiber merged.
- Nachmessen nach dem nächsten scharfen Durchsetzer-Lauf: die vier Produkte oben ohne Google/Werbekanal.
