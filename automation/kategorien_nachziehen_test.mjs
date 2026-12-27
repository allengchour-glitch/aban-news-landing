import assert from 'node:assert/strict';
import { fremd, plusTags } from './lib/kategorien_nachziehen.mjs';
import { lauf, BEREICHE, bereichKategorien } from './kategorien_nachziehen.mjs';
import { KATEGORIEN, gehoertIn } from './lib/kategorien.mjs';
let n = 0; const ok = (a, t) => { n++; assert.ok(a, t); }, gl = (a, b, t) => { n++; assert.deepEqual(a, b, t); };
const P = (title, g, tags = []) => ({ id: 'gid://' + title, handle: title.toLowerCase(), title, g, tags, productType: '' });
// Namen gegen die Regel
ok(fremd('sort-damen-roecke-midi', 'Midikleid mit Faltenrock')); ok(!fremd('sort-damen-roecke', 'Faltenrock mit hohem Bund'));
ok(!fremd('sort-damen-kleider-maxi', 'Maxikleid mit Volantrock')); ok(fremd('sort-damen-kleider', 'Langes Nachthemd mit Spitze')); ok(fremd('sort-damen-kleider', 'Cargo-Minirock mit Rüschen')); ok(!fremd('sort-damen-kleider', 'Abendkleid aus Satin'));
ok(fremd('sort-damen-kleider', 'Kleidungsset mit Rock')); ok(!fremd('sort-damen-kleider', 'Lange Damenrobe aus Polyester')); ok(fremd('sort-schmuck', 'Paillettenkleid mit Fransen')); ok(!fremd('sort-schmuck', 'Ring mit Zirkonia')); ok(!fremd('sort-hunde', 'Hundekleid'));
// echte Regeln: die Lücken vom 27.12.2026
const T = (t, g, tags) => plusTags([P(t, g, tags)], KATEGORIEN, gehoertIn)[0]?.plus ?? [];
const TIER = 'Animals & Pet Supplies > Pet Supplies > Pet Collars & Harnesses';
ok(T('Hundeleine für Spaziergänge', 'Animals & Pet Supplies > Pet Supplies > Pet Leashes').includes('sort-hunde'), 'Hundeleine gehört zu Hunde');
ok(T('Reflektierendes Hundehalsband', TIER).includes('sort-hunde')); ok(T('Verstellbares Katzengeschirr mit Leine', TIER).includes('sort-katzen')); ok(!T('Verstellbares Katzengeschirr mit Leine', TIER).includes('sort-hunde'));
{ const x = T('Halsband für Hunde und Katzen', TIER); ok(x.includes('sort-katzen') && x.includes('sort-hunde'), 'für beide Tiere: in beiden Kategorien'); } gl(T('Damen-Sweatshirt für Hundebesitzerinnen', 'Apparel & Accessories > Clothing > Shirts & Tops').includes('sort-hunde'), false);
ok(!T('Reflektierendes Hundehalsband', TIER, ['sort-hunde']).includes('sort-hunde'), 'vorhandener Tag wird nicht doppelt gesetzt');
gl(plusTags([P('X', null, ['a'])], [{ tag: 'a' }, { tag: 'b' }, { tag: 'b' }, {}], () => true).map(x => x.plus), [['b']]);
ok(!fremd('sort-damen-kleider', 'Kleid mit Stufenrock')); ok(!fremd('sort-damen-kleider', 'Neckholder-Kleid mit weitem Rock')); ok(fremd('sort-damen-kleider', 'Rock mit Kleiderbügel'));
// Bereiche: Lücke vom 27.12.2026 (4 871 Artikel ohne Beauty-, Wohn-, Tier- … Kategorie)
{ const B = bereichKategorien(); ok(B.length > 500, 'alle Bereichsdateien gebaut'); ok(B.every(k => /^sort-/.test(k.tag) && String(k.id).startsWith('b-'))); ok(BEREICHE.length === 13 && !BEREICHE.includes('schmuck-uhren'));
  const F = (t, g, tags) => plusTags([P(t, g, tags)], B, gehoertIn)[0]?.plus ?? [];
  ok(F('Matter Lippenstift mit Applikator', 'Health & Beauty > Personal Care > Cosmetics > Makeup > Lip Makeup > Lipstick').includes('sort-lippenstifte'), 'Lippenstift');
  ok(F('Hundepullover mit Streifen', 'Animals & Pet Supplies > Pet Supplies > Dog Supplies > Dog Apparel').includes('sort-tier-pullover'), 'Hundepullover');
  ok(!F('Hundepullover mit Streifen', 'Animals & Pet Supplies > Pet Supplies > Dog Supplies > Dog Apparel', ['sort-tier-pullover']).includes('sort-tier-pullover')); }
ok(fremd('sort-nagellack-gel-lack', 'Nagellack-Trocknungslampe 120 W')); ok(!fremd('sort-nagellack-gel-lack', 'Farbiger Nagellack')); ok(fremd('sort-velotaschen-rucksaecke', 'Rucksack mit Klappe')); ok(!fremd('sort-velotaschen-rucksaecke', 'Velo-Handytasche'));
ok(fremd('sort-tier-kauspielzeug', 'Hundebett mit Kopfteil und Knochenkissen')); ok(fremd('sort-smartwatches', 'Uhrenarmband für Apple Watch'));
// Ablauf mit nachgestelltem Shopify
const shop = (seiten, fehler = {}) => { const ruf = []; return { ruf, gql: async (q, v) => { ruf.push([q, v]); if (/^mutation/.test(q)) { if (fehler.wirft) throw new Error('weg'); const r = {}; for (const k of Object.keys(v).filter(k => k[0] === 'i')) r['a' + k.slice(1)] = { userErrors: fehler.nr === +k.slice(1) ? [{ message: 'nein' }] : [] }; return r; } const i = v.c ? +v.c : 0; return { products: { pageInfo: { hasNextPage: i < seiten.length - 1, endCursor: String(i + 1) }, nodes: seiten[i] } }; } }; };
const N = t => ({ ...P(t, null), g: { value: TIER } }), kat = [{ id: 'hunde', tag: 'sort-hunde', einschluss: /hund/i }, { id: 'r-x', tag: 'sort-r', einschluss: /./ }], leise = () => {};
{ const s = shop([[N('Hundehalsband')], [N('Hundeleine'), N('Napf')]]); const r = await lauf({ gql: s.gql, kategorien: kat, log: leise, jetzt: new Date('2026-12-27T12:00:00Z') });
  gl([r.artikel, r.gesetzt, s.ruf.length], [3, 0, 2], 'Trockenlauf schreibt nicht, liest alle Seiten'); ok(s.ruf[0][1].q.includes('created_at:>=2026-12-22')); ok(s.ruf[0][1].q.includes('status:active')); ok(/reverse:true/.test(s.ruf[0][0]), 'neueste zuerst'); }
{ const s = shop([[N('Hundehalsband'), N('Napf')]]); const r = await lauf({ gql: s.gql, live: true, kategorien: kat, log: leise }); gl([r.ok, r.gesetzt, r.fehler], [true, 3, 0]); gl(s.ruf[1][1].t0, ['sort-hunde', 'sort-r']); ok(!/tagsRemove/.test(s.ruf[1][0]), 'entfernt nie'); }
{ const s = shop([[N('Hundehalsband')]]); const r = await lauf({ gql: s.gql, live: true, frei: false, kategorien: kat, log: leise }); gl([r.gestoppt, s.ruf.length], [true, 0], 'ohne Freigabedatei kein Aufruf'); }
{ const s = shop([[N('Hund A'), N('Hund B')]], { nr: 1 }); const r = await lauf({ gql: s.gql, live: true, kategorien: kat, log: leise }); gl([r.ok, r.gesetzt, r.fehler], [false, 2, 1]); }
{ const s = shop([[N('Hund A')]], { wirft: true }); const r = await lauf({ gql: s.gql, live: true, kategorien: kat, log: leise }); gl([r.ok, r.fehler], [false, 1]); }
{ const s = shop([[N('Hund A')]]); const r = await lauf({ gql: s.gql, live: true, praefix: 'r-', kategorien: kat, log: leise }); gl(s.ruf[1][1].t0, ['sort-r'], 'Präfix schränkt ein'); gl(r.gesetzt, 1); }
{ const s = shop([[N('Hund A')], [N('Hund B')], [N('Hund C')]]); const r = await lauf({ gql: s.gql, max: 2, kategorien: kat, log: leise }); gl([r.artikel, s.ruf.length], [2, 2], 'Grenze hält'); }
// 27.12.2026 nachmittags: Reise, Westen, Armaturen, Buchstaben-Schmuck
for (const [tag, t, soll] of [['sort-sub-reise', 'Schminkkoffer mit Lidschatten und Lippenstiften', true], ['sort-sub-reise', 'Gesichtspflege-Set mit Reisextrakt', true], ['sort-sub-reise', 'Reiserucksack mit Packfach', false], ['sort-sub-reise', 'Kosmetikkoffer mit Spiegel', false],
  ['sort-westen-gilets', 'T-Shirt mit aufgedruckter Weste und Sixpack, Herren', true], ['sort-westen-gilets', 'Herren-Weste mit Grafik-T-Shirt', false], ['sort-armaturen', 'Saugmatte für Spüle und Wasserhahn', true], ['sort-armaturen', 'Waschtischarmatur mit Brausekopf', false],
  ['sort-handtaschen-umhaengetaschen', 'Werkzeug-Umhängetasche mit Fächern', true], ['tassen-becher', 'Badespielzeug Wassermühle mit Becher', true], ['tassen-becher', 'Tasse mit Namen', false]]) gl(fremd(tag, t), soll, `${tag}: ${t}`);

console.log(`kategorien_nachziehen: ${n} Prüfungen ok`);
