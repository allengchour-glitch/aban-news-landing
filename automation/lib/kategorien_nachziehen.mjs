/**
 * Fehlende Kategorie-Tags (sort-…) für neue Artikel. Rein, ohne Netz: die Regeln kommen von aussen (KATEGORIEN, gehoertIn).
 * Nur Zugänge: Entfernen ist Handarbeit, weil eine Umbenennung sonst Artikel aus passenden Kategorien wirft (27.12.2026: 2 950 Vorschläge, ein Teil falsch).
 */
const KEIN_KLEID = /nachthemd|bademantel|(?<!volant)(?<!falten)(?<!tüll)(?<!plissee-)rock(?!teil)|kleidungs|bekleid|verkleid|kleiderb|kleiders/i;

/** true = die Regel trifft zwar, der Name spricht aber dagegen */
export function fremd(tag, titel) {
  const t = String(titel || '');
  if (/^sort-damen-roecke/.test(tag)) return /kleid/i.test(t);
  if (/^sort-damen-kleider/.test(tag)) return !/kleid|robe|abaya|dirndl/i.test(t) || KEIN_KLEID.test(t);
  if (tag === 'sort-schmuck') return /kleid|hemd|schleife|tasche/i.test(t);
  return false;
}

/** [{id, handle, title, plus:[…]}] für alle Artikel, denen Tags fehlen */
export function plusTags(produkte, kategorien, gehoertIn) {
  const aus = [];
  for (const p of produkte) {
    const plus = [];
    for (const k of kategorien) {
      if (!k.tag || p.tags.includes(k.tag) || plus.includes(k.tag) || fremd(k.tag, p.title)) continue;
      if (gehoertIn(k, p)) plus.push(k.tag);
    }
    if (plus.length) aus.push({ id: p.id, handle: p.handle, title: p.title, plus });
  }
  return aus;
}
