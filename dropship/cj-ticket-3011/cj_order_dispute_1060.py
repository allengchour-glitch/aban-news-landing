#!/usr/bin/env python3
"""Dispute für LX1060 (CJ SD2612082056440651600, Ersatz-Drohne, noch UNSHIPPED) — Betreiber 10.12. «cj mail gekommen erledige alles».
(ohne Argument) = disputeConfirmInfo lesen (legt nichts an) · --create GRUND_ID = Dispute anlegen (Stornierung + Erstattung)."""
import json, sys, time, urllib.request
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']
OID = 'SD2612082056440651600'
PROD = [{'lineItemId': '2612082056440652800', 'quantity': 1, 'price': 28.49}]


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
    text = ("Order SD2612082056440651600 (our ref. LX1060), HD professional 4k quadcopter (SKU CJWJWJRC00139-Black-A-USB), status Unshipped, tracking EQKPT8613728337YQ. Our end customer cancelled the order before dispatch and has been refunded in full. "
            "Please cancel this order before shipment and refund USD 46.66 to our CJ account. Please do not ship.")
    body = {'orderId': OID, 'businessDisputeId': 'LX1060-' + time.strftime('%Y%m%d'), 'disputeReasonId': gid, 'expectType': 1, 'refundType': 1,
            'messageText': text, 'productInfoList': PROD}
    print(json.dumps(cj('/api2.0/v1/disputes/create', body), ensure_ascii=False)[:1500])
