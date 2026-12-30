// leder.mjs — Darf in den Produktdetails «Material: Leder» stehen? (30.12.2026)
// ANLASS: CJ führt «Leather» als Sammelwort, auch bei Kunstleder (Massagekissen «Material: PU leather», Feld ["Leather","Others"]). Im Bestand
// trugen 299 Artikel «Material: Leder», obwohl der eigene Text Kunstleder nennt (114) oder nirgends sonst von Leder spricht (185).
// «Leder» ist ein geschützter Begriff für tierisches Leder. Regel: Das Sammelfeld allein belegt nichts.
//   echt    = Tierart oder Lederart ist genannt (cowhide, first layer, 真皮 …)      → «Leder» bleibt
//   kunst   = PU, Kunst-, Mikrofaserleder genannt, keine Tierart                    → «PU-Leder» / «Kunstleder»
//   genannt = der Text sagt selbst «leather» ohne Zusatz                            → «Leder» bleibt (Angabe des Lieferanten)
//   null    = nur das Sammelfeld                                                    → «Leder» fällt weg
const ECHT = /\b(?:genuine|real|full[- ]?grain|top[- ]?grain|split)\s+(?:\w+\s+)?leather\b|\bcow\s?hide\b|\bcow\s?skin\b|\bcow\s+leather\b|\bcattle\s?hide\b|\bbovine\b|\bcalf\s?skin\b|\bsheep\s?skin\b|\blamb\s?skin\b|\bgoat\s?skin\b|\bpig\s?skin\b|\bhorse\s?hide\b|\bcrazy\s?horse\b|\bnubuck\b|\bfirst[- ]layer\b|\bhead layer\b|\btop[- ]layer\b|真皮|牛皮|羊皮|猪皮|马皮|头层|二层皮/i;
const PU = /\bPU\b|\bpolyurethane\b|PU皮/;
const KUNST = /\bfaux\b|\bimitation\b|\bsynthetic\s+leather\b|\bartificial\s+leather\b|\bvegan\s+leather\b|\bleatherette\b|\beco[- ]?leather\b|人造|仿皮|皮革面料/i;
const MIKRO = /\bmicro\s?fib(?:er|re)\s+leather\b|超纤/i;
const GENANNT = /\bleather\b/i;

/** @returns {{art:'echt'|'kunst'|'genannt'|null, wort:string}} wort = was in der Zeile stehen darf ('' = nichts) */
export function lederBeleg(text) {
  const t = String(text || '');
  if (ECHT.test(t)) return { art: 'echt', wort: 'Leder' };
  if (MIKRO.test(t)) return { art: 'kunst', wort: 'Mikrofaserleder' };
  if (PU.test(t)) return { art: 'kunst', wort: 'PU-Leder' };
  if (KUNST.test(t)) return { art: 'kunst', wort: 'Kunstleder' };
  if (GENANNT.test(t)) return { art: 'genannt', wort: 'Leder' };
  return { art: null, wort: '' };
}

/** Materialliste (deutsche Wörter) berichtigen: «Leder» nur mit Beleg. */
export function lederListe(mats, text) {
  if (!mats.includes('Leder')) return mats;
  const { wort } = lederBeleg(text);
  return [...new Set(mats.map(m => m === 'Leder' ? wort : m).filter(Boolean))];
}

// Kommandozeile für den Bestand: eine JSON-Zeile {"id","text"} je Artikel auf stdin → {"id","art","wort"}
if (process.argv[1] && process.argv[1].endsWith('leder.mjs') && process.argv.includes('--klassen')) {
  let s = ''; for await (const c of process.stdin) s += c;
  for (const z of s.split('\n').filter(Boolean)) { const { id, text } = JSON.parse(z); console.log(JSON.stringify({ id, ...lederBeleg(text) })); }
}
