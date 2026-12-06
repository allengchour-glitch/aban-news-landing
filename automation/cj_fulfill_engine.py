"""CJ-Nachlauf-Automatik: bezahlen (sobald Guthaben da ist) und Tracking nach Shopify zurueckschreiben.

Ergaenzt cj_order_engine.py (das die Bestellung bei CJ anlegt). Zusammen decken die beiden alles
ab ausser dem Aufladen der CJ-Geldboerse — das kann nur der Kontoinhaber.

Je Bestellung aus dropship/_cj_orders_done.txt — und seit 27.11.2026 auch jeder CJ-Auftrag «LXnnnn» aus der CJ-Liste,
der im Ledger fehlt (#1029–#1041, #1043 standen nie darin; Sync-Verzug dort 10,7–18,4 h statt 0–2,4 h). Bearbeitet wird nur,
was in Shopify noch offen ist (EINE Abfrage der unerfüllten/teilerfüllten Bestellungen der letzten 60 T); alles andere ohne
CJ-Aufruf übersprungen. Nicht-Ledger-Aufträge werden NIE bezahlt (nur gemeldet).
  IN_CART  + Guthaben reicht  -> bezahlen (mehrere ID-Varianten, CJ ist hier inkonsistent)
           ⚠️ Guthaben reicht bei diesem Shop NIE: CJ nimmt Einzahlungen erst ab USD 2000
           an (Betreiber 07.09.2026). Der Zweig bleibt fuer den Fall, dass sich das aendert;
           im Alltag meldet `cj_zahlung_offen.py`, was auf einen Betreiber-Klick wartet.
  SHIPPED  + Shopify offen    -> Fulfillment mit echter Tracking-Nummer anlegen

⚠️ Tracking wird NUR uebernommen, wenn CJ es selbst liefert. Bei #1011 stand eine Nummer in
Shopify, die in KEINER CJ-Bestellung existierte — der Kunde hatte einen Link, der sich nie
bewegt. Nie eine Nummer raten oder aus einer stornierten Bestellung uebernehmen.

DRY=1 meldet nur, was passieren wuerde.
"""
import json, subprocess, time, os, sys, re, datetime as _dt
import os as _os_takt, sys as _sys_takt
_sys_takt.path.insert(0, _os_takt.path.join(_os_takt.environ.get('REPO', '/home/user/aban-news-landing'), 'automation'))
from cj_takt import takt  # 21.09.: reservierte Startzeiten gegen CJs 1/s-Drossel

SELBSTTEST = __name__ == "__main__" and "--selbsttest" in sys.argv     # 06.12.2026: Selbsttest ohne Token-Dateien, ohne Netz
CJTOK = "" if SELBSTTEST else open("/tmp/_cjtok").read().strip()
STOK  = "" if SELBSTTEST else open("/tmp/cj_shop_token.txt").read().strip()
SHOP  = "au3j0y-hq.myshopify.com"
DRY   = os.environ.get("DRY") == "1"
LEDGER = "dropship/_cj_orders_done.txt"
# Kunden benachrichtigen, wenn die Sendung wirklich unterwegs ist (Standard: ja)
NOTIFY = os.environ.get("NOTIFY", "1") == "1"
try:   # 06.12.2026 (Lieferanten-Plan Rang 5): wie in cj_order_engine — der Push darf den Nachlauf nie aufhalten
    from betreiber_push import senden as _push
except Exception:
    _push = None


def melde(schluessel, titel, text):
    """Einmal je Schlüssel eine Handy-Nachricht an den Betreiber (betreiber_push); ohne Thema nur Log. Fehler hier stoppen den Lauf nie."""
    if _push and not DRY:
        try:
            _push(schluessel, titel, text, klick=None, tags="warning")
        except Exception as e:
            print(f"    (Push gescheitert: {type(e).__name__})", flush=True)


def status_meldung(liste_status, offene_cj_positionen):
    """(Zeile, laut) für einen CJ-Listenstatus, bei dem hier NICHTS erfüllt wird (nicht SHIPPED/DELIVERED/IN_CART).
    Vor dem 06.12.2026 hiess jeder dieser Stati «wartet auf Versand» — auch TRASH/CANCELLED (wird nie versandt) und CLOSED (abgeschlossen, ohne dass Shopify je erfüllt wurde = Kundin ohne Versandmeldung).
    offene_cj_positionen = Liste der in Shopify noch offenen CJ-Positionen (leer = Shopify ist schon erfüllt, None = nicht lesbar). laut=True → Betreiber-Hinweis."""
    if liste_status in ("TRASH", "CANCELLED", "CLOSED"):
        if offene_cj_positionen is None:
            return f"⚠️ CJ-Status {liste_status} — Shopify-Positionen nicht lesbar: von Hand prüfen (neu anlegen, erstatten oder Tracking eintragen)", True
        if not offene_cj_positionen:
            return f"CJ-Status {liste_status} — in Shopify keine offene CJ-Position, nichts zu tun", False
        if liste_status == "CLOSED":
            return "⚠️ CJ-Status CLOSED, Shopify noch offen — hier wird nichts erfüllt: Tracking bei CJ prüfen und von Hand erfüllen", True
        return f"⚠️ CJ-Status {liste_status} — wird NIE versandt: bei CJ neu anlegen oder die Kundin erstatten", True
    return f"Status {liste_status} — wartet auf Versand", False


def cj(path, body=None):
    a = ["curl", "-s", "--max-time", "45", "-H", "CJ-Access-Token: " + CJTOK]
    if body is not None:
        a += ["-X", "POST", "-H", "Content-Type: application/json", "-d", json.dumps(body)]
    a.append("https://developers.cjdropshipping.com" + path)
    # ⚠️ CJs Drosselung ist GUELTIGES JSON (22.08.2026, teuer gelernt). Die alte Schleife
    # wiederholte nur, wenn die Antwort kein JSON war — {"code":1600200,"message":"Too Many
    # Requests, QPS limit is 1 time/1second"} parst aber sauber, wurde also sofort
    # zurueckgegeben, hatte kein "data" und galt als «Detailabruf fehlgeschlagen».
    # CJ zaehlt 1 Anfrage/Sekunde ueber ALLE Prozesse gemeinsam; mit vier laufenden
    # Grind-Runnern verliert diese Engine dieses Rennen fast immer. Folge: Die
    # Sendungsnummer erreichte Shopify NIE, und keine Kundin bekam eine
    # Versandbenachrichtigung. Eine Drosselung ist kein Fehler, sie sagt nur, wie lange
    # zu warten ist (dieselbe Lehre wie bei cj_category_fill und variant_value_clean).
    for att in range(8):
        takt()
        out = subprocess.run(a, capture_output=True, text=True).stdout
        try:
            j = json.loads(out)
        except Exception:
            time.sleep(min(20, 2 ** att)); continue
        if "1600200" in str(j.get("code")) or "Too Many Requests" in str(j.get("message") or ""):
            time.sleep(1.5 + att); continue
        return j
    return {}


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}})
    for versuch in range(4):
        r = subprocess.run(["curl", "-s", "--max-time", "50",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + STOK,
                            "-H", "Content-Type: application/json", "-d", p],
                           capture_output=True, text=True)
        grund = "unbekannt"
        try:
            d = json.loads(r.stdout)
            if "data" in d:
                return d
            # ⚠️ 17.09.2026: Hier stand `except Exception: pass` und darunter `return {}`.
            # Der Grund wurde verschluckt UND der Aufrufer bekam ein leeres Ergebnis — ein
            # Waechter, der damit `.get(...)` weiterrechnet, meldet «0 Produkte». Eine Null,
            # die wie eine Messung aussieht und ein Ausfall ist. Deshalb: Grund benennen
            # und LAUT scheitern, statt still eine Null zu liefern.
            grund = str(d.get("errors") or d)[:300]
            if "THROTTLED" in grund.upper():
                # Shopifys Eimer fuellt sich mit restoreRate — kurz warten hilft nicht.
                time.sleep(12)
                continue
        except Exception as e:
            grund = "Antwort unlesbar (" + type(e).__name__ + "): " + (r.stdout or "")[:200]
        time.sleep(3)
    raise RuntimeError("Shopify antwortet nicht (" + str(versuch + 1)
                       + " Versuche). Letzter Grund: " + grund)


def guthaben():
    return float(((cj("/api2.0/v1/shopping/pay/getBalance").get("data")) or {}).get("amount") or 0)


def cj_bestellungen():
    """orderNum -> Detaildatensatz, ueber alle Seiten."""
    out, seite = {}, 1
    while seite <= 10:
        d = cj(f"/api2.0/v1/shopping/order/list?pageNum={seite}&pageSize=100")
        lst = (d.get("data") or {}).get("list") or []
        if not lst:
            break
        for o in lst:
            n = (o.get("orderNum") or "").strip().lstrip("#").upper()
            if n:
                out[n] = o
        if len(lst) < 100:
            break
        seite += 1
        time.sleep(0.5)
    return out


def bezahlen(det):
    """CJ ist bei der Order-ID inkonsistent: payBalance lehnte sowohl cjOrderCode als auch die
    interne orderId mit 'Order not found' ab. Darum alle bekannten Varianten durchprobieren und
    das Ergebnis protokollieren, statt eine zu raten."""
    kandidaten = [det.get("orderId"), det.get("cjOrderId"), det.get("cjOrderCode")]
    fehler = []
    for k in [x for x in kandidaten if x]:
        r = cj("/api2.0/v1/shopping/pay/payBalance", {"orderId": str(k)})
        if r.get("code") == 200 and r.get("result"):
            return True, f"bezahlt über orderId={k}"
        fehler.append(f"{k}: {r.get('message')}")
        time.sleep(1)
    return False, " | ".join(fehler)


def offene_bestellungen(tage=60):
    """27.11.2026: EINE Abfrage — Name → Bestellung (unerfüllt/teilerfüllt, letzte `tage` Tage), mit Fulfillment-Order-Positionen."""
    seit = (_dt.datetime.utcnow() - _dt.timedelta(days=tage)).strftime("%Y-%m-%d")
    # ⚠️ 27.11.: mit fulfillmentOrders/lineItems im selben Abruf lag die Abfrage über Shopifys Kostengrenze (dauerhaft «Throttled»)
    # → hier nur Name/Status (billig), die Positionen holt positionen_holen() je Kandidat.
    q = '''query($q:String!,$c:String){orders(first:100, after:$c, query:$q){pageInfo{hasNextPage endCursor} nodes{
      id name displayFulfillmentStatus cancelledAt
    }}}'''
    out, cur = {}, None
    for _ in range(10):
        d = ((gql(q, {"q": f"created_at:>={seit}", "c": cur}).get("data") or {}).get("orders") or {})
        for o in d.get("nodes") or []:
            if o.get("cancelledAt") or o["displayFulfillmentStatus"] not in ("UNFULFILLED", "PARTIALLY_FULFILLED", "IN_PROGRESS", "ON_HOLD", "OPEN", "SCHEDULED"):
                continue
            out[o["name"]] = o
        if not (d.get("pageInfo") or {}).get("hasNextPage"):
            break
        cur = d["pageInfo"]["endCursor"]
    return out


def positionen_holen(order_id):
    q = '''query($id:ID!){order(id:$id){ displayFulfillmentStatus
      fulfillmentOrders(first:5){nodes{id status lineItems(first:30){nodes{id remainingQuantity lineItem{sku}}}}}}}'''
    return ((gql(q, {"id": order_id}).get("data") or {}).get("order")) or {}


def _ist_cj_sku(sku):
    try:
        import cj_order_engine as _coe   # dieselbe Regel wie beim Bestellen (cj_sku + Zuordnung)
        return _coe.ist_cj_sku(sku)
    except Exception:  # noqa: BLE001
        u = (sku or "").strip().upper()
        return u.startswith("CJ-") or u.startswith("CJ")


def cj_positionen(order):
    """[(fo_id, [(foLineItemId, menge)…])] nur offene FO-Positionen mit CJ-SKU. Gemischte Bestellung (CJ + Fortura):
    nur die CJ-Zeilen werden erfüllt — vorher nahm der Code einfach fo[0] ganz."""
    erg, fremd = [], []
    for fo in (order.get("fulfillmentOrders") or {}).get("nodes") or []:
        if fo["status"] not in ("OPEN", "IN_PROGRESS", "SCHEDULED"):
            continue
        cjz = []
        for li in (fo.get("lineItems") or {}).get("nodes") or []:
            if not li.get("remainingQuantity"):
                continue
            sku = ((li.get("lineItem") or {}).get("sku")) or ""
            if _ist_cj_sku(sku):
                cjz.append((li["id"], li["remainingQuantity"]))
            else:
                fremd.append(sku or "?")
        if cjz:
            erg.append((fo["id"], cjz))
    return erg, fremd


def shopify_bestellung(name):
    """Eine bestimmte Bestellung gezielt holen.
    ⚠️ Vorher wurden pauschal die 30 neuesten bezahlten Bestellungen geladen — sobald der Shop
    mehr als 30 hat, wäre eine ältere versandte Bestellung stillschweigend nie gefunden worden
    und die Meldung hätte fälschlich «Shopify bereits None» gesagt."""
    q = '''query($q:String!){orders(first:5, query:$q){nodes{
      name displayFulfillmentStatus
      fulfillmentOrders(first:5){nodes{id status}}
    }}}'''
    nodes = ((gql(q, {"q": f"name:{name.lstrip('#')}"}).get("data") or {}).get("orders") or {}).get("nodes") or []
    for o in nodes:
        if o["name"].lstrip("#") != name.lstrip("#"):
            continue
        fo = [n for n in o["fulfillmentOrders"]["nodes"]
              if n["status"] in ("OPEN", "IN_PROGRESS", "SCHEDULED")]
        return (fo[0]["id"] if fo else None), o["displayFulfillmentStatus"]
    return None, None


# CJs trackingProvider ist ein interner Code (z.B. 'Yun_Standard_Electric'). Der landet
# ungefiltert in der Versandmail an den Kunden -> auf lesbare Namen abbilden.
CARRIER = {
    "yun": "YunExpress", "cjpacket": "CJPacket", "postnl": "PostNL",
    "4px": "4PX", "sunyou": "SunYou", "china": "China Post", "ems": "EMS",
    "dhl": "DHL", "ups": "UPS", "fedex": "FedEx", "usps": "USPS",
}


def carrier_name(provider, logistic):
    for quelle in (provider, logistic):
        s = (quelle or "").lower()
        for k, v in CARRIER.items():
            if k in s:
                return v
    return "CJPacket"


def fulfillen(fo_id, track, provider, logistic, positionen=None):
    m = '''mutation($f:FulfillmentV2Input!){ fulfillmentCreateV2(fulfillment:$f){
       fulfillment{ status trackingInfo{number company} } userErrors{message field} }}'''
    lbfo = {"fulfillmentOrderId": fo_id}
    if positionen:   # 27.11.: nur die CJ-Zeilen (gemischte Bestellung)
        lbfo["fulfillmentOrderLineItems"] = [{"id": i, "quantity": q} for i, q in positionen]
    v = {"f": {
        "lineItemsByFulfillmentOrder": [lbfo],
        "trackingInfo": {"number": track, "company": carrier_name(provider, logistic),
                         "url": f"https://t.17track.net/en#nums={track}"},
        "notifyCustomer": NOTIFY,
    }}
    r = gql(m, v)
    return (r.get("data") or {}).get("fulfillmentCreateV2") or {}


def schatten_warnen(cjo):
    """Meldet Doppelgänger-Bestellungen, die nicht von diesem Automaten stammen.

    GEFUNDEN AM 11.08.2026: Bei CJ liegen zu JEDER Shopify-Bestellung seit #1001 zwei Aufträge —
    einmal unter der Shopify-Nummer («#1012») und einmal unter der Nummer dieses Automaten
    («LX1012»). Die «#»-Aufträge legt die CJ-eigene Shopify-Anbindung an, nicht dieses Skript.

        #1012    CREATED    39.82 USD   ohne Tracking      ← Schatten, zahlbar
        LX1012   UNSHIPPED  39.82 USD   YT2622100705040170 ← der echte, bezahlte Auftrag

    Bezahlt werden sie hier nicht: `cj_bestellungen()` legt sie unter der Nummer OHNE «#» ab
    («1012»), gesucht wird aber «LX1012». Der Automat greift also am Schatten vorbei. Gefährlich
    wird es, wenn jemand in der CJ-Konsole den zahlbaren Schatten begleicht: dann geht dieselbe
    Ware zweimal an dieselbe Kundin, und der Shop zahlt zweimal.

    Gelöscht wird hier nichts — das sind Aufträge beim Lieferanten, und ein Skript, das
    Bestellungen still entfernt, ist gefährlicher als eine Warnung. Gemeldet wird nur, was
    tatsächlich Geld kosten könnte: ein Schatten MIT Preis.
    """
    riskant = []
    for num, o in cjo.items():
        if num.startswith("LX") or not str(o.get("orderAmount") or "").strip():
            continue
        if float(o.get("orderAmount") or 0) <= 0:
            continue
        if f"LX{num}" in cjo:
            riskant.append((num, float(o["orderAmount"])))
    if riskant:
        print("  ⚠️ SCHATTEN-BESTELLUNGEN bei CJ (von der CJ-Shopify-App, zahlbar!):", flush=True)
        for num, betrag in riskant:
            print(f"     #{num}: {betrag:.2f} USD — NICHT bezahlen, LX{num} ist der echte "
                  f"Auftrag. In der CJ-Konsole löschen.", flush=True)


def main():
    if not os.path.exists(LEDGER):
        print("kein Ledger — erst cj_order_engine.py laufen lassen"); return
    ledger = {}
    for l in open(LEDGER):
        t = l.strip().split("\t")
        if t and t[0]:
            ledger[t[0]] = (t[2] if len(t) > 2 else "").upper() or "LX" + t[0].lstrip("#")
    offen = offene_bestellungen()
    cjo = cj_bestellungen()
    # Kandidaten = Ledger ∪ CJ-Liste (LXnnnn) — nur was in Shopify noch offen ist
    kand = dict(ledger)
    for num in cjo:
        if re.fullmatch(r"LX\d{4}", num) and f"#{num[2:]}" not in kand:
            kand[f"#{num[2:]}"] = num
    arbeit = {n: lx for n, lx in kand.items() if n in offen}
    braucht_geld = any(n in ledger and (cjo.get(lx.lstrip("#")) or {}).get("orderStatus") == "IN_CART" for n, lx in arbeit.items())
    bal = guthaben() if braucht_geld else 0.0
    print(f"CJ-Guthaben {bal:.2f} USD | {len(cjo)} CJ-Bestellungen | Shopify offen {len(offen)} | Arbeit {len(arbeit)} "
          f"(davon ohne Ledger {sum(1 for n in arbeit if n not in ledger)}) | DRY={DRY}", flush=True)
    schatten_warnen(cjo)

    for name, lx in sorted(arbeit.items()):
        det = cjo.get(lx.lstrip("#"))
        im_ledger = name in ledger
        if not det:
            print(f"  {name}: {lx} nicht in der CJ-Liste", flush=True); continue
        liste_status = det.get("orderStatus")
        if liste_status == "IN_CART" and not im_ledger:
            print(f"  {name} ({lx}): IN_CART bei CJ, nicht im Ledger → ⚠️ Betreiber/Zahllink prüfen (wird hier nie bezahlt)", flush=True)
            continue
        if liste_status not in ("SHIPPED", "DELIVERED", "IN_CART"):
            # 27.11.: nie fulfillen, nur weil die Liste schon eine Nummer trägt (bei UNSHIPPED vorhanden, z. B. LX1045)
            # 06.12.2026 (Rang 5): TRASH/CANCELLED/CLOSED bei noch offener Shopify-Bestellung sind KEIN «wartet auf Versand» — laut sagen, was zu tun ist (erfüllt wird hier weiterhin nichts).
            offen_cj = None
            if liste_status in ("TRASH", "CANCELLED", "CLOSED"):
                bestellung = positionen_holen(offen[name]["id"])
                offen_cj = cj_positionen(bestellung)[0] if bestellung else None
            zeile, laut = status_meldung(liste_status, offen_cj)
            print(f"  {name} ({lx}): {zeile}", flush=True)
            if laut:
                melde(f"{name}-cj-{liste_status}", f"⚠️ Bestellung {name}: CJ-Auftrag {liste_status}",
                      f"{lx} steht bei CJ auf {liste_status}, die bezahlte Bestellung {name} ist in Shopify noch offen. "
                      + ("Der Auftrag wird nie versandt — bitte bei CJ neu anlegen oder die Kundin erstatten." if liste_status != "CLOSED"
                         else "CJ hat ihn abgeschlossen, die Versandmeldung an die Kundin fehlt — Tracking bei CJ nachsehen und in Shopify von Hand erfüllen (nichts wurde automatisch erfüllt)."))
            continue
        voll = (cj(f"/api2.0/v1/shopping/order/getOrderDetail?orderId={det.get('orderId')}").get("data"))
        if not voll:
            # Nicht auf den Listeneintrag ausweichen: der hat keine Tracking-Nummer, und
            # «nichts zu tun» wäre dann eine Falschmeldung für eine womöglich versandte Bestellung.
            print(f"  {name} ({lx}): ⚠️ Detailabruf bei CJ fehlgeschlagen — nächster Lauf", flush=True)
            continue
        status = voll.get("orderStatus")
        betrag = float(voll.get("orderAmount") or 0)

        if status == "IN_CART":
            if not im_ledger:
                print(f"  {name} ({lx}): IN_CART, nicht im Ledger — nur Meldung", flush=True); continue
            if bal < betrag:
                print(f"  {name} ({lx}): unbezahlt, {betrag:.2f} USD nötig, Guthaben {bal:.2f} "
                      f"→ ⚠️ Betreiber muss in der CJ-Konsole bezahlen "
                      f"(Guthaben ist erst ab USD 2000 aufladbar, Betreiber 07.09.)", flush=True)
                continue
            if DRY:
                print(f"  {name} ({lx}): würde {betrag:.2f} USD bezahlen", flush=True); continue
            ok, msg = bezahlen(voll)
            print(f"  {name} ({lx}): {'✅ ' if ok else '❌ '}{msg}", flush=True)
            if ok:
                bal -= betrag
            continue

        track = voll.get("trackNumber")
        if status in ("SHIPPED", "DELIVERED") and track:
            pos, fremd = cj_positionen(positionen_holen(offen[name]["id"]))
            if not pos:
                print(f"  {name} ({lx}): versendet ({track}), Shopify ohne offene CJ-Position "
                      f"({offen[name]['displayFulfillmentStatus']}{', fremd: ' + ','.join(fremd) if fremd else ''})", flush=True)
                continue
            zus = f" · andere Lieferanten offen: {','.join(fremd)}" if fremd else ""
            if DRY:
                print(f"  {name} ({lx}): würde {sum(len(p) for _, p in pos)} CJ-Position(en) mit {track} erfüllen "
                      f"(Versand: {carrier_name(voll.get('trackingProvider'), voll.get('logisticName'))}){zus}",
                      flush=True); continue
            for fo_id, p in pos:
                r = fulfillen(fo_id, track, voll.get("trackingProvider"), voll.get("logisticName"), positionen=p if fremd else None)
                errs = r.get("userErrors") or []
                print(f"  {name} ({lx}): {'✅ fulfilled ' + track if not errs else '❌ ' + str(errs[:1])}{zus}", flush=True)
            continue

        print(f"  {name} ({lx}): Status {status}, Tracking {track or '—'} — nichts zu tun", flush=True)


def selbsttest():
    """06.12.2026 (Lieferanten-Plan Rang 5): main() mit gespieltem CJ/Shopify — nichts geht ins Netz, nichts wird wirklich erfüllt oder gepusht.
    Je Fall: CJ-Listenstatus, Zustand der Shopify-Positionen, Text im Log, Anzahl Pushes, Anzahl Erfüllungen."""
    import io, contextlib, tempfile
    g = globals()
    alt = {k: g[k] for k in ("cj", "offene_bestellungen", "cj_bestellungen", "positionen_holen", "fulfillen", "guthaben", "_ist_cj_sku", "_push", "LEDGER", "DRY")}

    def pos(sku="CJYD225829901AZ", rest=1, fo_status="OPEN"):
        return {"displayFulfillmentStatus": "UNFULFILLED", "fulfillmentOrders": {"nodes": [{"id": "gid://shopify/FulfillmentOrder/1", "status": fo_status,
                "lineItems": {"nodes": [{"id": "gid://shopify/FulfillmentOrderLineItem/1", "remainingQuantity": rest, "lineItem": {"sku": sku}}]}}]}}
    faelle = [  # (Name, CJ-Status, Track, Shopify-Positionen, Text im Log, Pushes, Erfüllungen, Aufrufe positionen_holen)
        ("TRASH + offene CJ-Position → laut, nichts erfüllt", "TRASH", "TRK1", pos(), "wird NIE versandt", 1, 0, 1),
        ("CANCELLED + offene CJ-Position → laut", "CANCELLED", "", pos(), "CJ-Status CANCELLED", 1, 0, 1),
        ("CLOSED + offene CJ-Position → laut, NICHT automatisch erfüllt (CLOSED trägt auch Nummern ohne Versand)", "CLOSED", "TRK1", pos(), "CLOSED, Shopify noch offen", 1, 0, 1),
        ("CLOSED, Position schon erfüllt → still", "CLOSED", "TRK1", pos(rest=0), "keine offene CJ-Position", 0, 0, 1),
        ("CLOSED, nur Fortura-Position offen → still (anderer Automat)", "CLOSED", "TRK1", pos(sku="fortura-1234"), "keine offene CJ-Position", 0, 0, 1),
        ("TRASH, Shopify nicht lesbar → laut (kein Schweigen aus Unwissen)", "TRASH", "", {}, "nicht lesbar", 1, 0, 1),
        ("UNSHIPPED → «wartet auf Versand», kein Shopify-Aufruf", "UNSHIPPED", "TRK1", pos(), "wartet auf Versand", 0, 0, 0),
        ("SHIPPED mit Tracking → wird erfüllt (bisheriges Verhalten)", "SHIPPED", "TRK1", pos(), "fulfilled TRK1", 0, 1, 1),
    ]
    fehler = 0
    try:
        for name, cj_status, track, order, soll_text, soll_push, soll_erfuellt, soll_holen in faelle:
            led = tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt")
            led.write("#9001\tSDTEST\tLX9001\n"); led.close()
            pushes, erfuellt, geholt = [], [], []
            g.update(LEDGER=led.name, DRY=False, _ist_cj_sku=lambda sku: (sku or "").upper().startswith("CJ"),
                     cj_bestellungen=lambda _s=cj_status: {"LX9001": {"orderStatus": _s, "orderId": "OID9001"}},
                     offene_bestellungen=lambda: {"#9001": {"id": "gid://shopify/Order/9001", "name": "#9001", "displayFulfillmentStatus": "UNFULFILLED"}},
                     positionen_holen=lambda oid, _o=order: geholt.append(oid) or _o,
                     guthaben=lambda: 0.0,
                     cj=lambda path, body=None, _s=cj_status, _t=track: {"data": {"orderStatus": _s, "trackNumber": _t, "orderAmount": 10, "trackingProvider": "Yun", "logisticName": "CJPacket"}},
                     fulfillen=lambda fo_id, track, provider, logistic, positionen=None: erfuellt.append(track) or {},
                     _push=lambda schl, titel, text, klick=None, **kw: pushes.append((schl, titel, text)))
            log = io.StringIO()
            try:
                with contextlib.redirect_stdout(log):
                    main()
            except Exception as ex:
                log.write(f"\nAUSNAHME {type(ex).__name__}: {ex}")
            os.unlink(led.name)
            zeilen = [z for z in log.getvalue().splitlines() if z.startswith("  #9001")]
            push_ok = len(pushes) == soll_push and all(pu[0] == f"#9001-cj-{cj_status}" and cj_status in pu[1] for pu in pushes)
            ok = (soll_text in log.getvalue() and push_ok and len(erfuellt) == soll_erfuellt and len(geholt) == soll_holen
                  and len(zeilen) == 1 and "AUSNAHME" not in log.getvalue())
            fehler += not ok
            print(f"  {'OK  ' if ok else 'FEHL'} {name}: Pushes={len(pushes)} erfüllt={erfuellt or '—'} Shopify-Abrufe={len(geholt)}")
            if not ok:
                print("       Log: " + log.getvalue().strip().replace("\n", "\n            "))
    finally:
        g.update(alt)
    # reine Funktion: jeder Zweig einzeln
    for st, offen_cj, soll_laut, teil in (("TRASH", [1], True, "NIE versandt"), ("CANCELLED", [1], True, "NIE versandt"), ("CLOSED", [1], True, "CLOSED, Shopify noch offen"),
                                          ("TRASH", [], False, "nichts zu tun"), ("CLOSED", [], False, "nichts zu tun"), ("CLOSED", None, True, "nicht lesbar"),
                                          ("UNSHIPPED", [1], False, "wartet auf Versand"), ("UNPAID", None, False, "wartet auf Versand")):
        z, laut = status_meldung(st, offen_cj)
        ok = laut is soll_laut and teil in z
        fehler += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} status_meldung({st}, {offen_cj}) → laut={laut}")
    print("SELBSTTEST", "OK" if not fehler else f"FEHLER ({fehler})")
    return 0 if not fehler else 1


if __name__ == "__main__":
    if SELBSTTEST:
        sys.exit(selbsttest())
    main()
