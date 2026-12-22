# CJ-Autozahlung (22.12.2026)

Betreiber 22.12.2026: «auto paid machen habe jetzt geld drauf +kk». `automation/cj_autozahlung.py` bezahlt CJ-Aufträge aus dem CJ-Guthaben. Nur `SCHARF=1` zahlt, sonst Trockenlauf.

## Wann bezahlt wird (alles muss stimmen)
- `LX<Nummer>`, Status CREATED/IN_CART/UNPAID, genau ein lebender Auftrag, nicht geteilt, kein bepreister Zwilling `#<Nummer>`, nicht in `_cj_nicht_bezahlen.txt`, mindestens 5 min alt.
- Shopify `#<Nummer>`: PAID, nichts erstattet, nicht storniert, unerfüllt, Risiko nicht HIGH (PENDING wartet), Land CH/LI (EU nur mit Freigabe der Engine), Land bei CJ gleich.
- CJ-Artikel (vid) und Mengen = Shopify-Bestellung (Zuordnung der Engine), keine Mischbestellung, kein Sandbox-Auftrag, keine Personalisierung (Kundeneingabe, Sperr-Tag, Titel). Die Engine selbst hat keine Personalisierungs-Sperre; sie steckt deshalb hier.
- Betrag aus der CJ-Zahlung = Auftragsbetrag auf 0.01, **keine Betragsgrenze mehr** (Betreiber 22.12.: «du kannst alles abbuchen»; Notbremse USD 5000 je Auftrag/Tag gegen kaputte Zahlen), Guthaben reicht, Marge nicht negativ.
- Von CJ abgefangen (interceptOrders, result ≠ 0): nie akzeptiert, nur gemeldet.

Alles andere zahlt der Betreiber: `cj_zahlung_offen.py` schickt die Erinnerung mit dem Grund. Innerhalb der Grenzen heisst es 60 min lang «wird automatisch bezahlt».

## Nie doppelt
flock je Rechner; Ledger `dropship/_cj_autozahlung.tsv` mit «zahle» VOR dem Zahl-Aufruf; ein Aufruf je Lauf; danach zählt nur der gelesene Status. Bleibt er UNPAID, folgt höchstens ein zweiter Versuch mit derselben payId in einem späteren Lauf, und nur ohne vorheriges «code 200».
Vor JEDEM Zahlen werden CJ-Buchungsliste, Shopify-Stand (erstattet/storniert) und CJ-Status frisch gelesen. Die Buchungsliste schützt auch, wenn ein Neustart ein altes Ledger zurückbringt.
Gab es einen Zahlversuch oder ist die Bestellung erstattet/storniert, kommt statt des Zahllinks «⛔ NICHT bezahlen · zuerst prüfen».
Es zahlt nur die Cloud-Sitzung (`CLAUDE_CODE_REMOTE=true`) auf dem Zweig `claude/luxestyle-status-tztnn1`; **bei neuem Sitzungszweig `ZWEIG` in `cj_autozahlung.py` anpassen**, sonst wird nur gemeldet: Sperre und frisches Ledger gibt es nur je Rechner, und der Server legt seit 24.10. nichts mehr an. Server (`ubuntu-4gb-*`), GitHub Actions und `CJ_AUTOZAHLUNG=0` melden nur.
`cj_fulfill_engine.py` hatte noch einen eigenen, ungesicherten Zahlzweig (payBalance, sobald Guthaben reicht); er ist entfernt.

## Takt
`cj_fulfill_runner.sh` alle 5 min (anlegen → bezahlen → erfüllen), zweites Netz `engine_keepalive.sh` (~20 min), beide vor `cj_zahlung_offen.py`.

## Not-Aus und Rückweg
- **Sofort aus:** Datei `dropship/_cj_autozahlung_aus.txt` anlegen (Inhalt egal). Wieder an: löschen.
- Schalter `dropship/_cj_autozahlung.json`: `aktiv:false`, oder Grenzen senken. Anheben geht nur im Code (`DECKEL_*`). Fehlt sie oder ist sie kaputt: es wird nichts bezahlt. Ebenso, wenn die Sperrliste `_cj_nicht_bezahlen.txt` fehlt.
- Ganz zurück: den Aufruf in `cj_fulfill_runner.sh` und `engine_keepalive.sh` entfernen. Texte fallen von selbst auf «bitte bezahlen» zurück.

## Gemessen: warum getBalance nach LX1069 gleich blieb
`getBalance.amount` (2'290.70) zählt den CJ-Bonus nicht mit. LX1069 (15.03) wurde aus dem Bonus von USD 40 bezahlt: `noWithdrawalAmount` steht auf 24.97, `billingHistory` zeigt 07:20:05 UTC «Order Payment · Balance · -$15.03 · Success», Stand danach 2'315.67 = 2'290.70 + 24.97. Keine Verzögerung, keine Kreditkarte.
Ausserdem: in der Liste ist `cjOrderId` die SD-Nummer, im Detail heisst sie `cjOrderCode`; `cjOrderId` im Detail ist die Zahlungsnummer `CJ…` (= shipmentsId).

## Prüfen
`--selbsttest` (hermetisch), `--mutation`, `--probe LX1069` (nur lesen, keine Kundendaten).
