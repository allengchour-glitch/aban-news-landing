// Test für variantenmedien.mjs — node automation/lib/variantenmedien_test.mjs
import assert from 'node:assert/strict';
import { schluessel, dateiname, karte, planen } from './variantenmedien.mjs';

let n = 0;
const ok = (name, fn) => { fn(); n++; };

ok('schluessel: ohne Query, https, klein', () => {
  assert.equal(schluessel('http://CF.cjdropshipping.com/quick/product/AbC.JPG?x=1'), 'https://cf.cjdropshipping.com/quick/product/abc.jpg');
  assert.equal(schluessel(null), '');
});
ok('dateiname: letztes Segment', () => {
  assert.equal(dateiname('https://cdn.shopify.com/s/files/1/0943/files/AA11-bb22.jpg?v=1791637732'), 'aa11-bb22.jpg');
  assert.equal(dateiname(''), '');
});
ok('Anlege-Zuordnung: dieselbe URL → vorhandene ID', () => {
  const k = karte({ nachUrl: { 'https://cj/a.jpg': 'gid://m/1', 'https://cj/b.jpg': 'gid://m/2' } });
  const p = planen(['https://cj/a.jpg', 'https://cj/c.jpg', 'https://cj/b.jpg?w=1'], k);
  assert.deepEqual(p.vorhanden, { 'https://cj/a.jpg': 'gid://m/1', 'https://cj/b.jpg?w=1': 'gid://m/2' });
  assert.deepEqual(p.neu, ['https://cj/c.jpg']);
});
ok('Vorhandene Medien: Dateiname gleicht CDN gegen CJ-URL ab', () => {
  const k = karte({ nachBild: [{ id: 'gid://m/10', url: 'https://cdn.shopify.com/s/files/1/x/files/aaaa1111-bbbb-2222.jpg?v=5' }, { id: 'gid://m/11', url: 'https://cdn.shopify.com/s/files/1/x/files/cccc3333-dddd-4444.jpg?v=5' }] });
  const p = planen(['https://cf.cjdropshipping.com/quick/product/aaaa1111-bbbb-2222.jpg', 'https://cf.cjdropshipping.com/quick/product/eeee9999-ffff-0000.jpg'], k);
  assert.deepEqual(p.vorhanden, { 'https://cf.cjdropshipping.com/quick/product/aaaa1111-bbbb-2222.jpg': 'gid://m/10' });
  assert.deepEqual(p.neu, ['https://cf.cjdropshipping.com/quick/product/eeee9999-ffff-0000.jpg']);
});
ok('Kopie mit _uuid-Suffix ist NICHT dasselbe wie das Original (kein Fehlgriff auf Kopien)', () => {
  const k = karte({ nachBild: [{ id: 'gid://m/20', url: 'https://cdn.shopify.com/x/aaaa1111-bbbb-2222_ab12cd34.jpg' }] });
  const p = planen(['https://cf/quick/aaaa1111-bbbb-2222.jpg'], k);
  assert.deepEqual(p.vorhanden, {});
  assert.deepEqual(p.neu, ['https://cf/quick/aaaa1111-bbbb-2222.jpg']);
});
ok('Mehrdeutiger Dateiname (zwei Medien gleichen Namens) wird nicht wiederverwendet', () => {
  const k = karte({ nachBild: [{ id: 'gid://m/30', url: 'https://cdn/x/gleicher-dateiname-0001.jpg' }, { id: 'gid://m/31', url: 'https://cdn2/y/gleicher-dateiname-0001.jpg' }] });
  const p = planen(['https://cf/gleicher-dateiname-0001.jpg'], k);
  assert.deepEqual(p.vorhanden, {});
  assert.deepEqual(p.neu, ['https://cf/gleicher-dateiname-0001.jpg']);
});
ok('Kurzer Dateiname («1.jpg») ist kein Beleg — nie darüber zuordnen', () => {
  const k = karte({ nachBild: [{ id: 'gid://m/40', url: 'https://cdn.shopify.com/s/files/1/x/files/1.jpg?v=3' }] });
  const p = planen(['https://cf.cjdropshipping.com/product/2024/09/1.jpg'], k);
  assert.deepEqual(p.vorhanden, {});
  assert.deepEqual(p.neu, ['https://cf.cjdropshipping.com/product/2024/09/1.jpg']);
});
ok('leere Eingaben', () => {
  const p = planen([], karte());
  assert.deepEqual(p, { vorhanden: {}, neu: [] });
  const q = planen(['https://cf/a.jpg'], karte({ nachBild: [null, {}, { id: 'x' }, { url: 'u' }] }));
  assert.deepEqual(q.neu, ['https://cf/a.jpg']);
});
ok('Reihenfolge der neu anzulegenden URLs bleibt (Zuordnung lebt von ihr)', () => {
  const k = karte({ nachUrl: { 'https://cj/b.jpg': 'gid://m/2' } });
  const p = planen(['https://cj/a.jpg', 'https://cj/b.jpg', 'https://cj/c.jpg'], k);
  assert.deepEqual(p.neu, ['https://cj/a.jpg', 'https://cj/c.jpg']);
});
// --- variantenBilderAnhaengen mit Attrappe ---
import { variantenBilderAnhaengen } from './variantenmedien.mjs';
const attrappe = (vars, antworten = {}) => {
  const aufrufe = [];
  const f = async (q, v) => {
    aufrufe.push({ q, v });
    if (q.includes('variants(first:100)')) return { data: { product: { variants: { nodes: vars } } } };
    if (q.includes('productCreateMedia')) return antworten.create || { data: { productCreateMedia: { media: v.m.map((_, i) => ({ id: 'gid://neu/' + i })) } } };
    if (q.includes('productVariantsBulkUpdate')) return antworten.bulk || { data: { productVariantsBulkUpdate: { userErrors: [] } } };
    return {};
  };
  return { f, aufrufe };
};
const vs = [{ id: 'v1', sku: 'S1' }, { id: 'v2', sku: 'S2' }, { id: 'v3', sku: 'S3' }];
const bilder = { S1: 'https://cj/a.jpg', S2: 'https://cj/b.jpg', S3: 'https://cj/a.jpg' };
const lauf = async (name, fn) => { await fn(); n++; };
await lauf('alles in der Galerie: KEIN productCreateMedia, Varianten zeigen auf die Galerie-Medien', async () => {
  const { f, aufrufe } = attrappe(vs);
  const m = []; const z = await variantenBilderAnhaengen(f, 'gid://p/1', bilder, { 'https://cj/a.jpg': 'gid://g/1', 'https://cj/b.jpg': 'gid://g/2' }, { aufVorhandenes: (k) => m.push(k) });
  assert.equal(z, 3);
  assert.equal(aufrufe.filter((a) => a.q.includes('productCreateMedia')).length, 0);
  const bulk = aufrufe.find((a) => a.q.includes('productVariantsBulkUpdate')).v.v;
  assert.deepEqual(bulk, [{ id: 'v1', mediaId: 'gid://g/1' }, { id: 'v2', mediaId: 'gid://g/2' }, { id: 'v3', mediaId: 'gid://g/1' }]);
  assert.deepEqual(m, [2]);
});
await lauf('nichts in der Galerie: wie früher, ein Medium je URL, in der Reihenfolge', async () => {
  const { f, aufrufe } = attrappe(vs);
  const z = await variantenBilderAnhaengen(f, 'gid://p/1', bilder, {});
  assert.equal(z, 3);
  const cm = aufrufe.find((a) => a.q.includes('productCreateMedia'));
  assert.deepEqual(cm.v.m.map((x) => x.originalSource), ['https://cj/a.jpg', 'https://cj/b.jpg']);
  const bulk = aufrufe.find((a) => a.q.includes('productVariantsBulkUpdate')).v.v;
  assert.deepEqual(bulk.map((x) => x.mediaId), ['gid://neu/0', 'gid://neu/1', 'gid://neu/0']);
});
await lauf('gemischt: nur die fehlende URL wird neu angelegt', async () => {
  const { f, aufrufe } = attrappe(vs);
  const z = await variantenBilderAnhaengen(f, 'gid://p/1', bilder, { 'https://cj/a.jpg': 'gid://g/1' });
  assert.equal(z, 3);
  const cm = aufrufe.find((a) => a.q.includes('productCreateMedia'));
  assert.deepEqual(cm.v.m.map((x) => x.originalSource), ['https://cj/b.jpg']);
  const bulk = aufrufe.find((a) => a.q.includes('productVariantsBulkUpdate')).v.v;
  assert.deepEqual(bulk.map((x) => x.mediaId), ['gid://g/1', 'gid://neu/0', 'gid://g/1']);
});
await lauf('Lücke bei den neuen Medien: nur die vorhandenen werden zugeordnet, nichts geraten', async () => {
  const { f, aufrufe } = attrappe(vs, { create: { data: { productCreateMedia: { media: [] } } } });
  const z = await variantenBilderAnhaengen(f, 'gid://p/1', bilder, { 'https://cj/a.jpg': 'gid://g/1' });
  assert.equal(z, 2);
  const bulk = aufrufe.find((a) => a.q.includes('productVariantsBulkUpdate')).v.v;
  assert.deepEqual(bulk, [{ id: 'v1', mediaId: 'gid://g/1' }, { id: 'v3', mediaId: 'gid://g/1' }]);
});
await lauf('Lücke und nichts vorhanden: 0, kein Bulk-Update', async () => {
  const { f, aufrufe } = attrappe(vs, { create: { data: { productCreateMedia: { media: [] } } } });
  assert.equal(await variantenBilderAnhaengen(f, 'gid://p/1', bilder, {}), 0);
  assert.equal(aufrufe.filter((a) => a.q.includes('productVariantsBulkUpdate')).length, 0);
});
await lauf('Fehler im Bulk-Update bricht ab und meldet die bisherigen', async () => {
  const { f } = attrappe(vs, { bulk: { data: { productVariantsBulkUpdate: { userErrors: [{ message: 'x' }] } } } });
  assert.equal(await variantenBilderAnhaengen(f, 'gid://p/1', bilder, { 'https://cj/a.jpg': 'gid://g/1', 'https://cj/b.jpg': 'gid://g/2' }), 0);
});
await lauf('ohne Bilder / ohne passende Varianten: 0 und keine Mutation', async () => {
  const { f, aufrufe } = attrappe([{ id: 'v9', sku: 'ANDERE' }]);
  assert.equal(await variantenBilderAnhaengen(f, 'gid://p/1', bilder, {}), 0);
  assert.equal(aufrufe.filter((a) => a.q.includes('mutation')).length, 0);
  assert.equal(await variantenBilderAnhaengen(f, 'gid://p/1', {}, {}), 0);
});
console.log(`variantenmedien_test: OK (${n} Gruppen)`);
