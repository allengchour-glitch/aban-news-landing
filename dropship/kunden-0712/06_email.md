# Winkel 6 — E-Mail und Wiederkauf (Klaviyo, Shopify) — Messung 07.12.2026

Nur gelesen: Klaviyo-Konnektor (get_lists, get_list, get_segments, get_forms, get_flows, get_flow, get_flow_report, get_campaigns,
get_campaign_report, get_events, get_email_template, get_profile(s), query_metric_aggregates) und Shopify-Admin-API
(`customers`, `orders`, `codeDiscountNodeByCode`, `abandonedCheckoutsCount`) über das Shopify-MCP, 07.12.2026 ca. 07:00–07:50 UTC.
Im Shop, in Klaviyo, in Werbekonten und im Theme wurde nichts geändert, keine Mail gesendet. Das Repo ist öffentlich: keine Adressen,
Namen, Telefonnummern, Profil-IDs oder Kassen-Links im Bericht; Kunden nur als Zahl, Bestellungen mit Nummer und Betrag.

Vorarbeit gelesen und nicht doppelt gebaut: `KUNDEN-HOLEN-2026-12-04.md`, `KUNDEN-WEGE-2611.md`, `WARENKORB-MAIL-2026-10-10.md`,
`CHECKOUT-ABBRUCH-2026-10-05.md`, `WEBSEITE-KAUFSTRECKE-BILANZ.md`, `CHATGPT-KANAL.md`, `freunde-0212/LIESMICH.md`,
`_klaviyo_flow_stand.json`, `automation/data/klaviyo_flow_regel.json`, das Schwester-Dokument `kunden-0712/01_trichter.md` (Abbruch-Flow: 15/8/7 Bounces/0/0).
Neu gegenüber der Vorarbeit: Listen-Quellen, Flow-Ausfall 02.–29.11., Einwilligungs-Lücke Shopify → Klaviyo, WELCOME10-Weg, Obergrenzen-Rechnung.

---

## 0. Kurzfassung

1. **E-Mail ist in den nächsten 1–3 Wochen kein Mengenhebel.** Erreichbar sind 18 Abonnenten und rund 2 echte Abbrecher mit E-Mail pro Woche. Die beiden Black-Week-Mails
   (34 zugestellt, 12 geöffnet, **0 Klicks, 0 Käufe**) und der Abbruch-Flow (0 von 8 zurückgeholt) haben gemessen keinen einzigen Kauf ausgelöst, der nicht schon im Gang war.
2. **Der einzige E-Mail-Weg mit Bestellungen ist der Willkommens-Code:** 4 von 17 Abonnenten (24 %) bestellten kurz nach der Anmeldung mit WELCOME10
   (#1029, #1036, #1046, #1052; 4 von 26 Bestellungen seit 26.10. = 15 %). 22 % aller Bestellungen seit 08.09. (8 von 36) nutzten den Code. Er kostet rund CHF 6 je Bestellung.
3. **Die «8 von 15 = 53 %» sind keine Join-Quote.** Es ist die Kaufquote der ChatGPT-Kassen, die schon eine E-Mail hatten. Der Join selbst ist vollständig
   (Placed Order Klaviyo 15 = Shopify 15 im Fenster 09.11.–06.12.). Der «Rest» sind 7 echte Abbrecher mit E-Mail (alle bekamen Mail 1) plus Kassenbesuche,
   die nie eine Adresse tippen (laut Schwesterbericht 33–56 %); Klaviyo kann sie nicht sehen, weil «Checkout Started» erst mit der Adresse entsteht.
4. **Betriebsmängel, die niemand bemerkte (belegt):** Der Willkommens-Flow sendete vom 02.11. bis 29.11. nichts (7 Anmeldungen ohne Mail), die Bewertungsbitte seit
   dem 03.11. nichts (bis zu 17 Bestellungen #1029–#1045 ohne Bitte; erst am 24.11. 22:51 UTC wieder live, jetzt mit 28 statt 10 Tagen Wartezeit, erste Mail um den 24.12.).
   Der Bewertungs-Flow hat keinen Filter gegen erstattete Bestellungen (5 von 36 = 14 % vollständig erstattet). Dazu fehlen 5 Shopify-Abonnenten in Klaviyo
   (23 gegen 18; Haken an der Kasse landet bei Klaviyo als «NEVER_SUBSCRIBED»).
5. **Der ganze E-Mail-Kanal trägt heute ≈ 0.5 von 3.25 Netto-Bestellungen pro Woche (Willkommens-Code-Weg); die Abbruch-Rückholung trägt gemessen 0.**
   Was dieser Bericht zusätzlich holen kann: **realistisch +0.1 bis +0.3, höchstens +0.5 Bestellungen pro Woche.**
   Empfehlung: Betrieb absichern (Wächter, Filter), die Lücken schliessen, eine Entscheid-Karte; Kunden holt der Verkehr, nicht die Mail.

---

## 1. Methode und Grenzen

* Zeiten UTC, Wochen von Montag 00:00 (Europe/Zurich). «Zugestellt» = Klaviyo-Status delivered.
* Alles in Klaviyo ist ein Zeitpunkt-Stand 07.12. Eigene Prüfkörbe/Tests des Betreibers sind im Klaviyo-Strom nicht getrennt; die 12 Doppelzählungen der Woche 12.10. (13.10.) sind bekannt.
* n ist klein (18 Abonnenten, 8 echte Abbrecher in 28 Tagen). Wo 0 Ereignisse gemessen wurden, gilt die Dreier-Regel (obere 95-%-Grenze ≈ 3/n).
* `customersCount(query:…)` lieferte im Shopify-MCP für jeden Filter dieselbe Zahl (2'911) und wurde nicht verwendet; gezählt wurde über `customers(first:100, query)` mit < 100 Treffern und `hasNextPage=false`.
* Preisangaben in Klaviyo-Ereignissen sind CHF (Konto-Währung steht auf USD, Klaviyo rechnet nicht um; für die Zahlen hier ohne Folge).

---

## 2. (a) Listen, Segmente, Einwilligung, Wachstum, Quellen

### 2.1 Bestand (07.12. ca. 07:30 UTC)

| Liste / Segment | ID | Opt-in | Profile | Anmerkung |
|---|---|---|---:|---|
| Newsletter Subscribers | T2VHfu | single | **17** | alle SUBSCRIBED, alle mit Methode «API» (Klaviyo-Client-API aus dem Browser = unser Fenster); frühester Eintrag 03.09. |
| Email List | SfdmHY | double | **2** | 1 echter Abonnent (Shopify-Historical-Sync 02.07.), 1 Klaviyo-Systemprofil (unterdrückt) |
| Text Messaging List | SSeqkB | double | 0 | – |
| Preview List | WZtXCN | double | 1 | Testliste |
| Segment «Win-Back Opportunities (Shopify)» | VqjAXC | – | **0** | Auslöser des Entwurfs-Flows «At-Risk Win-Back» |
| Segment «VIP Customers (Shopify)» | WEmGcS | – | 1 | |
| Klaviyo-Formulare | – | – | **0** | `get_forms` leer: das einzige Fenster ist unser eigener Code in der Fusszeile |

Erreichbar für Kampagnen: **18** (17 + 1). In den Black-Week-Kampagnen waren es 17 Empfänger (16 + 1).

### 2.2 Wachstum

`Subscribed to List` (WL6mpS), Wochen ab Montag: 29.06. 1 · 31.08. 1 · 28.09. 3 · 19.10. 2 · 26.10. 4 · 02.11. 2 · 09.11. 3 · 16.11. 1 · 23.11. 2 · 30.11. 2 · 07.12. 0
= 21 Ereignisse seit Juni, **8 in den letzten 4 Wochen** (09.11.–06.12.), davon 2 inzwischen abgemeldet. `Subscribed to Email Marketing` (VAFww2) hat exakt dieselben Zahlen:
**kein einziger Abonnent kam über den Kassen-Haken in die Klaviyo-Liste.** Rund **2 neue Abonnenten pro Woche** bei 308–341 Sitzungen pro Woche (≈ 0.6 %).

### 2.3 Quellen und die Einwilligungs-Lücke Shopify → Klaviyo

| Gruppe | Anzahl | Beleg |
|---|---:|---|
| Klaviyo-Liste «Newsletter Subscribers» (Fenster) | 17 | alle Methode «API» |
| davon bestellten innert 6 Minuten bis 6 Stunden (mit WELCOME10) | **4** (24 %) | #1029 27.10. (4 min, CHF 81.81), #1036 05.11. (5.8 h, CHF 47.61), #1046 24.11. (1.5 min, CHF 35.71, später storniert/erstattet), #1052 30.11. (4.6 min, CHF 79.02) |
| Shopify-Kunden mit `accepts_marketing` | **23** | `customers(query:"accepts_marketing:true")` |
| davon in keiner Klaviyo-Liste | **5** | 3 Käufer mit Haken an der Kasse (SINGLE_OPT_IN: 07.09., 29.09. = #1020, 08.11. = #1038), 1 Nicht-Käufer SINGLE_OPT_IN (03.10.), 1 Nicht-Käufer (29.11.) |
| Stichprobe der Käufer #1020 und #1038 in Klaviyo | 2 von 2 | Einwilligung **NEVER_SUBSCRIBED**, in keiner Liste |

Lesart: Der Haken an der Kasse funktioniert in Shopify (3 von 44 externen Käufern = 7 %), kommt aber in Klaviyo nicht als Einwilligung an. Folge: Diese Personen bekommen keine Kampagne
und fallen aus jedem Flow-Schritt mit «nur Abonnierte» (Abbruch-Mail 2, Warenkorb-Erinnerung). Vermutete Ursache: die Shopify-Integration schreibt in die Doppel-Opt-in-Liste «Email List»
(`opt_in_process: double_opt_in`) und die Bestätigung bleibt aus; **unbelegt** (die Integrationseinstellung ist über das Konnektor-API nicht lesbar).

### 2.4 Käufer und Wiederkauf (Shopify)

* 45 Kundendatensätze mit mindestens einer Bestellung = **44 externe Käufer + der Betreiber** (6 Bestellungen). Davon **7 abonniert (16 %)**, 37 nicht.
* **Zweitkäufer: 1 von 44 (2.3 %)** (ein Datensatz mit 2 Bestellungen, angelegt 03.09.). Obere 95-%-Grenze für 1 von 44 ≈ 12 %.
* Alle 36 Bestellungen seit 08.09. sind Erstbestellungen ihres Kunden (`numberOfOrders` = 1). Es gibt **keine Stammkundschaft**, die ein Win-Back tragen würde.
* Weitere 2'866 Kundendatensätze (insgesamt 2'911) haben keine Bestellung, davon 16 mit Einwilligung (Fenster). Die übrigen rund 2'850 sind ohne Einwilligung und wurden in Schüben angelegt (12.06., 10.07., 05./06.08.): nicht anschreibbar, kein Hebel.

### 2.5 WELCOME10 (Shopify `codeDiscountNodeByCode`)

* `asyncUsageCount` **10** seit 28.05. (aktiv bis 31.12.2027, ohne Mindestwert). FREUND5 (seit 02.12.): **0** Einlösungen. COMEBACK10: 0.
* Bestellungen seit 08.09. (36, davon 5 vollständig erstattet): **8 mit WELCOME10 = 22 %** (netto 6 von 31 = 19 %). Rabatt je Netto-Bestellung ≈ CHF 5.96 (Näherung −10 % auf den Endbetrag),
  bei Ø CHF 16.24 Gewinn je Bestellung (Journal 25.11.) sind das ≈ 37 % des Durchschnittsgewinns.
* In zwei Fällen (#1036 05.11., #1046 24.11.) wurde der Code eingelöst, **während der Willkommens-Flow ausgeschaltet war**: der Code steht offenbar schon im Fenster, die Mail ist Beleg/Zweitweg.

---

## 3. (b) Flows

### 3.1 Übersicht (get_flows, get_flow mit Definition)

| Flow | ID | Status | Auslöser → Ablauf | Zielgruppe |
|---|---|---|---|---|
| Post-Purchase · Order + Review | RnTvsY | **live** | Placed Order → Bestellbestätigung (**Entwurf**, absichtlich: Shopify sendet selbst) → **28 Tage** → Bewertungsbitte (BCC Trustpilot, Smart Sending aus) | alle Käufer |
| Welcome Series | VbLQj6 | **live** | Added to List (T2VHfu) → 1 Mail «Willkommen 💛 Hier sind deine 10%» (WELCOME10) | Abonnenten |
| Abandoned Checkout · 1 Std | XEGbTB | **live** | Checkout Started → 1 h → Mail 1 (alle ausser Wegwerf-Muster) → 23 h → Mail 2 (nur Abonnierte, **ohne Code**) | alle mit E-Mail |
| Warenkorb-Erinnerung · 4 Std | T9aiM7 | **live** (26.11.) | Added to Cart → 4 h → 1 Mail; raus bei Checkout Started/Placed Order; Wiedereintritt 7 T | nur Abonnierte |
| 11 Entwürfe | – | draft | Abandoned Checkout (alt, Vse76a), Warenkorb-Dublette SqUKLJ, At-Risk Win-Back (UF8vfr), Birthday (Wvz8WW, «Unconfigured»), VIP Tier-Upgrade (Vig3U3), 5 EN/US- oder Alt-Fassungen, **«KI-Helfer · Start» (XHwUgX, angelegt 03.12. über «Klaviyo MCP Server», gehört nicht zu LuxeStyle)** | – |

### 3.2 Leistung 90 Tage (get_flow_report, Conversion = Placed Order)

| Flow / Mail | Empfänger | zugestellt | Bounces | geöffnet | Klicks | Käufe |
|---|---:|---:|---:|---:|---:|---:|
| Welcome Email #1 | 12 | 11 | 1 | 6 (55 %) | 1 | 1 (#1052, CHF 79.02) |
| Abbruch Mail 1 «nach 1 Std» (XEGbTB) | 15 | 8 | **7** | 4 (50 %) | **0** | 0 |
| Abbruch Mail 2 «nach 24 Std» (XEGbTB) | 5 | 5 | 0 | 2 (40 %) | 0 | 0 |
| Abbruch alt (Vse76a, Entwurf) | 11 | 9 | 2 | 4 | 1 | 1 (#1021, später erstattet, Kunde zahlte gerade) |
| Bewertungsbitte T+28 (RnTvsY) | 11 | 11 | 0 | 4 (36 %) | 1 | 0 |
| Warenkorb-Erinnerung (T9aiM7) | **0** | – | – | – | – | – |

Welcome: 2 Abmeldungen bei 11 zugestellten (18 %, n klein). Die einzige zugeordnete Welcome-Bestellung (#1052) fiel 4.6 Minuten nach der Anmeldung (Code im Fenster) → kein Beleg für eine durch die Mail ausgelöste Bestellung.

### 3.3 Ausfall der Flows (neu, belegt)

`get_events` Received Email (UMiykZ) ab 25.10., vollständig (`next=null`):

* **Welcome:** Sendungen 26.10., 27.10., 30.10., 01.11. — dann **keine bis 30.11. 22:57**. Anmeldungen in der Lücke: 05.11., 08.11., 10.11. (2), 11.11., 17.11., 24.11. = **7 ohne Willkommensmail**.
* **Bewertungsbitte:** letzte Sendung 02.11. 20:00 (damals noch «Review Request T+10d», Betreff mit **unaufgelöstem** `{{ event.first_item_name }}` in 4 von 4 Mails), seither **0**.
  Bestellungen #1029–#1045 (27.10.–24.11., bis zu 17 Stück) bekamen keine Bitte. Der Flow wurde am 24.11. 22:51 UTC neu live gesetzt (Journal 24.11. «Welcome + Bewertungs-Bitte wieder live»),
  Wartezeit jetzt 28 Tage → die erste Bitte geht um den **23./24.12.** raus (#1047 vom 25.11., erstattet, und #1048 vom 26.11. + 28 T).
* **Kein Filter gegen Erstattete:** `profile_filter` des Flows ist `null`; 5 von 36 Bestellungen seit 08.09. sind vollständig erstattet (14 %), eine weitere teilweise. Diese Kunden bekämen nach 28 Tagen «Wie gefällt dir deine Bestellung?» samt Trustpilot-Einladung.
* Wer sie am 02.–05.11. ausgeschaltet hat, ist **nicht belegt**. Gesichert ist: kein Wächter hat es in 3 Wochen gemeldet (`klaviyo_flow_pruefen.py` prüft nur den Abbruch-Flow).

### 3.4 Texte (Du-Form, de-CH, Knappheit)

| Mail | Befund |
|---|---|
| Welcome (VZnxDz, 29.11.) | Du-Form, «ss», kein Termin, «Gratisversand ab CHF 50 nach Rabatt (Schweiz)» stimmt mit dem Tarif. Nur eine Schaltfläche (Neuheiten). Vorschautext leer. Betreff «10%» ohne Leerzeichen. Unbedenklich. |
| Abbruch Mail 1 (RfQt4V, 27.11.) | Du-Form, «abschliessen», keine Knappheit, Vorschautext vorhanden, Bilder und Schaltfläche aus dem Ereignis. **Schaltfläche geprüft: das Ereignis trägt `checkout_url` (Wiederherstellungslink) und `line_items[].product.images`** (Ereignis 05.12.) → die Schaltfläche führt nicht auf die Startseite zurück. |
| Abbruch Mail 2 (RNefka, 10.11.) | ohne Code und ohne «nur für kurze Zeit»; nur an Abonnierte. Interner Nachrichtenname trägt noch «-10%» (kosmetisch). |
| Warenkorb-Erinnerung (W6Z3bs) | Du-Form, «Gratis-Versand … ab CHF 50 nach Rabatt», «Rückgabe innerhalb von 30 Tagen nach Erhalt», keine Knappheit. |
| Bewertungsbitte (V4KY2g) | Vorlagenname «nach 7 Tagen», Flow 28 Tage (nur Namen). Betreff jetzt ohne Platzhalter. Rabattfrei (Regel: nie Code an Bewertung koppeln). |

Kein Text enthält Mess-/Heilversprechen. Die Regeldatei `klaviyo_flow_regel.json` (verbotene Sätze, Wartezeit ≥ 30 min) gilt nur für den Abbruch-Flow.

### 3.5 Zustellbarkeit

`Bounced Email` (YvpPUe): 10 harte Bounces Okt./Nov. (8 Protonmail = Bot-Kassen, 1 Gmail, 1 Mail.com), **0 im Dezember**; Mail 1 seit 02.12.: 3 zugestellt, 0 Bounces.
Wegwerf-Filter laut Stand-Datei seit 02.12. (das Flow-Feld «updated» zeigt 09.11., weil Aktionsänderungen es nicht berühren). Eigene Sendedomain send.luxestyle.ch seit 27.11. aktiv.
Black-Week-Mails: 34 von 34 zugestellt, 0 Bounces. `Skipped Send` und `Dropped Email`: seit August 0. **Zustellbarkeit ist kein Problem mehr.**

---

## 4. (c) Ereignisse: kommen sie korrekt an?

| Ereignis (Metrik) | Wochen 09.11. / 16.11. / 23.11. / 30.11. | Urteil |
|---|---|---|
| Checkout Started (XhnJPv) | 4 / 7 / 7 / 10 = **28** Profile | kommt an, **nur mit E-Mail** |
| Placed Order (W7XTVD) | 2 / 3 / 5 / 5 = **15** | = Shopify (#1040–#1054 = 15) → **Join vollständig** |
| Added to Cart (TFy7Yn) | 2 / 1 / 0 / 2 = **5** (3 Profile) | Klaviyo sieht ≈ 7 % der Warenkörbe (ShopifyQL 28 T: 67) |
| Viewed Product (W3kDAf) | **0** seit Mai (jeden Monat 0) | Onsite-Skript liefert nichts → Browse-Abbruch unmöglich |
| Active on Site (SsuSzh) | **0** seit Mai | dito |
| Viewed Collection (YbrVa6) | 2 / 2 / 0 / 1 = 5 | nur identifizierte Besucher |
| Fulfilled Order (RU76i4) | 6 / 3 / 4 / 4 | kommt an |
| Delivered Shipment (SpNQux) | 1 Ereignis seit 16.11. | Zustell-Auslöser praktisch unbrauchbar |

Klaviyo «Checkout Started» 12.10.–06.12.: 53 Profile, 30 Bestellungen → **57 %** der Kassen mit E-Mail enden im Kauf (Schwesterbericht: 45–53 % im Fenster 28 T).

### 4.1 Die Frage «8 von 15 = 53 %: warum fehlt der Rest?»

* 15 = ChatGPT-Kassen, **die schon eine E-Mail hatten** (04.10.–03.12.); 8 davon kauften. Das ist eine **Kaufquote**, keine Join-Quote (`CHATGPT-KANAL.md`, Tabelle «Kassen mit E-Mail»).
* Der Join Kasse → Bestellung ist vollständig: alle 30 Bestellungen haben eine Kasse in Klaviyo; im Fenster 09.11.–06.12. stimmen die Zahlen exakt (15 = 15).
* Die 7 Nicht-Käufer mit E-Mail sind echte Abbrecher (CHF 19.90–255.20); Mail 1 ging an alle 7 echten seit 09.11. (Sendungen 10.11., 14.11., 18.11., 26.11., 02.12., 03.12., 05.12.), **0 Klicks, 0 Käufe**.
* Das Fehlende sind Kassenbesuche **ohne E-Mail**: ShopifyQL zählt «Kasse erreicht» ab dem Laden der Seite, Klaviyo «Checkout Started» erst mit der Adresse. 28 Klaviyo-Kassen (≈ 24 Online-Shop) gegen 36 ShopifyQL-Sitzungen
  in 28 Tagen → ein Drittel bis gut die Hälfte tippt nie eine Adresse (Schwesterbericht 1.2). Diese Verluste kann keine Mail erreichen.

---

## 5. (d) Kampagnen der letzten 90 Tage

| Kampagne | Versand | Empfänger | zugestellt | geöffnet | Klicks | Käufe | Abmeldungen |
|---|---|---:|---:|---:|---:|---:|---:|
| Black Friday 2026 · 15 % ab CHF 80 | 27.11. 06:00 UTC | 17 | 17 | 6 (35 %) | **0** | 0 | 0 |
| Black Week Endspurt + Geschenkkarte | 29.11. 17:00 UTC | 17 | 17 | 6 (35 %) | **0** | 0 | 0 |

Zusätzlich 4 Entwürfe vom Mai/Juni (48h Flash-Sale, Vatertag, Summer-Push, Sommer 2026 + WELCOME10), nie gesendet, veraltet.
Gemessen über alle zugestellten Verkaufsmails 90 Tage (Welcome 11, Abbruch 13, Kampagnen 34 = 58): **1 zugeordneter Kauf (#1052, CHF 79.02)**, und der fiel in die Minute der Anmeldung → **CHF 1.36 Umsatz je zugestellter Mail, ohne belegte Ursächlichkeit.**
E-Mail-Sitzungen: 0 (kein Klick, damit keine `utm_source=Klaviyo`-Sitzung).

---

## 6. (e) Was ist sofort einschaltbar, was ist Kundenmail?

| Kandidat | Stand | Einschalten? | Kundenmail? | Grund |
|---|---|---|---|---|
| Win-Back (UF8vfr, 15 %) | Entwurf | **nein** | ja | Segment 0 Profile; 0 Stammkunden; 15 % auf Ø CHF 37.33 = CHF 5.60 ≙ gut ein Drittel des Gewinns je Bestellung (CHF 16.24) |
| Birthday (Wvz8WW) | Entwurf, nicht konfiguriert | nein | ja | keine Geburtstagsdaten |
| VIP Tier-Upgrade (Vig3U3) | Entwurf | nein | ja | 1 Profil |
| EN/US-Fassungen (5) | Entwurf | nein | ja | Shop liefert nur CH/LI, Text de-CH |
| Bestellbestätigung in RnTvsY | Entwurf | **nein** | – | Shopify sendet sie; doppelt wäre ein Fehler |
| KI-Helfer · Start (XHwUgX) | Entwurf, fremdes Projekt | **nie** | – | würde Fremdtext an LuxeStyle-Profile senden; archivieren |
| Nachhol-Bewertungsbitte | Vorlage vorhanden (V4KY2g) | nur nach Betreiber-Wort | **ja** | siehe email-3 |
| Nachhol-Willkommen (5 Abonnenten ohne Mail) | Vorlage vorhanden (VZnxDz) | nur nach Betreiber-Wort | **ja** | siehe email-3 |
| Valentinstag-Mail an 18 (Termin 28.12.) | nicht angelegt | nur nach Betreiber-Wort | **ja** | Obergrenze ≈ 1.6 Käufe je Kampagne, gemessen 0 von 34 |

**Entscheid-Karte (ein Wort):** «Nachholen ja» oder «Nachholen nein» (email-3). Ohne Wort sendet die Sitzung nichts.

### 6.1 Entwurfstexte (nicht gesendet, nicht angelegt)

**Nachhol-Bewertungsbitte** (rabattfrei, an die 12 Käufer #1029–#1041 (ohne #1033), vorher Postfach/Bestellnotizen auf offene Reklamationen prüfen, BCC wie im Flow):
> Betreff: Wie gefällt dir deine Bestellung?
> Hallo{% if first_name %} {{ first_name }}{% endif %}, deine Bestellung bei LuxeStyle ist hoffentlich angekommen. Eine ehrliche Bewertung hilft anderen beim Einkaufen, egal ob gut oder kritisch. Es dauert eine Minute: [Bewertung schreiben]. Hat etwas nicht gepasst? Antworte einfach auf diese Mail, wir kümmern uns darum.

**Nachhol-Willkommen** (an die 5 Abonnenten ohne Mail, einmalig; Code steht im Fenster, die Mail liefert ihn nach):
> Betreff: Dein Willkommensgeschenk bei LuxeStyle
> Schön, dass du dabei bist. Als Dankeschön für deine Anmeldung gilt für dich WELCOME10: 10 % auf deine erste Bestellung, ohne Mindestbestellwert. Gratisversand ab CHF 50 nach Rabatt. [Neuheiten ansehen]

Beide ohne Frist, ohne «nur», ohne Heil- oder Messversprechen.

---

## 7. Rechnung (alles aus gemessenen Zahlen)

Basis: **13 Netto-Bestellungen in 28 Tagen (09.11.–06.12.) = 3.25 pro Woche**, Σ CHF 485.24 netto, Ø CHF 37.33; 308–341 Sitzungen pro Woche.

| Hebel | Rechenweg | gemessen | Obergrenze (95 %) | Bestellungen/Woche |
|---|---|---|---|---|
| Abbruch-Rückholung (läuft, XEGbTB) | 8 echte Abbrecher mit E-Mail in 28 T = **2.0/Woche** × Rückholquote × Ø Korb CHF 45.37 (Median 31.90) | Quote 0 von 8 | 3/8 = 37.5 % | **0 / ≤ 0.75** (≤ CHF 34 Umsatz) |
| Abbruch bei +5 Punkten Quote (hypothetisch) | 2.0 × 0.05 | – | – | 0.10 (CHF 4.5) |
| Willkommens-Code-Weg (läuft) | 4 Code-Bestellungen nach Anmeldung in 5.9 Wochen (27.10.–07.12. = 41 Tage) | 0.68/Woche brutto, 0.51 netto (ohne #1046) | – | **≈ 0.5** (CHF 208 netto ≙ 36/Woche) |
| Kampagne an 18 | 18 × Quote | 0 von 34 | 3/34 = 8.8 % | 0 / ≤ 1.6 **je Kampagne** |
| Wiederkauf (Post-Purchase/Win-Back) | 44 externe Käufer × Zweitkaufquote | 1 von 44 = 2.3 % | 12 % | ≈ 0.02 gemessen; Win-Back-Basis 0 |
| Nachholen (Bewertung 12, Code 5) | 12 × 1/11 (Klick je zugestellte Bitte, gemessen 1 von 11) | ≈ 1.1 Klicks/Bewertungen | – | ≤ 0.1 |
| Einwilligung schliessen (+5 Abonnenten) | 5 × Kampagnenquote | 0 | 8.8 % | ≈ 0 (nur Basis +28 %) |

**Lesart:** Der Code-Weg (≈ 0.5/Woche) steckt schon in den 3.25 Bestellungen. Die Abbruch-Rückholung trägt gemessen 0; ihre Obergrenze 0.75 ist die Messunsicherheit der laufenden Mail, kein neuer Hebel.
Neu aus diesem Bericht: Nachholen ≤ 0.1, Einwilligungs-Brücke ≈ 0, Wächter/Filter ≤ 0.1, +5 Punkte Abbruch-Quote 0.1 → **realistisch +0.1 bis +0.3, höchstens +0.5 Bestellungen pro Woche**
(≈ CHF 4–19 Umsatz, CHF 2–8 Gewinn bei Ø CHF 16.24). Ein zusätzlicher Abonnent bringt gemessen keinen Kauf ausser über den Code im selben Besuch; E-Mail-Sitzungen gab es 0.

---

## 8. Massnahmen

### email-1 · Klaviyo-Puls: ein Wächter für alle vier Flows + Erstattete aus der Bewertungsbitte (Sitzung, 2 h)

* **Warum:** Welcome 27 Tage und Bewertungsbitte 35 Tage still, niemand sah es (Abschnitt 3.3). Der vorhandene Prüfer deckt nur den Abbruch-Flow ab.
  Zusätzlich hat der Bewertungs-Flow keinen Filter gegen Erstattete/Stornierte (5 von 36 Bestellungen = 14 %).
* **Filter (Klaviyo-Schreiben, nur Ausschluss, kein Versand):** in RnTvsY Profilfilter «Refunded Order (VuWRj2) = 0 und Cancelled Order (XUpMs8) = 0 seit Flow-Start». Vorher `get_flow(definition)` sichern
  (`dropship/verkauf-2511/klaviyo-xegbtb-vorher.json` als Muster), danach zurücklesen. Rückweg `profile_filter = null`. Betreiber-Wort nicht nötig, weil keine Mail entsteht; Meldung im Journal.
* **Was:** `automation/klaviyo_flow_pruefen.py` und `dropship/_klaviyo_flow_stand.json` erweitern, **nicht neu bauen**. Die Shell hat keinen Klaviyo-Schlüssel; eine Sitzung mit Konnektor misst und schreibt den Stand (ohne Personendaten), der Aufseher liest ihn.
  Geprüft werden: (1) Status der 4 Live-Flows = live; (2) jede `Subscribed to List` der letzten 48 h hat innert 15 min ein `Received Email` des Welcome-Flows; (3) für jede Bestellung, die älter als die Wartezeit des Flows ist, gibt es eine Bewertungsbitte (Ausnahme: erstattet/storniert);
  (4) genau 1 live-Flow je Auslöser, Stand ≤ 7 T; (5) 0 fremde Entwürfe mit Auslöser auf LuxeStyle-Metriken (XHwUgX). Ampelzeile «KLAVIYO-PULS».
* **Test:** Selbsttest mit Köder-Stand (Welcome-Lücke, Review-Lücke, Draft-Status) muss je ein ⚠️ liefern; Mutanten wie bei den anderen Wächtern.
* **Wirkung:** Versicherung; auf Käufe nicht messbar (2 von 2 Abonnenten im Ausfall kauften trotzdem). ≈ 0–0.1 Bestellungen/Woche.
* **Termin:** erste Sendung der Bewertungsbitte T+28 um den **23./24.12.** per Wächter prüfen (Erinnerung setzen).

### email-2 · Einwilligung Shopify → Klaviyo schliessen (Betreiber 10 min, Sitzung 0.5 h)

* **Warum:** 23 Shopify-Abonnenten, 18 in Klaviyo; 2 von 2 geprüften Kassen-Haken stehen bei Klaviyo als NEVER_SUBSCRIBED.
* **Betreiber:** Klaviyo → Einstellungen → Integrationen → Shopify → Einstellungen (Zahnrad): die Liste für Anmeldungen an der Kasse auf **«Newsletter Subscribers» (Single Opt-in)** stellen statt «Email List» (Double Opt-in). Wortlaut der Menüpunkte kann abweichen; Hilfe-Suche «Shopify consent sync».
  Prüfweg: nach der nächsten Bestellung mit Haken zeigt Klaviyo beim Profil «Subscribed».
* **Sitzung:** die 5 Altfälle erst nach dem Wort aus email-3 nachtragen (das Hinzufügen löst den Willkommens-Flow aus = Kundenmail).
* **Wirkung:** Basis 18 → 23 (+28 %), danach ≈ +0.2 Abonnenten/Woche (3 Haken in 44 Käufern × 3.25 Bestellungen/Woche); Bestellungen ≈ 0 messbar.

### email-3 · Entscheid-Karte «Nachholen» (Kundenmail, Betreiber-Wort)

* **Inhalt:** (a) Bewertungsbitte an die Käufer #1029–#1041 (27.10.–11.11., mindestens 26 Tage alt; **ohne #1033** wegen offener Rückfrage, ohne Erstattete) jetzt, an #1043–#1045 (19.–24.11.) am 15.12.–22.12. (Kohorte B; #1042 teilweise erstattet, ausnehmen);
  (b) einmalige Willkommens-Mail an die 5 Abonnenten ohne Mail (Entwurfstexte Abschnitt 6.1).
* **Wirkung:** 12 × 1/11 ≈ 1.1 Klicks bzw. Bewertungen (4 von 29 meistbesuchten Produktseiten haben heute eine); Bestellungen ≤ 0.1/Woche. Kosten: 0. Risiko: Abmeldungen (gemessen 0 von 34 Kampagnen-Mails, 2 von 11 Welcome-Mails).
* **Nicht rückholbar** (Mail ist gesendet). Vorher: Postfach und Bestellnotizen auf offene Reklamationen lesen; Smart Sending und Trustpilot-BCC wie im Flow.
* **Karte:** «Nachholen ja» oder «Nachholen nein».

### email-4 · Messzeile «CODE-WEG»: Anmeldung → Bestellung, statt Bauchgefühl (Sitzung, 1 h)

* **Warum:** Der Willkommens-Code ist der einzige E-Mail-Weg mit Bestellungen (4 von 26; 22 % Code-Anteil). Jede Änderung am Fenster (Zeitpunkt, Seiten, Text) lässt sich bei 2 Anmeldungen pro Woche nur mit einer Zählung beurteilen, nicht mit einem A/B-Test.
* **Was:** wöchentlich aus Klaviyo (`Subscribed to List`) und Shopify (`orders` mit `discountCodes`): Anmeldungen, davon Bestellung ≤ 24 h, Einlösungen WELCOME10, Rabatt in CHF. Ein Satz in der Ampel.
* **Wirkung:** keine direkte; verhindert, dass jemand das Fenster «verbessert» und den einzigen laufenden Weg bricht. Entscheidungsregel: nur Änderungen mit ≥ +2 Anmeldungen/Woche über 2 Wochen weiterverfolgen.

---

## 9. Verworfen und warum

| Idee | Grund (gemessen) |
|---|---|
| Browse-Abbruch-Flow | `Viewed Product` = 0 Ereignisse seit Mai; Onsite-Skript einbinden kostet Ladezeit (Titelbild-Ziel PC-LCP ≈ 2 s) für ≈ 0 Besucher |
| Warenkorb-Erinnerung 4 h ausbauen | 0 Empfänger in 12 Tagen; Klaviyo sieht 5 von 67 Warenkörben; nur Abonnierte → ≤ 0.05/Woche (Dublette SqUKLJ archivieren) |
| Win-Back 15 % einschalten | Segment 0 Profile; 15 % ≙ gut ein Drittel des Gewinns je Bestellung (CHF 5.60 von 16.24); 1 Zweitkäufer in 44 |
| Birthday / VIP | keine Daten / 1 Profil |
| Abbruch-Mail 2 mit Code oder Gratisversand für Nicht-Abonnenten | 5 Mail-2-Empfänger, 0 Klicks; bei 2 Abbrechern/Woche nicht messbar; Code-Regel und falsche Verknappung (10.10.) |
| Abbruch-Mail 3 | Mail-1-Klicks 0 von 8 zugestellten; 2 Abbrecher pro Woche |
| Persönliche Nachfrage bei Körben ≥ CHF 75 | n = 2 in 28 Tagen (55 % des Warenwerts), Mail 1 lädt schon zur Antwort ein; kein Beleg |
| Willkommens-Serie auf 3 Mails | 2 Anmeldungen/Woche; Welcome-Mail 1 war für 2 von 2 Käufern im Ausfall nicht nötig; 2 Abmeldungen bei 11 |
| Popup auf Produktseiten/Warenkorb zeigen oder Code-Hinweis im Warenkorb | Code kostet 37 % des Gewinns je Bestellung; Mehrkäufe nicht belegt (Käufer, die ohnehin an der Kasse stehen); Clarity-Befund 05.10. (Fenster verdeckte «In den Warenkorb») |
| Freunde-Mail im Post-Purchase-Flow | FREUND5 0 Einlösungen seit 02.12.; Regel «nie in derselben Mail wie die Bewertungsbitte»; erst nach Nachmessung 09.12. neu bewerten |
| Kunden-Audiences (Meta/Google) aus der Liste | 18 Profile; Meta braucht 100, Google 1'000 |
| SMS/WhatsApp | Liste 0; kein Bedarf belegt |
| Shopify-eigene Abbruch-Mail zusätzlich aktivieren | Doppelversand (Schwesterbericht trichter-2 prüft den Ist-Zustand, Betreiber) |

---

## 10. Befehle und Rezepte (Konnektor, nur lesen)

* Listen/Segmente: `get_lists`, `get_list(id, additional_fields_list=["profile_count"])`, `get_segment(id, additional_fields_segment=["profile_count"])`, `get_forms`.
* Abonnenten ohne Adressen: `get_profiles_for_list(id, additional_fields_profile=["subscriptions"], fields_profile=["created","joined_group_at","subscriptions.email.marketing.consent","…method","…method_detail"], sort="-joined_group_at")`.
* Flows: `get_flows(fields_flow=[…])`, `get_flow(id, additional_fields_flow=["definition"])` (ohne `fields_flow_action`, sonst 400 bei Zeit-Verzögerungen), `get_flow_report(conversion_metric_id="W7XTVD", timeframe last_90_days, group_by flow_id/flow_message_id)`.
* Wochenzähler: `query_metric_aggregates` mit `interval=week`, `timezone=Europe/Zurich`, Metriken XhnJPv, W7XTVD, TFy7Yn, W3kDAf, WL6mpS, VAFww2, UMiykZ (`by=["$flow"]`), YvpPUe (`by=["Bounce Type","Inbox Provider"]`).
* Ausfall: `get_events(metric_id UMiykZ, datetime ≥ 2026-10-25, sort -datetime)` mit `Subject`, `$flow`.
* Shopify: `customers(first:100, query:"orders_count:>0")` mit `numberOfOrders`, `defaultEmailAddress{marketingState marketingOptInLevel}` (nicht `emailMarketingConsent`: in 2026-10 veraltet);
  `customers(query:"accepts_marketing:true")`; `orders(query:"created_at:>=2026-09-08")` mit `discountCodes`, `displayFinancialStatus`, `totalRefundedSet`; `codeDiscountNodeByCode(code)` → `asyncUsageCount`.
* Rechenskript: `…/scratchpad/rechnen.py` (Sitzungs-Ordner, nicht im Repo; Eingaben = die 36 Bestellungen ohne Personendaten).

## 11. Messtermine

* 09.12. FREUND5/Freunde-Aktion (vorhanden), dann entscheiden, ob der Post-Purchase-Flow eine Freunde-Mail braucht.
* 15.12.–22.12. Kohorte B der Nachhol-Bewertungsbitte (nach Karte email-3); 23./24.12. ersten regulären Bewertungsbitten T+28 (Wächter email-1 muss sie sehen).
* 18.12. Klaviyo-Join wiederholen (Erinnerung vorhanden): dabei Einwilligung Shopify/Klaviyo (23/18) und Code-Weg mitmessen.
* 31.12. Abbruch-Flow bewerten: bis dahin ≈ 8 echte Abbrecher mehr; selbst 0 von 16 trennt «0» nicht von «ein Viertel» (Dreier-Regel 3/16 = 19 %).
