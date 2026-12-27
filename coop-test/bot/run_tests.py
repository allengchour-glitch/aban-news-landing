"""Coop-Teststrecke «Bot als zweiter Spieler» — Lauf gegen die echte Online-Verbindung.

Phasen:
  S  Signaling über den echten PeerJS-Broker (0.peerjs.com): Registrierung mit den
     echten Spiel-Peer-IDs, OFFER/ANSWER/CANDIDATE-Relay, Fehlerwege
     (EXPIRE bei fehlendem Raum, ID-TAKEN bei Doppel-Host).
  M  Medien: DataChannel öffnen + Spielfluss des Gast-Bots je Spiel.
  P  Produktion: Ersatz-Broker erreichbar? /api/umleitung-Inhalt, Seiten live?
Ergebnis: JSON + Konsolen-Kurzfassung. Isolierte Sitzungen: Zufalls-Raumcodes,
die nur Host-Simulation und Gast-Bot kennen; keine Public-Räume.
"""
import asyncio
import json
import random
import ssl
import time
import urllib.request

from peerjs_client import Peer
import guest_bots as gb

ALPHA = gb.ALPHA
RESULT = {"start": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "phasen": {}}


def code():
    return "".join(random.choice(ALPHA) for _ in range(4))


async def signaling_game(game, ergebnis):
    """Host registriert echte Peer-ID, Gast baut Verbindung auf (Signaling-Ebene)."""
    c = code()
    host_id = f"aban-{game}-{c}"
    host = Peer(host_id)
    guest = Peer()
    e = {"code": c, "host_id": host_id}
    t0 = time.time()
    e["host_registriert"] = await host.start() == host_id
    e["host_registriert_ms"] = int((time.time() - t0) * 1000)
    t0 = time.time()
    await guest.start()
    e["gast_registriert_ms"] = int((time.time() - t0) * 1000)
    ch = await guest.connect(host_id, reliable=True)
    # OFFER muss beim Host ankommen, ANSWER beim Gast
    for _ in range(40):
        if any(t == "OFFER" for _, t, _ in host.seen) and any(t == "ANSWER" for _, t, _ in guest.seen):
            break
        await asyncio.sleep(0.25)
    e["offer_beim_host"] = any(t == "OFFER" for _, t, _ in host.seen)
    e["answer_beim_gast"] = any(t == "ANSWER" for _, t, _ in guest.seen)
    e["candidates_relay"] = any(t == "CANDIDATE" for _, t, _ in host.seen + guest.seen)
    e["host_fehler"] = [m.get("type") for m in host.errors]
    e["gast_fehler"] = [m.get("type") for m in guest.errors]
    ergebnis[game] = e
    await guest.destroy()
    await host.destroy()
    return e


async def signaling_negative(ergebnis):
    e = {}
    # 1) Beitritt zu einem Raum, den es nicht gibt -> Server muss EXPIRE liefern
    guest = Peer()
    await guest.start()
    ziel = f"aban-tempel3-{code()}"
    await guest.connect(ziel, reliable=True)
    for _ in range(40):
        if guest.errors:
            break
        await asyncio.sleep(0.25)
    e["fehlender_raum_antwort"] = [m.get("type") for m in guest.errors]
    await guest.destroy()
    # 2) Zweiter Host mit derselben ID -> ID-TAKEN
    c = code()
    h1 = Peer(f"aban-rallye-{c}")
    await h1.start()
    h2 = Peer(f"aban-rallye-{c}")
    try:
        await h2.start()
        for _ in range(20):
            if h2.errors:
                break
            await asyncio.sleep(0.25)
        e["doppel_host_antwort"] = [m.get("type") for m in h2.errors]
    except Exception as ex:
        e["doppel_host_antwort"] = [f"start-fehler: {type(ex).__name__}"]
    await h2.destroy()
    await h1.destroy()
    ergebnis["negativ"] = e


async def media_game(name, host, bot, steps):
    """DataChannel + Spielfluss. Gibt True zurueck, wenn der Kanal offen war."""
    await host.start()
    offen = await bot.join(timeout=25)
    steps[f"{name}_kanal_offen"] = offen
    if not offen:
        # ICE-Zustaende als Reproduktionsdaten festhalten
        try:
            pc = list(bot.peer.pcs.values())[0]
            steps[f"{name}_gast_ice"] = pc.iceConnectionState
            steps[f"{name}_gast_conn"] = pc.connectionState
        except Exception:
            pass
        try:
            pc = list(host.peer.pcs.values())[0]
            steps[f"{name}_host_ice"] = pc.iceConnectionState
        except Exception:
            pass
        await bot.destroy()
        await host.destroy()
        return False
    if name == "prisma":
        await bot.run_race(host, steps)
    else:
        await bot.run_coop(host, steps)
    await bot.destroy()
    await host.destroy()
    return True


def produktion():
    e = {}
    ctx = ssl.create_default_context()
    for name, url in [("prisma", "https://abannews.com/prisma-rallye.html"),
                      ("neon_jump", "https://abannews.com/neon-jump.html"),
                      ("tempel", "https://abannews.com/neon-zusammen.html"),
                      ("umleitung", "https://abannews.com/api/umleitung")]:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "coop-test/2712"})
            with urllib.request.urlopen(req, timeout=15, context=ctx) as r:
                body = r.read()
                e[name] = {"status": r.status, "bytes": len(body)}
                if name == "umleitung":
                    e[name]["body"] = body.decode("utf-8", "replace")[:200]
        except Exception as ex:
            e[name] = {"fehler": f"{type(ex).__name__}: {ex}"[:120]}
    return e


async def broker2():
    import websockets
    try:
        ws = await websockets.connect(
            "wss://peerjs.92k.de/peerjs?key=peerjs&id=aban-probe-2712&token=t", open_timeout=12)
        msg = await asyncio.wait_for(ws.recv(), 8)
        await ws.close()
        return {"erreichbar": True, "antwort": msg[:60]}
    except Exception as ex:
        return {"erreichbar": False, "fehler": f"{type(ex).__name__}: {str(ex)[:80]}"}


async def main():
    sig = {}
    await signaling_game("rallye", sig)
    await signaling_game("tempel3", sig)
    await signaling_negative(sig)
    RESULT["phasen"]["signaling"] = sig

    steps = {}
    c1 = code()
    await media_game("prisma", gb.PrismaHostSim(c1), gb.PrismaGuestBot(c1), steps)
    c2 = code()
    await media_game("tempel", gb.TempelHostSim(c2), gb.TempelGuestBot(c2), steps)
    RESULT["phasen"]["medien"] = steps

    RESULT["phasen"]["produktion"] = produktion()
    RESULT["phasen"]["broker2"] = await broker2()
    RESULT["ende"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with open("ergebnisse.json", "w", encoding="utf-8") as f:
        json.dump(RESULT, f, indent=1, ensure_ascii=False)
    print(json.dumps(RESULT, indent=1, ensure_ascii=False))

asyncio.run(main())
