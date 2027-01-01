#!/usr/bin/env node
/** Prüfungen der Übernahme-Regeln. Ohne Netz. Aufruf: node dropship/codex-uebernahme-0101/test.mjs */
import { strict as assert } from 'node:assert';
import { unbelegt, pruefe, aenderung, quellen, textAus, normalisiere, seoTitelStand, BEHAUPTUNG, CH_LAGER } from './lib.mjs';

let n = 0; const p = (name, fn) => { fn(); n++; };
const produkt = (x = {}) => ({ id: 'gid://1', status: 'ACTIVE', title: 'Altes Kleid', descriptionHtml: '<p>Ein Kleid aus Baumwolle.</p>', tags: [], options: [], seo: { title: '', description: '' }, optionen: [], ...x });
const ok = { titel: 'Hemdkleid mit Punkten und kurzem Arm', seo_titel: 'Hemdkleid mit Punkten kaufen | LuxeStyle CH', seo_text: 'Hemdkleid mit Punkten und kurzem Arm. Lieferung 10–20 Werktage, 30 Tage Rückgabe.' };

p('Text aus HTML', () => { assert.equal(textAus('<p>A <b>B</b></p>'), 'A B'); assert.equal(textAus(''), ''); assert.equal(textAus(null), ''); });
p('Quellen fassen alle Felder', () => {
  const q = quellen({ title: 'Ring', descriptionHtml: '<p>Silber</p>', tags: ['sort-ringe'], optionen: [{ name: 'Grösse', values: ['18 mm'] }] });
  for (const w of ['ring', 'silber', 'sort-ringe', 'grösse', '18 mm']) assert.ok(q.includes(w), w);
});
p('Behauptung ohne Beleg wird gefunden', () => {
  assert.deepEqual(unbelegt('Kleid aus Seide', produkt()), ['Seide']);
  assert.deepEqual(unbelegt('Kleid aus Baumwolle', produkt()), []);
  assert.deepEqual(unbelegt('Schlichtes Hemdkleid', produkt()), []);
});
p('Beleg darf aus jeder Quelle kommen', () => {
  assert.deepEqual(unbelegt('Ledertasche', produkt({ tags: ['material-leder'] })), []);
  assert.deepEqual(unbelegt('Tasche aus Leder', produkt({ descriptionHtml: '<p>PU-Leder</p>' })), []);
  assert.deepEqual(unbelegt('Tasche aus Leder', produkt({ title: 'Ledertasche klein' })), []);
});
p('Mehrere Behauptungen, ohne Doppel', () => {
  const r = unbelegt('Wasserdichte Seiden-Tasche aus Seide', produkt());
  assert.equal(r.length, 2); assert.ok(r.includes('Seiden') || r.includes('Seide'));
});
p('Regex findet die wichtigen Wörter', () => {
  for (const w of ['wasserdicht', 'Bluetooth', 'Echtleder', 'antibakteriell', 'Sterling', 'medizinisch']) {
    assert.ok(new RegExp(BEHAUPTUNG.source, 'i').test(w), w);
  }
  assert.ok(!new RegExp(BEHAUPTUNG.source, 'i').test('Hemdkleid'));
});
p('Guter Entwurf geht durch', () => { const r = pruefe(ok, produkt()); assert.ok(r.ok, r.gruende.join('|')); });
p('Fehlendes Produkt', () => assert.deepEqual(pruefe(ok, null).gruende, ['Produkt nicht gefunden']));
p('Entwurf blockt bei Entwurfs-Status', () => {
  const r = pruefe(ok, produkt({ status: 'DRAFT' }));
  assert.ok(!r.ok && r.gruende.some(x => x.includes('DRAFT')));
});
p('Zu langer SEO-Titel', () => {
  const r = pruefe({ ...ok, seo_titel: 'x'.repeat(61) }, produkt());
  assert.ok(!r.ok && r.gruende.some(x => x.includes('SEO-Titel 61')));
});
p('Zu langer SEO-Text', () => {
  const r = pruefe({ ...ok, seo_text: 'y'.repeat(156) }, produkt());
  assert.ok(!r.ok && r.gruende.some(x => x.includes('SEO-Text 156')));
});
p('Fehlende Felder', () => {
  assert.ok(pruefe({ titel: 'Kurz', seo_titel: '', seo_text: '' }, produkt()).gruende.length >= 3);
});
p('ss-Regel und CJK', () => {
  assert.ok(pruefe({ ...ok, titel: 'Grösse weiss, Fuß' }, produkt()).gruende.some(x => x.includes('ß')));
  assert.ok(pruefe({ ...ok, titel: 'Kleid 连衣裙 schlicht' }, produkt()).gruende.some(x => x.includes('chinesisch')));
});
p('Verbotene Wörter, wenn eine Liste mitkommt', () => {
  const r = pruefe({ ...ok, seo_text: 'Heilt die Haut. Lieferung.' }, produkt(), { verboten: /heilt/i });
  assert.ok(!r.ok && r.gruende.some(x => x.includes('verbotenes Wort')));
  assert.ok(pruefe(ok, produkt(), { verboten: /heilt/i }).ok);
});
p('Lieferzeit gegen Schweizer Lager', () => {
  const r = pruefe(ok, produkt({ tags: ['ch-lager'] }));
  assert.ok(!r.ok && r.gruende.some(x => x.includes('Schweizer Lager')));
  assert.ok(pruefe(ok, produkt({ tags: ['sort-kleider'] })).ok);
  assert.ok(!pruefe({ ...ok, seo_text: 'Hemdkleid mit Punkten. 30 Tage Rückgabe.' }, produkt({ tags: ['printful'] })).gruende.some(x => x.includes('Schweizer Lager')));
});
p('CH-Lager-Regex', () => { assert.ok(CH_LAGER.test('pod')); assert.ok(CH_LAGER.test('Fortura')); assert.ok(!CH_LAGER.test('sort-kleider')); });
p('Änderung nennt nur, was sich unterscheidet', () => {
  const a = aenderung(ok, produkt());
  assert.equal(a.title, ok.titel); assert.equal(a.seo.title, ok.seo_titel); assert.equal(a.seo.description, ok.seo_text);
});
p('Gleicher Stand heisst keine Änderung', () => {
  const pr = produkt({ title: ok.titel, seo: { title: ok.seo_titel, description: ok.seo_text } });
  assert.deepEqual(aenderung(ok, pr), {});
});
p('SEO wird immer als Paar gesendet', () => {
  const pr = produkt({ title: ok.titel, seo: { title: ok.seo_titel, description: 'alt' } });
  const a = aenderung(ok, pr);
  assert.ok(!('title' in a), 'Titel unverändert');
  assert.equal(a.seo.title, ok.seo_titel, 'SEO-Titel muss mitgesendet werden, sonst löscht Shopify ihn');
  assert.equal(a.seo.description, ok.seo_text);
});
p('Nur der Titel ändert sich', () => {
  const pr = produkt({ title: 'Anders', seo: { title: ok.seo_titel, description: ok.seo_text } });
  assert.deepEqual(aenderung(ok, pr), { title: ok.titel });
});
p('Shopify meldet gleichen SEO-Titel als leer', () => {
  // Bekannte Falle: ist der SEO-Titel gleich dem Produkttitel, liest Shopify ihn als null zurück.
  const pr = produkt({ title: ok.titel, seo: { title: null, description: ok.seo_text } });
  const a = aenderung(ok, pr);
  assert.equal(a.seo.title, ok.seo_titel);
});
p('Zweites Paket: Zeile ohne Titel wird übersprungen', () => {
  const r = normalisiere({ id: '1', melden: [['bild', 'Hauptbild tauschen']] });
  assert.equal(r.ueberspringen, true);
  assert.ok(r.grund.includes('keine Textzeile'));
});
p('Zweites Paket: Felder werden vereinheitlicht', () => {
  const r = normalisiere({ id: '166', titel: ' Hüftgürtel mit Nieten ', seo_text: ' Kurz. ', melden: [['a', 'b']] });
  assert.equal(r.ueberspringen, false);
  assert.equal(r.id, '166'); assert.equal(r.titel, 'Hüftgürtel mit Nieten'); assert.equal(r.seo_text, 'Kurz.');
  assert.equal(r.melden.length, 1);
  assert.equal(r.seo_titel, '', 'ohne Baufunktion bleibt der SEO-Titel leer');
});
p('Zweites Paket: SEO-Titel wird gebaut, wenn er fehlt', () => {
  const r = normalisiere({ id: '1', titel: 'Hüftgürtel mit Nieten' }, t => ({ title: t + ' | LuxeStyle CH' }));
  assert.equal(r.seo_titel, 'Hüftgürtel mit Nieten | LuxeStyle CH');
});
p('Zweites Paket: eigener SEO-Titel schlägt die Baufunktion', () => {
  const r = normalisiere({ id: '1', titel: 'A langer Titel', seo_titel: 'Eigener' }, () => ({ title: 'Gebaut' }));
  assert.equal(r.seo_titel, 'Eigener');
});
p('Zweites Paket: numerische id wird zu Text', () => {
  assert.equal(normalisiere({ id: 166033, titel: 'Ein Titel hier' }).id, '166033');
});
p('Normalisierte Zeile geht durch die Prüfung', () => {
  const r = normalisiere({ id: '1', titel: 'Hemdkleid mit Punkten', seo_text: 'Hemdkleid mit Punkten. 30 Tage Rückgabe.' }, t => ({ title: t + ' | LuxeStyle CH' }));
  assert.ok(pruefe(r, produkt()).ok);
});
p('Leerer SEO-Titel zaehlt als Produkttitel (Shopify-Normalform)', () => {
  assert.equal(seoTitelStand({ title: 'Hemdkleid mit Punkten', seo: { title: null } }), 'Hemdkleid mit Punkten');
  assert.equal(seoTitelStand({ title: 'Hemdkleid mit Punkten', seo: { title: 'Eigener' } }), 'Eigener');
  assert.equal(seoTitelStand({ title: 'Nur Titel' }), 'Nur Titel');
});
p('Rueckgelesenes Produkt mit leerem SEO-Titel gilt als im Soll', () => {
  const e = { titel: 'Hemdkleid mit Punkten', seo_titel: 'Hemdkleid mit Punkten', seo_text: 'Ein Text.' };
  const frisch = { title: 'Hemdkleid mit Punkten', seo: { title: null, description: 'Ein Text.' } };
  assert.deepEqual(aenderung(e, frisch), {}, 'sonst meldet das Ruecklesen ewig eine Abweichung');
});
p('Abweichender SEO-Titel wird weiterhin erkannt', () => {
  const e = { titel: 'Hemdkleid mit Punkten', seo_titel: 'Anderer Titel', seo_text: 'Ein Text.' };
  const frisch = { title: 'Hemdkleid mit Punkten', seo: { title: null, description: 'Ein Text.' } };
  assert.ok(aenderung(e, frisch).seo, 'ein echter Unterschied darf nicht verschwinden');
});
console.log(`${n} Prüfgruppen bestanden.`);
