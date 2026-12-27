import assert from 'node:assert/strict';
import { urteil, lauf, TAG_NAME } from './neuimport_pruefen.mjs';
let n = 0; const ok = (a, t) => { n++; assert.ok(a, t); }, gl = (a, b, t) => { n++; assert.deepEqual(a, b, t); };
const P = (title, tags = [], descriptionHtml = '') => ({ id: 'gid://' + title, handle: title.toLowerCase(), title, tags, descriptionHtml });
// Urteil: echte Namen aus den Importen vom 24. bis 26.12.2026
ok(urteil(P('Oversized Fishmouth Sandalen mit Metall-Wedge')).name); ok(urteil(P('Silk-Schal 53 cm – Farbe nach Wunsch')).name); ok(urteil(P('Chunky Heel Sandalen mit Schnalle')).name); ok(urteil(P('Elegante Mid-Heel Pumps')).name);
ok(!urteil(P('Weicher Schal mit Streifen')).name); ok(!urteil(P('High Heels mit spitzer Zehe')).name, 'Lehnwort'); ok(!urteil(P('Chunky-Sneaker mit dicker Sohle')).name); ok(!urteil(P('Oversized-Shirt für Herren')).name); ok(!urteil(P('Duschvorhang «Black Is Art»')).name, 'in Anführungszeichen');
ok(!urteil(P('Silk-Schal', [TAG_NAME])).name, 'schon markiert'); ok(!urteil(P('Silk-Schal', ['name-geprueft'])).name, 'von Hand geprüft');
gl(urteil(P('Laserpointer mit USB-Ladefunktion')).recht, ['laserpointer']); gl(urteil(P('Laserpointer mit USB-Ladefunktion', ['recht-laserpointer-geprueft'])).recht, []); gl(urteil(P('Weicher Schal mit Streifen')).recht, []);
// Ablauf
const shop = (seiten, { fehler = null } = {}) => { const ruf = []; return { ruf, gql: async (q, v) => { ruf.push([q, v]); if (/productUpdate/.test(q)) return { productUpdate: fehler === 'status' ? { product: { status: 'ACTIVE' }, userErrors: [] } : { product: { status: 'DRAFT' }, userErrors: fehler === 'recht' ? [{ message: 'nein' }] : [] } }; if (/tagsAdd/.test(q)) return { tagsAdd: { userErrors: [] } }; const i = v.c ? +v.c : 0; return { products: { pageInfo: { hasNextPage: i < seiten.length - 1, endCursor: String(i + 1) }, nodes: seiten[i] } }; } }; };
const leise = () => {}, jetzt = new Date('2026-12-27T12:00:00Z'), A = [[P('Laserpointer grün', ['neu']), P('Silk-Schal')], [P('Weicher Schal')]];
{ const s = shop(A), r = await lauf({ gql: s.gql, log: leise, jetzt }); gl([r.code, r.treffer, r.namen, s.ruf.length], [0, 1, 1, 2], 'Trockenlauf liest alles und schreibt nichts'); ok(s.ruf[0][1].q === 'status:active created_at:>=2026-12-23'); ok(/reverse:true/.test(s.ruf[0][0]), 'neueste zuerst'); }
{ const s = shop(A), r = await lauf({ gql: s.gql, live: true, log: leise, jetzt }); gl([r.code, r.entwurf, r.name], [0, 1, 1]); const e = s.ruf.find(x => /productUpdate/.test(x[0]))[1].p; gl([e.status, e.tags], ['DRAFT', ['neu', 'recht-laserpointer-nicht-live']], 'alte Tags bleiben'); gl(s.ruf.find(x => /tagsAdd/.test(x[0]))[1].t, [TAG_NAME]); }
{ const s = shop(A), r = await lauf({ gql: s.gql, live: true, frei: false, log: leise }); gl([r.code, s.ruf.length], [0, 0], 'ohne Freigabe kein Aufruf'); }
{ const viele = [Array.from({ length: 6 }, (_, i) => P('Laserpointer ' + i))], s = shop(viele), r = await lauf({ gql: s.gql, live: true, hoechstens: 5, log: leise }); gl([r.code, s.ruf.length], [2, 1], 'zu viele Treffer: nichts schreiben'); }
{ const s = shop([Array.from({ length: 5 }, (_, i) => P('Laserpointer ' + i))]), r = await lauf({ gql: s.gql, live: true, hoechstens: 5, log: leise }); gl([r.code, r.entwurf], [0, 5], 'genau an der Grenze'); }
for (const f of ['recht', 'status']) { const s = shop(A, { fehler: f }), r = await lauf({ gql: s.gql, live: true, log: leise }); gl([r.code, r.entwurf], [1, 0], 'Fehler ' + f); }
{ const s = shop([[P('A')], [P('B')], [P('C')]]), r = await lauf({ gql: s.gql, max: 2, log: leise }); gl([r.code, s.ruf.length], [0, 2], 'Grenze hält'); }
// Goldangaben und Wirkversprechen (27.12.2026)
const J = { fullName: 'Apparel & Accessories > Jewelry > Rings' }, S = (title, x = {}) => ({ ...P(title), category: J, seo: { title: null, description: null }, options: [], ...x });
ok(urteil(P('LED-Maske zur Hautverjüngung')).name); ok(urteil(P('Augenmassagegerät gegen Falten')).name); ok(!urteil(P('Creme gegen Falten')).name, 'Kosmetik zählt nicht'); ok(!urteil(P('Handy-Sperrbox · Digital Detox')).name); ok(urteil(P('Wärmegurt mit Infrarot-Therapie')).name); ok(!urteil(P('Aromatherapie-Set mit Lavendel')).name, 'Aromatherapie ist ein Fachwort'); ok(!urteil(P('Faltenrock in Schwarz')).name); ok(!urteil(P('Knitterfreies Hemd')).name);
gl(urteil(S('Moissanit-Ring in 18K Weissgold')).recht, ['massivgold']); gl(urteil(S('Ring in 18K Gold', { tags: ['recht-massivgold-geprueft'] })).recht, []); gl(urteil(P('Weicher Schal')).gold, null);
{ // eigenes Doppel: liefert die Auswahl mit Kennungen und merkt sich alle Schreibzüge
  const G = S('Ring mit 18K-Vergoldung', { options: [{ name: 'Farbe', values: ['18K Gold', 'Silber'] }], seo: { title: 'Ring | Shop', description: 'Ring mit 18K-Vergoldung.' } });
  const doppel = (seite, { fehlerAuswahl = false, stumm = false } = {}) => { const zug = []; return { zug, gql: async (q, v) => { zug.push([q, v]);
    if (/productOptionUpdate/.test(q)) return { productOptionUpdate: { userErrors: fehlerAuswahl ? [{ message: 'x' }] : [] } };
    if (/productUpdate/.test(q)) return stumm ? {} : { productUpdate: { product: { id: v.p.id, status: v.p.status || 'ACTIVE' }, userErrors: [] } };
    if (/product\(id/.test(q)) return { product: { options: [{ id: 'o1', name: 'Farbe', optionValues: [{ id: 'w1', name: '18K Gold' }, { id: 'w2', name: 'Silber' }] }, { id: 'o2', name: 'Grösse', optionValues: [{ id: 'w3', name: '18K Gold' }] }] } };
    if (/tagsAdd/.test(q)) return { tagsAdd: { userErrors: [] } };
    return { products: { pageInfo: { hasNextPage: false }, nodes: seite } }; } }; };
  { const d = doppel([G]), r = await lauf({ gql: d.gql, log: leise }); gl([r.code, r.goldTreffer, d.zug.length], [0, 1, 1], 'Trockenlauf schreibt keine Goldangabe'); }
  { const d = doppel([G]), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.code, r.gold], [0, 1]);
    gl(d.zug[1][1].p, { id: G.id, title: 'Ring mit Vergoldung', seo: { title: 'Ring | Shop', description: 'Ring mit Vergoldung.' } }, 'Suchtitel geht mit, Status und Tags bleiben unberührt');
    gl(d.zug[3][1], { p: G.id, o: { id: 'o1' }, v: [{ id: 'w1', name: 'Goldfarben' }] }, 'nur der betroffene Wert der betroffenen Auswahl'); gl(d.zug.length, 4); }
  { const d = doppel([G]), r = await lauf({ gql: (q, v) => d.gql(q, v), live: true, goldMax: 0, log: leise }); gl([r.code, r.gold, d.zug.length], [2, 0, 1], 'zu viele: nichts geschrieben'); }
  { const d = doppel([G]), r = await lauf({ gql: d.gql, live: true, goldMax: 1, log: leise }); gl([r.code, r.gold], [0, 1], 'genau an der Grenze'); }
  { const d = doppel([G], { fehlerAuswahl: true }), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.code, r.gold], [1, 0]); }
  { const d = doppel([G], { stumm: true }), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.code, r.gold], [1, 0], 'keine Antwort ist ein Fehler'); }
  // Auswahlnamen
  const X = { ...P('Leinenhemd'), options: [{ name: 'Farbe', values: ['Lochblau', 'Silber'] }] }, wahlShop = (seite, o = {}) => { const d = doppel(seite, o), alt = d.gql; return { zug: d.zug, gql: async (q, v) => { if (/product\(id/.test(q)) { d.zug.push([q, v]); return { product: { options: [{ id: 'o1', name: 'Farbe', optionValues: [{ id: 'w1', name: 'Lochblau' }, { id: 'w2', name: 'Silber' }] }] } }; } return alt(q, v); } }; };
  { const d = wahlShop([X]), r = await lauf({ gql: d.gql, log: leise }); gl([r.code, r.wahlTreffer, r.goldTreffer, d.zug.length], [0, 1, 0, 1], 'Trockenlauf'); }
  { const d = wahlShop([X]), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.code, r.wahl, r.gold, d.zug.length], [0, 1, 0, 3], 'nur die Auswahl, kein productUpdate'); gl(d.zug[2][1], { p: X.id, o: { id: 'o1' }, v: [{ id: 'w1', name: 'Pfauenblau' }] }); }
  { const d = wahlShop([X]), r = await lauf({ gql: d.gql, live: true, wahlMax: 1, log: leise }); gl([r.code, r.wahl], [0, 1], 'genau an der Grenze'); }
  { const Y = { ...G, options: [{ name: 'Farbe', values: ['Vollgold 18K', 'Silber'] }] }, d = doppel([Y]), alt = d.gql, r = await lauf({ gql: async (q, v) => /product\(id/.test(q) ? { product: { options: [{ id: 'o1', name: 'Farbe', optionValues: [{ id: 'w1', name: 'Vollgold 18K' }] }] } } : alt(q, v), live: true, log: leise }); gl([r.code, r.gold], [0, 1]); gl(d.zug.at(-1)[1].v.length, 1, 'ein Wert, eine Änderung'); }
  { const d = wahlShop([X]), r = await lauf({ gql: d.gql, live: true, wahlMax: 0, log: leise }); gl([r.code, r.wahl, d.zug.length], [2, 0, 1], 'zu viele Auswahlnamen'); }
  { const d = doppel([{ ...G, options: [{ name: 'Farbe', values: ['18K Gold', 'Silber', 'Haqing'] }] }]), r = await lauf({ gql: d.gql, live: true, goldMax: 0, log: leise }); gl([r.code, r.gold, r.wahl], [2, 0, 1], 'Goldgrenze hält die Auswahlnamen nicht auf'); ok(!d.zug.some(z => /productUpdate/.test(z[0]))); }
  { const d = wahlShop([{ ...X, title: 'Laserpointer grün' }]), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.entwurf, r.wahl], [1, 0], 'Entwurf: Auswahl bleibt'); }
  { const d = wahlShop([X], { fehlerAuswahl: true }), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.code, r.wahl], [1, 0]); }
  gl(urteil({ ...G, options: [{ name: 'Farbe', values: ['Vollgold'] }] }).wahl, [{ option: 'Farbe', alt: 'Vollgold', neu: 'Ganz goldfarben' }]); gl(urteil(P('Weicher Schal')).wahl, null);
  { const d = doppel([S('Kette aus 14K Gold')]), r = await lauf({ gql: d.gql, live: true, log: leise }); gl([r.entwurf, r.gold, d.zug.length], [1, 0, 2], 'ganzes Gold: Entwurf statt Umschreiben'); gl(d.zug[1][1].p.tags, ['recht-massivgold-nicht-live']); }
}
console.log(`neuimport_pruefen: ${n} Prüfungen ok`);
