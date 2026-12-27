// Fasnachts-Texte setzen (Fassung 2). Trocken ohne LIVE=1. NRN=1,2,3 fuer einzelne Artikel, TEIL/TEILE fuer Gleichzeitigkeit.
// Neu gegen anwenden.mjs: Titel und Angaben je Artikel, Groessen aus der Auswahl, Packungszeile, Ratgeber-Link und Warnhinweis bleiben erhalten.
import { g } from '../werkzeug/g.mjs';
import { link } from './anwenden.mjs';
import { readFileSync, existsSync, appendFileSync } from 'fs';
const LIVE = process.env.LIVE === '1', TEIL = Number(process.env.TEIL ?? 0), TEILE = Number(process.env.TEILE ?? 1), NRN = process.env.NRN?.split(',').map(Number);
const schlaf = ms => new Promise(r => setTimeout(r, ms));
const G = async (q, v) => { for (let i = 0; i < 80; i++) try { return await g(q, v); } catch (e) { if (!/THROTTLED|fetch failed|ECONNRESET|50[234]/.test(e.message)) throw e; await schlaf(1200 + Math.random() * 1800); } throw new Error('gedrosselt'); };
const L = Object.fromEntries(JSON.parse(readFileSync('alle.json', 'utf8')).map(x => [x.nr, x])), T = JSON.parse(readFileSync('texte3.json', 'utf8'));
const esc = s => String(s).replace(/&(?!amp;|[a-z]+;)/g, '&amp;').replace(/</g, '&lt;');
export function bau(x, t, p) {
  const alt = p.descriptionHtml, d = { ...x.d, ...(t.d || {}) };
  // Anlaesse nur aus dem eigenen Text und den bisherigen Angaben, nichts pauschal ergaenzen
  const A = [['Fasnacht', /fasnacht|umzug|gugge/i], ['Halloween', /halloween|grusel/i], ['Kindergeburtstag', /kindergeburtstag|geburtstagsfest/i], ['Mottoparty', /motto|80er|90er|70er|party/i], ['Polterabend', /polterabend|junggesell/i], ['Oktoberfest', /oktoberfest|chilbi/i], ['Theater', /theater|b[uü]hne/i], ['Weihnachten', /krippenspiel|chlaus|weihnacht/i]];
  const alle = [...new Set([...(d.Anlass ? String(d.Anlass).split(/,\s*/) : []), ...A.filter(([, r]) => r.test(t.text + ' ' + t.m)).map(([k]) => k)])].slice(0, 4); if (alle.length) d.Anlass = alle.join(', '); else delete d.Anlass;
  const o = p.options.find(o => /^gr[öo]sse$/i.test(o.name)); if (o && o.optionValues.length > 1 && !d['Grösse']) d['Grössen'] = o.optionValues.map(v => v.name).join(', ');
  const li = ['Marke', 'Farbe', 'Masse', 'Grösse', 'Anlass', 'Lieferumfang'].filter(k => d[k]).map(k => `<li>\n<strong>${k}:</strong> ${esc(d[k])}</li>`).join('\n');
  const pack = [...alt.matchAll(/<p>(📦 Verkauf in[^<]*)<\/p>/g)].map(m => `<p>${m[1]}</p>`).join('');
  const rat = (alt.match(/<div[^>]*>(?:(?!<\/div>)[\s\S])*Passend dazu im Ratgeber[\s\S]*?<\/div>/) || [''])[0];
  const warn = [...alt.matchAll(/<p class="ls-warnhinweis"[\s\S]*?<\/p>/g)].map(m => m[0]).join('');
  return `<p>${esc(t.text)}</p>${pack}<h4>Details</h4><ul>\n${li}\n</ul><h4>Warum bei LuxeStyle kaufen?</h4><ul>\n<li>🇨🇭 <strong>Versand ab Schweizer Lager</strong> mit DPD, meist in 2–3 Werktagen bei dir</li>\n<li>🚚 Bestellst du nur Artikel ab Schweizer Lager, ist der Versand in die Schweiz gratis</li>\n<li>↩️ 30 Tage Rückgaberecht</li>\n<li>🔒 Kauf auf Rechnung mit Klarna · TWINT · Karten · PayPal · Apple Pay</li>\n<li>💬 Schweizer Support: info@luxestyle.ch</li>\n</ul>${rat}${warn}<!-- ls-xsell-v1 --><p><strong>🛍️ Das könnte dir auch gefallen:</strong> ${link(x).join(' · ')}</p>`;
}
const seo = t => ({ title: `${t.st} | LuxeStyle CH`, description: `${t.m.trim().replace(/([^.?!])$/, '$1.')} Ab Schweizer Lager, meist in 2–3 Werktagen bei dir.` });
if (process.argv[1].endsWith('setzen.mjs')) {
  const zu = T.filter(t => seo(t).description.length > 165 || seo(t).title.length > 64); if (zu.length) console.log('zu lang', zu.map(t => t.nr + ':' + seo(t).title.length + '/' + seo(t).description.length).join(' '));
  const fertig = new Set(existsSync('ledger.txt') ? readFileSync('ledger.txt', 'utf8').split('\n').filter(z => / ok /.test(z)).map(z => z.split(' ')[0]) : []);
  const offen = NRN ? T.filter(t => NRN.includes(t.nr)) : T.filter((t, i) => i % TEILE === TEIL && !fertig.has(String(t.nr)));
  let ok = 0, ab = 0; const t0 = Date.now();
  for (const t of offen) {
    if (Date.now() - t0 > Number(process.env.ZEIT_MS ?? 50000)) { console.log('Zeit um'); break; }
    const x = L[t.nr], p = (await G('query($i:ID!){p:product(id:$i){id handle title status descriptionHtml seo{title description} options{name optionValues{name}}}}', { i: x.id })).p;
    if (!p || p.status !== 'ACTIVE') { appendFileSync('ledger.txt', `${t.nr} uebersprungen ${p?.status ?? 'weg'}\n`); continue; }
    const h = bau(x, t, p), s = seo(t);
    if (!LIVE) { console.log('\n##', t.nr, p.title, '=>', t.titel || '(Titel bleibt)', '\n', h.replace(/<h4>Warum[\s\S]*?<\/ul>/, '[Warum]'), '\n', s); continue; }
    appendFileSync(`vorher-${TEIL}.jsonl`, JSON.stringify(p) + '\n');
    const r = (await G('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{title descriptionHtml seo{title description}} userErrors{message}}}', { p: { id: p.id, descriptionHtml: h, seo: s, ...(t.titel ? { title: t.titel } : {}) } })).productUpdate;
    const n = r.product, gut = !r.userErrors.length && n?.seo.description === s.description && n.descriptionHtml.includes(esc(t.text).slice(0, 60)) && (!t.titel || n.title === t.titel);
    appendFileSync('ledger.txt', `${t.nr} ${gut ? 'ok' : 'ABWEICHUNG ' + JSON.stringify(r.userErrors)} ${p.handle}\n`); gut ? ok++ : ab++;
  }
  console.log('Teil', TEIL, 'offen war', offen.length, 'geschrieben', ok, 'Abweichungen', ab);
}
