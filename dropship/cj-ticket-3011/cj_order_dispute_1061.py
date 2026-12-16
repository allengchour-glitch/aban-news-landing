#!/usr/bin/env python3
"""Dispute für LX1061 (CJ SD2612091920100643700, M22-Drohne, in Shanghai zurück «Returned to Original depot» 14.12.) — Betreiber 16.12. «ja» (stornieren, Kunde will andere Drohne).
(ohne Argument) = disputeConfirmInfo lesen (legt nichts an) · --create GRUND_ID = Dispute anlegen (Stornierung + Erstattung)."""
import json, sys, time, urllib.request
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']
OID = 'SD2612091920100643700'
PROD = [{'lineItemId': '2612091920100645100', 'quantity': 1, 'price': 59.37}]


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
    text = ("LX1061 / SD2612091920100643700, M22 drone, tracking EQKPT8613733586YQ: returned to Shanghai depot on 14 Dec (carrier refused drone). Please do NOT reship. Customer wants another product. Please cancel and refund USD 74.02 to our CJ balance. Replaces ticket T202612160913055881.")
    body = {'orderId': OID, 'businessDisputeId': 'LX1061-' + time.strftime('%Y%m%d'), 'disputeReasonId': gid, 'expectType': 1, 'refundType': 1,
            'messageText': text, 'productInfoList': PROD}
    print(json.dumps(cj('/api2.0/v1/disputes/create', body), ensure_ascii=False)[:1500])
