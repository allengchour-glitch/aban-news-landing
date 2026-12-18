#!/usr/bin/env python3
"""Dispute für LX1066 (CJ SD2612162000260652000, F8-8K-Drohne, UNSHIPPED, Kunde storniert 18.12.). CJ-Support 18.12. 12:31 UTC: Storno nur per Dispute, Erstattung ausdrücklich auf CJ-Guthaben.
(ohne Argument) = disputeConfirmInfo lesen (legt nichts an) · --create GRUND_ID = Dispute anlegen (Stornierung + Erstattung). Betreiber 18.12. «automation dropshipping ohne zu fragen»."""
import json, sys, time, urllib.request
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']
OID = 'SD2612162000260652000'
PROD = [{'lineItemId': '2612162000260654400', 'quantity': 1, 'price': 144.5}]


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
    text = ("Please cancel order SD2612162000260652000 (LX1066). It is Unshipped (paid) and has not been dispatched. "
            "I request the full refund to my CJ balance, not to the original payment method. Please approve and credit it to my CJ balance. Thank you.")
    body = {'orderId': OID, 'businessDisputeId': 'LX1066-' + time.strftime('%Y%m%d'), 'disputeReasonId': gid, 'expectType': 1, 'refundType': 1,
            'messageText': text, 'productInfoList': PROD}
    print(json.dumps(cj('/api2.0/v1/disputes/create', body), ensure_ascii=False)[:1500])
