/** Reine Regeln: ordnet einen Codex-Befund nach dem echten Produktstand ein. Kein Netz, keine Dateien. */

/** Entfernt HTML-Tags und macht Leerraum einheitlich. */
export function textAus(html = '') {
  return String(html ?? '')
    .replace(/<[^>]*>/g, ' ')
    .replace(/&nbsp;/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/** Wörter, die im Text ein nicht belegtes Wirkungsversprechen anzeigen. */
export const WIRKUNG = /(heilung|heilt|lindert|linderung|schmerzlinder\w*|therapie|therapeutisch|medizinisch|blutdruck|akne|entzündung\w*|antibakteriell|desinfizier\w*|kollagenbildung|durchblutung\w*|allergi\w*|abnehmen|fettverbrenn\w*|straff\w*)/i;

/**
 * Urteil je Produkt:
 *  - schon-entwurf      → nichts zu tun, steht nicht im Verkauf
 *  - text-entschaerfen  → das Versprechen steht IM TEXT und lässt sich dort streichen
 *  - bild-pruefen       → der Befund betrifft ein Bild; es bleiben genug andere Bilder
 *  - produkt-klaeren    → Befund am Produkt selbst, oder es bliebe kein Bild übrig
 *  - unklar             → nichts davon trifft zu
 */
export function einordnen(produkt = {}, meldungen = [], bilder = []) {
  const arten = new Set(meldungen.map((m) => m.art));
  const text = textAus(produkt.descriptionHtml);

  if (produkt.status !== 'ACTIVE') return { urteil: 'schon-entwurf', grund: `Status ${produkt.status}` };

  // Funk und Stromimpulse am Auge sind Eigenschaften des Produkts, nicht des Textes.
  if (arten.has('funk')) return { urteil: 'produkt-klaeren', grund: 'Funkfrequenz ohne Schweizer Zulassung belegt' };

  const treffer = text.match(WIRKUNG);
  if (arten.has('gesundheit') && treffer) {
    return { urteil: 'text-entschaerfen', grund: `Wirkungswort im Text: ${treffer[0]}` };
  }

  if (arten.has('gesundheit') || arten.has('fremdes-bild')) {
    if (bilder.length <= 1) return { urteil: 'produkt-klaeren', grund: `nur ${bilder.length} Bild(er) — Lösen liesse nichts übrig` };
    return { urteil: 'bild-pruefen', grund: `${bilder.length} Bilder vorhanden` };
  }

  if (arten.has('stecker')) {
    const hatWahl = (produkt.options || []).some((o) => /stecker|plug|norm|ausführung|version/i.test(String(o.name)));
    return hatWahl
      ? { urteil: 'unklar', grund: 'Auswahl nennt die Steckerart bereits' }
      : { urteil: 'produkt-klaeren', grund: 'keine Steckerauswahl, Schweizer Ausführung nicht belegt' };
  }

  return { urteil: 'unklar', grund: 'keine Regel trifft zu' };
}
