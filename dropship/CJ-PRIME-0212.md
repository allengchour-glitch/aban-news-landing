# CJ Prime ausnutzen — Stand 02.12.2026 (Betreiber: «cj prime ausnutzen»)

Quellen: eigene Messung am Konto (02.12. ~19:10 UTC), CJ-Seiten `cjdropshipping.com/prime`, `developers.cjdropshipping.cn/en/api/start/limit.html`
und `…/api2/standard/points.html`, CJ-API-Doku Produkt §5 «Sourcing». Marke: **GEMESSEN** = selbst am Konto gelaufen, **DOKU** = CJ-Seite.

## 1. Welche Stufe hat das Konto? — GEMESSEN: Prime-Stufe (4 Anfragen/s)
- Salventest gegen `setting/get` (kostet keine Punkte): 3 gleichzeitige Aufrufe → 3 ok · 5 → 4 ok, 1× HTTP 429/1600200 · 8 → 4 ok, 4× 429.
  Das ist exakt CJs Staffel (DOKU): Free/Verkaufsstufe 0–1 = 1/s · Plus/Stufe 2 = 2/s · **Prime/Stufe 3 = 4/s** · Advanced/Stufe 4–5 = 6/s.
  Ob durch das Prime-Abo oder die Verkaufsstufe 3, ist von hier nicht trennbar; für uns gleichwertig.
- `setting/get`: `qpsLimit` 100 (Platzhalter), alle 90 Endpunkt-Kontingente −1 (unbegrenzt), `root` GENERAL. Keine Stufenangabe im Konto-Objekt.
- Unser Takt (`cj_takt.py`): 1.8 s Start-Abstand (0.55/s) und 180 s je Maschine für nicht dringende Aufrufe. **Das Tempo war nie der Engpass** — 4/s liegen ungenutzt.

## 2. Der echte Engpass sind Punkte, und Prime bringt keine
- DOKU: **Total = 50'000 Basis + 100 × MAX(Bestellsummen der letzten 3 Monate)**; Nachfüllung = Total/1440 je Minute; mehr Punkte «nur über mehr CJ-Umsatz».
  Die Prime-Seite nennt keine Punkte (Leistungen: Coupons, VIP-/empfohlene Produkte, Sourcing, Kurse, Support).
- GEMESSEN 19:13 UTC (`pointsInfo` jeder Antwort, auch bei kostenlosen Aufrufen): **total 93'861, usedToday 168'800, remaining 6** (später 71).
  93'861 = 50'000 + 43'861 → MAX-Bestellsumme heute **$438.61**. Am 24.11. stand die Zahl bei ≈ 149k (CLAUDE.md) — sie **fällt**, weil grosse Zahlungen aus dem 3-Monats-Fenster laufen.
- Der Topf startet am Tag voll und füllt mit ≈ 65 Punkten/min nach: 93'861 + 93'861 × 1153/1440 = 169'011 ≈ usedToday + remaining (168'806–168'871). **Tagesverbrauch also ≈ 2 × Total (≈ 187k), und er ist leer.**
  Das ist auch der Grund, warum `remaining` mal «kein Tagesbudget» wirkte (Fehllesung vom 05.10.).
- Punktepreise (DOKU): `product/list`, `listV2` **50** · `product/query`, `variant/query`, `variant/queryByVid`, `stock/*`, `logistic/freightCalculate`, `getAvailableLogistics` **10** · `queryProductsByImage` **1000** · `apiCallLog/queryPage` 20.
  **Gratis (0):** `product/sourcing/*`, `shopping/order/create*/list/getOrderDetail`, `logistic/getTrackInfo`, `setting/get`, `product/productComments`, `shopping/pay/getBalance`, `disputes/*` (ausser uploadFile).
- Folge: Wer Punkte sparen will, ersetzt 10-/50-Punkte-Aufrufe durch gratis Wege — und ordnet den Rest nach Kundennutzen (Bestellung, Fracht vor Zahlung, Lagerstand der verkauften Ware) vor Import/Kosten-Backfill. Ergebnis des Spähtrupps «cj-punkte»: siehe Journal 02.12.

## 3. Was Prime kann (DOKU `cjdropshipping.com/prime`) und wie wir es nutzen
| Leistung | Prime ($19.99/Mt) | Nutzen für uns | Weg |
|---|---|---|---|
| $3-Coupon ab $10 Bestellwert | ×5 | **$3 = 12–20 % einer typischen CJ-Rechnung ($15–25), ≈ +CHF 2.40 Marge je Bestellung**; 5 → ≈ $15/Mt | Beim Bezahlen im CJ-Fenster anwenden (Betreiber-Klick, die Zahlungs-API fassen wir nie an). Ob CJ den Coupon von selbst nimmt, ist unbelegt → bei der nächsten Zahlung auf «Coupon» achten |
| Zusatz-Sourcing je Tag | +20 (zusammen 25) | Sourcing = CJ sucht ein Produkt bei 1688/Taobao/AliExpress und ordnet es dem Konto zu | API `POST /product/sourcing/create` {productName, productImage ≤ 200 Zeichen, productUrl, remark, price, acceptSimilar 0/1}, Abfrage `GET /product/sourcing/queryList?sourceIds=…` (bis 100), **0 Punkte**. Noch nicht eingebaut — braucht Kandidaten mit Bild (Hype-Lücken «Bestand 0», verlorene Nachfrage-Seiten) |
| VIP-Produkte | 10 | Exklusivware «von CJs Premium-Lieferanten» | **Nicht per API** — nur auf der CJ-Website (Prime-Seite) sichtbar → Betreiber-Screenshot nötig |
| Empfohlene Produkte («grosse Marktchance») | 15 | Kandidaten für Hype-Reihe | Nur Website. In den Produktdaten stehen `setRecommendedTime` und `zoneRecommendList`; `product/listV2` kennt `productFlag` 0 = Trending, `zonePlatform` (shopify, tiktok …), `addMarkStatus` = Gratisversand — **im Code ungenutzt** |
| Kurse (CJ Academy) −50 % | ≤ $30 | keiner | — |
| Mitarbeiterkonten, Store-Autorisierung, 24/7 Support (KI + Mensch), Qualitätsprüfung, Bestellüberwachung | ja (Free: teils ohne Mensch) | Support-Chat kann die hängenden Tickets T202611280705577051 / T202611271548558321 schliessen (Erinnerungsmails kommen weiter) | Betreiber im CJ-Portal |

## 4. Lohnt sich Prime? (Rechnung, 02.12.)
- Fee $19.99/Mt. Greifbarer Gegenwert: 5 Coupons = $15 (nur wenn angewendet). Netto ≈ −$5/Mt, solange VIP-/empfohlene Produkte und Sourcing nichts bringen.
  Plus ($15.99): 2 Coupons = $6 → ≈ −$10; Advanced ($59.99): 10 Coupons = $30 → −$30; Free: $0.
- **Empfehlung:** Prime nur behalten, wenn mindestens eines davon in 30 Tagen belegt wird: (a) alle 5 Coupons genutzt, (b) ≥ 1 VIP-/empfohlenes Produkt mit Verkauf, (c) ≥ 1 gelungene Sourcing-Anfrage als Verkaufsprodukt. Sonst auf Free zurück (das Tempo 4/s nutzen wir nicht). Entscheid des Betreibers.
- Punkte erhöhen **nur** mehr CJ-Umsatz (Bestellsumme): kein Abo-Effekt.

## 5. Offen / nächste Schritte
1. Betreiber: bei der nächsten Zahlung prüfen, ob der $3-Coupon angeboten/angewendet wird; Screenshot der Prime-Seite «VIP-Produkte» und «Empfohlene Produkte» (und «Meine Coupons»).
2. Sitzung: Sourcing-Werkzeug (Tageslimit 20, Ledger, Abfrage) erst bauen, wenn Kandidaten mit Bild und Nachfragebeleg vorliegen (Spähtrupps «produkte», «suche»).
3. Sitzung: Punkte-Reserve und Prioritätsregel nach Ergebnis des Spähtrupps «cj-punkte» (Aufgabe #42).
