/**
 * Auswahl, die nur ein Teil ist: leerer Karton, Filter, Pumpe, Bezug … Reine Rechnung, kein Netz (Test: nur_zubehoer_test.mjs).
 *
 * Anlass (27.12.2026, GEMESSEN an 737 000 Ausführungen): Beim Katzennapf war der leere Karton für CHF 14.90 vorausgewählt, bei zehn Artikeln war das
 * Hauptprodukt ausverkauft und nur noch Pumpe, Kaminrohr oder Patrone kaufbar («Heissluftfritteuse» für CHF 15.90). Der Shop springt beim
 * Ausverkauf auf die nächste kaufbare Ausführung, also auf das Zubehör.
 */
/** Wort am Anfang («Nur Deckel», «Ersatzfilter») oder Ausführung, die nach einem Teil heisst. */
const TEIL_ANFANG = /^(?:nur|only|ersatz|spare|replacement|extra|zusätzliche[rs]?|akku|batterien?|battery|netzteil|ladegerät|charger|kabel|cable)(?![\p{L}])|^ersatz/iu; // «Schwarz Akku» ist ein Gerät mit Akku, «Akku» allein ein Teil
const TEIL_WORT = /(?:^|[\s,/·-])(?:leer(?:er|e|es)? karton|karton|verpackung|colou?r ?box|packaging|farbkarton|geschenkbox|filter(?:kartusche|schwamm|patrone|baumwolle)?n?|ersatz\p{L}*|pumpe|düsen?|deckel|lid|bezug|kissenbezug|überzug|schutzhülle|hülle|cover|aufbewahrungstasche|tragetasche|beutel|ladekabel|adapter|fernbedienung|patronen?|papier|kaminrohr|rohre?|schlauch|halterung|bürstenk[oö]pfe?|schleifk[oö]pfe?|klingen?|nadeln?|schrauben|griff|accessor\p{L}*|pump|nozzle|refill|zubehör(?:set)?)(?: \d+)?(?: \(?\d*x?\)?)?(?:$|[\s,/·-](?:\d+ ?(?:stück|stk\.?|er|x|m|cm|ml|mah)?|schwarz|weiss|grau|blau|rot|grün|rosa|gelb|beige|braun|silber|gold|usb|eu)$)/iu;
/** Gegenbeispiele: «mit Deckel», «ohne Netzteil», «Set + Tasche» sind das Hauptprodukt. */
const HAUPT = /(?:^|[\s,/·+-])(?:mit|with|und|and|inkl\.?|ohne|without|plus)(?![\p{L}])|\+|\bset\b|\bbox\s*\d+\s*(?:stück|teile)/iu;
export const istTeil = (name) => { const n = String(name || '').trim(); return TEIL_ANFANG.test(n) || (TEIL_WORT.test(n) && !HAUPT.test(n)); };

const mitte = (L) => { const s = [...L].sort((a, b) => a - b); return s.length ? s[Math.floor((s.length - 1) / 2)] : 0; };
/**
 * variants: [{title, price, availableForSale, position, gramm?}]
 * → null oder {art:'hauptware-weg', …}: kaufbar ist nur noch Zubehör · {art:'teil-zuerst', …}: vorausgewählt ist ein Teil, das Hauptprodukt gibt es daneben.
 */
export function urteilTeile(variants) {
  const V = [...(variants || [])].map((v) => ({ ...v, preis: Number(v.price), gramm: Number(v.gramm || 0) })).sort((a, b) => a.position - b.position);
  const K = V.filter((v) => v.availableForSale), A = V.filter((v) => !v.availableForSale);
  if (!K.length || V.some((v) => !(v.preis > 0))) return null;
  const haupt = A.filter((v) => !istTeil(v.title));
  if (K.every((v) => istTeil(v.title)) && Math.max(...K.map((v) => v.preis)) <= 0.5 * mitte(haupt.map((v) => v.preis))) {
    return { art: 'hauptware-weg', kaufbar: K.map((v) => `${v.title} ${v.price}`), weg: haupt.map((v) => `${v.title} ${v.price}`) };
  }
  const erst = K[0], menge = /\d ?(?:stück|stk|er|x|paar|pack|farben|yard|teil)|\b(?:set|pack(?:ung)?|mit)\b/iu, rest = K.slice(1).filter((v) => !istTeil(v.title) && !menge.test(v.title));
  if (!rest.length) return null;
  const preis = mitte(rest.map((v) => v.preis)), schwer = mitte(rest.map((v) => v.gramm).filter((g) => g > 0));
  if (erst.preis > 0.75 * preis) return null;
  const leicht = erst.gramm > 0 && schwer > 0 && erst.gramm <= 0.3 * schwer && !/\d/.test(erst.title) && !/klein|mini|einzeln|vorder|(?:^|[ /,])(?:xx?s|s|m|l|xx?l)$/iu.test(erst.title);
  return istTeil(erst.title) || leicht ? { art: 'teil-zuerst', erst: `${erst.title} ${erst.price}`, daneben: rest.slice(0, 3).map((v) => `${v.title} ${v.price}`) } : null;
}
