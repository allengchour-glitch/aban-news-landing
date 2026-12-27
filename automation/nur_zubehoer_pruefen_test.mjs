import assert from 'node:assert/strict';
import { lauf, urteil, mitGramm, TAG_WEG, TAG_PRUEFEN, TAG_OK } from './nur_zubehoer_pruefen.mjs';
let n = 0; const gl = (a, b, t) => { n++; assert.deepEqual(a, b, t); }; const ja = (a, t) => { n++; assert.ok(a, t); };
const g = (w, unit = 'GRAMS') => ({ measurement: { weight: { value: w, unit } } });
const V = (title, price, kaufbar, position, w) => ({ title, price: String(price), availableForSale: kaufbar, position, inventoryItem: w ? g(w) : null });
const M = 'gid://shopify/Product/';
function laden() {
  return { produkte: [
    { id: M + 1, handle: 'fritteuse', title: 'Fritteuse', status: 'ACTIVE', tags: ['sort-kueche', 'sort-kueche-fritteusen'], v: [V('Schwarz', 129.9, false, 1), V('Ersatzkorb', 15.9, true, 2)] },
    { id: M + 2, handle: 'brunnen', title: 'Trinkbrunnen', status: 'ACTIVE', tags: [], v: [V('Filter', 14.9, true, 1), V('Brunnen', 44.9, true, 2)] },
    { id: M + 3, handle: 'gut', title: 'Becher', status: 'ACTIVE', tags: [], v: [V('Rot', 19.9, true, 1), V('Blau', 19.9, true, 2)] },
    { id: M + 4, handle: 'kissen', title: 'Sofakissen', status: 'ACTIVE', tags: [], v: [V('Nur Bezug', 19.9, true, 1), V('Kissen', 39.9, true, 2)] },
    { id: M + 5, handle: 'erlaubt', title: 'Pumpenset', status: 'ACTIVE', tags: [TAG_OK], v: [V('Boot', 200, false, 1), V('Pumpe', 20, true, 2)] },
    { id: M + 7, handle: 'erlaubt2', title: 'Napf', status: 'ACTIVE', tags: [TAG_OK], v: [V('Karton', 14.9, true, 1), V('Napf', 32.9, true, 2)] },
    { id: M + 6, handle: 'schon', title: 'Napf', status: 'ACTIVE', tags: [TAG_PRUEFEN], v: [V('Karton', 14.9, true, 1), V('Napf', 32.9, true, 2)] },
  ], umleitungen: [], schreib: [], kategorien: { kueche: 500, 'kueche-fritteusen': 3 } };
}
function attrappe(S, { belegt = 0, abbruch = false, status = 'COMPLETED', fehlerBei = null, still = false } = {}) {
  const f = async (q, v) => {
    if (q.includes('bulkOperationRunQuery')) return { bulkOperationRunQuery: belegt-- > 0 ? { bulkOperation: null, userErrors: [{ message: 'A bulk query operation for this app and shop is already in progress' }] } : abbruch ? { bulkOperation: null, userErrors: [{ message: 'Zugriff verweigert' }] } : { bulkOperation: { id: 'gid://b/1', status: 'CREATED' }, userErrors: [] } };
    if (q.includes('BulkOperation{')) { assert.equal(v.i, 'gid://b/1'); return { node: { status, url: 'https://datei' } }; }
    if (q.includes('product(id:')) { const p = S.produkte.find((x) => x.id === v.i); return { product: p && { ...p, variants: { nodes: p.v } } }; }
    if (q.includes('collectionByHandle')) return { collectionByHandle: S.kategorien[v.h] ? { productsCount: { count: S.kategorien[v.h] } } : null };
    S.schreib.push([q.match(/\{(\w+)\(/)[1], v]);
    if (q.includes('productUpdate')) { const p = S.produkte.find((x) => x.id === v.p.id); if (p.handle === fehlerBei) return { productUpdate: { product: null, userErrors: [{ message: 'nein' }] } }; if (!still) p.status = v.p.status; return { productUpdate: { product: { id: p.id, status: p.status }, userErrors: [] } }; }
    if (q.includes('tagsAdd')) { const p = S.produkte.find((x) => x.id === v.i); p.tags = [...p.tags, ...v.t]; return { tagsAdd: { userErrors: [] } }; }
    if (q.includes('urlRedirectCreate')) { S.umleitungen.push(v.u); return { urlRedirectCreate: { userErrors: [] } }; }
    throw new Error('unbekannte Anfrage ' + q.slice(0, 60));
  };
  return f;
}
const datei = (S, aendern) => async function* (url) { assert.equal(url, 'https://datei'); for (const p of S.produkte.filter((x) => x.status === 'ACTIVE')) { const { v, ...k } = p; yield JSON.stringify(k); for (const [i, x] of v.entries()) yield JSON.stringify({ id: `v${p.id}${i}`, ...x, __parentId: p.id }); } yield ''; if (aendern) aendern(S); };
const starte = async (o = {}, a = {}) => { const S = a.S || laden(), log = []; const r = await lauf({ gql: attrappe(S, a), zeilen: datei(S, a.aendern), warte: async () => { S.gewartet = (S.gewartet || 0) + 1; }, log: (x) => log.push(x), ...o }); return { S, r, log: log.join('\n') }; };
const p = (S, h) => S.produkte.find((x) => x.handle === h);

let t = await starte(); gl([t.r.code, t.r.weg, t.r.teil], [0, 1, 1], 'Trockenlauf zählt'); gl(t.S.schreib, [], 'Trockenlauf schreibt nichts'); ja(/ENTWURF fritteuse: kaufbar nur Ersatzkorb 15.9 \| ausverkauft Schwarz 129.9/.test(t.log)); ja(/PRÜFEN brunnen: zuerst Filter 14.9/.test(t.log)); ja(/7 Artikel, 14 Ausführungen/.test(t.log));
t = await starte({ live: true, frei: false }); gl([t.r.code, t.S.schreib.length], [0, 0], 'ohne Freigabedatei'); ja(/Freigabedatei fehlt/.test(t.log));
t = await starte({ live: true }); gl([t.r.code, t.r.entwurf, t.r.markiert, t.r.anders], [0, 1, 1, 0]); gl([p(t.S, 'fritteuse').status, p(t.S, 'fritteuse').tags.includes(TAG_WEG)], ['DRAFT', true]); gl(t.S.umleitungen, [{ path: '/products/fritteuse', target: '/collections/kueche' }], 'genaueste Kategorie hat nur 3 Artikel');
gl([p(t.S, 'brunnen').status, p(t.S, 'brunnen').tags], ['ACTIVE', [TAG_PRUEFEN]], 'nur markiert'); gl(['gut', 'kissen', 'erlaubt', 'schon'].map((h) => p(t.S, h).status + p(t.S, h).tags.length), ['ACTIVE0', 'ACTIVE0', 'ACTIVE1', 'ACTIVE1'], 'Rest unberührt');
{ const S = laden(); p(S, 'fritteuse').tags = []; const u = await starte({ live: true }, { S }); gl(u.S.umleitungen[0].target, '/collections/all', 'ohne Kategorie-Tag'); }
{ const u = await starte({ live: true }, { aendern: (S) => { p(S, 'fritteuse').v[0].availableForSale = true; p(S, 'brunnen').status = 'DRAFT'; } }); gl([u.r.anders, u.S.schreib.length], [2, 0], 'inzwischen anders: nichts schreiben'); }
{ const u = await starte({ live: true }, { aendern: (S) => { p(S, 'fritteuse').v.push(V('Schwarz klein', 99, true, 3)); } }); gl([u.r.anders, u.r.entwurf, p(u.S, 'fritteuse').status], [1, 0, 'ACTIVE'], 'Hauptprodukt wieder da, jetzt ein anderer Fall'); }
{ const S = laden(); S.kategorien['kueche-fritteusen'] = 20; const u = await starte({ live: true }, { S }); gl(u.S.umleitungen[0].target, '/collections/kueche-fritteusen', 'die genaueste Kategorie'); }
{ const u = await starte({ live: true, hoechstens: 0 }); gl([u.r.code, u.S.schreib.length], [2, 0], 'zu viele Treffer'); }
{ const u = await starte({ live: true }, { fehlerBei: 'fritteuse' }); gl(u.r.code, 1); gl(u.S.umleitungen, [], 'keine Umleitung nach Fehler'); ja(/FEHLER fritteuse: nein/.test(u.log)); }
{ const u = await starte({ live: true }, { still: true }); gl(u.r.code, 1, 'Status blieb aktiv'); gl(u.S.umleitungen, []); }
{ const u = await starte({ nurMontag: true, jetzt: new Date('2026-12-29T05:00:00Z') }); gl([u.r.code, /nur montags/.test(u.log)], [0, true]); const m = await starte({ nurMontag: true, jetzt: new Date('2026-12-28T05:00:00Z') }); gl(m.r.weg, 1, 'Montag'); }
{ const u = await starte({}, { belegt: 3 }); gl([u.r.weg, u.S.gewartet], [1, 3], 'wartet auf den anderen Abruf'); }
await assert.rejects(starte({}, { abbruch: true }), /Zugriff verweigert/); n++; await assert.rejects(starte({}, { status: 'FAILED' }), /FAILED/); n++; await assert.rejects(starte({}, { belegt: 99 }), /belegt/); n++; await assert.rejects(starte({}, { status: 'RUNNING' }), /nicht fertig/); n++;
{ const S = laden(); S.produkte = []; const u = await starte({ live: true }, { S }); gl(u.r.code, 1, 'leere Datei ist kein «alles gut»'); }
gl(mitGramm(V('x', 1, true, 1, 2)).gramm, 2); gl(mitGramm({ inventoryItem: g(1.5, 'KILOGRAMS') }).gramm, 1500); gl(Math.round(mitGramm({ inventoryItem: g(2, 'POUNDS') }).gramm), 907); gl(mitGramm({}).gramm, 0);
gl(urteil({ title: 'Kissenhülle Samt', tags: [] }, [V('Weiss', 200, false, 1), V('Pumpe', 20, true, 2)])?.art, 'hauptware-weg', 'Kissen nur bei «Teil zuerst» ausgenommen'); gl(urteil({ title: 'Napf', tags: [] }, [V('Weiss', 16, true, 1, 60), V('Rosa', 44, true, 2, 900)])?.art, 'teil-zuerst', 'Gewicht zählt');
console.log(`nur_zubehoer_pruefen: ${n} Prüfungen ok`);
