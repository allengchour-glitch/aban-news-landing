/**
 * Reine Regeln für das Vorziehen eines sauberen Hauptbilds. Keine Netzaufrufe,
 * darum testbar. Google nimmt als `image_link` das ERSTE Bild des Produkts;
 * trägt es Werbetext, sperrt Google das Angebot (image_unwanted_overlays).
 * Gelöscht wird nichts: Variantenbilder und Galerie bleiben vollständig.
 */

/** Liest die Kennungen der Bilder in ihrer jetzigen Reihenfolge. */
export function kennungen(medien = []) {
  return medien.map((m) => m?.id).filter((x) => typeof x === 'string' && x.length > 0);
}

/**
 * Prüft den Plan gegen den frisch gelesenen Stand und sagt, was zu tun ist.
 * Wirft, wenn der Plan nicht mehr passt — nie still weitermachen.
 */
export function zug(medien, neuesErstes, altesErstes) {
  const ids = kennungen(medien);
  if (ids.length < 2) throw new Error('Produkt hat weniger als zwei Bilder');
  if (!neuesErstes) throw new Error('Plan nennt kein neues erstes Bild');
  const ziel = ids.indexOf(neuesErstes);
  if (ziel < 0) throw new Error('Plan veraltet: das gewählte Bild hängt nicht mehr am Produkt');
  if (ziel === 0) return null; // schon erledigt
  // Das alte erste Bild muss noch da sein, sonst hat jemand anders schon umgeräumt.
  if (altesErstes && ids[0] !== altesErstes) {
    throw new Error('Plan veraltet: an Position 1 steht ein anderes Bild als geplant');
  }
  return { id: neuesErstes, newPosition: '0' };
}

/** Prüft nach dem Schreiben: steht das gewählte Bild vorn und ist kein Bild verloren? */
export function nachPruefen(medien, neuesErstes, anzahlVorher) {
  const ids = kennungen(medien);
  if (ids.length !== anzahlVorher) {
    return `Bildzahl hat sich geändert: ${anzahlVorher} vorher, ${ids.length} jetzt`;
  }
  if (ids[0] !== neuesErstes) return 'das gewählte Bild steht nicht an Position 1';
  return null;
}

/** Stellt die gesicherte Reihenfolge wieder her: jedes Bild an seinen alten Platz. */
export function zugZurueck(medien, reihenfolgeVorher = []) {
  const ids = new Set(kennungen(medien));
  const moves = reihenfolgeVorher
    .filter((id) => ids.has(id))
    .map((id, i) => ({ id, newPosition: String(i) }));
  if (moves.length === 0) throw new Error('Sicherung passt nicht mehr zum Produkt');
  return moves;
}
