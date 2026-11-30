#!/usr/bin/env python3
"""Dispute für LX1047 (CJ SD2611251301040644900, Augencreme, noch UNSHIPPED) — Betreiber 30.11. «mach du alles».
(ohne Argument) = disputeConfirmInfo lesen (legt nichts an) · --create GRUND_ID = Dispute anlegen (Stornierung + Erstattung)."""
import json, sys, time, urllib.request
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']
OID = 'SD2611251301040644900'
PROD = [{'lineItemId': '2611251301050641400', 'quantity': 1, 'price': 2.37}]


def cj(path, body=None):
    takt()
    req = urllib.request.Request('https://developers.cjdropshipping.com' + path, headers={'CJ-Access-Token': TOK, 'Content-Type': 'application/json'},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        return json.load(urllib.request.urlopen(req, timeout=40))
    except Exception as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {'fehler': str(e)[:150]}


if '--create' not in sys.argv:
    print(json.dumps(cj('/api2.0/v1/disputes/disputeConfirmInfo', {'orderId': OID, 'productInfoList': PROD}), ensure_ascii=False)[:3000])
else:
    gid = int(sys.argv[sys.argv.index('--create') + 1])
    text = ("Order SD2611251301040644900 (our ref. LX1047), Hyaluronic Acid Anti-Aging Eye Cream, status Unshipped. The product listing shown to our customer used "
            "images of a third-party brand, which does not match the generic product you supply. Please cancel this order before shipment and refund USD 9.08 to our CJ account. Please do not ship.")
    body = {'orderId': OID, 'businessDisputeId': 'LX1047-' + time.strftime('%Y%m%d'), 'disputeReasonId': gid, 'expectType': 1, 'refundType': 1,
            'messageText': text, 'productInfoList': PROD}
    print(json.dumps(cj('/api2.0/v1/disputes/create', body), ensure_ascii=False)[:1500])
