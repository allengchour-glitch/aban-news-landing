# Konnektoren in der Automatik — Inventar, Ampel, fünf schnelle Gewinne (21.12.2026)

**Kurz (gemessen 21.12.2026, 17:34–17:45 UTC):** 47 Konnektoren sind verbunden (ListConnectors). **11 arbeiten in der Automatik, 2 nur von Hand, 7 sind gesperrt oder leer, 27 ungenutzt.** Neu seit der Späher-Messung (16:46–17:08 UTC): «HyperFrames by HeyGen». **4 Routinen bauen auf Gesperrtes:** die Buchhaltung liest die Werbekonten über Opus Growth (gesperrt); Auswahl-Lauf, Mengenrabatt und Krypto-Wochenroutine rufen abgeschaltete GitHub-Werkzeuge auf. Darum steht die neue Ampelzeile KONNEKTOREN auf ⚠️, bis die Prompts umgestellt sind (§5).

Auftrag: Betreiber 21.12. «alle conector nutzen automatisierung, metricool und ads», «meta one und so nutzen», «nutze alles».
**Grundregel:** Aufseher und Repo-Skripte können keine Konnektoren aufrufen, das kann nur eine Sitzung. Automatik mit Konnektoren läuft darum immer so: Eine Routine liest über den Konnektor, legt die Zahlen als JSON ab, ein Repo-Werkzeug prüft sie und schreibt ein Ledger, der Keepalive zeigt EINE Zeile.

Wahrheit: `data/konnektoren.json` · Werkzeug: `tools/konnektoren_inventar.py` · Ampel: Zeile `KONNEKTOREN:` im Keepalive · Ankerprüfung täglich: `KONNEKTOREN-WO` in `tools/taegliche_pruefungen.py`.

## 1. Messung (selbst nachgemessen, nur Gratis-Lesen)

| Messung | Ergebnis | Späher 16:46–17:08 UTC |
|---|---|---|
| ListConnectors | 61 Einträge, **47 verbunden**, 14 nicht | 60 / 46 / 14 — neu ist «HyperFrames by HeyGen» (verbunden, Werkzeuge in dieser Sitzung nicht ladbar) |
| vidIQ `vidiq_balance` | 4 Credits (Zusatz), Plan 0 von 150, Reset 24.12. 07:24 UTC | ✔ gleich |
| Higgsfield `balance` | 0 Credits, Tarif free | ✔ |
| Picsart `picsart_balance` | 5 Credits, Reset 28.12. 16:48 UTC | ✔ |
| Adspirer `get_usage_status` | 15 von 15, Tarif free, Ende 04.01.2027 | ✔ |
| OpenSEO `whoami` | 1 Credit (die Antwort trägt eine Mailadresse: nicht ins Repo) | ✔ |
| Cloudinary `get-usage-details` | Free, 0.34 von 25 Credits, 393 Dateien | ✔ |
| Firecrawl REST `/v2/team/credit-usage` | 1'261 von 5'000, Periode bis 24.12. 16:51 UTC | ✔ |
| HYPD `hypd_list_connected_accounts` | Google Ads 7198263241, Merchant 5797470070, GA4 561291627, Meta act_1009159934884793, Microsoft 189309385; Search Console und Tag Manager verbunden, aber **nicht ausgewählt** | ✔ |
| TikTok Ads `auth_advertiser_get` | 1 Konto 7691398659300179974 | ✔ |
| `get_trigger` (15 Routinen) | Buchhaltung-Prompt: «Werbekonten lesend (Opus Growth)»; KI-Büro hat 12 Konnektoren, **kein Metricool**, erwartet ihn aber; Bestellwächter und Lagebeurteilung je 19 Konnektoren; Auswahl-Lauf, Mengenrabatt und Krypto ohne Konnektoren, ihre Prompts nennen `mcp__github__actions_list`, `update_pull_request`, `merge_pull_request` | ✔ |
| Sicherung der Routinen | Keepalive `trig_01Uy3z…` und Meta-One-Entscheid `trig_01Js7b…` fehlten; Cron der Verbesserungsrunde («25 6 * * 1» statt «25 */4 * * *») und der Zahlungswache («42 8,17» statt «42 7-22/3») veraltet | ✔ — **nachgezogen** (s. §5) |
| Indiz | `dropship/mengenrabatt_ledger.txt` auf `main` ohne neue Zeile seit 27.10. (die Wochenroutine soll je Lauf eine anhängen und mergen) | neu |

Nicht selbst nachgemessen (Späher-Werte, im Inventar als «Späher 21.12.» markiert): Metricool-Marke und Planer, Klaviyo-Flows und Liste, AnythingMCP-Ablauf, Canva/Coupler-Leerstand, die Google-Zahlen (Search Console, Merchant, GA4).

## 2. Tabelle der 47 (Stand 21.12.2026)

**In der Automatik (11)**

| Konnektor | Wozu | Wo | Rhythmus | Kosten, Grenze |
|---|---|---|---|---|
| Shopify | Bestellungen, Produkte, Kennzahlen; Zustandsspeicher der Routinen | Routinen Bestellwächter, Lagebeurteilung, KI-Büro; Aufseher über Admin-API (`automation/bestell_ampel.py`) | 08:20/18:20, 07:33, 07:16 Zürich; Aufseher stündlich | Routinen schreiben nur ihre Metafelder |
| Metricool | Social-Planer und Kennzahlen; Werbezahlen als zweiter Leseweg | `automation/social_autopilot.sh`, `metricool-schedule.mjs`, `metricool_planer_wache.py`, `social_lernen.mjs`; Routine Selbstlernen Werbestil | Poster nach Takt (REST-Schlüssel); Konnektor Mo 07:17 | **nie** `createScheduledPost`/`updateScheduledPost` über den Konnektor |
| HYPD | Werbekonten, Merchant Center, GA4 lesen | Routine «Werbe-Wache täglich», `automation/ads_wache_auswerten.py`, `tools/ads_wache.md`, `automation/merchant_sperren_klassen.py` | täglich 20:08 UTC bis zum Neustart | Schreiben nur Entwurf + wörtliches Ja des Betreibers |
| OpenSEO | Search Console, Index-Anträge | `tools/gsc_schnappschuss.py`, `tools/index_runde.py`; Verbesserungsrunde | täglich | 1 Credit: nur Gratis-Funktionen |
| Klaviyo | Flows prüfen, Anlass-Entwürfe | `automation/klaviyo_flow_pruefen.py` + Stand-Datei, `automation/saison_wache.py` | Stand ≤ 7 Tage | Kampagnen nur als Entwurf |
| TikTok Ads | Ausgaben/Klicks lesen | Routine «Werbe-Wache täglich» | täglich | schreibt ohne Freigabe im Werkzeug → nur lesen, ausser im Deckel CHF 10/Tag |
| Gmail | Postfach lesen, Entwürfe | Routinen CJ-Zahlungswache, Lagebeurteilung, Buchhaltung | 3-stündlich, täglich, monatlich | an Einzelpersonen/Behörden/Fortura nur Entwürfe |
| Zoho Mail | Geschäftspostfach, Nachfragen an CJ | Routine CJ-Zahlungswache (4b), `automation/cj_nachfrage_queue.py`, `automation/zoho_mail.py` | 3-stündlich | sendet NUR an den CJ-Support |
| Google Drive | Buchhaltung | Routine Buchhaltung (erster Lauf 04.01.2027) | monatlich am 4. | nur Ordner «LuxeStyle Buchhaltung» |
| #memory | Sicherung der Routine-Prompts | `dropship/ERINNERUNGEN-SICHERUNG.tsv`, `tools/erinnerungen_vergleich.py`; Verbesserungsrunde | jede Runde (Sonde) | nur auf Anweisung speichern |
| Firecrawl | Preisvergleich Schweiz | `automation/firecrawl_preisvergleich.py` im Keepalive (REST) | täglich, 40 Produkte | Reserve 1'500 → ruht bis Reset 24.12. |

**Nur von Hand (2):** vidIQ (4 Credits bis 24.12., danach höchstens 1 Hook-Abfrage je Woche, nie generieren oder veröffentlichen) · Semrush (Abo gekündigt, Berichte kosten Einheiten).

**Gesperrt oder leer (7):** Adspirer ×3 (gemeinsam 15/15 bis 04.01.2027, frei nur Status- und Schema-Aufrufe; danach fürs Schreiben bei Google aufsparen) · Opus Growth (Abo nötig; **die Buchhaltung baut noch darauf**) · AnythingMCP (Testphase seit 18.11. abgelaufen) · Higgsfield (0 Credits) · Apollo.io (verlangt Anmeldung; B2B ist aus).

**Ungenutzt (27):** TikTok for Business (Doppel zu TikTok Ads, kann schreiben) · Cloudinary (Free, kein Bedarf seit Grow) · Google Calendar (Fristen nur mit seinem Ja) · Google Docs, Sheets, Slides, BigQuery, Coupler.io (Ledger liegen im Repo) · Canva, Adobe, Figma, Picsart (eigene ffmpeg-Strecke; KI kostet; Picsart kann veröffentlichen → nie) · Notion, Slack, Asana, HubSpot (kann Social-Posts anlegen → nie), Dropbox, Zoho CRM, Zoho Sign (kein Bezug) · Context7, Microsoft Learn (von Hand beim Programmieren) · Netlify (abannews), Gemini (Krypto), Expedia, Rome2Rio, Spotify (fachfremd) · **HyperFrames by HeyGen** (§8).

**Abgeschaltet, aber noch in Routinen:** eingebaute GitHub-MCP-Werkzeuge (Ersatz `gh api`): Auswahl-Lauf, Mengenrabatt, Krypto-Wochenroutine.

**Nicht verbunden (14):** Ahrefs, Amazon Selling Partner, Bling MCP, Docusign, ElevenLabs, Elevenlabs MCP, Google Compute Engine, Graph of Thought, Linear, MagicSchool AI, Microsoft 365, PayPal, Porter Metrics, Personal Finance.

## 3. Ampel und Prüfungen

```
python3 tools/konnektoren_inventar.py --zeile      # Keepalive, jede Stunde (Exit immer 0)
python3 tools/konnektoren_inventar.py --pruefen    # täglich: jeder Anker «wo» = Repo-Datei oder geführte Routine
python3 tools/konnektoren_inventar.py --abgleich LISTE.json [--schreiben]   # Antwort von ListConnectors gegen das Inventar
python3 tools/konnektoren_inventar.py --selbsttest | --mutation
```

Zeile heute: `⚠️ KONNEKTOREN: 4 Routinen bauen auf gesperrte Konnektoren — Opus Growth (gesperrt/leer): «Buchhaltung: Monatslauf»; GitHub-MCP (abgeschaltet): «Auswahl-Lauf täglich prüfen», «Mengenrabatt wöchentlich messen», «Krypto-Wochenroutine» — Prompt umstellen, dann Inventar nachziehen … · 47 verbunden · 11 in der Automatik · 2 nur von Hand · 27 ungenutzt (…) · 7 gesperrt/leer · Stand 2026-12-21`

- ⚠️ auch, wenn der älteste `stand_datum` mehr als 14 Tage zurückliegt (erstmals am 05.01.2027, wenn niemand nachmisst).
- Zusatz «Kontingent wieder da, neu messen: …» am Reset-Tag (vidIQ und Firecrawl 24.12., Picsart 28.12., Adspirer 04.01.).
- `--pruefen` zählt eine Routine nur, wenn sie in `dropship/ERINNERUNGEN-SICHERUNG.tsv` steht: Datenzeile oder Kommentarzeile `# trig_… | Cron/Termin | Name`. Hinter einer ID mit «GELÖSCHT» zählt nichts mehr; ein Einmal-Termin über 3 Tage alt gilt als gerissene Kette.
- **Pflege, einmal je Woche (Verbesserungsrunde, Montag, erster Lauf nach 05:00 UTC):** ListConnectors → Antwort als JSON in den Scratchpad → `--abgleich DATEI --schreiben` (setzt das Datum der ungenutzten). Dann die Guthaben-Aufrufe aus §1 (alle gratis) und bei den übrigen Einträgen `kosten_grenze` und `stand_datum` von Hand nachziehen. Neuer Konnektor ⇒ Eintrag anlegen, bevor irgendeine Routine ihn nutzt.
- Endet eine Kette (die Werbe-Wache nach dem Neustart 26.12./04.01.), meldet `KONNEKTOREN-WO` ihren Anker nach 3 Tagen als gerissen: dann den Namen der Nachfolge-Routine bei HYPD und TikTok Ads eintragen.
- Gemessen 21.12.: Gegenprobe `--abgleich` mit der echten Liste 47 von 47, kein neuer; mit einem erfundenen und einem getrennten Konnektor 2 Befunde, nichts geschrieben. Selbsttest 145 Fälle grün (Kopie an anderem Pfad), Mutationsprobe 75 von 75 erkannt (153 s bei Last 12 auf 4 Kernen, darum 600 s Zeitgrenze in den Tagesprüfungen). Unabhängiger Prüfer 21.12. 18:22 UTC: drei fehlende Fälle ergänzt (Datum mit Anhang, Löschvermerk «GELOESCHT», «...» gegen «…»), jetzt 148 Fälle und 78 von 78 Mutanten (183 s); 13 weitere Mutanten ausserhalb der Liste ebenfalls erkannt.

## 4. Fünf schnelle Gewinne — genauer Ablauf

Alle fünf lesen nur. Nichts davon postet, sendet, schaltet oder kauft.

**G1 Google-Gratis-Trend (der einzige Kanal mit Käufen; noch nicht gebaut).**
Routine: Verbesserungsrunde `trig_01XDyghjogoXy7aZ5MvJri1m`, einmal je UTC-Tag nach dem GSC-Schnappschuss. Aufrufe:
1. `mcp__OpenSEO__get_search_console_performance` {projectId `443c940c-93c9-4feb-9d0c-1e4d1d88c6cf`, dimensions ["date"], startDate heute−31, endDate heute−1, rowLimit 40}
2. HYPD `merchant_center_get_product_performance` {merchantCenterId `5797470070`, startDate heute−21, endDate heute, segments ["date","marketing_method"], orderBy "clicks", limit 100}; dazu einmal segments ["offer_id","title","marketing_method"], limit 50, letzte 7 Tage
3. HYPD `google_analytics_run_report` {propertyId `properties/561291627`, metrics ["eventCount"], dimensions ["date","eventName"], dateRanges [{startDate "14daysAgo", endDate "yesterday"}], eventName in purchase, begin_checkout, add_to_cart}
4. Bestellungen desselben Fensters über die Admin-API (nur Zahl und Datum).
Werkzeug (zu bauen): `tools/google_gratis_trend.py DATEI.json` → Ledger `dropship/_google_gratis_trend.jsonl`, Zeile `GOOGLE-GRATIS:`. Regeln: R1 Suchklicks der letzten 7 abgeschlossenen Tage (bis heute−3) unter 70 % des Mittels der zwei Wochen davor; R2 Merchant ORGANIC 3 Tage in Folge 0 Klicks bei sonst ≥ 1/Tag; R3 GA4 purchase unter 70 % der Bestellungen (ab 5 Bestellungen). Stand älter als 36 h = «Messung fällig», leere Eingabe = «unklar».
Grenze: nur Lesen; keine OpenSEO-Recherche, kein HYPD-Recherche-Aufruf. Ohne Betreiber machbar: ja (Bau + Prompt-Satz in der eigenen Routine).

**G2 Werbe-Tagesstand mit Budget-Deckel (in Arbeit in der ADS-Spur, 21.12.).**
Routine: «Werbe-Wache täglich» (Kette, heute `trig_01FRMrHm9zUzxshdKke4otD8`), Text `dropship/ads_tageswache_prompt.txt`, Ablauf `dropship/ADS-AUTOMATION-2112.md` §9–§10. Werkzeug `tools/ads_tagesstand.py --eintragen DATEI.json` → `dropship/_ads_tagesstand.tsv`, Zeile `ADS:` (⚠️ bei Summe eingeschalteter Tagesbudgets > CHF 10). Lesen: HYPD GAQL (Google), HYPD Microsoft, HYPD Meta, TikTok Ads `report_integrated_get`; Metricool (Google/TikTok-Werbezahlen) als zweiter Weg. Grenze: kein Schreibaufruf; Adspirer nur Status.

**G3 Meta-One-Entscheid messbar (in Arbeit in der Meta-One-Spur, 21.12.).**
Erinnerung `trig_01Js7bgAuYJpZHYfssKT8ohf` am 23.12. 18:00 UTC; Werkzeug `tools/meta_one_messung.py`, Bericht `dropship/META-ONE-2112.md` (Stand 17:51 UTC: KÜNDIGEN nach seiner Regel). Konnektoren: Metricool `getAnalyticsDataByMetrics` (Instagram-Reichweite), ShopifyQL nach UTM, Käufe über Bestellungen. Grenze: kündigen und bezahlen nur der Betreiber.

**G4 Saison-Schritte an den Bestellschluss koppeln (noch nicht gebaut).**
`automation/saison_wache.py` rechnet 21 Kalendertage vor dem Anlass; der letzte Bestelltag liegt bei 12 Werktagen davor. Silvester (Bestellschluss 14.12.) und Dreikönig (17.12.) stehen deshalb noch «offen». Sofort möglich: beide mit Grund schliessen (`python3 automation/saison_wache.py --erledigt silvester-2026 …` bzw. `dreikoenig-2027 …`). Später: Fälligkeit von «Bestellschluss − 14 Tage» bis Bestellschluss, danach selbst «entfällt»; Lesen über Klaviyo `get_list` {id `T2VHfu`, additional_fields_list ["profile_count"]} und `get_campaigns` {tool_version "2026-10-15", sort "-created_at"}, Metricool `getScheduledPosts` {brandId `6227837`, fromDate jetzt, toDate Anlass, timezone Europe/Zurich} (fromDate/toDate sind Pflicht). Grenze: Klaviyo nur Entwurf; Social nur über die Vorrangliste der Repo-Poster, nie `createScheduledPost`. Valentinstag-Paket: Erinnerung `trig_01EXhX7wub6HL8AxgJX9bMmT` am 28.12.

**G5 Konnektor-Stand und tote Werkzeuge in Routinen (diese Spur, gebaut).**
Inventar, Ampel und Ankerprüfung stehen (§3). Was die Ampel heute meldet, behebt nur ein neuer Prompt (§5 Punkte 2–3). Wöchentliche Pflege wie in §3. Grenze: nur Gratis-Status-Aufrufe; Konto-Mailadressen nie ins Repo.

## 5. Was die Sitzung heute noch selbst tun kann (ohne Betreiber)

1. **Committen und pushen, bevor die Keepalive-Routine um ~20:07 UTC läuft:** sie holt `automation/engine_keepalive.sh` frisch von origin und würde die ungepushten Zeilen (auch KONNEKTOREN) überschreiben.
2. **Buchhaltung umstellen (vor dem 04.01.2027):** `update_trigger trig_01RmUDXibLKWqJuq4e8rekae`, im Prompt «Werbekonten lesend (Opus Growth)» ersetzen durch «Werbekonten lesend: HYPD (Google Ads 7198263241, Microsoft 189309385, Meta act_1009159934884793), TikTok Ads (7691398659300179974), Metricool als zweiter Weg; Opus Growth ist gesperrt». Danach im Inventar bei Opus Growth den Routine-Anker durch `dropship/BUCHHALTUNG-STEUERN.md` ersetzen, Sicherung und #memory-Notiz nachziehen.
3. **Auswahl-Lauf, Mengenrabatt, Krypto:** in den drei Prompts `mcp__github__…` durch `gh api` ersetzen (`gh api repos/{owner}/{repo}/actions/workflows/…/runs`, `…/pulls/{n}/merge`, `…/pulls/{n}/ccr/ready_for_review`), sonst nichts ändern (Krypto: Echtgeld-Sperren unverändert lassen). Danach den Eintrag «GitHub-MCP (eingebaut)» im Inventar leeren oder streichen.
4. Prompts von Keepalive und Meta-One-Entscheid an die #memory-Notiz `luxestyle-erinnerungen-sicherung-t11` anhängen (in der Sicherung als «#memory-Kopie fehlt» vermerkt).
5. G4 sofort: Silvester und Dreikönig in `dropship/_saison_stand.json` mit Grund schliessen.
6. G1 bauen (Werkzeug + Selbsttest), danach einen Satz in Schritt 3 der Verbesserungsrunde.

Schon erledigt in dieser Spur: Sicherung `dropship/ERINNERUNGEN-SICHERUNG.tsv` — zwei Cron-Werte nachgezogen, Keepalive und Meta-One-Entscheid als Datenzeilen, die sechs Routinen frischer Sitzungen als Kommentarzeilen (`tools/erinnerungen_vergleich.py --erwartet` liest die Datei weiter fehlerfrei).

## 6. Nur der Betreiber

- claude.ai → Routinen → «KI-Büro auffrischen» → Konnektoren → **Metricool** anhaken (die Sitzung kann Konnektoren einer Routine nicht ändern). Freiwillig: beim Bestellwächter alles ausser Shopify abwählen, bei der Lagebeurteilung alles ausser Shopify und Gmail.
- Freiwillig: claude.ai → Einstellungen → Konnektoren → «Opus Growth» und «AnythingMCP» trennen (beide gesperrt, HYPD liest dieselben Konten). Keine Abos und keine Credits kaufen: vidIQ (24.12.), Firecrawl (24.12.), Picsart (28.12.) und Adspirer (04.01.) füllen sich selbst.
- Freiwillig: app.hypd.ai/sources?select=search-console → luxestyle.ch auswählen (dann liest HYPD die Search Console als zweiter Weg neben OpenSEO).

## 7. Nie, in keiner Automatik

- Über Konnektoren veröffentlichen: Metricool `createScheduledPost`/`updateScheduledPost`, Picsart `picsart_social_publish`, vidIQ `vidiq_social_post_publish`, Higgsfield `tiktok_prepare_publish`, HubSpot `manage_social_posts`. Posts laufen nur über die Repo-Poster (Ledger, Doppelpost-Sperre, Formate nur Videos/Karussells/Pins, Takt unverändert).
- Werbung schreiben ohne seine Freigabe: HYPD `approve_change_draft`/`apply_change_draft`, Adspirer-Schreibaufrufe (Kontingent leer bis 04.01.), Opus Growth (gesperrt), Higgsfield `meta_ads_write`; TikTok nur im Deckel CHF 10/Tag.
- Kostenpflichtige Credits: Higgsfield, vidIQ-Generierung, Picsart, Firecrawl-Agent, Semrush-Berichte, OpenSEO-Recherche.

## 8. HyperFrames by HeyGen (Betreiber 21.12.: «Produkte und Avatar», «asiatische Personen mit europäischen austauschen»)

Seit 21.12. verbunden; in dieser Sitzung liess sich die Werkzeugliste nicht laden (erst eine neue Sitzung bekommt sie). Laut Server-Anleitung des Konnektors setzt HyperFrames fertige Effekte auf einen **eigenen** Clip (Titel, Banner, Untertitel) und «generiert keine Bilder, Videos, Stimmen oder Musik». Personen austauschen oder Avatare bauen kann er damit nicht; im Inventar steht er unter «ungenutzt», bis ein Ablauf belegt ist.
