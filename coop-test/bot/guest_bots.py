"""Coop-Teststrecke: Gast-Bots (Spieler 2) + Gastgeber-Simulationen.

Die Abläufe und Nachrichtenformen sind dem echten Spielcode nachgebaut
(js/mp.js Engine A, js/prisma-rallye/netz.js, neon-zusammen.html):
- Prisma Rallye: gameId "rallye", MP.mehrHost/joinMehr, Slot 1 = Basis-ID.
  Gast: hallo -> raum -> lauf -> bereit -> los -> h-Pakete/p-Ping -> Ziel -> auf.
- Tempel der Zwei: gameId "tempel3", MP.host/join (1:1).
  Nachrichten: pos (fast), act, gate, gem, progress, ping, win.
Die Bots sprechen die echte PeerJS-Cloud an (0.peerjs.com) und echte
WebRTC-DataChannels; BinaryPack-Serialisierung wie der echte Client.
"""
import asyncio
import time

from peerjs_client import Peer, wait_open

ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ"


def now_ms():
    return int(time.time() * 1000)


class Inbox:
    """Sammelt Nachrichten eines Kanals und erlaubt Warten auf Typen."""

    def __init__(self):
        self.msgs = []
        self._waiters = []

    def feed(self, ch, d):
        self.msgs.append((time.time(), d))
        for pred, fut in list(self._waiters):
            if not fut.done() and pred(d):
                fut.set_result(d)

    async def wait(self, typ, timeout=20, pred=None):
        def p(d):
            return isinstance(d, dict) and d.get("t") == typ and (pred is None or pred(d))
        for _, d in self.msgs:
            if p(d):
                return d
        fut = asyncio.get_event_loop().create_future()
        self._waiters.append((p, fut))
        try:
            return await asyncio.wait_for(fut, timeout)
        except asyncio.TimeoutError:
            return None

    def types(self):
        return [d.get("t") for _, d in self.msgs if isinstance(d, dict)]


# ---------------------------------------------------------------- Prisma ---
class PrismaHostSim:
    """Gastgeber-Verhalten nach netz.js (Lobby, Start, Ping-Antwort, Ende)."""

    def __init__(self, code):
        self.code = code
        self.peer = Peer(f"aban-rallye-{code}")
        self.main_in = Inbox()
        self.fast_in = Inbox()
        self.main = None
        self.fast = None
        self.leute = [{"w": "host-sim", "n": "GastgeberSim", "a": 0, "kart": "funke",
                       "lack": "feuer", "s": "funke", "h": 1, "k": 0}]
        self.nr = 0
        self.packs = []
        self.finished = asyncio.Event()
        self.probe_seen = []
        self.peer.on_connection = self._conn

    def _conn(self, ch):
        if ch.label == "probe":
            def on_probe(c, d):
                if isinstance(d, str) and '"__lobby?"' in d:
                    self.probe_seen.append(d)
                    c.send_raw_string('{"t":"__lobby","n":"GastgeberSim","p":1,"voll":false}')
            ch.on_message = on_probe
            return
        if ch.label == "fast":
            self.fast = ch
            ch.on_message = self.fast_in.feed
            ch.on_message = lambda c, d: (self.fast_in.feed(c, d), self._fast(d))
            return
        self.main = ch
        ch.on_message = lambda c, d: (self.main_in.feed(c, d), self._main(d))

    def _main(self, d):
        if not isinstance(d, dict):
            return
        if d.get("t") == "hallo":
            q = {"w": d.get("w", "gast"), "n": d.get("n", "Spieler"), "a": d.get("a", 0),
                 "kart": d.get("kart", "funke"), "lack": d.get("lack", "feuer"),
                 "s": d.get("s", "funke"), "h": d.get("h", 1), "k": 1}
            self.leute = [self.leute[0], q]
            self.main.send({"t": "raum", "l": self.leute,
                            "w": {"art": "rennen", "s": "bucht", "w": 1, "st": 1}, "p": {}})
        elif d.get("t") == "bereit" and d.get("nr") == self.nr:
            self.main.send({"t": "los", "nr": self.nr})

    def _fast(self, d):
        if not isinstance(d, dict):
            return
        if d.get("t") == "p":
            # Host antwortet auf dem Fast-Kanal mit q (netz.js: sendFastAn {t:"q",a})
            if self.fast:
                self.fast.send({"t": "q", "a": d.get("a")})
        elif d.get("t") == "h" and isinstance(d.get("d"), list):
            for pack in d["d"]:
                if isinstance(pack, list) and len(pack) == 23:
                    self.packs.append(pack)
                    if pack[21] and pack[21] > 0:
                        self.finished.set()

    async def start(self):
        await self.peer.start()

    def start_race(self):
        self.nr = 1
        self.main.send({"t": "lauf", "nr": self.nr, "l": self.leute,
                        "w": {"art": "rennen", "s": "bucht", "w": 1, "st": 1},
                        "saat": 4242, "p": {}})

    def end_race(self):
        self.main.send({"t": "auf", "p": {}})

    async def destroy(self):
        await self.peer.destroy()


class PrismaGuestBot:
    """Spieler 2 für Prisma Rallye — der eigentliche Bot unter Test."""

    def __init__(self, code):
        self.code = code
        self.peer = Peer()
        self.main_in = Inbox()
        self.fast_in = Inbox()
        self.main = None
        self.fast = None
        self.rtts = []

    async def join(self, timeout=25):
        await self.peer.start()
        self.main = await self.peer.connect(f"aban-rallye-{self.code}", reliable=True)
        self.main.on_message = self.main_in.feed
        if not await wait_open(self.main, timeout):
            return False
        self.fast = await self.peer.connect(f"aban-rallye-{self.code}", label="fast", reliable=False)
        self.fast.on_message = lambda c, d: (self.fast_in.feed(c, d), self._fast(d))
        await wait_open(self.fast, 10)
        return True

    def _fast(self, d):
        if isinstance(d, dict) and d.get("t") == "q" and isinstance(d.get("a"), (int, float)):
            self.rtts.append(now_ms() - d["a"])

    async def run_race(self, host, steps):
        # Lobby: hallo senden, raum erwarten
        self.main.send({"t": "hallo", "w": "bot-2712", "n": "TestBot", "a": 0,
                        "kart": "funke", "lack": "feuer", "s": "funke", "h": 1, "nr": 0})
        raum = await self.main_in.wait("raum", 20)
        steps["prisma_lobby_raum"] = bool(raum and isinstance(raum.get("l"), list) and len(raum["l"]) == 2)
        if not raum:
            return
        # Start: Host startet, Gast meldet bereit, Host gibt los
        host.start_race()
        lauf = await self.main_in.wait("lauf", 20)
        steps["prisma_start_lauf"] = bool(lauf and lauf.get("nr") == 1 and isinstance(lauf.get("l"), list))
        if not lauf:
            return
        self.main.send({"t": "bereit", "nr": 1})
        los = await self.main_in.wait("los", 20)
        steps["prisma_start_los"] = bool(los)
        if not los:
            return
        # Rennen: Positions-Pakete (23 Zahlen) + Ping p -> q
        pack = [1, 0.5, 10.0, 2.0, 0.0, 1.57, 12.0, 0.0, 0, 0, 0, 0.0, 1.0, 0.0, 0.0,
                0, 0, 0, 0, 0, 0.0, 0, 0.0]
        for i in range(6):
            pack[1] = 0.5 + i * 0.25
            pack[2] = 10.0 + i * 15.0
            self.fast.send({"t": "h", "nr": 1, "d": [list(pack)]})
            self.fast.send({"t": "p", "a": now_ms()})
            await asyncio.sleep(0.25)
        await asyncio.sleep(1.0)
        steps["prisma_sync_pakete_beim_host"] = len(host.packs)
        steps["prisma_ping_rtt_ms"] = self.rtts[-1] if self.rtts else None
        # Spielende: Ziel-Paket (fertig-Feld Index 21 > 0), dann "auf" vom Host
        pack[21] = 1.5
        self.fast.send({"t": "h", "nr": 1, "d": [list(pack)]})
        try:
            await asyncio.wait_for(host.finished.wait(), 10)
            steps["prisma_ziel_registriert"] = True
        except asyncio.TimeoutError:
            steps["prisma_ziel_registriert"] = False
        host.end_race()
        auf = await self.main_in.wait("auf", 15)
        steps["prisma_ende_auf"] = bool(auf)

    async def destroy(self):
        await self.peer.destroy()


# ---------------------------------------------------------------- Tempel ---
class TempelHostSim:
    """Gastgeber-Verhalten nach neon-zusammen.html (pos/act/gate/gem/progress/ping/win)."""

    def __init__(self, code):
        self.code = code
        self.peer = Peer(f"aban-tempel3-{code}")
        self.main_in = Inbox()
        self.fast_in = Inbox()
        self.main = None
        self.fast = None
        self.peer.on_connection = self._conn

    def _conn(self, ch):
        if ch.label == "fast":
            self.fast = ch
            ch.on_message = self.fast_in.feed
            return
        if ch.label == "probe":
            return
        self.main = ch
        ch.on_message = self.main_in.feed

    async def start(self):
        await self.peer.start()

    def send_win(self):
        state = {"gates": [True, False], "actions": [True, False, False, False, False, False],
                 "gems": [True, False]}
        self.main.send({"t": "win", "state": state, "secs": 123})

    async def destroy(self):
        await self.peer.destroy()


class TempelGuestBot:
    """Spieler 2 für Tempel der Zwei."""

    def __init__(self, code):
        self.code = code
        self.peer = Peer()
        self.main_in = Inbox()
        self.fast_in = Inbox()
        self.main = None
        self.fast = None

    async def join(self, timeout=25):
        await self.peer.start()
        self.main = await self.peer.connect(f"aban-tempel3-{self.code}", reliable=True)
        self.main.on_message = self.main_in.feed
        if not await wait_open(self.main, timeout):
            return False
        self.fast = await self.peer.connect(f"aban-tempel3-{self.code}", label="fast", reliable=False)
        self.fast.on_message = self.fast_in.feed
        await wait_open(self.fast, 10)
        return True

    async def run_coop(self, host, steps):
        # Positions-Sync über Fast-Kanal, beide Richtungen
        for i in range(5):
            self.fast.send({"t": "pos", "x": round(-5 + i * 1.5, 2), "z": round(-20 + i * 3.0, 2)})
            if host.fast:
                host.fast.send({"t": "pos", "x": 3.25, "z": -12.5})
            await asyncio.sleep(0.2)
        await asyncio.sleep(0.8)
        steps["tempel_pos_beim_host"] = len([1 for _, d in host.fast_in.msgs
                                            if isinstance(d, dict) and d.get("t") == "pos"])
        steps["tempel_pos_beim_gast"] = len([1 for _, d in self.fast_in.msgs
                                            if isinstance(d, dict) and d.get("t") == "pos"])
        # Koop-Aktionen auf dem Hauptkanal
        self.main.send({"t": "act", "slot": 1, "what": "lever"})
        self.main.send({"t": "gate", "i": 0})
        self.main.send({"t": "gem", "i": 0})
        self.main.send({"t": "progress", "state": {
            "gates": [True, False],
            "actions": [False, False, True, False, False, False],
            "gems": [True, False]}})
        self.main.send({"t": "ping"})
        await asyncio.sleep(1.0)
        got = host.main_in.types()
        steps["tempel_aktionen_beim_host"] = {t: got.count(t) for t in ("act", "gate", "gem", "progress", "ping")}
        # Spielende: Host meldet win
        host.send_win()
        win = await self.main_in.wait("win", 15)
        steps["tempel_win_empfangen"] = bool(win and isinstance(win.get("state"), dict)
                                             and isinstance(win.get("secs"), (int, float)))

    async def destroy(self):
        await self.peer.destroy()
