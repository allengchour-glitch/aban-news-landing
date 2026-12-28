// erotik_tor_test/register.mjs (21.12.2026, Aufbau des Prüfers R1 übernommen): Vorlader für die Importer — (1) Loader-Hook für die Attrappen-Module, (2) globalThis.fetch ohne Netz.
import { register } from 'node:module';
import fs from 'node:fs';
register('./hooks.mjs', import.meta.url);
const SZ = JSON.parse(fs.readFileSync(process.env.PRUEF_SZENARIO, 'utf8'));
const LOG = process.env.PRUEF_LOG;
const log = (o) => fs.appendFileSync(LOG, JSON.stringify(o) + '\n');
const antwort = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json' } });
const detail = (pid) => {
  const p = SZ.liste.find((x) => x.pid === pid) || SZ.einzel?.find((x) => x.pid === pid);
  if (!p) return null;
  return { pid: p.pid, ...(p.productName ? { productName: p.productName } : {}), productNameEn: p.detailName || p.productNameEn, categoryName: p.categoryName || '', sellPrice: p.sellPrice, productType: 'ORDINARY_PRODUCT',
    productWeight: p.productWeight || '120', packingWeight: p.productWeight || '140', description: p.description || '<p>Material: PU. Package includes 1 piece.</p>',
    productImageSet: ['https://cf.cjdropshipping.com/pruef/' + p.pid + '_1.jpg', 'https://cf.cjdropshipping.com/pruef/' + p.pid + '_2.jpg', 'https://cf.cjdropshipping.com/pruef/' + p.pid + '_3.jpg'],
    productImage: 'https://cf.cjdropshipping.com/pruef/' + p.pid + '_1.jpg',
    variants: [{ vid: 'V-' + p.pid, variantNameEn: (p.productNameEn || '') + ' Default', variantSku: 'CJPRUEF' + p.pid, variantSellPrice: p.sellPrice, variantWeight: p.productWeight || '120', variantKey: 'Default' }] };
};
globalThis.fetch = async (url, opts = {}) => {
  const u = String(url);
  // 22.12.2026 Bildfrage (nur wenn das Szenario «bild» trägt): Fotos und Gratis-Bildmodell. bild[Lieferantenname] = Modellantwort, bildStatus = HTTP-Fehler statt Antwort.
  if (SZ.bild && u.includes('cf.cjdropshipping.com')) return new Response(new Uint8Array(2000).fill(7).map((x, i) => (i === 0 ? 0xff : i === 1 ? 0xd8 : x)), { status: 200 });
  if (SZ.bild && u.includes('generativelanguage.googleapis.com')) {
    const text = String(JSON.parse(opts.body).contents[0].parts[1].text), name = Object.keys(SZ.bild).find((n) => text.includes(n));
    log({ art: 'bildfrage', name });
    if (SZ.bildStatus) return antwort({ error: { code: SZ.bildStatus, message: 'Quota exceeded: requests per day' } }, SZ.bildStatus);
    return antwort({ candidates: [{ content: { parts: [{ text: JSON.stringify(SZ.bild[name] || {}) }] } }] });
  }
  if (u.includes('developers.cjdropshipping.com')) {
    const pfad = u.split('/api2.0/v1')[1] || '';
    if (pfad.startsWith('/product/list')) {
      const seite = Number((/pageNum=(\d+)/.exec(pfad) || [])[1] || 1);
      log({ art: 'cj-liste', pfad: pfad.slice(0, 120) });
      const list = seite === SZ.seite ? SZ.liste.map((p) => ({ pid: p.pid, productNameEn: p.productNameEn, categoryName: p.categoryName || '', sellPrice: p.sellPrice, productType: 'ORDINARY_PRODUCT',
        productWeight: p.productWeight || '120', packingWeight: p.productWeight || '140', productImage: 'https://cf.cjdropshipping.com/pruef/' + p.pid + '_1.jpg', listedNum: 500 })) : [];
      return antwort({ code: 200, result: true, message: 'Success', data: { pageNum: seite, pageSize: list.length, total: SZ.liste.length, list } });
    }
    if (pfad.startsWith('/product/query')) {
      const pid = decodeURIComponent((/pid=([^&]+)/.exec(pfad) || [])[1] || '');
      log({ art: 'cj-detail', pid });
      const d = detail(pid);
      return antwort(d ? { code: 200, result: true, data: d } : { code: 1600100, result: false, message: 'not found', data: null });
    }
    log({ art: 'cj-sonst', pfad: pfad.slice(0, 80) });
    return antwort({ code: 200, result: true, data: null });
  }
  if (u.includes('myshopify.com/admin/oauth/access_token')) { log({ art: 'shopify-token' }); return antwort({ access_token: 'attrappe-kein-echtes-token', expires_in: 86399 }); }
  if (u.includes('myshopify.com/admin/api/')) {
    let body = {}; try { body = JSON.parse(opts.body || '{}'); } catch { /* leer */ }
    const q = String(body.query || '');
    if (/^\s*mutation/.test(q)) {
      const name = (/\{\s*([A-Za-z]+)\s*\(/.exec(q) || [])[1] || '?';
      log({ art: 'shopify-mutation', name, titel: body.variables?.i?.title || null, status: body.variables?.i?.status || null, typ: body.variables?.i?.productType || null, tags: body.variables?.i?.tags || null });
      if (name === 'productSet') return antwort({ data: { productSet: { product: null, userErrors: [{ field: ['attrappe'], message: 'ATTRAPPE: keine echte Anlage' }] } }, extensions: { cost: { requestedQueryCost: 1, throttleStatus: { currentlyAvailable: 2000, restoreRate: 100, maximumAvailable: 2000 } } } });
      return antwort({ data: { [name]: { userErrors: [{ message: 'ATTRAPPE' }] } } });
    }
    log({ art: 'shopify-abfrage', q: q.replace(/\s+/g, ' ').slice(0, 90), v: JSON.stringify(body.variables || {}).slice(0, 120) });
    const leer = { edges: [], nodes: [], pageInfo: { hasNextPage: false, endCursor: null } };
    return antwort({ data: { products: leer, productVariants: leer, productByHandle: null, productByIdentifier: null, productsCount: { count: 0 }, node: null, nodes: [] },
      extensions: { cost: { requestedQueryCost: 1, throttleStatus: { currentlyAvailable: 2000, restoreRate: 100, maximumAvailable: 2000 } } } });
  }
  log({ art: 'BLOCKIERT', host: (() => { try { return new URL(u).host; } catch { return '?'; } })() });
  return new Response('ATTRAPPE: Netz gesperrt', { status: 599 });
};
