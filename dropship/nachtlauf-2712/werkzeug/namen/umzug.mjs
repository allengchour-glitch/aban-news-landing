// Artikel nach Umbenennung in die richtige Kategorie: rechnet mit den Regeln des Shops, was die Artikel mit dem HEUTIGEN Titel tragen müssten.
// MODE_BEREICHE=bekleidung,schuhe,taschen,accessoires node umzug.mjs liste.json ziel_tag.json   liste: [{h, g?}] (g = neue Google-Kategorie)
import { KATEGORIEN, gehoertIn } from '../wtsg/automation/lib/kategorien.mjs';
import { fremd } from '../wtsg/automation/lib/kategorien_nachziehen.mjs';
import { g } from '../tk/g.mjs'; import fs from 'fs';
const J = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), M = KATEGORIEN.filter(k => k.tag && String(k.id).startsWith('m-')), MT = new Set(M.map(k => k.tag)), aus = [];
for (let i = 0; i < J.length; i += 40) {
  const P = J.slice(i, i + 40), r = await g('query(' + P.map((_, k) => `$a${k}:String!`).join(',') + '){' + P.map((_, k) => `p${k}:productByHandle(handle:$a${k}){id handle title productType tags status category{fullName} m:metafield(namespace:"mm-google-shopping",key:"google_product_category"){value}}`).join(' ') + '}', Object.fromEntries(P.map((j, k) => ['a' + k, j.h])));
  P.forEach((j, k) => { const p = r['p' + k]; if (!p || p.status !== 'ACTIVE') return;
    const frau = p.tags.some(t => /^sort-damen/.test(t)), mann = p.tags.some(t => /^sort-herren/.test(t)), ohne = !/dam|frau|herr|männ|mann|kind|baby|mädchen|jungen|unisex|partner|paar/i.test(p.title); // GESCHLECHT: fehlt das Wort, gilt das bisherige
    const q = { ...p, title: p.title + (ohne ? (frau && mann ? ' für Damen und Herren' : frau ? ' für Damen' : mann ? ' für Herren' : '') : ''), g: j.g || p.m?.value || p.category?.fullName || null }, soll = [...new Set(M.filter(x => !fremd(x.tag, p.title) && gehoertIn(x, q)).map(x => x.tag))], ist = p.tags.filter(t => MT.has(t));
    aus.push({ h: p.handle, t: p.title, g: q.g, kat: p.category?.fullName, plus: soll.filter(t => !ist.includes(t)), minus: ist.filter(t => !soll.includes(t)), bleibt: ist.filter(t => soll.includes(t)) }); });
}
fs.writeFileSync(process.argv[3], JSON.stringify(aus)); const s = a => a.map(t => t.replace('sort-', '')).join(' ');
for (const a of aus) if (a.plus.length || a.minus.length) console.log(a.t.slice(0, 60), '|', (a.g || '').split(' > ').slice(-1)[0], '| +', s(a.plus), '| -', s(a.minus), '| =', s(a.bleibt)); console.log(aus.length, 'mit Änderung', aus.filter(a => a.plus.length || a.minus.length).length, 'ohne Ziel', aus.filter(a => !a.plus.length && !a.bleibt.length).length);
