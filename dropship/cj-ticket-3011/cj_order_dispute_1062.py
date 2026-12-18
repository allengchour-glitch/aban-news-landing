#!/usr/bin/env python3
"""Dispute für LX1062 (CJ SD2612111038290667600, Kinder-Telefonuhr, UNSHIPPED, CJ meldet Products Discontinued (Ticket T202612181040023531)). CJ-Support 18.12. 12:31 UTC: Storno nur per Dispute, Erstattung ausdrücklich auf CJ-Guthaben.
(ohne Argument) = disputeConfirmInfo lesen (legt nichts an) · --create GRUND_ID = Dispute anlegen (Stornierung + Erstattung). Betreiber 18.12. «automation dropshipping ohne zu fragen»."""
import json, sys, time, urllib.request
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']
OID = 'SD2612111038290667600'
PROD = [{'lineItemId': '2612111038290669900', 'quantity': 1, 'price': 12.8}]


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
    text = ("Please cancel order SD2612111038290667600 (LX1062). It is Unshipped (paid) and has not been dispatched. "
            "I request the full refund to my CJ balance, not to the original payment method. Please approve and credit it to my CJ balance. Thank you.")
    body = {'orderId': OID, 'businessDisputeId': 'LX1062-' + time.strftime('%Y%m%d'), 'disputeReasonId': gid, 'expectType': 1, 'refundType': 1,
            'messageText': text, 'productInfoList': PROD}
    print(json.dumps(cj('/api2.0/v1/disputes/create', body), ensure_ascii=False)[:1500])
