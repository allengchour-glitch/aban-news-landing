/** Reine Regeln für den Overlay-Leser. Keine Netzaufrufe, darum testbar. */

/**
 * Eine nackte Zahl ist für Shopify keine Kennung (Invalid global id, Lauf 53179165423).
 * Die Merchant-Angebots-ID ist bei LuxeStyle meist die Varianten-ID, kann aber auch eine
 * Produkt-ID sein: beide Formen zurückgeben, Variante zuerst.
 */
export function kennungen(z) {
  const t = String(z ?? '').trim();
  if (!t) throw new Error('leere Kennung in der Zielliste');
  if (t.startsWith('gid://shopify/')) return [t];
  if (/^\d+$/.test(t)) return [`gid://shopify/ProductVariant/${t}`, `gid://shopify/Product/${t}`];
  throw new Error(`Kennung nicht lesbar: ${t}`);
}
