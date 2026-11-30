# Liest den vollen Datensatz eines CJ-Disputes (nur lesen). Aufruf: python3 cj_order_dispute_lesen_3011.py SH2610301526061308500
import json, sys, os, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cj_takt import takt
tok = json.load(open('/tmp/cj_token.json'))['accessToken']
takt()
req = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/disputes/getDisputeList?pageNum=1&pageSize=50", headers={"CJ-Access-Token": tok})
d = json.load(urllib.request.urlopen(req, timeout=30))
for x in (d.get("data") or {}).get("list") or []:
    if sys.argv[1] in (str(x.get("disputeId")), str(x.get("orderNumber"))):
        print(json.dumps(x, ensure_ascii=False, indent=1))
