/**
 * Reine Regeln für die Bild- und Textkorrektur vom 1.1.2027. Kein Netz, keine Seiteneffekte.
 * Die Bildnummern sind 1-basiert und zählen die Medien in der Reihenfolge, in der Shopify sie
 * ausliefert — genau so, wie die Kontaktbögen beim Ansehen nummeriert waren.
 */
import { textAus, WIRKUNG } from '../codex-befunde-0101/lib.mjs';

export { textAus, WIRKUNG };

/** Bildnummern auf Medien abbilden. Wirft, sobald eine Nummer nicht existiert (fail closed). */
export function auswahl(medien = [], weg = []) {
  const aus = [];
  for (const n of weg) {
    if (!Number.isInteger(n) || n < 1 || n > medien.length) {
      throw new Error(`Bild ${n} gibt es nicht — das Produkt hat ${medien.length} Bilder`);
    }
    const m = medien[n - 1];
    if (aus.some((x) => x.id === m.id)) throw new Error(`Bild ${n} doppelt im Plan`);
    aus.push({ nummer: n, id: m.id, url: m?.image?.url || '' });
  }
  return aus;
}

/** Wie viele Bilder nach dem Lösen übrig blieben — und ob das dem Plan entspricht. */
export function restPruefen(medien = [], weg = [], bleiben = 0) {
  const rest = medien.length - weg.length;
  if (rest < 1) return { ok: false, rest, grund: 'es bliebe kein Bild übrig' };
  if (rest !== bleiben) return { ok: false, rest, grund: `es blieben ${rest} Bilder, der Plan sagt ${bleiben}` };
  return { ok: true, rest, grund: '' };
}

/** Sätze eines Textes, die ein Wirkungs- oder Heilwort enthalten. */
export function wirkungsSaetze(html = '') {
  return textAus(html)
    .split(/(?<=[.!?;])\s+/)
    .map((s) => s.trim())
    .filter((s) => s && WIRKUNG.test(s));
}

/** Textersetzungen anwenden. Ein Paar, dessen «alt» fehlt, ist ein veralteter Plan. */
export function ersetzen(html = '', paare = []) {
  let text = String(html ?? '');
  const fehler = [];
  for (const [alt, neu] of paare) {
    if (!text.includes(alt)) { fehler.push(alt); continue; }
    text = text.split(alt).join(neu);
  }
  return { text, fehler };
}

/** Nach dem Schreiben: steht im Text noch ein Wirkungswort? */
export function nochWirkung(html = '') {
  const t = textAus(html);
  const m = t.match(WIRKUNG);
  return m ? m[0] : '';
}

/**
 * Ist dieser Bildplan schon ausgeführt? Zwei Bedingungen müssen BEIDE gelten:
 * die Bilderzahl stimmt, und keines der gesicherten, gelösten Bilder hängt noch am
 * Produkt. Die Zahl allein genügt nicht — ein anderer Lauf kann andere Bilder
 * entfernt haben. Ohne Sicherung ist nichts belegt, also false.
 */
export function schonErledigt(medien = [], bleiben = 0, geloest = []) {
  if (!Array.isArray(geloest) || geloest.length === 0) return false;
  if (medien.length !== bleiben) return false;
  if (medien.length < 1) return false;   // ohne Bild ist ein Produkt nie in Ordnung
  const ids = new Set(medien.map((m) => m?.id));
  return geloest.every((x) => !ids.has(x?.id));
}
