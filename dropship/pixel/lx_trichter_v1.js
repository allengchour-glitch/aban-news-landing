/* ⚠️ NICHT VERWENDEN (11.12.2026, nach Prüfung durch Codex): v1 setzt Analytics- UND Werbe-Einwilligung fest auf «granted», liest Cookies ohne Shopify-Freigabe und sendet volle URLs. Ersatz: lx_trichter_v2.js (Codex, einwilligungsgesteuert, 8 Tests). v1 bleibt nur als Verlauf. */
/* LuxeStyle Trichter v1 (Stand 11.12.2026)
   Wo: Shopify-Admin > Einstellungen > Kundenereignisse > Eigene Pixel > Pixel hinzufuegen > Name «LuxeStyle Trichter»
   Was: sendet drei Ereignisse an Google Analytics 4 (G-YJXJVC5KRX), damit der Weg zum Kauf sichtbar wird:
        view_item (Produkt angesehen), add_to_cart (In den Warenkorb), begin_checkout (Kasse begonnen).
   Warum: GA4 zeigte in 14 Tagen nur page_view und 1 purchase, keine Trichter-Ereignisse (gemessen 11.12.).
   Gleiche Kennung wie der Kauf-Pixel: client_id aus dem Cookie _ga, session_id aus dem Cookie _ga_YJXJVC5KRX,
        item_id = shopify_ZZ_<Produkt>_<Variante> (wie im Merchant-Feed). Der Kauf-Pixel «LuxeStyle Kaufmessung» bleibt unveraendert.
   Aus-Schalter: Kundenereignisse > dieses Pixel > «Trennen». */

const GA4_ID = 'G-YJXJVC5KRX';
const LOG = false;   // true = jede Nutzlast in die Browser-Konsole schreiben (nur zum Testen)
const SITE = 'https://luxestyle.ch';

window.dataLayer = window.dataLayer || [];
function gtag() { window.dataLayer.push(arguments); }

const skript = document.createElement('script');
skript.async = true;
skript.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA4_ID;
document.head.appendChild(skript);
gtag('js', new Date());
gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'granted', ad_user_data: 'granted', ad_personalization: 'granted' });

function zahl(m) { const v = (m !== null && typeof m === 'object') ? m.amount : m; const n = Number(v); return isFinite(n) ? n : 0; }
function rund(n) { return Math.round(n * 100) / 100; }
function ziffern(id) { return String(id === undefined || id === null ? '' : id).replace(/^gid:\/\/shopify\/[A-Za-z]+\//, ''); }
async function cookie(name) { try { const v = await browser.cookie.get(name); return v ? String(v) : ''; } catch (e) { return ''; } }
function gaKlient(c) { const t = String(c || '').split('.'); return t.length >= 4 ? t[2] + '.' + t[3] : ''; }
// _ga_<ID>: "GS1.1.<session>.<n>..." oder "GS2.1.s<session>$o<n>..."
function gaSitzung(c) {
  const s = String(c || '');
  let m = s.match(/^GS1\.\d\.(\d+)\./); if (m) return m[1];
  m = s.match(/^GS2\.\d\.s(\d+)/); if (m) return m[1];
  return '';
}
function melde(was, nutzlast) { if (LOG) console.log('LX Trichter', was, JSON.stringify(nutzlast)); }

function position(variant, menge, zeilenpreis, i) {
  const v = variant || {}; const p = v.product || {};
  const m = Math.max(1, Number(menge) || 1);
  const o = {
    item_id: 'shopify_ZZ_' + ziffern(p.id) + '_' + ziffern(v.id),
    item_name: p.title || '',
    price: zeilenpreis > 0 ? rund(zeilenpreis / m) : rund(zahl(v.price)),
    quantity: m,
    index: i
  };
  if (v.title && v.title !== 'Default Title') o.item_variant = v.title;
  if (p.type) o.item_category = p.type;
  return o;
}

async function senden(name, daten, ort, titel) {
  try {
    const klient = gaKlient(await cookie('_ga'));
    const sitzung = gaSitzung(await cookie('_ga_' + GA4_ID.replace(/^G-/, '')));
    const konfig = { send_page_view: false, page_location: ort || SITE + '/', page_title: titel || '' };
    if (klient) konfig.client_id = klient;
    if (sitzung) konfig.session_id = sitzung;
    gtag('config', GA4_ID, konfig);
    daten.send_to = GA4_ID;
    gtag('event', name, daten);
    melde(name, daten);
  } catch (fehler) {
    console.error('LX Trichter: Fehler', fehler);
  }
}

function ortVon(event) {
  try { return (event.context.document.location.href) || ''; } catch (e) { return ''; }
}

analytics.subscribe('product_viewed', (event) => {
  const v = event && event.data && event.data.productVariant;
  if (!v) return;
  const it = position(v, 1, 0, 0);
  senden('view_item', { currency: (v.price && v.price.currencyCode) || 'CHF', value: it.price, items: [it] }, ortVon(event), (event.context && event.context.document && event.context.document.title) || '');
});

analytics.subscribe('product_added_to_cart', (event) => {
  const cl = event && event.data && event.data.cartLine;
  if (!cl || !cl.merchandise) return;
  const zeile = zahl(cl.cost && cl.cost.totalAmount);
  const it = position(cl.merchandise, cl.quantity, zeile, 0);
  senden('add_to_cart', { currency: (cl.cost && cl.cost.totalAmount && cl.cost.totalAmount.currencyCode) || 'CHF', value: rund(zeile > 0 ? zeile : it.price * it.quantity), items: [it] }, ortVon(event), '');
});

analytics.subscribe('checkout_started', (event) => {
  const co = event && event.data && event.data.checkout;
  if (!co) return;
  const items = (co.lineItems || []).map((li, i) => position(li && li.variant, li && li.quantity, zahl(li && li.finalLinePrice), i));
  const gesamt = zahl(co.subtotalPrice) || zahl(co.totalPrice);
  senden('begin_checkout', { currency: co.currencyCode || 'CHF', value: rund(gesamt), items: items }, ortVon(event), '');
});
