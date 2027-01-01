/**
 * Regeln der Korrekturrunde vom 1.1.2027 — reine Rechnung, ohne Netz, damit sie testbar ist.
 *
 * WARUM: Am 1.1. gemessen (dropship/verkaufshebel-0101/README.md): Das beworbene Fitness-Armband
 * heisst im Shop «Wasserdichtes Fitnessarmband …» und nennt «wasserdicht» auch im Text, obwohl der
 * Lieferant keinen Prüfwert (IP-Klasse) liefert — dieselbe Wortsperre steht längst in
 * automation/lib/fakten_block.mjs (VERBOTEN). Und der Rizinusöl-Ratgeber schreibt «Das Öl ist nicht
 * im Lieferumfang», verlinkt aber kein einziges Öl.
 */

/** Wörter, die ohne Prüfwert nichts auf der Seite zu suchen haben. */
export const NASS = /wasserdicht\w*|wasserfest\w*|waterproof|IP6[0-9]|IPX[0-9]/gi;

/**
 * Findet die Sätze, in denen eine unbelegte Dichtheits-Angabe steht.
 * Gibt Sätze zurück, nicht Treffer: Ein Wort kann man nicht ersatzlos streichen, ohne den Satz
 * zu lesen — das ist die Lehre «bei Massenersetzungen den Diff lesen, nicht die Zahl».
 */
export function nasseSaetze(html = '') {
  const text = String(html).replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ');
  const saetze = text.split(/(?<=[.!?:;])\s+|(?=<)/);
  return saetze.map(s => s.trim()).filter(s => s && new RegExp(NASS.source, 'i').test(s));
}

/** Ist in Titel, Text oder SEO noch eine unbelegte Dichtheits-Angabe? */
export function nochNass(felder = {}) {
  const r = new RegExp(NASS.source, 'i');
  return Object.entries(felder).filter(([, v]) => v && r.test(String(v))).map(([k]) => k);
}

/**
 * Wendet die geplanten Ersetzungen an. Jede muss genau einmal greifen, sonst ist der Plan veraltet
 * und der Lauf hält an — ein stiller Fehlschlag sähe aus wie «nichts zu tun».
 * @returns {{text:string, fehler:string[]}}
 */
export function ersetzen(html, liste = []) {
  let text = String(html); const fehler = [];
  for (const { alt, neu } of liste) {
    const teile = text.split(alt);
    if (teile.length === 1) { fehler.push(`nicht gefunden: «${alt}»`); continue; }
    if (teile.length > 2) { fehler.push(`${teile.length - 1}× gefunden (erwartet 1×): «${alt}»`); continue; }
    text = teile.join(neu);
  }
  return { text, fehler };
}

/**
 * Setzt den Hinweisblock in den Artikel — idempotent über den Marker, damit ein zweiter Lauf
 * nichts doppelt.
 * @returns {{text:string, wo:string}}
 */
export function hinweisEinsetzen(html, { marker, block, nach }) {
  const text = String(html);
  const voll = `<!-- ${marker} -->\n${block}`;
  // Auf den ganzen Kommentar prüfen, nicht auf das blosse Wort: ein kurzer Marker käme sonst
  // zufällig im Fliesstext vor und der Block würde nie gesetzt.
  if (text.includes(`<!-- ${marker} -->`)) return { text, wo: 'schon da' };
  if (nach) {
    const i = text.indexOf(nach);
    if (i >= 0) {
      const ende = text.indexOf('</p>', i);
      if (ende >= 0) return { text: text.slice(0, ende + 4) + '\n' + voll + text.slice(ende + 4), wo: `nach «${nach}»` };
    }
  }
  return { text: text + '\n' + voll, wo: 'am Ende (Ankertext nicht gefunden)' };
}
