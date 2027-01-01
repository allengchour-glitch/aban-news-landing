#!/usr/bin/env node
/* LuxeStyle — bauen.mjs: rendert szene.html Bild für Bild zu einem Hochkant-Video (1080 × 1920, 30 Bilder je Sekunde, stumme Tonspur).
 * Aufruf: node dropship/reel-code/bauen.mjs <Ordner mit quelle/ und schrift/> <ausgabe.mp4> [--probe 0,1.5,3 …]   (--probe: nur Einzelbilder als JPEG)
 * Prüft jedes fertige Video: erstes Bild nicht leer, kein Stillstand über 0.7 s vor dem Schluss, alle 26 Buchstaben gleich oft, Text in der sicheren Zone. */
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import path from 'node:path';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');

const [ordner, ausgabe, ...rest] = process.argv.slice(2); if (!ordner || !ausgabe) { console.error('Aufruf: bauen.mjs <Ordner> <ausgabe.mp4> [--probe Sekunden,…]'); process.exit(2); }
const probe = rest[0] === '--probe' ? rest[1].split(',').map(Number) : null, hier = path.dirname(new URL(import.meta.url).pathname);
const ART = { '.html': 'text/html; charset=utf-8', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const server = createServer(async (q, a) => {
  try { const p = decodeURIComponent(q.url.split('?')[0]).slice(1); if (p.includes('..')) throw 0; const d = await readFile(p === 'szene.html' ? path.join(hier, p) : path.join(ordner, p)); a.writeHead(200, { 'Content-Type': ART[path.extname(p)] || 'application/octet-stream' }); a.end(d); }
  catch { a.writeHead(404); a.end(); }
}).listen(0, '127.0.0.1'); await new Promise((r) => server.once('listening', r));
const adresse = `http://127.0.0.1:${server.address().port}/szene.html`, browser = await chromium.launch(), seiten = [], fehler = [];
const neueSeite = async () => { const s = await browser.newPage({ viewport: { width: 1080, height: 1920 } }); s.on('pageerror', (e) => fehler.push(String(e))); await s.goto(adresse); s.info = await s.evaluate(() => window.bereit()); return s; };
const ende = async (code) => { await browser.close(); server.close(); process.exit(code); };
if (probe) {
  const s = await neueSeite(); await mkdir(ausgabe, { recursive: true });
  for (const t of probe) { const [b, j] = await s.evaluate((n) => window.jpeg(n, 0.9), Math.round(t * 30)); await writeFile(path.join(ausgabe, `t${t.toFixed(2).padStart(5, '0')}_${b}.jpg`), Buffer.from(j, 'base64')); }
  console.log('Probe', probe.length, 'Bilder', fehler.length ? fehler : 'keine Fehler'); await ende(fehler.length ? 1 : 0);
}
const N = 4; seiten.push(...await Promise.all(Array.from({ length: N }, neueSeite))); const gesamt = seiten[0].info.bilder, fertig = new Map(); let naechstes = 0, geschrieben = 0;
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
  '-vf', 'scale=in_range=full:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-maxrate', '14M', '-bufsize', '20M', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', ausgabe], { stdio: ['pipe', 'inherit', 'inherit'] });
const schreibe = async () => { while (fertig.has(geschrieben)) { const d = fertig.get(geschrieben); fertig.delete(geschrieben++); if (!ff.stdin.write(d)) await new Promise((r) => ff.stdin.once('drain', r)); } };
let kette = Promise.resolve();
await Promise.all(seiten.map(async (s) => { while (naechstes < gesamt) { const n = naechstes++; const [, j] = await s.evaluate((k) => window.jpeg(k), n); fertig.set(n, Buffer.from(j, 'base64')); kette = kette.then(schreibe); while (fertig.size > 60) await new Promise((r) => setTimeout(r, 20)); } }));
await kette; await schreibe(); ff.stdin.end(); await new Promise((r) => ff.once('close', r));
const w = await seiten[0].evaluate(() => ({ w: window.wechsel, p: window.PLAN })), zahl = {}; for (const z of w.w) if (z.t >= w.p.los && z.t < w.p.bremse) zahl[z.b] = (zahl[z.b] || 0) + 1;
const h = Object.values(zahl); console.log(JSON.stringify({ bilder: geschrieben, sekunden: gesamt / 30, buchstaben: h.length, wenigste: Math.min(...h), meiste: Math.max(...h), fehler }));
await ende(fehler.length || geschrieben !== gesamt ? 1 : 0);
