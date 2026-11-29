// Holt aus den Monatsarchiven von Binance (data.binance.vision, 1-Minuten-Kerzen) je Quartal die ersten ~8 Tage jedes Marktes.
// Technik: HTTP-Range auf den Anfang der ZIP-Datei, der Anfang wird roh entpackt (deflate). Nur Lesen. Aufruf: node holen.mjs <ausgabeordner>
import fs from 'node:fs'; import zlib from 'node:zlib';
const out = process.argv[2] || './daten', SYMS = ['BTCUSDT','ETHUSDT','SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT','ADAUSDT','AVAXUSDT','LINKUSDT','DOTUSDT','LTCUSDT','BCHUSDT','TRXUSDT'];
const MONATE = ['01','04','07','10'], BYTES = +process.env.BYTES || 760000, ZEILEN = +process.env.ZEILEN || 11520; // 8 Tage
fs.mkdirSync(out, { recursive: true });
const jobs = []; for (let y = 2017; y <= 2026; y++) for (const m of MONATE) { if (y === 2026 && +m > 10) continue; for (const s of SYMS) jobs.push([s, y, m]); }
function entpacke(b) {
  const n = b.readUInt16LE(26), m = b.readUInt16LE(28), meth = b.readUInt16LE(8); if (meth !== 8) throw Error('Methode ' + meth);
  const d = zlib.createInflateRaw(); // Rohdaten, Anfang reicht
  const r = zlib.inflateRawSync(b.subarray(30 + n + m), { finishFlush: zlib.constants.Z_SYNC_FLUSH });
  const zeilen = r.toString('latin1').split('\n'); zeilen.pop(); // letzte Zeile ist abgeschnitten
  return zeilen.slice(0, ZEILEN).map(z => z.split(',').slice(0, 7).map((v, i) => i === 0 || i === 6 ? Math.trunc(+v / (+v > 1e14 ? 1000 : 1)) : v));
}
let ok = 0, fehlt = 0, fehler = 0, i = 0;
async function arbeiter() {
  while (i < jobs.length) {
    const [s, y, m] = jobs[i++], f = `${out}/${s}-${y}-${m}.json`; if (fs.existsSync(f)) { ok++; continue; }
    try {
      const r = await fetch(`https://data.binance.vision/data/spot/monthly/klines/${s}/1m/${s}-1m-${y}-${m}.zip`, { headers: { Range: `bytes=0-${BYTES}` } });
      if (r.status === 404 || r.status === 403) { fehlt++; continue; }
      if (!r.ok && r.status !== 206) { fehler++; continue; }
      const k = entpacke(Buffer.from(await r.arrayBuffer())); if (k.length < 1000) { fehlt++; continue; }
      fs.writeFileSync(f, JSON.stringify(k)); ok++;
    } catch (e) { fehler++; if (fehler < 4) console.error(s, y, m, e.message); }
  }
}
await Promise.all(Array.from({ length: 8 }, arbeiter));
console.log(JSON.stringify({ auftraege: jobs.length, ok, fehlt_oder_zu_kurz: fehlt, fehler }));
