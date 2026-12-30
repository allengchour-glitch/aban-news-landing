// Rendert Zeichnungen (Folien) als PNG mit durchsichtigem Grund.
//   node tools/anime/folien.mjs <liste.json> <zielordner> <skript.js> [weitere.js]
// Ein Eintrag: { n: Dateiname, f: Zeichenfunktion, p: Parameter, b, h: Groesse (Vorgabe 1920x1080),
//   fenster: { W: 0.25, WIND: 1 } = globale Regler, setze: [x, y, hoehe] = Figur mit Hoehe 1000 an diese Stelle }
// stift.js wird immer zuerst geladen. Vier Browserseiten arbeiten gleichzeitig.
import { createRequire } from 'module'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
const [, , liste, ziel, ...skripte] = process.argv;
if (!skripte.length) { console.error('Aufruf: node folien.mjs <liste.json> <zielordner> <skript.js> ...'); process.exit(2); }
const L = JSON.parse(fs.readFileSync(liste)), S = [path.join(path.dirname(fileURLToPath(import.meta.url)), 'stift.js'), ...skripte].map(f => fs.readFileSync(f, 'utf8'));
fs.mkdirSync(ziel, { recursive: true }); const b = await chromium.launch(), t = Date.now(); let i = 0, regler = [...new Set(L.flatMap(e => Object.keys(e.fenster || {})))];
await Promise.all([0, 1, 2, 3].map(async () => {
  const s = await b.newPage(); s.on('pageerror', e => { console.error('FEHLER im Skript:', e.message); process.exitCode = 1; }); await s.setContent('<canvas id=c></canvas>'); for (const content of S) await s.addScriptTag({ content });
  while (i < L.length) {
    const e = L[i++], d = await s.evaluate(([e, regler]) => {
      const c = document.getElementById('c'); c.width = e.b || 1920; c.height = e.h || 1080; C = c.getContext('2d'); C.lineJoin = C.lineCap = 'round'; for (const k of regler) window[k] = (e.fenster || {})[k];
      if (typeof window[e.f] !== 'function') return 'fehlt'; if (e.setze) { C.save(); C.translate(e.setze[0], e.setze[1]); C.scale(e.setze[2] / 1000, e.setze[2] / 1000); window[e.f](e.p); C.restore(); } else window[e.f](e.p); return c.toDataURL('image/png');
    }, [e, regler]);
    if (d === 'fehlt') { console.error('Zeichenfunktion fehlt:', e.f); process.exitCode = 1; continue; } fs.writeFileSync(path.join(ziel, e.n + '.png'), Buffer.from(d.split(',')[1], 'base64'));
  }
}));
await b.close(); console.log(L.length, 'Folien in', ((Date.now() - t) / 1000).toFixed(1), 's');
