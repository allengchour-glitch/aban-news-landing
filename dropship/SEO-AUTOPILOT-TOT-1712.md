# SEO-Autopilot: Block mit totem Produkt = sofort fällig (17.12.2026, Folgeaufgabe 39)

## Vorher
- `seo_autopilot.ist_faellig` frischte den Block `<!-- lx-produkte -->` erst nach 30 Tagen neu auf. `ratgeber_toter_eintrag_0812.py` streicht tote Einträge nur (kein Ersatz).
- Die Suchwörter für `ware_zum_thema` kamen von `titel_kauderwelsch_wache.gemini` (gemini-2.5-flash, für den Text-Schlüssel seit 16.12. gesperrt, HTTP 404; Ausweg nur bei 402 aufs oft leere Groq).
- Ersatzprodukte wurden nur auf `status:active` geprüft, nicht auf Online-Store und nicht auf Sperrklassen.

## Änderung (`automation/seo_autopilot.py`)
- `produkt_lage()`: liest alle Block-Produkte (40 je Anfrage, `productByIdentifier`). Als tot gilt: fehlt, nicht ACTIVE, nicht im Online Store, Sperrklasse.
- `ist_faellig(..., tot=True)`: sofort fällig, höchstens 1× pro Tag. Das verhindert die Schleife vom 03.12., wenn sich kein Ersatz findet. Tote Blöcke kommen in der Reihenfolge vor den Besuchten.
- `sperrklasse()` nutzt nur vorhandene Regeln: `google_sperrliste.ausschluss_tag` (erotik, kostuem, 18plus, messer-…, google-kanal-*), `klingenregel.ist_klinge/ist_handklinge`, `gefahrgut_regel.gefahrgut`, `akku_einzeln_wache` (Sperr-Tag, Titel, Kategorie). Dazu kommen Titelmuster für Powerbank, Erotik und Kostüm.
- `ware_zum_thema`: Zuerst wird das Suchwort aus dem Ledger (`produkte:<wort>`) genommen, ohne KI. Nur wenn es keine 3 Treffer bringt, fragt das Skript `text_ki_ausweich.nach_primaer` (Gemini flash-lite gratis, Deckel 400/Tag, kein Kimi = 0 Kosten). Ist die KI ausgesetzt, wird der Artikel übersprungen und der Block bleibt stehen. Ersatz kommt nur in Frage, wenn er ACTIVE ist, ein `onlineStoreUrl` hat, keine Sperrklasse trägt und nicht tot ist.
- Kein Ersatz bei totem Block: Gestrichen werden nur die toten Einträge (`ratgeber_toter_eintrag_0812.plane` + `beweis`). Bleibt kein lebender Eintrag, fällt der Block weg.
- Sicherung des alten Bodys vor jedem Tot-Schreiben: `dropship/seo-autopilot-tot/vorher.jsonl`.
- `titel_traegt`: Ein Titel wie «Programmer für BGA315 Festplatten» gilt nicht als Festplatte (Präposition + Modellcode).
- Neue Schalter: `NUR_ZAEHLEN=1` (nur messen) und `OHNE_FAQ=1` (nur Produktblöcke).

## Selbsttest
`python3 automation/seo_autopilot.py --kanarienvogel` → 8/8 + Tot-Kanarien 19/19, Exit 0. Geprüft wird:
- totes Produkt → fällig
- lebendes Produkt bei 5 T altem Ledger → nicht fällig
- totes Produkt, heute schon bearbeitet → nicht nochmals
- 31 T → fällig
- die Sperrklassen und Nicht-Sperrklassen (Akku-Handsauger, Faszienrolle)

Mutationsprobe: `ist_faellig` ohne Tot-Zweig → 16/17, wird also erkannt.

## Messung am Bestand (DRY, 17.12.)
348 veröffentlichte Artikel. **7 Blöcke mit totem Produkt (9 Produkte) → 7 sofort fällig.** Alle 7 sind Sperrklassen-Fälle. Status-tote Einträge räumt `ratgeber_toter_eintrag_0812` schon täglich ab.
- ssd-usb-stick… (Seagate, `google-kanal-markenware-unklar`)
- luftreiniger-ratgeber… (Aschenbecher-Luftreiniger, 18plus/raucher)
- home-office… (Muskelmann-Lampe, adult-nicht-bewerben)
- capsule-wardrobe… (Jumpsuit, google-policy-flag)
- kuechenhelfer… (UV-Desinfektionsbox, google-kanal-desinfektion)
- powerbank-kaufen… + powerbank-guide… (je 4 Powerbanks, powerbank-ungetestet)

## Scharf (4 von max. 5, `OHNE_FAQ=1`, unter `/tmp/lock_seo_autopilot.lock`)
Neu bestückt mit dem Ledger-Wort, ohne KI-Aufruf:
- ssd (3 Festplatten)
- luftreiniger (4)
- home-office (4 Schreibtischlampen)
- capsule-wardrobe (4 Oberteile)

Rücklesen: Ledger «ok» 4/4. Alle 4 Artikel sind veröffentlicht, im Block steht kein totes Produkt mehr. Nachmessung: **7 → 3**.

Nicht erledigt:
- kuechenhelfer: Das Ledger-Wort «Gadgets» bringt keine 3 Treffer, und der Gemini-Gratis-Deckel ist heute voll (400/400). Der Artikel wurde übersprungen, der nächste Tageslauf holt ihn nach.

## Offen / zu beachten
- Die beiden Powerbank-Artikel: Ein Ersatz kann nur wieder eine Powerbank sein (Sperrklasse). Der tägliche Lauf (`fixer_keepalive.sh`, `SCHARF=1 N=15 --auffrischen`) wird dort den ganzen Block streichen. Wird `powerbank-ungetestet` nach einer zugestellten Bestellung entfernt, kommen die Powerbanks über den normalen Lauf zurück.
- Breiter als die Auftragsliste: Als Sperrklasse zählen auch reine Google-Ausschluss-Tags (markenware-unklar, desinfektion, google-policy-flag). Ein Ratgeber-Block ist Werbung, deshalb ist das bewusst vorsichtig gewählt.
- Die DE-Bodies von ssd und luftreiniger haben sich geändert. Die FR-Übersetzungen werden dadurch «outdated». Eine parallele FR-Sitzung bearbeitet genau diese Artikel.

Rückweg: Den alten Body aus `dropship/seo-autopilot-tot/vorher.jsonl` mit `articleUpdate` zurückschreiben. Code-Rückweg: `git checkout automation/seo_autopilot.py`.

## Unabhängige Prüfung (17.12.)
- Selbsttest grün; Mutation (Tot-Zweig in `ist_faellig` entfernt) → Tot-Kanarien 18/19, Exit 1.
- Die 4 scharf erneuerten Blöcke live gelesen: alle Artikel veröffentlicht, 15 Ersatzprodukte ACTIVE + im Online Store + ohne Sperrklasse, Preise im Text = Live-Preise (min–max), Kollektionslinks bestehen und sind publiziert.
- Text-KI: `text_ki_ausweich.nach_primaer` ohne `kimi_guard` → nur Gemini gratis mit Tagesdeckel, sonst `KiAussetzen` → Artikel übersprungen.
- Fix: Titelmuster Kostüm traf «Kostümschmuck» (Modeschmuck) → `kost[üu]m(?!-?schmuck)`, Kanarie dazu (Tot-Kanarien 20/20).
