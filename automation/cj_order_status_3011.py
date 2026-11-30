# Liest den Status einzelner CJ-Aufträge (nur lesen). Aufruf: python3 cj_order_status_3011.py SD2611301205390648200 [...]
import json, sys, os, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cj_takt import takt
tok = json.load(open('/tmp/cj_token.json'))['accessToken']
for oid in sys.argv[1:]:
    takt()
    r = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/shopping/order/getOrderDetail?orderId=" + urllib.parse.quote(oid), headers={"CJ-Access-Token": tok})
    d = json.load(urllib.request.urlopen(r, timeout=30)).get("data") or {}
    print(oid, d.get("orderNum"), "status=", d.get("orderStatus"), "betrag=", d.get("orderAmount"), "bezahlt=", d.get("payDate") or d.get("paymentDate"), "tracking=", d.get("trackNumber"))
