"""Minimaler PeerJS-Client (Engine-A-Protokoll von js/mp.js) auf aiortc.

Spricht das echte PeerJS-Cloud-Signaling (wss://0.peerjs.com) und echte
WebRTC-DataChannels. Daten werden wie beim echten Client binär serialisiert
(BinaryPack ~ msgpack). Nur Standardbibliothek + aiortc + websockets + msgpack.
"""
import asyncio
import json
import os
import random
import string
import sys
import uuid

DEBUG = os.environ.get("PJDEBUG")


def dbg(*a):
    if DEBUG:
        print("[pj]", *a, file=sys.stderr, flush=True)

import msgpack
import websockets
from aiortc import RTCPeerConnection, RTCSessionDescription, RTCIceServer, RTCConfiguration
from aiortc.sdp import candidate_from_sdp

BROKER = "wss://0.peerjs.com/peerjs?key=peerjs"
ICE = RTCConfiguration(iceServers=[
    RTCIceServer(urls="stun:stun.l.google.com:19302"),
    RTCIceServer(urls="stun:global.stun.twilio.com:3478"),
    RTCIceServer(urls=["turn:eu-0.turn.peerjs.com:3478", "turn:us-0.turn.peerjs.com:3478"],
                 username="peerjs", credential="peerjsp"),
])


def _rand(n, alpha=string.ascii_lowercase + string.digits):
    return "".join(random.choice(alpha) for _ in range(n))


def pack(obj):
    return msgpack.packb(obj, use_bin_type=True)


def unpack(data):
    if isinstance(data, (bytes, bytearray)):
        return msgpack.unpackb(bytes(data), raw=False, strict_map_key=False)
    return data


class Channel:
    def __init__(self, dc, conn_id, label, peer_id):
        self.dc = dc
        self.conn_id = conn_id
        self.label = label
        self.peer_id = peer_id
        self.on_message = None
        self.on_open = None
        self.is_open = False

        @dc.on("open")
        def _open():
            self.is_open = True
            if self.on_open:
                self.on_open(self)

        @dc.on("message")
        def _msg(data):
            if self.on_message:
                self.on_message(self, unpack(data))

        @dc.on("close")
        def _close():
            self.is_open = False

    def send(self, obj):
        self.dc.send(pack(obj))

    def send_raw_string(self, s):
        # Wie mp.js-Probe: JSON-String wird als Wert serialisiert gesendet.
        self.dc.send(pack(s))

    def close(self):
        try:
            self.dc.close()
        except Exception:
            pass


class Peer:
    """Ein PeerJS-Peer: registriert eine ID beim Broker, nimmt Verbindungen an / baut sie auf."""

    def __init__(self, peer_id=None):
        self.id = peer_id or str(uuid.uuid4())
        self.token = _rand(12)
        self.ws = None
        self.pcs = {}          # connectionId -> RTCPeerConnection
        self.channels = {}     # connectionId -> Channel
        self.on_connection = None  # fn(Channel) bei eingehender Verbindung
        self.errors = []
        self.seen = []  # (zeit, typ, src) aller Signaling-Nachrichten
        self._open_evt = asyncio.Event()
        self._tasks = []

    async def start(self):
        url = f"{BROKER}&id={self.id}&token={self.token}"
        self.ws = await websockets.connect(url, ping_interval=20, ping_timeout=20)
        t = asyncio.create_task(self._loop())
        self._tasks.append(t)
        await asyncio.wait_for(self._open_evt.wait(), timeout=20)
        return self.id

    async def _loop(self):
        try:
            async for raw in self.ws:
                try:
                    msg = json.loads(raw)
                except Exception:
                    continue
                import time as _t
                self.seen.append((_t.time(), msg.get("type"), msg.get("src")))
                dbg(self.id, "recv", msg.get("type"), "from", msg.get("src"))
                try:
                    await self._handle(msg)
                except Exception as e:
                    dbg(self.id, "handle-error", type(e).__name__, e)
        except Exception as e:
            dbg(self.id, "ws-loop-error", type(e).__name__, e)

    async def _handle(self, msg):
        typ = msg.get("type")
        src = msg.get("src")
        payload = msg.get("payload") or {}
        if typ == "OPEN":
            self._open_evt.set()
        elif typ == "OFFER":
            await self._answer(src, payload)
        elif typ == "ANSWER":
            pc = self.pcs.get(payload.get("connectionId"))
            if pc:
                await pc.setRemoteDescription(RTCSessionDescription(
                    sdp=payload["sdp"]["sdp"], type=payload["sdp"]["type"]))
        elif typ == "CANDIDATE":
            pc = self.pcs.get(payload.get("connectionId"))
            cand = payload.get("candidate") or {}
            if pc and cand.get("candidate"):
                try:
                    c = candidate_from_sdp(cand["candidate"].split(":", 1)[1])
                    c.sdpMid = cand.get("sdpMid")
                    c.sdpMLineIndex = cand.get("sdpMLineIndex")
                    await pc.addIceCandidate(c)
                except Exception:
                    pass
        elif typ in ("EXPIRE", "ERROR", "ID-TAKEN", "INVALID-KEY"):
            self.errors.append(msg)

    async def _wait_ice(self, pc):
        if pc.iceGatheringState == "complete":
            return
        fut = asyncio.get_event_loop().create_future()

        @pc.on("icegatheringstatechange")
        def _chg():
            if pc.iceGatheringState == "complete" and not fut.done():
                fut.set_result(True)

        try:
            await asyncio.wait_for(fut, timeout=8)
        except asyncio.TimeoutError:
            pass

    async def connect(self, dst_id, label=None, reliable=True):
        conn_id = "dc_" + _rand(13)
        label = label or conn_id
        pc = RTCPeerConnection(configuration=ICE)
        self.pcs[conn_id] = pc
        if reliable:
            dc = pc.createDataChannel(label, ordered=True)
        else:
            dc = pc.createDataChannel(label, ordered=False, maxRetransmits=0)
        ch = Channel(dc, conn_id, label, dst_id)
        self.channels[conn_id] = ch

        @pc.on("icecandidate")
        async def _ice(cand):
            if cand:
                await self._send({
                    "type": "CANDIDATE", "dst": dst_id,
                    "payload": {"candidate": {
                        "candidate": "candidate:" + cand.to_sdp(),
                        "sdpMid": cand.sdpMid, "sdpMLineIndex": cand.sdpMLineIndex},
                        "type": "data", "connectionId": conn_id}})

        offer = await pc.createOffer()
        await pc.setLocalDescription(offer)
        await self._wait_ice(pc)
        await self._send({
            "type": "OFFER", "dst": dst_id,
            "payload": {"sdp": {"type": pc.localDescription.type, "sdp": pc.localDescription.sdp},
                        "type": "data", "connectionId": conn_id, "label": label,
                        "reliable": reliable, "serialization": "binary",
                        "metadata": {}, "browser": "PeerJS"}})
        return ch

    async def _answer(self, src, payload):
        conn_id = payload.get("connectionId")
        pc = RTCPeerConnection(configuration=ICE)
        self.pcs[conn_id] = pc
        label = payload.get("label") or conn_id

        @pc.on("datachannel")
        def _dc(dc):
            ch = Channel(dc, conn_id, dc.label or label, src)
            self.channels[conn_id] = ch
            if self.on_connection:
                self.on_connection(ch)

        @pc.on("icecandidate")
        async def _ice(cand):
            if cand:
                await self._send({
                    "type": "CANDIDATE", "dst": src,
                    "payload": {"candidate": {
                        "candidate": "candidate:" + cand.to_sdp(),
                        "sdpMid": cand.sdpMid, "sdpMLineIndex": cand.sdpMLineIndex},
                        "type": "data", "connectionId": conn_id}})

        await pc.setRemoteDescription(RTCSessionDescription(
            sdp=payload["sdp"]["sdp"], type=payload["sdp"]["type"]))
        answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)
        await self._wait_ice(pc)
        await self._send({
            "type": "ANSWER", "dst": src,
            "payload": {"sdp": {"type": pc.localDescription.type, "sdp": pc.localDescription.sdp},
                        "type": "data", "connectionId": conn_id, "browser": "PeerJS"}})

    async def _send(self, obj):
        if self.ws:
            await self.ws.send(json.dumps(obj))

    async def destroy(self):
        for pc in list(self.pcs.values()):
            try:
                await pc.close()
            except Exception:
                pass
        for t in self._tasks:
            t.cancel()
        if self.ws:
            try:
                await self.ws.close()
            except Exception:
                pass


async def wait_open(ch, timeout=25):
    fut = asyncio.get_event_loop().create_future()

    def _o(c):
        if not fut.done():
            fut.set_result(True)

    prev = ch.on_open

    def _both(c):
        if prev:
            prev(c)
        _o(c)

    ch.on_open = _both
    if ch.is_open:
        return True
    try:
        await asyncio.wait_for(fut, timeout=timeout)
        return True
    except asyncio.TimeoutError:
        return False
