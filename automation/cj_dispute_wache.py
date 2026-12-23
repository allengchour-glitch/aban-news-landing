#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cj_dispute_wache.py — CJ-Disputes automatisch nachverfolgen (30.11.2026, Betreiber «ja mach du automation»).

ANLASS: LX1046 schloss CJ von sich aus («Purchase out of stock», USD 35.54 erstattet), LX1047 brauchte einen Dispute per API,
LX1021 («Incorrect Product») hing 31 Tage auf «offen» — gesehen hat es jeder Fall erst, als der Betreiber danach fragte.
Disputes sind über die CJ-API lesbar (`disputes/getDisputeList`), also braucht es dafür keine Mail und keinen Menschen.

WAS DIESER WÄCHTER TUT (nur LESEN, nie schreiben, nie erstatten):
  1. liest die Dispute-Liste und vergleicht mit dem Stand `dropship/_cj_dispute_stand.json`
  2. meldet in der Keepalive-Ampel EINE Zeile «CJ-DISPUTE: …», nur wenn etwas zu tun ist:
       ABGESCHLOSSEN   CJ hat entschieden (Status 600/finallyDeal=1), Shopify-Bestellung aber nicht erstattet/storniert → Kundin erstatten
       NEU             ein Dispute, den wir nicht kannten (CJ-seitig angelegt, z. B. «Purchase out of stock») → Bestellung prüfen
       ALT             Status «offen» (100) seit mehr als ALT_TAGE (5) Tagen → bei CJ nachfassen (Mail an support@cjdropshipping.com)
  3. Ein Ausfall meldet «unklar», nie Schweigen.
Die Sitzung, die die Zeile liest, handelt (Erstattung, Kundenmail, CJ-Mail). Kein automatisches Erstatten: Geld bewegt nur ein Mensch bzw. die Sitzung.

  python3 automation/cj_dispute_wache.py            # Ampel-Zeile(n), schweigt wenn nichts zu tun ist
  python3 automation/cj_dispute_wache.py --selbsttest
Der Dateiname beginnt mit «cj_dispute» → steht in `cj_takt.IMMER_FREI` (ein Aufruf je Lauf, Kundenschutz).
"""
import datetime as dt
import json
import os
import sys
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "automation"))
STAND = os.path.join(REPO, "dropship", "_cj_dispute_stand.json")
ALT_TAGE = int(os.environ.get("CJ_DISPUTE_ALT_TAGE", "5"))
SHOP = "au3j0y-hq.myshopify.com"
FERTIG = ("600",)


def jetzt():
    return dt.datetime.now(dt.timezone.utc)


def lade():
    try:
        return json.load(open(STAND, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return None            # None = noch nie gelaufen (Grundlauf)


def speichere(stand):
    with open(STAND, "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=1, sort_keys=True)


ERLEDIGT = os.path.join(REPO, "dropship", "_cj_dispute_erledigt.txt")


def erledigt_ids():
    """Vom Betreiber abgeschlossene Disputes (eine ID je Zeile, # = Kommentar): kein ALT-/NEU-Alarm mehr."""
    try:
        return {z.split("#")[0].strip() for z in open(ERLEDIGT, encoding="utf-8") if z.split("#")[0].strip()}
    except Exception:  # noqa: BLE001
        return set()


def cj_liste():
    from cj_takt import takt
    tok = json.load(open("/tmp/cj_token.json"))["accessToken"]
    takt()
    req = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/disputes/getDisputeList?pageNum=1&pageSize=50",
                                 headers={"CJ-Access-Token": tok})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    if d.get("code") != 200:
        raise RuntimeError(f"CJ-Code {d.get('code')}: {str(d.get('message'))[:60]}")
    return (d.get("data") or {}).get("list") or []


def shop_status(nummern):
    """{'LX1046': ('PAID', cancelledAt|None)} über die Admin-API; Fehler → {}"""
    try:
        tok = open("/tmp/cj_shop_token.txt").read().strip()
        out = {}
        for n in nummern:
            nr = n.lstrip("#").upper().replace("LX", "")
            q = '{orders(first:1,query:"name:#%s"){nodes{displayFinancialStatus cancelledAt}}}' % nr
            req = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json", data=json.dumps({"query": q}).encode(),
                                         headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
            nodes = (((json.load(urllib.request.urlopen(req, timeout=30)).get("data") or {}).get("orders") or {}).get("nodes")) or []
            if nodes:
                out[n.lstrip("#")] = (nodes[0]["displayFinancialStatus"], nodes[0]["cancelledAt"])
        return out
    except Exception:  # noqa: BLE001
        return {}


def erstattet(finanz):
    return finanz in ("REFUNDED", "PARTIALLY_REFUNDED", "VOIDED") or False


def auswerten(liste, stand, heute, shop):
    """→ (meldungen, neuer_stand). stand None = Grundlauf: kennt alles, meldet nur ALT/ABGESCHLOSSEN-ohne-Erstattung."""
    grund = stand is None
    stand = dict(stand or {})
    meld = []
    for x in liste:
        did = str(x.get("disputeId") or "")
        if not did:
            continue
        nr = str(x.get("orderNumber") or "").lstrip("#")
        nr = nr if nr.upper().startswith("LX") else (nr or "?")
        status = str(x.get("status") or "")
        fertig = status in FERTIG or x.get("finallyDeal") == 1
        angelegt = dt.datetime.fromtimestamp(int(x.get("createDate") or 0) / 1000, dt.timezone.utc) if x.get("createDate") else heute
        geaendert = dt.datetime.fromtimestamp(int(x.get("updateDate") or x.get("createDate") or 0) / 1000, dt.timezone.utc) if (x.get("updateDate") or x.get("createDate")) else heute
        alt = stand.get(did)
        stand[did] = {"nr": nr, "status": status, "fertig": bool(fertig), "grund": x.get("disputeReason"), "refund": x.get("refundMoney")}
        if fertig:
            fin = shop.get(nr)
            if fin and not erstattet(fin[0]) and not fin[1]:
                meld.append(f"{nr} ABGESCHLOSSEN (CJ erstattet USD {x.get('refundMoney')}, {x.get('disputeReason')}) — Shopify-Bestellung noch {fin[0]}, nicht storniert → Kundin prüfen/erstatten")
            elif alt is None and not grund and (heute - angelegt).days < 3:
                meld.append(f"{nr} ABGESCHLOSSEN von CJ (USD {x.get('refundMoney')}, {x.get('disputeReason')}) — Zahlart-Eingang prüfen (CJ-Wallet bleibt 0.00)")
            continue
        if status == "700" and str(x.get("finallyDeal")) == "4":  # von uns zurückgezogen (disputes/cancel; LX1021 02.12., LX1062 18.12.) → nichts nachzufassen
            stand[did]["zurueckgezogen"] = True
            continue
        if alt is None and not grund:
            meld.append(f"{nr} NEU: {x.get('disputeReason')} (Status {status}) — Bestellung prüfen")
        if (heute - geaendert).days >= ALT_TAGE:
            meld.append(f"{nr} ALT: «{x.get('disputeReason')}» seit {(heute - geaendert).days} T ohne Bewegung (Status {status}) — bei CJ nachfassen")
    return meld, stand


def main():
    heute = jetzt()
    try:
        liste = cj_liste()
    except Exception as e:  # noqa: BLE001
        print(f"CJ-DISPUTE: unklar ({type(e).__name__}: {str(e)[:70]})")
        return 0
    stand = lade()
    ign = erledigt_ids()
    liste = [x for x in liste if str(x.get("disputeId")) not in ign]
    fertige = [str(x.get("orderNumber") or "") for x in liste if str(x.get("status")) in FERTIG or x.get("finallyDeal") == 1]
    meld, neu = auswerten(liste, stand, heute, shop_status([n for n in fertige if n]))
    speichere(neu)
    if meld:
        print("⚠️ CJ-DISPUTE: " + " · ".join(meld))
    return 0


def selbsttest():
    f = []

    def gl(n, ist, soll):
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    h = dt.datetime(2026, 11, 30, 12, tzinfo=dt.timezone.utc)
    ms = lambda d: int(d.timestamp() * 1000)  # noqa: E731
    offen_alt = {"disputeId": "A", "orderNumber": "LX1021", "status": "100", "disputeReason": "Incorrect Product", "createDate": ms(h - dt.timedelta(days=31)), "updateDate": ms(h - dt.timedelta(days=29))}
    fertig_neu = {"disputeId": "B", "orderNumber": "LX1046", "status": "600", "finallyDeal": 1, "refundMoney": 35.54, "disputeReason": "Purchase out of stock", "createDate": ms(h - dt.timedelta(hours=9))}
    offen_frisch = {"disputeId": "C", "orderNumber": "LX1047", "status": "100", "disputeReason": "Unfulfilled Order Cancellation", "createDate": ms(h - dt.timedelta(hours=6))}
    # Grundlauf: ALT wird gemeldet, NEU nicht
    m, st = auswerten([offen_alt, offen_frisch], None, h, {})
    gl("Grundlauf meldet ALT", [x for x in m if "ALT" in x] != [], True)
    gl("Grundlauf schweigt zu NEU", [x for x in m if "NEU" in x], [])
    # Folgelauf: neuer fremder Dispute → NEU
    m2, st2 = auswerten([offen_alt, offen_frisch, dict(offen_frisch, disputeId="D", orderNumber="LX1050")], st, h, {})
    gl("Folgelauf meldet NEU LX1050", any("LX1050 NEU" in x for x in m2), True)
    # abgeschlossen + Bestellung nicht erstattet → Meldung; erstattet → keine «nicht erstattet»-Meldung
    m3, _ = auswerten([fertig_neu], st, h, {"LX1046": ("PAID", None)})
    gl("ABGESCHLOSSEN ohne Erstattung", any("noch PAID" in x for x in m3), True)
    m4, _ = auswerten([fertig_neu], st, h, {"LX1046": ("REFUNDED", None)})
    gl("erstattet → kein 'noch'", any("noch" in x for x in m4), False)
    m5, _ = auswerten([fertig_neu], st, h, {"LX1046": ("PAID", "2026-11-29T15:14:12Z")})
    gl("storniert → keine Erstattungsmeldung", any("noch PAID" in x for x in m5), False)
    m7, _ = auswerten([dict(offen_alt, status="700", finallyDeal=4)], st, h, {})
    gl("zurückgezogen (700/4) → schweigt", m7, [])
    m8, _ = auswerten([dict(offen_alt, status="700"), dict(offen_alt, finallyDeal=4)], st, h, {})
    gl("nur 700 oder nur 4 → meldet weiter", len(m8), 2)
    # Mutationsprobe: ALT_TAGE hoch → ALT-Fall verschwindet
    global ALT_TAGE
    alt = ALT_TAGE
    ALT_TAGE = 99
    try:
        m6, _ = auswerten([offen_alt], st, h, {})
        gl("ALT_TAGE=99 → keine ALT-Meldung", any("ALT" in x for x in m6), False)
    finally:
        ALT_TAGE = alt
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f)); return 1
    print("SELBSTTEST OK (10 Prüfungen)"); return 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
