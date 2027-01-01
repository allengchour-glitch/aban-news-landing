/** Prüfungen für die Bild- und Textkorrektur 1.1.2027. Ohne Netz. */
import { auswahl, restPruefen, wirkungsSaetze, ersetzen, nochWirkung, textAus, schonErledigt } from './lib.mjs';

let n = 0, schlecht = 0;
const ok = (b, was) => { n++; if (!b) { schlecht++; console.error(`✗ ${was}`); } };
const wirft = (f, teil, was) => { n++; try { f(); schlecht++; console.error(`✗ ${was} (warf nicht)`); }
  catch (e) { if (!String(e.message).includes(teil)) { schlecht++; console.error(`✗ ${was}: «${e.message}»`); } } };

const M = [{ id: 'a', image: { url: 'u1?x' } }, { id: 'b', image: { url: 'u2' } }, { id: 'c' }, { id: 'd' }];

// auswahl
ok(auswahl(M, [1]).length === 1, 'auswahl: eine Nummer');
ok(auswahl(M, [2, 4]).map((x) => x.id).join() === 'b,d', 'auswahl: Nummern sind 1-basiert');
ok(auswahl(M, [1])[0].url === 'u1?x', 'auswahl: URL mitgegeben');
ok(auswahl(M, [3])[0].url === '', 'auswahl: Bild ohne image-Feld gibt leere URL');
ok(auswahl(M, []).length === 0, 'auswahl: leere Liste');
wirft(() => auswahl(M, [0]), 'gibt es nicht', 'auswahl: Nummer 0 abgelehnt');
wirft(() => auswahl(M, [5]), 'gibt es nicht', 'auswahl: Nummer über der Bilderzahl abgelehnt');
wirft(() => auswahl(M, [-1]), 'gibt es nicht', 'auswahl: negative Nummer abgelehnt');
wirft(() => auswahl(M, [1.5]), 'gibt es nicht', 'auswahl: Bruchzahl abgelehnt');
wirft(() => auswahl(M, [2, 2]), 'doppelt', 'auswahl: dieselbe Nummer zweimal abgelehnt');
wirft(() => auswahl([], [1]), 'gibt es nicht', 'auswahl: leeres Produkt abgelehnt');

// restPruefen — die Sperre gegen ein Produkt ohne Bild
ok(restPruefen(M, [2], 3).ok, 'restPruefen: Plan stimmt');
ok(!restPruefen(M, [1, 2, 3, 4], 0).ok, 'restPruefen: kein Bild übrig wird abgelehnt');
ok(restPruefen(M, [1, 2, 3, 4], 0).grund.includes('kein Bild'), 'restPruefen: nennt den Grund');
ok(!restPruefen(M, [2], 2).ok, 'restPruefen: falsche Erwartung wird abgelehnt');
ok(restPruefen(M, [2], 2).grund.includes('3'), 'restPruefen: nennt die wirkliche Zahl');
ok(restPruefen(M, [1, 2, 3], 1).ok, 'restPruefen: ein Bild reicht');
ok(restPruefen(M, [], 4).ok, 'restPruefen: nichts lösen ist in Ordnung');

// wirkungsSaetze
const T = '<p>Das Band ist weich. Sorgt für ungestörte Heilung der Haut! Die Grösse ist verstellbar.</p>';
ok(wirkungsSaetze(T).length === 1, 'wirkungsSaetze: genau ein Treffer');
ok(wirkungsSaetze(T)[0].startsWith('Sorgt'), 'wirkungsSaetze: der richtige Satz');
ok(wirkungsSaetze(T)[0].endsWith('!'), 'wirkungsSaetze: Satzzeichen bleibt');
ok(wirkungsSaetze('<p>Nur Stoff und Naht.</p>').length === 0, 'wirkungsSaetze: harmloser Text');
ok(wirkungsSaetze('').length === 0, 'wirkungsSaetze: leerer Text');
ok(wirkungsSaetze(null).length === 0, 'wirkungsSaetze: null');
ok(wirkungsSaetze('lindert Schmerzen').length === 1, 'wirkungsSaetze: Satz ohne Schlusszeichen');
ok(wirkungsSaetze('<p>Eins lindert.</p><p>Zwei heilt.</p>').length === 2, 'wirkungsSaetze: zwei Treffer');
for (const w of ['Heilung', 'Therapie', 'medizinisch', 'Blutdruck', 'Akne', 'antibakteriell', 'Durchblutung', 'Fettverbrennung'])
  ok(wirkungsSaetze(`Das Gerät und ${w} hier.`).length === 1, `wirkungsSaetze: ${w} wird gefunden`);

// textAus
ok(textAus('<p>a</p><p>b</p>').includes('a'), 'textAus: Tags raus');
ok(!textAus('<p>a</p>').includes('<'), 'textAus: keine spitzen Klammern');
ok(textAus(undefined) === '', 'textAus: undefined gibt leeren Text');

// ersetzen
ok(ersetzen('abc', [['b', 'X']]).text === 'aXc', 'ersetzen: einfache Ersetzung');
ok(ersetzen('aba', [['a', 'X']]).text === 'XbX', 'ersetzen: alle Vorkommen');
ok(ersetzen('abc', [['z', 'X']]).fehler.length === 1, 'ersetzen: fehlendes «alt» gemeldet');
ok(ersetzen('abc', [['z', 'X']]).text === 'abc', 'ersetzen: bei Fehler unverändert');
ok(ersetzen('abc', []).text === 'abc', 'ersetzen: leere Paarliste');
ok(ersetzen('abc', [['a', 'X'], ['c', 'Y']]).text === 'XbY', 'ersetzen: zwei Paare');
ok(ersetzen(null, [['a', 'X']]).fehler.length === 1, 'ersetzen: null ist kein Treffer');
ok(ersetzen(null, []).text === '', 'ersetzen: null gibt leeren Text, nicht das Wort «null»');
ok(ersetzen('abc', [['b', '']]).text === 'ac', 'ersetzen: leerer Ersatz löscht');

// nochWirkung — die Sperre nach der Ersetzung
ok(nochWirkung('<p>lindert</p>') === 'lindert', 'nochWirkung: nennt das gefundene Wort');
ok(nochWirkung('<p>Stoff und Naht</p>') === '', 'nochWirkung: harmloser Text');
ok(nochWirkung('') === '', 'nochWirkung: leerer Text');
ok(nochWirkung('<p>HEILT</p>') === 'HEILT', 'nochWirkung: Grossschreibung zählt auch');


// ── schonErledigt: erkennt einen bereits ausgeführten Bildplan ──────────────
// Gemessen am Rückenkissen (Lauf 53182314371): ohne diese Prüfung zeigt «Bild 3»
// nach dem Löschen auf ein echtes Produktfoto.
{
  const m = (...ids) => ids.map((id) => ({ id, image: { url: `u/${id}` } }));
  const g = [{ id: 'a' }, { id: 'b' }];

  ok(schonErledigt(m('x', 'y'), 2, g) === true,
    'schonErledigt: Zahl stimmt und die gelösten Bilder sind weg');
  ok(schonErledigt(m('x', 'y', 'a'), 3, g) === false,
    'schonErledigt: ein gelöstes Bild hängt wieder am Produkt — nicht erledigt');
  ok(schonErledigt(m('x'), 2, g) === false,
    'schonErledigt: falsche Bilderzahl — nicht erledigt');
  ok(schonErledigt(m('x', 'y'), 2, []) === false,
    'schonErledigt: ohne Sicherung ist nichts belegt');
  ok(schonErledigt(m('x', 'y'), 2, null) === false,
    'schonErledigt: keine Sicherung vorhanden (null)');
  ok(schonErledigt([], 0, g) === false,
    'schonErledigt: ein Produkt ohne Bilder gilt nie als erledigt');
  ok(schonErledigt(m('x', 'y'), 2, [{ id: 'a' }, { id: 'y' }]) === false,
    'schonErledigt: EINES der gelösten reicht, um nicht erledigt zu sein');
}

console.log(`${n} Prüfungen, ${schlecht} Fehler`);
process.exit(schlecht ? 1 : 0);
