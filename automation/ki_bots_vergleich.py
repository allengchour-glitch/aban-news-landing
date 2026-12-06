#!/usr/bin/env python3
"""Vergleich der KI-Bots (nur lesend, Spielgeld): Schattenkonto-Strategien und KI-Trader gegen eine passive Vergleichslinie.

Liest data/ki-bot-schatten.json (Verlauf je Strategie) und data/ki-cloud/ki-trader.json (Kurse der Einschätzungen).
Passive Vergleichslinie = Strategie «Ausgleich» (gleichgewichtet, kein Eingreifen); KI-Trader gegen den reinen Kursverlauf
von BTC und ETH seit der ersten Einschätzung. Gibt Text aus; ändert nichts. Wenige Wochen Spielgeld belegen keinen Vorteil.
"""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

BASIS = "Ausgleich"


def rendite(a, b):
    return (b / a - 1.0) * 100.0 if a else None


def schatten(daten):
    """[(name, start, ende, rendite %)] je Strategie mit mindestens zwei Einträgen."""
    out = []
    for name, v in (daten.get("strategien") or {}).items():
        e = [x for x in v.get("eintraege") or [] if isinstance(x.get("depot"), (int, float))]
        if len(e) >= 2:
            out.append((name, e[0]["stand"], e[-1]["stand"], rendite(e[0]["depot"], e[-1]["depot"])))
    return out


def trader(daten):
    """Kursverlauf BTC/ETH von der ersten bis zur letzten Einschätzung: {coin: (von, bis, %)}; leer bei weniger als 2 Einträgen."""
    e = [x for x in daten.get("entscheide") or [] if isinstance(x.get("kurse"), dict)]
    if len(e) < 2:
        return {}
    return {c: (e[0]["kurse"][c], e[-1]["kurse"][c], rendite(e[0]["kurse"][c], e[-1]["kurse"][c])) for c in ("btc", "eth") if c in e[0]["kurse"] and c in e[-1]["kurse"]}


def bericht(sch, tr, n_trader):
    z = ["KI-Bots (Spielgeld, kein Beleg für einen Vorteil):"]
    basis = next((r for n, _, _, r in sch if n == BASIS), None)
    for n, a, b, r in sch:
        zusatz = "" if basis is None or n == BASIS else f" ({r - basis:+.1f} Punkte gegen {BASIS})"
        z.append(f"- {n}: {r:+.1f} % ({a} bis {b}){zusatz}")
    if tr:
        z.append(f"- KI-Trader ({n_trader} Einschätzungen): Markt BTC {tr['btc'][2]:+.1f} %, ETH {tr['eth'][2]:+.1f} % im selben Zeitraum; Ergebnis des Bots steht nicht im Logbuch" if "btc" in tr and "eth" in tr else "- KI-Trader: Kursdaten unvollständig")
    return "\n".join(z)


def soll_senden(heute, senden_an):
    """Nur montags und nur, wenn der Lauf ausdrücklich senden soll (BERICHT_SENDEN=1)."""
    return bool(senden_an) and heute.weekday() == 0


def telegram_senden(text, token, chat, post=None):
    """Schickt den Text per Telegram. Gibt True bei Erfolg zurück; Fehler brechen nie ab."""
    def _post(url, daten):
        req = urllib.request.Request(url, data=urllib.parse.urlencode(daten).encode())
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    try:
        return (post or _post)(f"https://api.telegram.org/bot{token}/sendMessage", {"chat_id": chat, "text": text}) == 200
    except Exception:
        return False


def main(pfad_s="data/ki-bot-schatten.json", pfad_t="data/ki-cloud/ki-trader.json", heute=None):
    s = json.load(open(pfad_s, encoding="utf-8"))
    t = json.load(open(pfad_t, encoding="utf-8"))
    text = bericht(schatten(s), trader(t), len(t.get("entscheide") or []))
    print(text)
    tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    heute = heute or dt.datetime.now(dt.timezone.utc)
    if soll_senden(heute, os.environ.get("BERICHT_SENDEN") == "1") and tok and chat:
        print("Telegram:", "gesendet" if telegram_senden(text, tok, chat) else "nicht gesendet")


if __name__ == "__main__":
    sys.exit(main())
