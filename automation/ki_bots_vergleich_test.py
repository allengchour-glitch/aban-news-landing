#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import ki_bots_vergleich as k
n = 0
def ok(c, m):
    global n; n += 1
    if not c: print("FAIL", m); sys.exit(1)
S = {"strategien": {"KI-Bot": {"eintraege": [{"stand": "a", "depot": 100}, {"stand": "b", "depot": 110}]},
                    "Ausgleich": {"eintraege": [{"stand": "a", "depot": 100}, {"stand": "b", "depot": 90}]},
                    "Leer": {"eintraege": [{"stand": "a", "depot": 100}]}}}
s = k.schatten(S)
ok(len(s) == 2, "Strategie mit einem Eintrag wird übersprungen")
ok(abs(dict((x[0], x[3]) for x in s)["KI-Bot"] - 10.0) < 1e-9, "Rendite +10 %")
T = {"entscheide": [{"kurse": {"btc": 100.0, "eth": 50.0}}, {"kurse": {"btc": 80.0, "eth": 55.0}}]}
t = k.trader(T)
ok(abs(t["btc"][2] + 20.0) < 1e-9 and abs(t["eth"][2] - 10.0) < 1e-9, "Kursverlauf BTC -20 %, ETH +10 %")
ok(k.trader({"entscheide": [{"kurse": {"btc": 1.0, "eth": 1.0}}]}) == {}, "ein Eintrag: kein Vergleich")
b = k.bericht(s, t, 2)
ok("+20.0 Punkte gegen Ausgleich" in b, "Abstand zur Vergleichslinie: " + b)
ok("kein Beleg für einen Vorteil" in b and "Ergebnis des Bots steht nicht im Logbuch" in b, "ehrliche Grenzen im Text")
ok(k.rendite(0, 5) is None, "Start 0 gibt None")
import datetime as dt
mo, mi = dt.datetime(2026, 12, 7, tzinfo=dt.timezone.utc), dt.datetime(2026, 12, 9, tzinfo=dt.timezone.utc)
ok(k.soll_senden(mo, True) and not k.soll_senden(mi, True) and not k.soll_senden(mo, False), "Senden nur montags und nur mit Schalter")
gesendet = []
ok(k.telegram_senden("x", "tok", "chat", post=lambda u, d: (gesendet.append((u, d)), 200)[1]) is True and gesendet[0][1]["text"] == "x" and "bottok" in gesendet[0][0], "Telegram-Aufruf")
def kaputt(u, d): raise OSError("netz")
ok(k.telegram_senden("x", "tok", "chat", post=kaputt) is False, "Netzfehler bricht nicht ab")
print(f"ok Prüfungen KI-Bots-Vergleich: {n}")
