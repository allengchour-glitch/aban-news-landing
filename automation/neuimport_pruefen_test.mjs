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
console.log(`neuimport_pruefen: ${n} Prüfungen ok`);
