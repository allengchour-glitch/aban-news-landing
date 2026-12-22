#!/usr/bin/env node
// shop_autopilot_test.mjs — prüft den SCHREIBWEG von shop_autopilot.mjs (21.12.2026, dropship/SEO-BESCHREIBUNG-2112.md, Klasse «B-clip»).
//
// ANLASS: Der Autopilot ersetzte bei leerem SEO-Titel die gute Importer-Beschreibung durch eine Werbevorlage, auf 158 Zeichen abgeschnitten
// («… sichere Zahlung. Code W…»). Belegt an description_tag.updatedAt = Endzeit der Actions-Läufe (20.12. 12:52:09, 21.12. 16:13:14 UTC).
//
// Jeder Fall startet eine KOPIE des Autopiloten in einem Wegwerf-Ordner (LIVE=1, gefälschtes fetch, env ohne echte Schlüssel) und liest,
// was er an Shopify senden würde. Die Gegenprobe baut die alte Vorlage wieder ein und MUSS den kaputten Text erzeugen.
// AUFRUF: node automation/shop_autopilot_test.mjs [pfad/zum/shop_autopilot.mjs]     Exit 0 = alles richtig
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { klassifiziere } from './seo_beschreibung_heilen.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const QUELLE = path.resolve(process.argv[2] || path.join(HIER, 'shop_autopilot.mjs'));
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'autopilot-test-'));
const GUT = 'Leichter Freizeitschuh aus Kunstleder mit flacher Sohle und Schnürung.';
const LANG = 'Ergonomisches Kopfkissen aus Memory-Schaum mit Armauflagen (Schmetterlingsform) für Rücken- und Seitenschläfer';
const P = (n, title, productType, seo) => ({ id: `gid://shopify/Product/${n}`, title, vendor: 'LuxeStyle', productType, seo, media: { nodes: [] } });
const PRODUKTE = [
  P(1, 'Kunstleder Casual Sneaker mit flacher Sohle', 'Herrenschuhe', { title: null, description: GUT }),
  P(2, 'GPS-Drohne mit 4K HD Kamera und bürstenlosem Motor', 'Gadget', { title: null, description: GUT }),
  P(3, LANG, 'Kissen', { title: null, description: GUT }),
  P(4, LANG, 'Kissen', { title: 'Eigener SEO-Titel', description: GUT }),
];

const PRELOAD = path.join(TMP, 'fetch.mjs');
fs.writeFileSync(PRELOAD, `import fs from 'node:fs';
globalThis.fetch = async (url, opt = {}) => {
  const b = JSON.parse(opt.body || '{}');
  fs.appendFileSync(process.env.CALLS, JSON.stringify({ host: new URL(url).host, query: b.query || '' }) + '\\n');
  const q = b.query || '';
  const data = /^\\s*mutation/.test(q) ? Object.fromEntries([...q.matchAll(/(p\\d+): productUpdate/g)].map(m => [m[1], { product: { id: 'x' }, userErrors: [] }]))
    : { products: { pageInfo: { hasNextPage: false, endCursor: null }, nodes: ${JSON.stringify(PRODUKTE)} } };
  return { ok: true, status: 200, json: async () => ({ data }) };
};\n`);

let nr = 0;
function lauf(code, live = '1') {                                        // → Map Produktnummer → {title, description} der gesendeten Mutationen
  const d = path.join(TMP, `lauf${++nr}`, 'automation'), calls = path.join(TMP, `calls${nr}.jsonl`);
  fs.mkdirSync(path.join(d, 'lib'), { recursive: true });
  fs.writeFileSync(path.join(d, 'shop_autopilot.mjs'), code);
  fs.writeFileSync(path.join(d, 'lib', 'shopify_secret.mjs'), 'export const shopifyClientSecret = s => s;\n');   // die Fassung auf main lädt diese Lib
  fs.writeFileSync(calls, '');
  const r = spawnSync(process.execPath, ['--import', PRELOAD, path.join(d, 'shop_autopilot.mjs')], { encoding: 'utf8', timeout: 30000,
    env: { PATH: process.env.PATH, CALLS: calls, SHOPIFY_SHOP: 'attrappe.example', SHOPIFY_ADMIN_TOKEN: 'attrappe', LIVE: live, TASK: 'seo' } });
  const zeilen = fs.readFileSync(calls, 'utf8').trim().split('\n').filter(Boolean).map(z => JSON.parse(z));
  const m = new Map();
  for (const z of zeilen) for (const t of z.query.matchAll(/productUpdate\(input:\{id:"gid:\/\/shopify\/Product\/(\d+)", seo:\{(.*?)\}\}\)/g)) {
    const feld = k => { const f = t[2].match(new RegExp(`${k}:"((?:[^"\\\\]|\\\\.)*)"`)); return f ? JSON.parse(`"${f[1]}"`) : undefined; };
    m.set(+t[1], { title: feld('title'), description: feld('description') });
  }
  return { m, gelesen: zeilen.length, bericht: r.stdout || '', fehler: r.status !== 0 || /Fehler:/.test(r.stderr || '') ? (r.stderr || `Exit ${r.status}`) : '' };
}

function maengel(code) {
  const { m, gelesen, bericht, fehler } = lauf(code), x = [];
  if (fehler || !gelesen || !/"scanned": 4/.test(bericht)) return [`Lauf ungültig: ${fehler || bericht || 'nichts gelesen'}`];
  if (m.has(1) || m.has(2)) x.push('kurzer Titel mit leerem SEO-Titel wird beschrieben');
  if (m.has(4)) x.push('vorhandener SEO-Titel wird überschrieben');
  if (!m.has(3)) x.push('langer Titel bekommt keinen SEO-Titel');
  for (const [n, s] of m) {
    if (s.title === undefined || s.description === undefined) x.push(`${n}: SEOInput ohne title+description (Shopify leert das fehlende Feld)`);
    if (s.description !== GUT) x.push(`${n}: Beschreibung ersetzt «…${String(s.description).slice(-28)}»`);
    const k = klassifiziere(s.description); if (k.id) x.push(`${n}: kaputte Vorlage ${k.id}`);
    if (/LuxeStyle|…/.test(s.title || '') || (s.title || '').length > 70) x.push(`${n}: SEO-Titel «${s.title}»`);
  }
  return x;
}

let schlecht = 0;
const ok = (name, gut, mehr = '') => { if (!gut) schlecht++; console.log(`${gut ? '✅' : '❌'} ${name}${mehr ? ' — ' + mehr : ''}`); };
try {
  const code = fs.readFileSync(QUELLE, 'utf8');
  const ist = maengel(code);
  ok('Autopilot lässt gute Beschreibungen stehen und schreibt keine Werbevorlage', ist.length === 0, ist.join(' | '));

  // Trockenlauf (LIVE nicht 1) darf nichts senden — mit eigener Gegenprobe
  const trocken = c => { const l = lauf(c, '0'); return l.fehler || !l.gelesen ? 'Lauf ungültig' : l.m.size ? `${l.m.size} Mutation(en) gesendet` : ''; };
  ok('Trockenlauf sendet keine Mutation', trocken(code) === '', trocken(code));
  const scharf = code.replace('if(LIVE && missing.length)', 'if(missing.length)');
  ok('Mutante «LIVE-Schalter ignoriert» wird rot', scharf !== code && /gesendet/.test(trocken(scharf)), trocken(scharf));

  // Gegenprobe + Mutationen: jede MUSS den genannten Mangel zeigen, sonst misst der Test nichts.
  const ALT = `export function seoFor(p){
  const t = stripE(p.title);
  const title = clip(t,57)+' | LuxeStyle';
  const what = [p.vendor && p.vendor!=='LuxeStyle' ? p.vendor : '', p.productType].filter(Boolean).join(' ');
  const ctx = what ? \` (\${what})\` : '';
  const desc = clip(\`\${t} – jetzt bei LuxeStyle Schweiz\${ctx}. Gratis-Versand ab CHF 50, 30 Tage Rückgabe, sichere Zahlung. Code WELCOME10 für –10 %.\`,158);
  return { title, desc };
}`;
  const MUT = [
    ['alte Werbevorlage wieder eingebaut', c => c.replace(/(?:export )?function seoFor\(p\)\{[\s\S]*?\n\}/, () => ALT), 'kaputte Vorlage B-clip'],
    ['Längengrenze entfernt', c => c.replace('if (t.length <= 70) return null;', ''), 'kurzer Titel'],
    ['Beschreibung geleert', c => c.replace("(p.seo && p.seo.description) || ''", "''"), 'Beschreibung ersetzt'],
    ['Beschreibung nicht mitgeschickt', c => c.replace(', description:"${gqstr(s.desc)}"', ''), 'SEOInput ohne'],
    ['Filter auf leeren SEO-Titel entfernt', c => c.replace('!(p.seo&&p.seo.title) && seoFor(p)', 'seoFor(p)'), 'vorhandener SEO-Titel'],
    ['Marke im SEO-Titel', c => c.replace('title: kuerzen(t, 70)', "title: kuerzen(t, 55) + ' | LuxeStyle'"), 'SEO-Titel «'],
  ];
  for (const [name, f, soll] of ist.length ? MUT.slice(0, 1) : MUT) {
    const mut = f(code);
    if (mut === code) { ok(`Mutante «${name}»`, ist.length > 0, 'nicht anwendbar'); continue; }
    const g = maengel(mut);
    ok(`Mutante «${name}» wird rot`, g.some(z => z.includes(soll)), g.find(z => z.includes(soll)) || g.join(' | '));
  }
} finally { fs.rmSync(TMP, { recursive: true, force: true }); }
console.log(schlecht ? `❌ ${schlecht} Fehler` : '✅ Autopilot-Schreibweg in Ordnung');
process.exit(schlecht ? 1 : 0);
