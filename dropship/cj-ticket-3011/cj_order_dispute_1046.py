#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dispute für LX1046 (CJ SD2611240711180655600) über die CJ-API — Betreiber 30.11. «fix du und mache du».
Stufen: (ohne Argument) = nur LESEN: disputeProducts + Bestellstatus · --create = Dispute anlegen (nur nach Prüfung der Lesestufe).
Kein Geld wird bewegt: Stornierung + Erstattung aufs CJ-Wallet beantragen (Schwarz-Variante, CJ-Foto zeigt Weiss)."""
import json, sys, time, urllib.parse, urllib.request
sys.path.insert(0, '/home/user/aban-news-landing/automation')
from cj_takt import takt
TOK = json.load(open('/tmp/cj_token.json'))['accessToken']
OID = 'SD2611240711180655600'


def cj(path, body=None):
    for att in range(3):
        takt()
        req = urllib.request.Request('https://developers.cjdropshipping.com' + path, headers={'CJ-Access-Token': TOK, 'Content-Type': 'application/json'},
                                     data=json.dumps(body).encode() if body is not None else None)
        try:
            return json.load(urllib.request.urlopen(req, timeout=40))
        except Exception as e:
            err = str(e)[:200]
            try:
                return json.loads(e.read().decode())
            except Exception:
                time.sleep(5 * (att + 1))
    return {'code': 'fehler', 'message': err}


if '--create' not in sys.argv:
    print('ORDER DETAIL:', json.dumps(cj('/api2.0/v1/shopping/order/getOrderDetail?orderId=' + OID), ensure_ascii=False)[:1800])
    print('DISPUTE PRODUCTS:', json.dumps(cj('/api2.0/v1/disputes/disputeProducts?orderId=' + OID), ensure_ascii=False)[:1800])
    print('BESTEHENDE DISPUTES:', json.dumps(cj('/api2.0/v1/disputes/getDisputeList?pageNum=1&pageSize=20'), ensure_ascii=False)[:1200])
