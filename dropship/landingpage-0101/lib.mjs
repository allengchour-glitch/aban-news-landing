/**
 * Reine Regeln für «Google kann die Produktseite nicht laden» (landing_page_error).
 * Keine Netzaufrufe, darum testbar.
 */

/** Shopify verlangt eine volle Kennung; die Zielliste führt nackte Zahlen. */
export function kennung(z) {
  const t = String(z ?? '').trim();
  if (!t) throw new Error('leere Kennung in der Zielliste');
  if (t.startsWith('gid://shopify/Product/')) return t;
  if (/^\d+$/.test(t)) return `gid://shopify/Product/${t}`;
  throw new Error(`Kennung nicht lesbar: ${t}`);
}

/**
 * Urteil zu einem Produkt. Eine Sperre ist RICHTIG, wenn das Produkt gar nicht
 * mehr verkauft wird — dann räumt Google von selbst auf. Sie ist ein BEFUND,
 * wenn das Produkt aktiv und im Shop veröffentlicht ist: dann fehlt Umsatz.
 */
export function urteil(p, http) {
  if (!p) return { art: 'geloescht', text: 'Produkt gibt es nicht mehr — Sperre ist richtig' };
  if (p.status !== 'ACTIVE') return { art: 'nicht-aktiv', text: `Status ${p.status} — Sperre ist richtig` };
  if (!p.onlineStoreUrl) return { art: 'nicht-veroeffentlicht', text: 'nicht im Onlineshop veröffentlicht — Sperre ist richtig' };
  const v = p.variants?.nodes || [];
  if (v.length && !v.some((x) => x.availableForSale)) {
    return { art: 'ausverkauft', text: 'aktiv, aber keine Ausführung kaufbar' };
  }
  // 429 ist die Drosselung des Shops gegen unseren Messabruf, kein Fehler der Seite:
  // Google bekommt sie nicht. Darum zählt sie hier nicht als Seitenfehler.
  if (http && http >= 400 && http !== 429) return { art: 'seite-fehler', text: `Seite antwortet HTTP ${http}` };
  if (http === 200) return { art: 'befund', text: 'aktiv, kaufbar, Seite lädt — Sperre kostet Umsatz' };
  return { art: 'befund', text: 'aktiv und kaufbar — Sperre kostet Umsatz' };
}

/** Zählt die Urteilsarten für den Bericht. */
export function zaehlen(zeilen = []) {
  const z = new Map();
  for (const r of zeilen) z.set(r.art, (z.get(r.art) || 0) + 1);
  return [...z.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}
