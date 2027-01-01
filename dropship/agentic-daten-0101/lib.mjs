/**
 * Reine Regeln für die Datenqualität der Produkte, die wirklich verkaufen.
 * Keine Netzaufrufe, darum testbar.
 *
 * ChatGPT/Agentic und Google Shopping lesen dieselben Felder. Fehlt eines,
 * erscheint das Produkt schlechter oder gar nicht — unabhängig vom Preis.
 */

/** Zählt die verkauften Stück je Produkt aus den Bestellzeilen. */
export function verkaufsZahl(bestellungen = []) {
  const z = new Map();
  for (const b of bestellungen) {
    for (const l of b?.lineItems?.nodes || []) {
      const id = l?.product?.id;
      if (!id) continue;                       // gelöschtes Produkt: nicht zählbar
      const n = Number(l.quantity) || 0;
      z.set(id, (z.get(id) || 0) + n);
    }
  }
  return z;
}

/** Die Produkte mit den meisten verkauften Stück, grösste zuerst. */
export function topListe(zahl, grenze = 40) {
  return [...zahl.entries()]
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
    .slice(0, Math.max(0, grenze))
    .map(([id, stueck]) => ({ id, stueck }));
}

const leer = (s) => !String(s ?? '').trim();

/**
 * Was dem Produkt für Agentic und Google fehlt. Gibt eine Liste von Kurzwörtern.
 * Nur Fehlendes wird gemeldet — nie geraten, was richtig wäre.
 */
export function luecken(p) {
  const f = [];
  if (!p) return ['produkt-fehlt'];
  if (leer(p.vendor) || String(p.vendor).trim().toLowerCase() === 'luxestyle') f.push('marke');
  if (leer(p.productType)) f.push('art');
  if (leer(p.category?.name)) f.push('google-kategorie');
  if (leer(p.descriptionHtml) || String(p.descriptionHtml).replace(/<[^>]*>/g, '').trim().length < 200) f.push('text-zu-kurz');
  if (leer(p.seo?.description)) f.push('seo-text');
  const v = p.variants?.nodes || [];
  if (v.length === 0) f.push('keine-ausfuehrung');
  if (v.length && v.every((x) => leer(x.barcode))) f.push('gtin');
  if (v.some((x) => leer(x.sku))) f.push('sku');
  if (v.length && v.every((x) => !Number(x.inventoryItem?.measurement?.weight?.value))) f.push('gewicht');
  if (v.length && !v.some((x) => x.availableForSale)) f.push('nicht-kaufbar');
  if ((p.media?.nodes || []).length < 3) f.push('wenig-bilder');
  return f;
}

/** Zählt, wie oft jede Lücke vorkommt — für den Bericht. */
export function luckenZaehlen(zeilen = []) {
  const z = new Map();
  for (const r of zeilen) for (const f of r.luecken || []) z.set(f, (z.get(f) || 0) + 1);
  return [...z.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
}
