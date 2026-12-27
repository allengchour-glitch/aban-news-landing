/**
 * Fehlende Kategorie-Tags (sort-…) für neue Artikel. Rein, ohne Netz: die Regeln kommen von aussen (KATEGORIEN, gehoertIn).
 * Nur Zugänge: Entfernen ist Handarbeit, weil eine Umbenennung sonst Artikel aus passenden Kategorien wirft (27.12.2026: 2 950 Vorschläge, ein Teil falsch).
 */
const KEIN_KLEID = /nachthemd|bademantel|(?<!volant)(?<!falten)(?<!tüll)(?<!plissee-)rock(?!teil)|kleidungs|bekleid|verkleid|kleiderb|kleiders/i;

/** Bereiche (Beauty, Wohnen, Tiere …): Stichproben vom 27.12.2026, wo die Regel trifft, der Name aber etwas anderes sagt */
const GEGEN = {
  'sort-gesichtscreme-serum': /gesichtsschild|stab\b|gerät|roller|bürste/i, 'sort-gesichtscremes-lotionen': /gesichtsschild|stab\b|gerät|roller|bürste/i,
  'sort-make-up-sets': /gerät|radiofrequenz|massage/i, 'sort-deko-objekte-accessoires': /wickel|fussst/i, 'sort-tier-kauspielzeug': /bett|kissen|decke|matte/i,
  'sort-puzzles-3d-holz': /klemmbau|baustein/i, 'sort-puzzles-holz': /klemmbau/i, 'sort-tastaturen': /halterung|reinig|abdeckung|ablage/i, 'sort-tastaturen-kabellos': /halterung|reinig|abdeckung|ablage/i,
  'sort-nagellack-gel-lack': /lampe|schüttel|trocknung|entferner/i, 'sort-tier-geschirre': /jacke|mantel|weste\b.*kühl/i, 'sort-baby-zubehoer-geschenke': /anzug|babydoll|strampler|\bbody|kleid|hose/i,
  'sort-smartwatches': /armband für|uhrenarmband|schutzfolie|ladekabel|ladestation|hülle/i, 'sort-beamer-heimprojektoren': /leinwand|halter|stativ|sternen/i,
  // 27.12.2026 nachmittags: «Schminkkoffer» ist kein Reisegepäck, «Reisextrakt» keine Reise
  'sort-sub-reise': /schmink|make-?up-?(?:koffer|set)|reisextrakt|kettens/i, 'sort-westen-gilets': /^t-shirt|aufgedruckt/i, 'sort-armaturen': /matte/i,
  'sort-handtaschen-umhaengetaschen': /werkzeug/i, 'sort-kinder-baby': /drohne/i, 'tassen-becher': /badespiel/i,
};
const MUSS = { 'sort-velotaschen-rucksaecke': /velo|fahrrad|lenker|rahmen|sattel|bike|gepäckträger/i };

/** true = die Regel trifft zwar, der Name spricht aber dagegen */
export function fremd(tag, titel) {
  const t = String(titel || '');
  if (GEGEN[tag]?.test(t) || (MUSS[tag] && !MUSS[tag].test(t))) return true;
  if (/^sort-damen-roecke/.test(tag)) return /kleid/i.test(t);
  // «Kleid mit Stufenrock» ist ein Kleid: nur der Teil vor «mit» sagt, was es ist (27.12.2026)
  if (/^sort-damen-kleider/.test(tag)) return !/kleid|robe|abaya|dirndl/i.test(t) || KEIN_KLEID.test(t.split(/\s+mit\s+/i)[0]);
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
