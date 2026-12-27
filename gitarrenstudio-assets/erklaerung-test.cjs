/* Tests: Erklär-System für Fortgeschrittene (erklaerung.js)
 * + Integration Live-Gespräch-Intents. Node, keine Abhängigkeiten.
 * Zählweise wie die übrigen Modul-Tests: jede Prüfgruppe = 1 OK. */
'use strict';
const assert = require('assert');
const fs = require('fs');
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

/* ---------- Erweiterungen 13:15–13:20: Kalibrierung, Menge, Anatomie, Gesicht, Stimme ---------- */
const F = require(A('fortgeschrittene.js'));
const AN = require(A('animationen.js'));

/* 11: Könnens-Check – gekonnt wird übersprungen, nicht Gekonntes geübt, Fallback ehrlich */
pruefe('koennens-check-logik', () => {
  const gut = F.bewerteCheck({
    wechsel: { tempoBpm: 112, griffQuote: 0.95, timingQuote: 0.9 },
    timing: { fensterMs: 48, timingQuote: 0.92 },
    rhythmus: { tempoBpm: 112, halteQuote: 0.8, driftBpm: 2 },   // halteQuote unter Schwelle
    gehoer: { trefferQuote: 0.85 },
  });
  assert.deepStrictEqual(gut.gekonnt.sort(), ['gehoer', 'timing', 'wechsel']);
  assert.deepStrictEqual(gut.offen, ['rhythmus']);
  assert.ok(gut.danielSatz.includes('Das sitzt'));
  assert.deepStrictEqual(F.gekonnteThemen(gut).sort(), ['akkorde', 'gehoer', 'timing', 'wechsel']);
  const leer = F.bewerteCheck({});
  assert.strictEqual(leer.fallback, true); assert.deepStrictEqual(leer.gekonnt, []);
  assert.deepStrictEqual(F.gekonnteThemen(leer), []);
});

/* 12: Grosser Pool – Zählung + keine Duplikate nach Merkmalen */
pruefe('fort-pool-zaehlung-eindeutig', () => {
  const pool = F.fortgeschritteneUebungen();
  assert.ok(pool.length >= 300, 'Pool zu klein: ' + pool.length);
  assert.strictEqual(F.poolEindeutig(pool), true, 'Duplikate nach Merkmal-Schlüssel');
  const pro = { tempo: 0, rhythmus: 0, technik: 0, gehoer: 0, dynamik: 0 };
  for (const u of pool) { pro[u.schwerpunkt]++; assert.ok(u.toncheckZiel && u.toncheckZiel.length > 10, u.id); }
  assert.deepStrictEqual(pro, { tempo: 180, rhythmus: 72, technik: 75, gehoer: 12, dynamik: 40 });
});

/* 13: Serien-Logik – Rotation, keine Wiederholung in der Serie, Gekonntes ausgeschlossen */
pruefe('serien-logik', () => {
  const pool = F.fortgeschritteneUebungen();
  const s1 = F.serieZusammenstellen(pool, { tagIndex: 3 });
  assert.strictEqual(s1.length, 5);
  assert.strictEqual(new Set(s1.map(u => u.id)).size, 5, 'Wiederholung in Serie');
  const s2 = F.serieZusammenstellen(pool, { tagIndex: 4 });
  assert.notDeepStrictEqual(s1.map(u => u.id), s2.map(u => u.id), 'Keine Tages-Rotation');
  const ohne = F.serieZusammenstellen(pool, { schwerpunkt: 'tempo', ausschlussSchwerpunkte: ['tempo'] });
  assert.strictEqual(ohne.length, 0);
  const nurRhythmus = F.serieZusammenstellen(pool, { schwerpunkt: 'rhythmus', anzahl: 5, tagIndex: 1 });
  assert.ok(nurRhythmus.every(u => u.schwerpunkt === 'rhythmus'));
});

/* 14: Schnell-Lerner + Geschafft-Regel */
pruefe('schnell-lerner-logik', () => {
  const schnell = F.lernTempoAuswerten([{ ersterLaufSauber: true }, { ersterLaufSauber: true }, { ersterLaufSauber: true }]);
  assert.strictEqual(schnell.modus, 'schnell'); assert.strictEqual(schnell.erklaerTiefe, 'feinschliff');
  const bremse = F.lernTempoAuswerten([{ ersterLaufSauber: true }, { ersterLaufSauber: false }]);
  assert.strictEqual(bremse.modus, 'gebremst'); assert.strictEqual(bremse.startTempoFaktor, 0.9);
  const u = F.fortgeschritteneUebungen().find(x => x.schwerpunkt === 'tempo' && x.fensterMs === 50);
  assert.strictEqual(F.uebungGeschafft({ quote: 0.92, fensterMs: 45 }, u), true);
  assert.strictEqual(F.uebungGeschafft({ quote: 0.92, fensterMs: 70 }, u), false);
  assert.strictEqual(F.uebungGeschafft({ quote: 0.8, fensterMs: 40 }, u), false);
});

/* 15: Feinschliff-Schicht nur bei Ultra Profi im Plan, Inhalt vorhanden */
pruefe('feinschliff-schicht', () => {
  for (const typ of E.ERK_TYPEN) {
    const e = erklaerungFuer({ typ, akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], bpm: 112, muster: 'Achtel' });
    assert.ok(e.feinschliff && e.feinschliff.length >= 60, typ + ' Feinschliff fehlt');
  }
  assert.ok(schichtenPlan('ultra-profi').aufklappbar.includes(7));
  assert.ok(!schichtenPlan('meisterklasse').aufklappbar.includes(7));
  assert.ok(!schichtenPlan('profi').aufklappbar.includes(7));
});

/* 16: Anatomie – Posen im Grenzen, Wechsel ohne Sprung, Anschlag auf dem Beat */
pruefe('anatomie-grenzen-und-wechsel', () => {
  assert.deepStrictEqual(AN.posePruefen(AN.GRIFF_POSEN.Em), []);
  assert.deepStrictEqual(AN.posePruefen(AN.GRIFF_POSEN.Am), []);
  const kaputt = JSON.parse(JSON.stringify(AN.GRIFF_POSEN.Em));
  kaputt.handgelenk = 60; kaputt.finger.mittel[0] = 140;
  assert.ok(AN.posePruefen(kaputt).length >= 2, 'Verletzungen nicht erkannt');
  const sprung = AN.wechselMaxSprung(AN.GRIFF_POSEN.Em, AN.GRIFF_POSEN.Am, 10);
  assert.ok(sprung <= 25, 'Wechsel-Sprung zu gross: ' + sprung);
  for (const bpm of [68, 84, 96, 112]) {
    const beat = AN.schlagMs(bpm);
    assert.strictEqual(AN.aufDemBeat(beat, beat + 20), true);
    assert.strictEqual(AN.aufDemBeat(beat, beat + 90), false);
  }
  assert.strictEqual(AN.anschlagWinkel(0.5, 'ab'), -AN.anschlagWinkel(0.5, 'auf'));
  assert.ok(AN.ANSCHLAG_KINEMATIK.ellbogenAnteilMax <= 0.2);
});

/* 17: Gesicht – Blinzeln, Sprech-Mund nur mit TTS, Blick-Vorlauf, Kopf-Grenzen */
pruefe('gesicht-zustandsmaschine', () => {
  assert.strictEqual(AN.blinzelZustand(100), 0, 'Auge ausserhalb Blinzel offen');
  assert.ok(AN.blinzelZustand(AN.BLINZEL_STARTS ? 1260 : 1260) >= 0, 'Blinzelwert gültig');
  let maxZu = 0; for (let t = 1000; t < 6000; t += 20) maxZu = Math.max(maxZu, AN.blinzelZustand(t));
  assert.ok(maxZu > 0.9, 'Kein vollständiges Blinzeln gefunden');
  assert.strictEqual(AN.sprechMund(false, 500), 0, 'Mund ohne TTS offen');
  assert.strictEqual(AN.sprechMund(true, 1300), 0, 'Mund in Sprech-Pause nicht zu');
  assert.ok(AN.sprechMund(true, 300) > 0, 'Mund beim Sprechen starr');
  assert.strictEqual(AN.blickZiel('akkordwechsel').vorlaufMs, 150);
  assert.strictEqual(AN.blickZiel('erklaeren').ziel, 'schueler');
  assert.deepStrictEqual(AN.kopfPruefen({ nicken: 5, drehen: 20, neigen: 5 }), []);
  assert.ok(AN.kopfPruefen({ drehen: 90 }).length === 1);
  assert.ok(Math.abs(AN.kopfNicken(68, 100, 'erklaeren')) === 0);
});

/* 18: Stimme in allen Tönen + Referenz-Töne + Tonarten-Ehrlichkeit */
pruefe('stimme-und-referenztoene', () => {
  assert.ok(F.stimmProfil('erklaeren', 'einstieg').rate < F.stimmProfil('erklaeren', 'profi').rate);
  assert.strictEqual(F.stimmProfil('korrigieren', 'ultra-profi').name, F.STIMM_PROFILE.streng.name);
  assert.strictEqual(F.stimmProfil('erfolg', 'profi').pitch, F.STIMM_PROFILE.erfolg.pitch);
  assert.strictEqual(F.REFERENZ_TOENE.length, 10);
  assert.strictEqual(F.REFERENZ_TOENE[0].hz, 82.41);
  const ton = F.referenzTonSpielen(3, null);
  assert.strictEqual(ton.hz, 196.0); assert.ok(ton.kennzeichnung.includes('Synth'));
  assert.deepStrictEqual(F.TONART_ABDECKUNG.vorhanden.map(t => t.tonart), ['e-Moll (Em)', 'a-Moll (Am)']);
  assert.ok(F.TONART_ABDECKUNG.fehlend.length >= 5);
});

/* 19: Handy-Sicht als CSS-Prüfung (Media-Query, Touch-Ziele, kein Überlauf) */
pruefe('handy-css-regeln', () => {
  const css = fs.readFileSync(path.join(__dirname, 'erklaerung.css'), 'utf8');
  assert.ok(css.includes('@media (max-width:420px)'), 'Handy-Media-Query fehlt');
  assert.ok(css.includes('min-height:44px') || css.includes('min-height:52px'), 'Touch-Ziele <44px');
  assert.ok(css.includes('overflow-x:hidden'), 'Horizontales Scrollen nicht gesperrt');
  assert.ok(css.includes('94vw'), 'Dialogbreite nicht handy-sicher');
  assert.ok(css.includes('font-size:.95rem'), 'Mindest-Schrift fehlt');
  const prem = fs.readFileSync(path.join(__dirname, 'premium.css'), 'utf8');
  assert.ok(prem.includes('@media (max-width:420px)'), 'Premium-Handy-Query fehlt');
});

/* 20: Lehrer immer sichtbar – Kompakt-Bühne-Logik + CSS-Regeln */
pruefe('buehne-kompakt-logik', () => {
  assert.strictEqual(F.buehneModus(0), 'gross');
  assert.strictEqual(F.buehneModus(200), 'gross');
  assert.strictEqual(F.buehneModus(400), 'kompakt');
  const css = fs.readFileSync(path.join(__dirname, 'erklaerung.css'), 'utf8');
  assert.ok(css.includes('gs-kompakt'), 'Kompakt-Klasse fehlt im CSS');
  assert.ok(css.includes('position:sticky'), 'Sticky-Regel fehlt');
});

/* 21: Live-Agent (API) – Agent-ID eingetragen (Besitzer-Ja 13:38), kein Key im Code, Fallback vorhanden */
pruefe('live-agent-konfig-und-fallback', () => {
  const LA = require(A('live-agent.js'));
  assert.strictEqual(LA.LIVE_AGENT_ID, 'agent_3401mas5ah6feky9a0ysz19e4zd8');
  const z = LA.agentZustand();
  assert.strictEqual(z.bereit, true);
  assert.ok(z.text.includes('bereit'));
  const code = fs.readFileSync(path.join(__dirname, 'live-agent.js'), 'utf8');
  assert.ok(!/api[_-]?key\s*[:=]\s*['"][^'"]+/i.test(code), 'API-Key im Frontend gefunden!');
  assert.ok(code.includes('elevenlabs-convai'), 'Widget-Einbettung fehlt');
  assert.ok(code.includes('lgDialog'), 'Fallback aufs bisherige Gespräch fehlt');
  assert.ok(code.includes('Datenschutz'), 'Datenschutz-Hinweis fehlt');
});

console.log('ERKLAERUNG-TESTS: ' + ok + '/' + ok + ' OK');
