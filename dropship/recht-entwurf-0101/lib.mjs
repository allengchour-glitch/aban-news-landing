/**
 * Reine Regeln: Produkt wegen eines Rechtsrisikos auf ENTWURF stellen.
 * Keine Netzaufrufe, darum testbar. Gelöscht wird nie — der Schritt ist umkehrbar.
 */

/** Was zu tun ist. Wirft, wenn der Plan nicht mehr zum Shop passt. */
export function zug(p, tag) {
  if (!p) throw new Error('Produkt nicht gefunden');
  if (!tag) throw new Error('Plan nennt keinen Arbeits-Tag');
  const tags = p.tags || [];
  if (p.status === 'DRAFT') return null;                 // schon erledigt
  if (p.status !== 'ACTIVE') throw new Error(`unerwarteter Status ${p.status}`);
  return { status: 'DRAFT', tags: tags.includes(tag) ? tags : [...tags, tag] };
}

/** Prüft nach dem Schreiben. */
export function nachPruefen(p, tag) {
  if (!p) return 'Produkt nach dem Schreiben nicht lesbar';
  if (p.status !== 'DRAFT') return `Status ist ${p.status}, nicht DRAFT`;
  if (!(p.tags || []).includes(tag)) return 'Arbeits-Tag fehlt';
  return null;
}

/** Rücknahme: Status und Tags von vorher. Der Arbeits-Tag fällt weg. */
export function zugZurueck(p, vorher, tag) {
  if (!vorher) throw new Error('keine Sicherung');
  if (p?.status === vorher.status && !(p.tags || []).includes(tag)) return null;
  return { status: vorher.status, tags: (vorher.tags || []).filter((t) => t !== tag) };
}
