// eine_ausfuehrung.mjs — CJ führt nur EINE Ausführung: ihr Bild wird Hauptbild, ihre Farbe steht in den Produktdetails (29.12.2026).
// Anlass: Von 66 nachgemessenen Artikeln ohne Auswahl zeigten 25 vorne eine Farbe, die niemand liefert (Handtuchhalter schwarz statt gold,
// Rucksack beige statt schwarz). Die Bilder kamen in der Reihenfolge des Lieferanten, das Bild der einzigen Ausführung lag an Stelle 3 bis 16.
// Bestand: automation/geliefert.py. Test: automation/lib/eine_ausfuehrung_test.mjs
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i;
export const bildStamm = u => { const n = String(u || '').split('?')[0].split('/').pop().replace(/\.[^.]*$/, ''); const m = n.match(UUID); return (m ? m[0] : n).toLowerCase(); };

// Bilder in neuer Reihenfolge; unverändert bei keiner oder mehreren Ausführungen oder ohne Bild an der Ausführung.
export function ausfuehrungZuerst(imgs, variants, max = 20) {
  const b = (variants || []).length === 1 ? String(variants[0].variantImage || '').trim() : '';
  if (!/^https/.test(b)) return imgs;
  const i = imgs.findIndex(u => bildStamm(u) === bildStamm(b));
  if (i === 0) return imgs;
  return (i > 0 ? [imgs[i], ...imgs.slice(0, i), ...imgs.slice(i + 1)] : [b, ...imgs]).slice(0, max);
}

const FARBE = { black: 'Schwarz', white: 'Weiss', red: 'Rot', blue: 'Blau', green: 'Grün', yellow: 'Gelb', pink: 'Rosa', purple: 'Violett', violet: 'Violett', grey: 'Grau', gray: 'Grau', brown: 'Braun', beige: 'Beige',
  gold: 'Gold', golden: 'Gold', silver: 'Silber', orange: 'Orange', khaki: 'Khaki', 'rose gold': 'Roségold', 'navy blue': 'Marineblau', navy: 'Marineblau', 'sky blue': 'Himmelblau', 'army green': 'Armeegrün', 'creamy white': 'Cremeweiss', 'wood color': 'Holz natur' };
const NEBEN = /^(?:(?:eu|us|uk|au)(?:\s*plug)?|usb|usb\s*charging|one\s*size|free\s*size|s|m|l|xl|\d+\s*(?:cm|mm|ml|l|pcs?)|\d+(?:x\d+)+\s*(?:cm|mm)?)$/i;
// «Black-EU» → «Schwarz», «Dark brown» → «Dunkelbraun», «Style 1» oder «Photo Color» → '' (nur ganz sichere Farbnamen).
export function gelieferteFarbe(variants) {
  if ((variants || []).length !== 1) return '';
  const T = String(variants[0].variantKey || '').trim().toLowerCase().split('-').map(x => x.trim()).filter(x => x && !NEBEN.test(x));
  if (T.length !== 1) return '';
  if (FARBE[T[0]]) return FARBE[T[0]];
  const m = T[0].match(/^(dark|light)\s*(black|red|blue|green|yellow|pink|purple|grey|gray|brown)$/);
  return m && m[2] !== 'black' ? (m[1] === 'dark' ? 'Dunkel' : 'Hell') + FARBE[m[2]].toLowerCase() : '';
}
// Zeile «Farbe» als erste in den Block «Produktdetails» setzen; ohne Block oder mit vorhandener Farbzeile unverändert.
export const mitFarbe = (block, farbe) => !farbe || !/<ul>/.test(block || '') || /<strong>Farbe:/.test(block) ? block : block.replace('<ul>', `<ul><li><strong>Farbe:</strong> ${farbe}</li>`);
// Zeile für dropship/_geliefert.tsv (gleiches Format wie automation/geliefert.py), damit der Bestandslauf nicht noch einmal fragt.
export const geliefertZeile = (gid, variants, datum = new Date().toISOString().slice(0, 10)) => (variants || []).length !== 1 ? '' :
  [String(gid).split('/').pop(), String(variants[0].variantKey || '').replace(/\s+/g, ' ').trim(), bildStamm(variants[0].variantImage), /^https/.test(variants[0].variantImage || '') ? '1' : '0', datum].join('\t') + '\n';
