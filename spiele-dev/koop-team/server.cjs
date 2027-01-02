// Testserver für «Zu zweit»: die Website mit den echten _headers-Regeln und zwei PeerJS-Vermittler
// (/m0/, /m1/) mit demselben Protokoll wie 0.peerjs.com. Nur für Tests auf diesem Rechner.
const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const WebSocket = require("ws"); // kommt mit den Entwicklungspaketen, Fassung 7 oder 8
const ROOT = path.resolve(__dirname, "../..");
// FASSUNG=origin/main liefert geänderte Dateien in der alten Fassung aus: für Vergleiche vorher und nachher.
const { execFileSync } = require("node:child_process");
const git = (...a) => execFileSync("git", ["-C", ROOT, ...a], { maxBuffer: 1 << 28 });
const FASSUNG = process.env.FASSUNG;
const geaendert = new Set(FASSUNG ? String(git("diff", "--name-only", FASSUNG)).split("\n") : []);
const FRIST = 5000; // so lange hebt der echte Dienst Nachrichten für Abwesende auf

const regeln = [];
for (const zeile of fs.readFileSync(path.join(ROOT, "_headers"), "utf8").split("\n")) {
  if (!zeile.trim() || zeile.trim().startsWith("#")) continue;
  if (!/^\s/.test(zeile)) regeln.push({ muster: zeile.trim(), zeilen: [] });
  else regeln.at(-1)?.zeilen.push(zeile.trim());
}
function kopf(url) {
  const aus = {};
  for (const r of regeln) {
    const re = new RegExp("^" + r.muster.split("*").map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join(".*") + "$");
    if (!re.test(url)) continue;
    for (const z of r.zeilen) {
      if (z.startsWith("! ")) delete aus[z.slice(2).toLowerCase()];
      else if (z.indexOf(":") > 0) aus[z.slice(0, z.indexOf(":")).toLowerCase()] = z.slice(z.indexOf(":") + 1).trim();
    }
  }
  return aus;
}
const ART = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".webp": "image/webp", ".png": "image/png", ".json": "application/json", ".mp3": "audio/mpeg", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".woff2": "font/woff2" };

// Die echte Funktion functions/api/arcade-online.js mit einem Speicher im Arbeitsspeicher.
const speicher = new Map();
const KV = {
  getWithMetadata: async (k) => ({ metadata: speicher.get(k)?.bis > Date.now() ? speicher.get(k).metadata : null }),
  put: async (k, v, o = {}) => void speicher.set(k, { v, metadata: o.metadata, bis: Date.now() + (o.expirationTtl || 1e6) * 1000 }),
  get: async (k) => (speicher.get(k)?.bis > Date.now() ? JSON.parse(speicher.get(k).v) : null),
  delete: async (k) => void speicher.delete(k),
  list: async ({ prefix }) => ({ list_complete: true, keys: [...speicher].filter(([k, e]) => k.startsWith(prefix) && e.bis > Date.now()).map(([name, e]) => ({ name, metadata: e.metadata })) }),
};
const funktionen = new Map();
async function online(req, res) {
  const datei = req.url.split("?")[0] === "/api/versteck-gruppen" ? "versteck-gruppen" : "arcade-online";
  if(!funktionen.has(datei)) funktionen.set(datei,import("data:text/javascript;base64," + fs.readFileSync(path.join(ROOT, "functions/api/"+datei+".js")).toString("base64")));
  const funktion = funktionen.get(datei);
  const teile = [];
  for await (const t of req) teile.push(t);
  const a = await (await funktion).onRequest({
    env: { RIFT_KV: KV },
    request: new Request("http://" + req.headers.host + req.url, { method: req.method, headers: req.headers, body: req.method === "POST" ? Buffer.concat(teile) : undefined }),
  });
  res.writeHead(a.status, { "Content-Type": "application/json", "Cache-Control": "no-store" }).end(await a.text());
}

function starten(port = 0) {
  const vermittler = [0, 1].map(() => ({ an: true, wer: new Map(), post: new Map(), anmeldungen: 0 }));
  const server = http.createServer((req, res) => {
    const u = new URL(req.url, "http://x");
    const m = /^\/m([01])\/peerjs\/id$/.exec(u.pathname);
    if (m) {
      if (!vermittler[m[1]].an) return res.writeHead(503).end();
      return res.writeHead(200, { "Content-Type": "text/plain" }).end(crypto.randomUUID());
    }
    if (u.pathname === "/api/arcade-online" || u.pathname === "/api/versteck-gruppen") return void online(req, res);
    // Wie Cloudflare Pages: Adressen mit .html leiten mit 308 auf die ohne .html um.
    if (u.pathname.endsWith(".html"))
      return res.writeHead(308, { Location: u.pathname.replace(/(?:(\/)index)?\.html$/, "$1") + u.search }).end();
    let datei = decodeURIComponent(u.pathname);
    if (datei.endsWith("/")) datei += "index.html";
    else if (!path.extname(datei)) datei += ".html";
    datei = path.resolve(ROOT, "." + datei);
    if (!datei.startsWith(ROOT + path.sep) || !fs.existsSync(datei) || !fs.statSync(datei).isFile())
      return res.writeHead(404).end("Nicht gefunden");
    res.writeHead(200, { ...kopf(u.pathname), "Content-Type": ART[path.extname(datei)] || "application/octet-stream", "Cache-Control": "no-store" });
    const rel = path.relative(ROOT, datei);
    if (geaendert.has(rel)) return res.end(git("show", FASSUNG + ":" + rel));
    fs.createReadStream(datei).pipe(res);
  });
  const wss = new WebSocket.Server({ noServer: true });
  server.on("upgrade", (req, socket, rest) => {
    const u = new URL(req.url, "http://x"),
      m = /^\/m([01])\/peerjs$/.exec(u.pathname),
      v = m && vermittler[m[1]];
    if (!v || !v.an) return socket.destroy();
    wss.handleUpgrade(req, socket, rest, (ws) => {
      const id = u.searchParams.get("id"),
        token = u.searchParams.get("token"),
        alt = v.wer.get(id);
      const sende = (z, o) => z.readyState === 1 && z.send(JSON.stringify(o));
      if (alt && alt.token !== token) {
        sende(ws, { type: "ID-TAKEN", payload: { msg: "ID is taken" } });
        return ws.close();
      }
      v.anmeldungen++;
      v.wer.set(id, { ws, token });
      sende(ws, { type: "OPEN" });
      for (const o of v.post.get(id) || []) sende(ws, o);
      v.post.delete(id);
      ws.on("message", (roh) => {
        const o = JSON.parse(roh);
        if (o.type === "HEARTBEAT") return;
        const n = { type: o.type, src: id, dst: o.dst, payload: o.payload },
          ziel = v.wer.get(o.dst);
        if (ziel) return sende(ziel.ws, n);
        if (["LEAVE", "EXPIRE"].includes(o.type)) return;
        const liste = v.post.get(o.dst) || [];
        liste.push(n);
        v.post.set(o.dst, liste);
        setTimeout(() => {
          const l = v.post.get(o.dst);
          if (!l?.includes(n)) return;
          l.splice(l.indexOf(n), 1);
          if (o.type === "OFFER") sende(ws, { type: "EXPIRE", src: o.dst, dst: id });
        }, FRIST);
      });
      ws.on("close", () => {
        if (v.wer.get(id)?.ws === ws) v.wer.delete(id);
      });
    });
  });
  return new Promise((ok) =>
    server.listen(port, "127.0.0.1", () =>
      ok({
        url: "http://127.0.0.1:" + server.address().port,
        vermittler,
        aus(nr) {
          vermittler[nr].an = false;
          for (const { ws } of vermittler[nr].wer.values()) ws.terminate();
        },
        zu() {
          for (const c of wss.clients) c.terminate();
          server.closeAllConnections?.();
          return new Promise((r) => server.close(r));
        },
      }),
    ),
  );
}
module.exports = { starten };
if (require.main === module)
  starten(Number(process.env.PORT) || 8160).then((s) => console.log("Testserver: " + s.url + "/spiele.html"));
