# Kollektions-Landeseiten aus ChatGPT/Google (16.12.2026)

Messung: ShopifyQL, menschliche Sitzungen CH+LI, 30 Tage, Einstieg `/collections/…`, Quelle chatgpt.com (utm/referrer) oder Google.
Ohne pc-gaming und herren-umhaengetaschen (schon erledigt, `landeseiten_saeubern_1612.py`).

| # | Kollektion | Sitz. | Körbe | Käufe | Befund | Massnahme |
|---|---|---|---|---|---|---|
| 1 | weihnachtspyjama-familie | 46 (45 Google) | 3 | 0 | 16/16 oben aktiv, kaufbar, ≥5 Bilder; Text ehrlich («vor Weihnachten nicht garantiert») | keine — Reihenfolge + Text gehören `anlass_lieferzeit_wache.py` |
| 2 | damen-jacken-kunstfell | 8 | 2 | 1 | Top 12 passend (3 Ponchos mit Fellkragen) | keine |
| 3 | kinder-familien-looks | 7 | 2 | 0 | Einleitung 22 Wörter ohne Preis/Versand/Lieferzeit; 4 Artikel nur für eine Seite kaufbar (Strampler 3–12 M als «Familienpaket», Mutter&Tochter nur 8T–12T, 2 Sets nur S–3XL) | Einleitung DE+FR; 4× Tag `sort-kinder-familien-looks` weg |
| 4 | kochutensilien-sets | 7 | 0 | 0 | oben ein einzelner Spatel, ein Entwurf, Fleischklopfer | Top 12 = kaufbare Sets reihum Silikon/Holz/Edelstahl |
| 5 | personalisierte-armbaender | 6 | 1 | 0 | nur 14 aktiv (52 Entwürfe, unsichtbar); Pi-Xiu-Sutra-Armband nicht personalisierbar | Tag weg |
| 6 | selbst-gestalten | 6 | 0 | 0 | POD, CREATED_DESC | nicht angefasst (Editor heilig) |
| 7 | kinder-familie-weihnachten | 5 | 1 | 0 | Einleitung 7 Wörter; Mutter&Tochter nur Kindergrössen | Einleitung DE+FR; Tag weg |
| 8 | wandbilder-wanddeko | 5 | 1 | 0 | Text mit Preis/Versand; Top 12 passend | keine |
| 9 | weihnachten-2026 | 5 | 1 | 0 | oben Sofort-/CH-Lager-Ware (Anlass-Wache) | keine (Anlass-Wache) |
| 10 | personalisierte-ketten | 5 | 3 | 0 | passend | keine |
| 11 | punk-gothic-schmuck | 4 | 3 | 1 | passend | keine |
| 12 | 🎁-geschenke-bis-chf-30 | 4 | 0 | 0 | Einleitung ohne Versand/Lieferzeit; 2 von 400 bei CHF 31.90 | Einleitung DE+FR vor den bestehenden Text; Mitglieder/Reihe gehören `geschenk_unterwelten.py` |

Werkzeug: `automation/kollektion_landing_1612.py` (Trockenlauf / SCHARF / `--wache` / `FIX=1 --wache` / `--zurueck` / `--selbsttest`).
Sicherung: `dropship/_kollektion_landing_vor_1612/sicherung.json`. Tageslauf in `fixer_keepalive.sh` (FIX=1, nur markierter Block
`<!--lx-landing-intro-1612-->`; Preis «ab CHF» = kleinster aktiver Einstiegspreis, Weihnachtssatz nur 15.11.–24.12.).
Rücklesen 16.12.: 6/6 Tags weg (product(id:)), 3/3 FR-Einleitungen, `--wache` 0 Befunde, WebFetch zeigt «Partnerlook für Eltern und Kinder ab CHF 14.90.».
Offen (andere Spur): Produkttitel «Familienpaket aus rotem Baumwoll-Remo für Eltern und Kind» verkauft nur Strampler 3–12 M («Remo» = Romper).
