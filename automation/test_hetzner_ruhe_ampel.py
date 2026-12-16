#!/usr/bin/env python3
"""Selbsttest hetzner_ruhe (16.12.2026): Karte «bot_still» in «Ruhen» → Hetzner-Alarme still, 1×/Woche ℹ️; sonst voller Alarm."""
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import betreiber_ampel as A

d = tempfile.mkdtemp()
st = os.path.join(d, "s.json")
posten = [("bot_puls", "⚠️ BOT STILL"), ("server_platte_netz", "⚠️ SERVER-PLATTE"), ("server_waechter", "🖥️ STILL"), ("ki_antworten", "x")]
F = []
def ok(n, b):
    print(("  OK   " if b else "  FEHL ") + n); b or F.append(n)
r = A.hetzner_ruhe(posten, ruht=False, jetzt=1e9, stand_pfad=st)
ok("nicht ruhend → unverändert", r == posten)
r = A.hetzner_ruhe(posten, ruht=True, jetzt=1e9, stand_pfad=st)
ok("ruhend erster Lauf → 1 ℹ️ statt 3 ⚠️", [n for n, _ in r] == ["ki_antworten", "hetzner_ruhe"] and "BOT STILL" not in json.dumps(r))
r = A.hetzner_ruhe(posten, ruht=True, jetzt=1e9 + 3600, stand_pfad=st)
ok("ruhend 1 h später → still", [n for n, _ in r] == ["ki_antworten"])
r = A.hetzner_ruhe(posten, ruht=True, jetzt=1e9 + 7 * 86400, stand_pfad=st)
ok("nach 7 Tagen → wieder 1 ℹ️", [n for n, _ in r] == ["ki_antworten", "hetzner_ruhe"])
it = os.path.join(d, "i.json")
json.dump({"gruppen": [{"titel": "Ruhen (nur wenn du es wieder willst)", "items": [{"id": "bot_still"}]}]}, open(it, "w"))
ok("items: Karte in Ruhen → ruht", A.hetzner_ruht(it))
json.dump({"gruppen": [{"titel": "Jetzt", "items": [{"id": "bot_still"}]}]}, open(it, "w"))
ok("items: Karte in Jetzt → voller Alarm", not A.hetzner_ruht(it))
ok("items fehlt → voller Alarm", not A.hetzner_ruht(os.path.join(d, "fehlt.json")))
print("SELBSTTEST", "OK" if not F else f"FEHLER {F}")
sys.exit(1 if F else 0)
