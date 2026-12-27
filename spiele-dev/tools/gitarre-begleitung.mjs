// Begleitung im echten Gitarrenstudio (Browser). Lädt die Live-Seite und blendet
// die lokalen Dateien ein. Aufruf: node spiele-dev/tools/gitarre-begleitung.mjs [bildordner]
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const wurzel = path.resolve(new URL('../..', import.meta.url).pathname);
const bilder = process.argv[2];
const typ = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html', '.webp': 'image/webp' };
let ok = 0, rot = 0;
const pruefe = (name, wahr, mehr = '') => { if (wahr) ok++; else { rot++; console.log('ROT ' + name + ' ' + mehr); } };
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
for (const [name, vp] of [['handy', { width: 390, height: 844 }], ['desktop', { width: 1280, height: 800 }]]) {
  const p = await b.newPage({ viewport: vp });
  const fehler = [];
  p.on('pageerror', e => fehler.push(String(e)));
  await p.route(/abannews\.com\/(gitarrenstudio(\.html)?$|gitarrenstudio-assets\/)/, route => {
    const u = new URL(route.request().url());
    let datei = path.join(wurzel, u.pathname === '/gitarrenstudio' ? 'gitarrenstudio.html' : u.pathname);
    if (!fs.existsSync(datei)) return route.continue();
    route.fulfill({ body: fs.readFileSync(datei), contentType: typ[path.extname(datei)] || 'application/octet-stream' });
  });
  await p.addInitScript(() => {
    window.__z = { osc: 0, rausch: 0, freq: [] };
    const C = window.AudioContext.prototype, o = C.createOscillator, q = C.createBufferSource;
    C.createOscillator = function () { window.__z.osc++; const n = o.call(this); setTimeout(() => window.__z.freq.push(Math.round(n.frequency.value)), 0); return n; };
    C.createBufferSource = function () { const n = q.call(this); setTimeout(() => { if (n.buffer && n.buffer.duration < .06) window.__z.rausch++; }, 0); return n; };
  });
  await p.goto('https://abannews.com/gitarrenstudio', { waitUntil: 'load', timeout: 90000 });
  await p.waitForSelector('#backing', { timeout: 20000 });
  const z = () => p.evaluate(() => ({ ...window.__z, an: Begleitung.an(), laeuft: Begleitung.laeuft(), gedrueckt: document.getElementById('backing').getAttribute('aria-pressed') }));
  const knopf = await p.evaluate(() => { const r = document.getElementById('backing').getBoundingClientRect(), t = document.querySelector('.togs').getBoundingClientRect(); return { w: r.width, h: r.height, drin: r.right <= innerWidth + 1, zeile: Math.abs(r.top - document.getElementById('click').getBoundingClientRect().top) < 2, quer: document.documentElement.scrollWidth <= innerWidth }; });
  pruefe(name + ': Knopf sichtbar, in der Reihe, kein seitliches Scrollen', knopf.w >= 34 && knopf.drin && knopf.zeile && knopf.quer, JSON.stringify(knopf));
  let s = await z();
  pruefe(name + ': anfangs aus', !s.an && s.gedrueckt === 'false');
  // Aus: Abspielen erzeugt keinen Begleitton.
  await p.click('#listen'); await p.waitForTimeout(1500);
  s = await z();
  pruefe(name + ': aus heisst kein Oszillator', s.osc === 0 && !s.laeuft, JSON.stringify(s));
  // Im Lauf einschalten: setzt sofort ein.
  await p.click('#backing'); await p.waitForTimeout(1800);
  s = await z();
  pruefe(name + ': Einschalten im Lauf setzt ein', s.an && s.gedrueckt === 'true' && s.osc > 0, JSON.stringify(s));
  await p.evaluate(() => Sound.stop()); await p.waitForTimeout(300);
  s = await z();
  pruefe(name + ': Stopp beendet die Begleitung', !s.laeuft);
  // Neu starten: Begleitung von Schlag 1 an, Bass E (82 Hz) und Fläche.
  await p.evaluate(() => { window.__z.osc = 0; window.__z.freq = []; });
  // Nach Sound.stop() von aussen hält die Seite den Lauf noch für aktiv: der erste Klick beendet ihn nur.
  for (let i = 0; i < 2 && !(await z()).laeuft; i++) { await p.click('#listen'); await p.waitForTimeout(1500); }
  await p.waitForTimeout(1000);
  s = await z();
  pruefe(name + ': Neustart mit Bass E und drei Flächentönen', s.freq.includes(82) && s.freq.includes(165) && s.osc >= 4, JSON.stringify(s));
  if (bilder) await p.screenshot({ path: path.join(bilder, 'begleitung-' + name + '.png') });
  // Takt-Test: nie Begleitung (das Mikrofon würde sie hören).
  await p.evaluate(() => { Sound.stop(); window.__z.osc = 0; });
  await p.click('#mode [data-mode=test]'); await p.waitForTimeout(200);
  await p.evaluate(() => Sound.start({ pattern: 'K.T.K.T.', bpm: 120, steps: 8, rounds: 1, practice: true, backing: true }).catch(() => {}));
  await p.waitForTimeout(1500);
  s = await z();
  pruefe(name + ': Takt-Test ohne Begleitung', s.osc === 0 && !s.laeuft, JSON.stringify(s));
  // Wahl bleibt nach dem Neuladen.
  await p.reload({ waitUntil: 'load' }); await p.waitForSelector('#backing');
  s = await z();
  pruefe(name + ': Wahl gemerkt', s.an && s.gedrueckt === 'true');
  await p.click('#backing'); s = await z();
  pruefe(name + ': Ausschalten', !s.an && s.gedrueckt === 'false');
  pruefe(name + ': 0 JS-Fehler', fehler.length === 0, fehler.join(' | ').slice(0, 300));
  await p.close();
}
await b.close();
console.log(`${ok} bestanden, ${rot} rot`);
process.exit(rot ? 1 : 0);
