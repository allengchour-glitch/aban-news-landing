/* Tests: Erklär-System für Fortgeschrittene (erklaerung.js)
 * + Integration Live-Gespräch-Intents. Node, keine Abhängigkeiten.
 * Zählweise wie die übrigen Modul-Tests: jede Prüfgruppe = 1 OK. */
'use strict';
const assert = require('assert');
const path = require('path');
const A = p => path.join(__dirname, p);

const E = require(A('erklaerung.js'));
const { erklaerungFuer, schichtenPlan, erklaerIntent, erklaerAntwort, kontextAusEtappe, kontextAusEtuede, ERK_SCHICHTEN } = E;
const { MK_ETAPPEN_STAND } = require(A('meisterklasse.js'));
const { etuedenBibliothek } = require(A('premium.js'));

let ok = 0;
function pruefe(name, fn) { fn(); ok++; console.log('OK', name); }

/* 1: Alle 6 Typen liefern alle 6 Schichten, kurz aber substanziell */
pruefe('alle-typen-6-schichten', () => {
  for (const typ of E.ERK_TYPEN) {
    const e = erklaerungFuer({ typ, akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], bpm: 84, muster: 'Achtel' });
    for (const s of ERK_SCHICHTEN) {
      assert.ok(typeof e[s.key] === 'string' && e[s.key].length >= 60, typ + '/' + s.key + ' zu kurz: ' + (e[s.key] || '').length);
      assert.ok(e[s.key].length <= 1400, typ + '/' + s.key + ' zu lang');
    }
    assert.ok(e.ziel.includes('84'), 'Ziel ohne BPM');
  }
});

/* 2: Vollständigkeit über alle Meisterklasse-Etappen (Profi-Lektionen) */
pruefe('etappen-vollstaendig', () => {
  assert.strictEqual(MK_ETAPPEN_STAND.length, 5);
  for (const et of MK_ETAPPEN_STAND) {
    const e = erklaerungFuer(kontextAusEtappe(et));
    for (const s of ERK_SCHICHTEN) assert.ok(e[s.key] && e[s.key].length >= 60, et.id + '/' + s.key);
    assert.ok(e.ziel.includes(String(et.bpm)), et.id + ' BPM fehlt im Ziel');
  }
});

/* 3: Vollständigkeit über alle 150 Profi+-Etüden */
pruefe('profi-etueden-vollstaendig', () => {
  const alle = etuedenBibliothek();
  const profiPlus = alle.filter(x => ['profi', 'meisterklasse', 'ultra-profi'].includes(x.stufe));
  assert.strictEqual(profiPlus.length, 150, 'Profi+-Etüden: ' + profiPlus.length);
  for (const et of profiPlus) {
    const e = erklaerungFuer(kontextAusEtuede(et));
    for (const s of ERK_SCHICHTEN) assert.ok(e[s.key] && e[s.key].length >= 60, et.id + '/' + s.key);
  }
});

/* 4: Stufen-Logik */
pruefe('stufen-plan', () => {
  assert.deepStrictEqual(schichtenPlan('einstieg').offen, [1]);
  assert.deepStrictEqual(schichtenPlan('aufbau').offen, [1]);
  const p = schichtenPlan('profi');
  assert.deepStrictEqual(p.offen, [1, 2, 3]); assert.deepStrictEqual(p.aufklappbar, [4, 5, 6]); assert.strictEqual(p.tief, true);
  const m = schichtenPlan('meisterklasse');
  assert.deepStrictEqual(m.offen, [1, 2, 3, 4]); assert.deepStrictEqual(m.aufklappbar, [5, 6]);
  assert.deepStrictEqual(schichtenPlan('ultra-profi').offen, [1, 2, 3, 4]);
  assert.deepStrictEqual(schichtenPlan('unbekannt').offen, [1]);
});

/* 5: Intent-Erkennung */
pruefe('intents', () => {
  assert.strictEqual(erklaerIntent('Warum ist das so?'), 'warum');
  assert.strictEqual(erklaerIntent('Wieso muss der Akkord auf die Eins?'), 'warum');
  assert.strictEqual(erklaerIntent('Erklär mir das genau'), 'genau');
  assert.strictEqual(erklaerIntent('Erkläre die Technik im Detail'), 'genau');
  assert.strictEqual(erklaerIntent('Was mache ich falsch?'), 'falsch');
  assert.strictEqual(erklaerIntent('Zeig mir das'), null);
  assert.strictEqual(erklaerIntent('War das richtig?'), null);
  assert.strictEqual(erklaerIntent(''), null);
});

/* 6: Varianten – gleiche Erklärung 5×, Einstieg nie wortgleich */
pruefe('varianten-kein-doppelter-einstieg', () => {
  const ctx = { typ: 'wechsel', akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], bpm: 68, muster: 'Schlag' };
  const einstiege = new Set();
  for (let i = 0; i < 5; i++) {
    const a = erklaerAntwort('warum', ctx, {});
    einstiege.add(a.split(':')[0]);
    assert.ok(a.includes('Moll'), 'Warum-Inhalt fehlt');
  }
  assert.strictEqual(einstiege.size, 5, 'Einstiege doppelt: ' + [...einstiege].join(' | '));
});

/* 7: Ehrlichkeit bei «Was mache ich falsch?» ohne Messung */
pruefe('falsch-ohne-messung-ehrlich', () => {
  const ctx = { typ: 'rhythmus', akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], bpm: 80, muster: 'Achtel' };
  const ohne = erklaerAntwort('falsch', ctx, { gemessen: false });
  assert.ok(/Messung|hören|rate ich nicht/.test(ohne), 'Ohne-Messung-Hinweis fehlt');
  const mit = erklaerAntwort('falsch', ctx, { gemessen: true, letzterFehler: 'Timing in Takt 3 um 90 ms zu spät' });
  assert.ok(mit.includes('Zuletzt gemessen'), 'Mess-Bezug fehlt');
  assert.ok(mit.includes('90 ms'), 'Messwert fehlt');
});

/* 8: Schicht 5 trennt Selbst-Prüfung und Toncheck-Messung ehrlich */
pruefe('fehler-schicht-ehrlich-getrennt', () => {
  for (const typ of E.ERK_TYPEN) {
    const e = erklaerungFuer({ typ, akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], bpm: 96, muster: 'Achtel' });
    assert.ok(/Selbst prüfen/.test(e.fehler), typ + ': Selbst-Prüfung fehlt');
    assert.ok(/Toncheck/.test(e.fehler), typ + ': Toncheck-Grenze fehlt');
  }
});

/* 9: Integration Live-Gespräch – neue Intents antworten mit Schichten */
pruefe('live-gespraech-intents', () => {
  const erk = require(A('erklaerung.js'));
  global.erklaerIntent = erk.erklaerIntent; global.erklaerAntwort = erk.erklaerAntwort; global.erklaerungFuer = erk.erklaerungFuer;
  delete require.cache[require.resolve(A('live-gespraech.js'))];
  const { LiveGespraech } = require(A('live-gespraech.js'));
  const g = new LiveGespraech({});
  const w = g.schuelerSagt('Warum ist das so?');
  assert.strictEqual(w.intent, 'erklaer-warum'); assert.ok(w.text.includes('Moll'));
  const t = g.schuelerSagt('Erklär mir das genau');
  assert.strictEqual(t.intent, 'erklaer-genau'); assert.ok(t.text.length > 100);
  const f = g.schuelerSagt('Was mache ich falsch?');
  assert.strictEqual(f.intent, 'erklaer-falsch'); assert.ok(/Messung|hören|ehrlich|Durchlauf|rate ich nicht|gehört/.test(f.text), 'Ehrlichkeits-Hinweis fehlt: ' + f.text.slice(0, 80));
  /* Bestand darf nicht brechen: */
  assert.strictEqual(g.schuelerSagt('Zeig mir das').aktion, 'vormachen');
  assert.strictEqual(g.schuelerSagt('Blabla Wetter').intent, 'nicht-verstanden');
});

/* 10: Beispiel Lektion 06 (Nachweis für den Bericht) */
pruefe('beispiel-lektion-06', () => {
  const ctx = kontextAusEtappe(MK_ETAPPEN_STAND.find(e => e.id === 'pro-06'));
  const e = erklaerungFuer(ctx);
  assert.strictEqual(ctx.bpm, 68);
  assert.ok(e.ziel.includes('Zwei Wege zum Akkord'));
  assert.ok(e.warum.includes('Em') && e.warum.includes('Am'));
});

console.log('ERKLAERUNG-TESTS: ' + ok + '/10 OK');
