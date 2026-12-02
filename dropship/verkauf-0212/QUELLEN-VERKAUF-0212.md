# Kundensuche & Verkauf — die Trichter-Wahrheit (02.12.2026)

Betreiber 02.12. 12:54 UTC «push kundensuche und verkauf». Marken: **GEMESSEN** = selbst gelaufen (02.12. ~13:00 UTC; ShopifyQL mit `human_or_bot_session = 'human'`,
Admin-API, Klaviyo-Konnektor, Search Console über OpenSEO), **ABGELEITET** = aus gemessenen Zahlen gerechnet. Keine Personendaten in dieser Datei.

## GEMESSEN
- **Rohzahlen täuschen.** 30 T: 5'236 Sitzungen, aber nur **1'352 aus der Schweiz**; die übrigen 3'884 sind Roboter (US 916, CN 768, PK 298, IN 200, ZA, BR, AR …).
  Echte Menschen aus der Schweiz, 28 T: **1'038 Sitzungen · Warenkorb 6.1 % · 10 Käufe** (≈ 1 %). Das Tempo ist seit dem 27.11. flach (damals 1'345 → 67 → 36 → 11).
- **Quellen (Menschen, Schweiz, 28 T):** ChatGPT **575 (55 %)** · Google 171 (16 %) · Rest direkt/andere. Social: 76 Sitzungen, 1 Warenkorb, 0 Käufe; Pinterest 15; Facebook 58 (0 Körbe).
  ChatGPT-Sitzungen je Woche seit 05.10.: 17 → 31 → 91 → 111 → 152 → 176 → 122 → 168; sie landen auf **192 verschiedenen Seiten** (Sortiment-breit, kein Einzeltreffer).
- **Bestellungen seit 01.10. (31), letzte Quelle:** ChatGPT 10 (CHF 531) · direkt 8 (300) · Shop-App 7 (264) · Google 6 (212). ChatGPT-Käufe: Jacke, Heizdecke, Kette, Küchenhelfer, Katzen-Set (CHF 158) …
- **Gewinnerprodukt Rizinusöl-Wickel** (`rizinusol-wickel-wiederverwendbar-bauch-nacken`): 58 CH-Sitzungen → 4 Käufe (**6.9 %**), 5 von 31 Bestellungen. Search Console 28 T:
  «rizinusöl wickel schweiz» Pos. 1.5 (4 Klicks) · «rizinusöl wickel» Pos. 9.8 (145 Impr., 1 Klick) · «… bauch» Pos. 7.1 (137 Impr., 1 Klick). **0 Bewertungen** (echte Anfrage läuft T+28 d).
- **Abbruchkassen seit 01.10.: 45** — 20 eigene Tests (`example.com`), 8 Bot-Kassen (`mailNNNNNNN@protonmail.com`), 6 Wegwerf (`ilovemyemail.net`), rund 11 echte (gmail/hotmail/gmx/web.de, ≈ CHF 450 in 2 Monaten).
  Klaviyo-Flow «Abandoned Checkout · 1 Std» (90 T): **Mail 1 an 12, davon 7 hart zurück** (`550 5.1.1 Address does not exist`, 6 davon das Bot-Muster), 0 Klicks, 0 Käufe; Mail 2 an 5, 0 Klicks.
  Willkommen 12/13 zugestellt, Nachkauf-Flow 12/12. → Das Problem war nie die Sendedomain (seit 01.12. verifiziert), sondern Bot-Adressen.
- **Erstattungen** (#1046 CJ-Farbabweichung, #1047 Markenbilder statt Produkt, #1027 Bestand): Lieferanten-/Bildwahrheit, keine Bot-Fälle.
- **ABGELEITET:** Ø netto **CHF 19.04** je regulärer Bestellung (`bestell_marge_wahrheit.py`, 02.12.) bei Ø Warenkorb ≈ CHF 44 → Marge ≈ 43 % vor Werbung → **Break-even-ROAS ≈ 2.3**
  (mit Erstattungsreserve ≈ 2.6). Die Shop-Campaign läuft mit **ROAS 5.2 / CHF 6.48 je Neukunde** und nutzt nur ~13 % ihres Budgets (`SHOP-APP-KAMPAGNE-2611.md`).

## GETAN (02.12.)
1. **Klaviyo Abbruch-Mail 1** (Flow `XEGbTB`, Aktion `120053545`): überspringt jetzt Bot- und Wegwerf-Adressen (`email nregex ^mail[0-9]{6,8}@proton(mail)?[.](com|me)$`, nicht auf `@example.com`,
   nicht auf `@ilovemyemail.net`). Nachgelesen: Flow live, 4 Aktionen und Verknüpfungen unverändert, Mail 2 unverändert. **Rückweg:** `update_flow_action` mit `additional_filters = null`
   (Vorher-Stand `klaviyo-XEGbTB-vorher-0212.json`). Geplant war der Schritt seit 27.11. («Ab 01.12.: Abbruch-Mail ohne Wegwerf-Adressen»). `update_flow` ändert NUR den Status.
2. **Wächter:** `automation/klaviyo_flow_pruefen.py` verlangt am ersten Mail eines live Abbruch-Flows den Filter (Regel `erste_mail_braucht_wegwerf_filter`, Selbsttest 9/9);
   **`automation/quellen_zeile.py`** (Selbsttest 14/14) → Aufseher-Zeile «QUELLEN:» täglich, ⚠️ wenn ChatGPT (Ø ≥ 40/Woche), Google (≥ 20) oder alle (≥ 100) in 7 T unter die Hälfte des Wochenschnitts fallen;
   Verlauf `dropship/_quellen_verlauf.jsonl`.

## Bewusst NICHT getan
- Rizinus anschieben: der Betreiber hat es am 29.11. als Hero **gestrichen**, Titel/Meta bleiben unangetastet (Journal «im Zweifel nicht anfassen»).
- Rabatte, Werbebudget, Creator-Anfragen (Betreiber 06.10.), CJ-Bewertungen importieren (Stopp 12.10.), erfundene Bewertungen.
- Zustellereignisse an Shopify melden (bleibt aus, bis gemessen ist, ob CJ-Zustellungen ≤ 10 T kommen).

## Hebel, die nur der Betreiber ziehen kann (nach Wirkung)
1. **Shop → Werbung → Autopilot → Guardrails:** Ziel-ROAS 4× → **3×** (Break-even ≈ 2.3–2.6), CAC CHF 8 → **12**, Monatsbudget CHF 100 prüfen (heute ~13 % genutzt, Tagesbudget 24). Das ist der einzige bezahlte Kanal mit
   belegtem Gewinn und der einzige, der mit einem Klick skaliert; die Admin-API zeigt die Einstellungen nicht.
2. Shop → Store → Customize: Kategorien (Uhren, Smartwatches, Weihnachten 2026 …), Logo, Hintergrund; Shop → Catalog → «Ineligible products» (Screenshot an mich) — `SHOP-APP-KAMPAGNE-2611.md`.
3. Trustpilot-Profil: Land von «United States» auf Schweiz.
