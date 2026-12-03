// variantenmedien.mjs — Variantenbilder auf VORHANDENE Galerie-Medien legen statt Kopien anzulegen (Landeseiten-QA B24, 03.12.2026).
//
// BEFUND: `variantenBilder()` in cj_category_fill.mjs und der Nachtrag cj_variantenbild.mjs riefen `productCreateMedia` mit derselben CJ-URL auf, die schon als Galerie-Bild
// hochgeladen war. Shopify legt jedes Mal ein neues Medium an (Dateiname `<original>_<uuid>.jpg`), die Variante zeigt auf die Kopie, das Original hängt an keiner Variante und
// bleibt als zusätzlicher, identischer Slide stehen (gemessen: byte-gleiche Dateien, Pixeldifferenz 0). Stichprobe 03.12.: 15 von 20 neuesten aktiven cj-real-Produkten tragen solche Kopien.
// Eine Variante darf auf ein vorhandenes Medium zeigen (`mediaId` ist die ID des Mediums, nicht der Datei) — die Farbwahl-Vorschau und der Google-Feed (`image_link` je Variante) bleiben gleich.
//
// Rein, ohne Netz. Gibt für jede Variantenbild-URL zurück, ob ein Galerie-Medium dieselbe Datei trägt (dann dessen ID) oder ob ein neues angelegt werden muss.

// Kürzere Dateinamen gelten nicht als Beleg für «dasselbe Bild» (CJ vergibt UUID-Namen; ein Name wie `1.jpg` kann bei zwei Bildern vorkommen).
const MIN_NAME = 16;

/** URL → Vergleichsschlüssel: ohne Query, https, klein. */
export const schluessel = (u) => String(u || '').split('?')[0].trim().replace(/^http:/i, 'https:').toLowerCase();

/** Dateiname einer URL (letztes Pfadsegment, ohne Query, klein). */
export const dateiname = (u) => {
  const s = schluessel(u);
  return s.slice(s.lastIndexOf('/') + 1);
};

/**
 * Karte für den Abgleich.
 *  - `nachUrl`: beim ANLEGEN bekannte Zuordnung URL → Medien-ID (genau die URL-Zeichenkette, die an productCreateMedia ging);
 *  - `nachBild`: bereits vorhandene Medien aus der API ([{id, url}] mit `image.url` = CDN-Adresse), Abgleich über den Dateinamen.
 * Ein Dateiname, der in der Galerie mehrfach vorkommt, wird NICHT wiederverwendet (mehrdeutig → lieber neu anlegen).
 */
export function karte({ nachUrl = {}, nachBild = [] } = {}) {
  const url = new Map();
  for (const [u, id] of Object.entries(nachUrl || {})) if (u && id) url.set(schluessel(u), id);
  const dateien = new Map();
  const doppelt = new Set();
  for (const m of nachBild || []) {
    if (!m || !m.id || !m.url) continue;
    const d = dateiname(m.url);
    if (d.length < MIN_NAME) continue;   // «1.jpg», «main.jpg»: Namen, die bei verschiedenen Bildern vorkommen — nie darüber zuordnen
    if (dateien.has(d) && dateien.get(d) !== m.id) doppelt.add(d);
    dateien.set(d, m.id);
  }
  for (const d of doppelt) dateien.delete(d);
  return { url, dateien };
}

/** Zerlegt die Variantenbild-URLs in {vorhanden: {url → mediaId}, neu: [url]} (Reihenfolge der neuen bleibt). */
export function planen(urls, k) {
  const vorhanden = {};
  const neu = [];
  for (const u of urls) {
    const id = k.url.get(schluessel(u)) || k.dateien.get(dateiname(u));
    if (id) vorhanden[u] = id;
    else neu.push(u);
  }
  return { vorhanden, neu };
}

/**
 * Variantenbilder anhängen — mit Wiederverwendung. `abfrage(query, variablen)` ist ein Einzeiler um den jeweiligen sgql
 * (Importer: `(q,v)=>sgql(st,q,v)`). `galerie` = {URL → Medien-ID} der beim Anlegen bekannten Galerie-Bilder (kann leer sein).
 * Fehlt die Zuordnung, wirkt es wie bisher (neues Medium); eine abweichende Medienzahl hängt nichts Neues an (die Zuordnung lebt von der Reihenfolge),
 * die schon vorhandenen Medien werden trotzdem zugeordnet. Gibt die Zahl der Varianten mit Bild zurück.
 */
export async function variantenBilderAnhaengen(abfrage, pid, bilder, galerie = {}, { aufVorhandenes } = {}) {
  if (!bilder || !Object.keys(bilder).length) return 0;
  const q = await abfrage(`query($id:ID!){product(id:$id){variants(first:100){nodes{id sku}}}}`, { id: pid });
  const vs = (q.data?.product?.variants?.nodes || []).filter((v) => bilder[v.sku]);
  if (!vs.length) return 0;
  // Dieselbe URL kann zu mehreren Varianten gehören (Farbe × Grösse) — dann EIN Medium, mehrfach angehängt.
  const urls = [...new Set(vs.map((v) => bilder[v.sku]))];
  let plan = { vorhanden: {}, neu: urls };
  try { plan = planen(urls, karte({ nachUrl: galerie })); } catch { plan = { vorhanden: {}, neu: urls }; }
  const zu = { ...plan.vorhanden };
  if (Object.keys(plan.vorhanden).length && aufVorhandenes) aufVorhandenes(Object.keys(plan.vorhanden).length);
  if (plan.neu.length) {
    const cm = await abfrage(`mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$m){media{id} mediaUserErrors{message}}}`,
      { id: pid, m: plan.neu.map((u) => ({ originalSource: u, mediaContentType: 'IMAGE' })) });
    const neu = cm.data?.productCreateMedia?.media || [];
    if (neu.length === plan.neu.length) plan.neu.forEach((u, i) => { zu[u] = neu[i].id; });   // bei Lücke lieber nichts Neues anhängen
  }
  const ein = vs.filter((v) => zu[bilder[v.sku]]).map((v) => ({ id: v.id, mediaId: zu[bilder[v.sku]] }));
  if (!ein.length) return 0;
  let n = 0;
  for (let i = 0; i < ein.length; i += 25) {
    const teil = ein.slice(i, i + 25);
    const r = await abfrage(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}`, { p: pid, v: teil });
    const e = r.data?.productVariantsBulkUpdate?.userErrors || [];
    if (e.length) { console.log('  ⚠️ Variantenbild:', JSON.stringify(e[0]).slice(0, 90)); break; }
    n += teil.length;
  }
  return n;
}
