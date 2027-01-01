#!/usr/bin/env node
/** Prüft die Einordnungs-Regeln der Codex-Befunde. Ohne Netz, ohne Shop. */
import { einordnen, textAus, WIRKUNG } from './lib.mjs';

let ok = 0, schlecht = 0;
const p = (name, bedingung) => { if (bedingung) ok++; else { schlecht++; console.error(`FEHLER: ${name}`); } };
const aktiv = (extra = {}) => ({ status: 'ACTIVE', descriptionHtml: '<p>Ein Gerät.</p>', options: [], ...extra });
const bilder = (n) => Array.from({ length: n }, (_, i) => ({ id: `b${i}` }));

// textAus
p('textAus entfernt Tags', textAus('<p>Hallo <b>Welt</b></p>') === 'Hallo Welt');
p('textAus null', textAus(null) === '');
p('textAus undefined', textAus(undefined) === '');
p('textAus nbsp', textAus('a&nbsp;b') === 'a b');
p('textAus faltet Leerraum', textAus('<p>a</p>\n\n<p>b</p>') === 'a b');

// Status geht vor allem anderen
for (const s of ['DRAFT', 'ARCHIVED']) {
  const r = einordnen({ status: s }, [{ art: 'gesundheit' }], bilder(5));
  p(`Status ${s} → schon-entwurf`, r.urteil === 'schon-entwurf');
  p(`Status ${s} nennt den Status`, r.grund.includes(s));
}

// Funk schlägt jede Bildregel
p('funk → produkt-klaeren', einordnen(aktiv(), [{ art: 'funk' }], bilder(9)).urteil === 'produkt-klaeren');
p('funk auch mit Wirkungstext', einordnen(aktiv({ descriptionHtml: 'lindert Schmerzen' }), [{ art: 'funk' }, { art: 'gesundheit' }], bilder(9)).urteil === 'produkt-klaeren');

// Gesundheit: Wort im Text → Text entschärfen
for (const w of ['Schmerzlinderung', 'Heilung', 'lindert', 'Blutdruck', 'Akne', 'Kollagenbildung', 'Durchblutung', 'Therapie', 'medizinisch', 'Allergiesymptome', 'antibakteriell', 'straffende']) {
  const r = einordnen(aktiv({ descriptionHtml: `<p>Sorgt für ${w} im Alltag.</p>` }), [{ art: 'gesundheit' }], bilder(4));
  p(`Wirkungswort ${w} erkannt`, r.urteil === 'text-entschaerfen' && r.grund.toLowerCase().includes(w.toLowerCase().slice(0, 6)));
}
p('harmloser Text → bild-pruefen', einordnen(aktiv({ descriptionHtml: '<p>Weiches Kissen aus Baumwolle.</p>' }), [{ art: 'gesundheit' }], bilder(4)).urteil === 'bild-pruefen');

// Bildregel: zu wenige Bilder
p('gesundheit, 1 Bild → produkt-klaeren', einordnen(aktiv(), [{ art: 'gesundheit' }], bilder(1)).urteil === 'produkt-klaeren');
p('gesundheit, 0 Bilder → produkt-klaeren', einordnen(aktiv(), [{ art: 'gesundheit' }], bilder(0)).urteil === 'produkt-klaeren');
p('gesundheit, 2 Bilder → bild-pruefen', einordnen(aktiv(), [{ art: 'gesundheit' }], bilder(2)).urteil === 'bild-pruefen');
p('fremdes-bild, 3 Bilder → bild-pruefen', einordnen(aktiv(), [{ art: 'fremdes-bild' }], bilder(3)).urteil === 'bild-pruefen');
p('fremdes-bild, 1 Bild → produkt-klaeren', einordnen(aktiv(), [{ art: 'fremdes-bild' }], bilder(1)).urteil === 'produkt-klaeren');
p('Bildzahl steht im Grund', einordnen(aktiv(), [{ art: 'fremdes-bild' }], bilder(3)).grund.includes('3'));

// Stecker
p('stecker ohne Auswahl → produkt-klaeren', einordnen(aktiv(), [{ art: 'stecker' }], bilder(4)).urteil === 'produkt-klaeren');
for (const n of ['Stecker', 'Plug', 'Ausführung', 'Version', 'Steckernorm']) {
  p(`stecker mit Option ${n} → unklar`, einordnen(aktiv({ options: [{ name: n, values: ['EU'] }] }), [{ art: 'stecker' }], bilder(4)).urteil === 'unklar');
}
p('stecker mit Option Farbe → produkt-klaeren', einordnen(aktiv({ options: [{ name: 'Farbe', values: ['Rot'] }] }), [{ art: 'stecker' }], bilder(4)).urteil === 'produkt-klaeren');

// Unbekannte Art
p('lieferumfang → unklar', einordnen(aktiv(), [{ art: 'lieferumfang' }], bilder(4)).urteil === 'unklar');
p('leere Meldungen → unklar', einordnen(aktiv(), [], bilder(4)).urteil === 'unklar');

// Robustheit
p('ohne Argumente kein Absturz', typeof einordnen().urteil === 'string');
p('options fehlt', einordnen({ status: 'ACTIVE', descriptionHtml: 'x' }, [{ art: 'stecker' }], bilder(2)).urteil === 'produkt-klaeren');
p('WIRKUNG trifft nicht bei Kissen', !WIRKUNG.test('Weiches Kissen aus Baumwolle'));

console.log(`${ok} Prüfungen bestanden, ${schlecht} fehlgeschlagen.`);
process.exit(schlecht ? 1 : 0);
