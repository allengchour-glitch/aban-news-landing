# Schliesst GENAU EINEN CJ-Dispute per API: LX1062 (Kinder-Telefonuhr): Dispute zurückgezogen, weil der Betreiber 18.12. den ähnlichen Ersatzartikel annimmt («doch schick das uhr»)
# Ersatz-Annahme im Ticket T202612181040023531. Prüft vorher per getDisputeList, dass der Dispute noch offen (Status 100) und zu dieser Bestellung gehört.
# Aufruf: python3 cj_order_dispute_schliessen_0212.py            (Trockenlauf)   |   SCHARF=1 python3 …   (schliesst, liest zurück)
import json, os, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "automation"))
from cj_takt import takt
ORDER, DISPUTE = "SD2612111038290667600", "SH2612181307191302400"
tok = json.load(open("/tmp/cj_token.json"))["accessToken"]
H = {"CJ-Access-Token": tok, "Content-Type": "application/json"}

def liste():
    takt()
    r = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/disputes/getDisputeList?pageNum=1&pageSize=50", headers=H)
    return [x for x in ((json.load(urllib.request.urlopen(r, timeout=40)).get("data") or {}).get("list") or []) if x.get("disputeId") == DISPUTE]

vor = liste()
print("vorher:", json.dumps([{k: x.get(k) for k in ("orderNumber", "orderId", "status", "finallyDeal", "updateDate")} for x in vor], ensure_ascii=False))
if len(vor) != 1 or vor[0].get("orderId") != ORDER or str(vor[0].get("status")) != "100":
    print("ABBRUCH: Dispute nicht (mehr) offen oder gehört nicht zu", ORDER); sys.exit(2)
if os.environ.get("SCHARF") != "1":
    print("TROCKEN — SCHARF=1 schliesst den Dispute"); sys.exit(0)
for versuch in range(4):
    takt()
    req = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/disputes/cancel", data=json.dumps({"orderId": ORDER, "disputeId": DISPUTE}).encode(), method="POST", headers=H)
    try:
        antwort = json.load(urllib.request.urlopen(req, timeout=40))
    except urllib.error.HTTPError as e:
        antwort = {"http": e.code, "body": e.read().decode()[:200]}
    print(f"cancel (Versuch {versuch + 1}):", json.dumps({k: antwort.get(k) for k in ("code", "result", "message", "data", "success", "http", "body")}, ensure_ascii=False))
    if antwort.get("result") or antwort.get("success"):
        break
    time.sleep(20)
time.sleep(5)
nach = liste()
print("nachher:", json.dumps([{k: x.get(k) for k in ("orderNumber", "status", "finallyDeal", "updateDate")} for x in nach], ensure_ascii=False) or "Dispute nicht mehr in der Liste")
