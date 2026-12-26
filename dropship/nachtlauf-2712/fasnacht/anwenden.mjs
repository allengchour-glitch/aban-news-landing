// Fasnachts-Texte in den Shop schreiben. Trocken ohne LIVE=1. NN-Liste als Argumente (Vorgabe: alle vorhandenen Boegen).
// Behaelt Marke, Farbe, Anlass, Lieferumfang; ersetzt nur Fuelltext, Suchtitel und Vorschautext. Sicherung und Ruecklesen je Artikel.
import { g } from '../werkzeug/g.mjs';
import { readFileSync, writeFileSync, existsSync, readdirSync, appendFileSync } from 'fs';
const LIVE = process.env.LIVE === '1', TEIL = Number(process.env.TEIL ?? 0), TEILE = Number(process.env.TEILE ?? 1);
const schlaf = ms => new Promise(r => setTimeout(r, ms));
const G = async (q, v) => { for (let i = 0; i < 60; i++) try { return await g(q, v); } catch (e) { if (!/THROTTLED|fetch failed|ECONNRESET|50[234]/.test(e.message)) throw e; await schlaf(1500 + Math.random() * 1500); } throw new Error('gedrosselt'); };
const L = Object.fromEntries(JSON.parse(readFileSync('alle.json', 'utf8')).map(x => [x.nr, x]));
const boegen = process.argv.slice(2).length ? process.argv.slice(2) : readdirSync('aus').filter(f => f.endsWith('.json')).map(f => f.slice(0, 2)).sort();
const T = boegen.flatMap(n => JSON.parse(readFileSync(`aus/${n}.json`, 'utf8'))).filter(t => !t.x || t.ok);
const esc = s => s.replace(/&(?!amp;|[a-z]+;)/g, '&amp;').replace(/</g, '&lt;');
const L1 = (h, t) => `<a href="/collections/${h}">${t}</a>`;
export function link(x) {
  const t = x.t.toLowerCase();
  if (/per[uü]ck/.test(t)) return [L1('ft-peruecke', 'Perücken'), L1('kostueme-ch-lager', 'Kostüme ab Schweizer Lager')];
  if (/hut|zylinder|m[uü]tze|\bcap\b|helm|krone|diadem|haarreif/.test(t)) return [L1('ft-kostuem-hut', 'Hüte und Kopfschmuck'), L1('kostueme-ch-lager', 'Kostüme ab Schweizer Lager')];
  if (/maske/.test(t)) return [L1('ft-maske', 'Masken'), L1('kostueme-ch-lager', 'Kostüme ab Schweizer Lager')];
  if (/kinder|m[aä]dchen|jungen|baby/.test(t)) return [L1('ft-kinderkostuem', 'Kinderkostüme'), L1('ft-kostuem-accessoire', 'Kostüm-Zubehör')];
  return [L1('ft-kostuem-accessoire', 'Kostüm-Zubehör'), L1('kostueme-ch-lager', 'Kostüme ab Schweizer Lager')];
}
export function html(x, t) {
  const d = { ...x.d }; if (!d.Anlass) d.Anlass = 'Fasnacht';
  const li = ['Marke', 'Farbe', 'Masse', 'Grösse', 'Anlass', 'Lieferumfang'].filter(k => d[k]).map(k => `<li>\n<strong>${k}:</strong> ${esc(d[k])}</li>`).join('\n');
  return `<p>${esc(t.text)}</p><h4>Details</h4><ul>\n${li}\n</ul><h4>Warum bei LuxeStyle kaufen?</h4><ul>\n<li>🇨🇭 <strong>Versand ab Schweizer Lager</strong> mit DPD, meist in 2–3 Werktagen bei dir</li>\n<li>🚚 Bestellst du nur Artikel ab Schweizer Lager, ist der Versand in die Schweiz gratis</li>\n<li>↩️ 30 Tage Rückgaberecht</li>\n<li>🔒 Kauf auf Rechnung mit Klarna · TWINT · Karten · PayPal · Apple Pay</li>\n<li>💬 Schweizer Support: info@luxestyle.ch</li>\n</ul><!-- ls-xsell-v1 --><p><strong>🛍️ Das könnte dir auch gefallen:</strong> ${link(x).join(' · ')}</p>`;
}
const seo = t => ({ title: `${t.st} | LuxeStyle CH`, description: `${t.m.replace(/\s*$/, '').replace(/([^.?])$/, '$1.')} Ab Schweizer Lager, meist in 2–3 Werktagen bei dir.` });
if (process.argv[1].endsWith('anwenden.mjs')) {
  const fertig = new Set(existsSync('ledger.txt') ? readFileSync('ledger.txt', 'utf8').split('\n').map(z => z.split(' ')[0]) : []);
  const offen = T.filter((t, i) => i % TEILE === TEIL && !fertig.has(String(t.nr)));
  console.log('Bögen', boegen.length, '| Texte', T.length, '| offen in diesem Teil', offen.length);
  if (!LIVE) { const t = offen[0]; console.log(html(L[t.nr], t), '\n', seo(t)); const lang = T.filter(t => seo(t).description.length > 160 || seo(t).title.length > 62); console.log('zu lang', lang.map(t => t.nr).join(',')); process.exit(); }
  let ok = 0, ab = 0; const t0 = Date.now();
  for (const t of offen) {
    if (Date.now() - t0 > Number(process.env.ZEIT_MS ?? 52000)) { console.log('Zeit um'); break; }
    const x = L[t.nr], p = (await G('query($i:ID!){p:product(id:$i){id handle title status descriptionHtml seo{title description}}}', { i: x.id })).p;
    if (!p || p.status !== 'ACTIVE') { appendFileSync('ledger.txt', `${t.nr} uebersprungen ${p?.status ?? 'weg'}\n`); continue; }
    appendFileSync(`vorher-${TEIL}.jsonl`, JSON.stringify(p) + '\n');
    const h = html(x, t), s = seo(t);
    const r = (await G('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{descriptionHtml seo{title description}} userErrors{message}}}', { p: { id: p.id, descriptionHtml: h, seo: s } })).productUpdate;
    const n = r.product, gut = !r.userErrors.length && n?.seo.description === s.description && n.descriptionHtml.includes(esc(t.text).slice(0, 60));
    appendFileSync('ledger.txt', `${t.nr} ${gut ? 'ok' : 'ABWEICHUNG ' + JSON.stringify(r.userErrors)} ${p.handle}\n`); gut ? ok++ : ab++;
  }
  console.log('geschrieben', ok, 'Abweichungen', ab);
}
