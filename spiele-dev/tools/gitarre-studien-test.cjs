// Lokal mit node --test gitarre-studien-test.cjs. Kein Browser oder Mikrofon nötig.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const plan = require('../../gitarrenstudio-assets/studien-plan.js');
for (const name of ['finger', 'solo', 'harmonie', 'percussion']) require('../../gitarrenstudio-assets/studien-' + name + '.js');
const gruppen = {finger: StudienFinger, solo: StudienSolo, harmonie: StudienHarmonie, perc: StudienPercussion};
const alle = Object.values(gruppen).flat();
const drei = StudienPercussion.find(u => u.id === 'perc-drei');
const klick = e => e.schlag === 'click' || e.schlag === 'accent';
const platz = (zeit, step) => {
  const i = Math.round(zeit / step);
  assert.ok(Math.abs(zeit - i * step) < 1e-9, 'Ausserhalb des Sechzehntelrasters');
  return i;
};

test('Vier Gruppen mit je sechs unterschiedlichen Etüden und zwei Takten', () => {
  assert.equal(new Set(alle.map(u => u.id)).size, 24);
  for (const [art, gruppe] of Object.entries(gruppen)) {
    assert.equal(gruppe.length, 6);
    for (const u of gruppe) {
      assert.ok(u.id.startsWith(art + '-'), u.id);
      for (const key of ['titel', 'tonart', 'technik', 'ziel', 'tipp', 'fehler', 'extra'])
        assert.ok(typeof u[key] === 'string' && u[key].trim(), u.id + ' ' + key);
      assert.equal(u.takte.length, 2);
      assert.ok(Number.isInteger(u.bpm) && u.bpm >= 36 && u.bpm <= 140);
    }
  }
});

test('Standardstimmung, zweistellige Bünde und Zählzeiten', () => {
  assert.deepEqual([1,2,3,4,5,6].map(s => plan.ton(s,0)), ['E','H','G','D','A','E']);
  assert.equal(plan.ton(1,10), 'D');
  assert.equal(plan.ton(3,12), 'G');
  assert.deepEqual(Array.from({length:16}, (_,i) => plan.zaehlzeit(i)),
    [1,2,3,4].flatMap(n => [String(n), n+' e', n+' &', n+' a']));
  for (const griff of ['1100','113','00','10 11'])
    assert.throws(() => plan.taktDaten({id:'finger-test', takte:[{noten:[[0, griff]]}]}, 0));
});

test('Alle 48 Takte stimmen in Tabulatur, Hörbeispiel und Prüfung überein', () => {
  for (const u of alle) {
    const solo = StudienSolo.includes(u);
    const perc = StudienPercussion.includes(u);
    const a = plan.ablauf(u, {bpm:u.bpm, klick:'aus'});
    assert.equal(a.step, 15 / u.bpm);
    assert.equal(a.vorlauf, 0);
    assert.equal(a.dauer, 32 * a.step);
    const erwartet = [];
    const raster = [];
    for (const [bar, takt] of u.takte.entries()) {
      assert.ok(takt.akkord.trim() && takt.noten.length);
      const felder = plan.taktDaten(u, bar);
      assert.equal(felder.length, 16);
      const roh = takt.noten.flatMap(([i,griff,pegel=.83,dauer]) => {
        assert.ok(Number.isInteger(i) && i >= 0 && i < 16, u.id);
        assert.ok(pegel >= .35 && pegel <= 1.1, u.id);
        assert.ok(dauer === undefined || (Number.isInteger(dauer) && dauer > 0 && i+dauer <= 16), u.id);
        assert.match(griff, perc ? /^[KTNSXg]$/ : /^[1-6](?:[0-9]|1[0-2])(?: [1-6](?:[0-9]|1[0-2]))*$/);
        return griff.split(' ').map(n => ({i,n,pegel,dauer}));
      }).sort((x,y) => x.i-y.i);
      for (const [i, feld] of felder.entries()) {
        const soll = roh.filter(x => x.i === i);
        assert.equal(new Set(soll.map(x => x.n[0])).size, soll.length, u.id);
        assert.equal(feld.length, soll.length, u.id);
        raster.push(!soll.length ? '.' : perc ? soll[0].n : '0');
        for (const [j,{n,pegel,dauer}] of soll.entries()) {
          const zeit = (16*bar+i)*a.step;
          if (perc) {
            assert.deepEqual(feld[j], {i,schlag:n,pegel});
            erwartet.push({zeit,schlag:n,pegel});
          } else {
            const nr = +n[0], bund = +n.slice(1);
            const ende = roh.find(x => x.i > i && (solo || x.n[0] === n[0]));
            const bis = Math.min(ende?.i ?? 16, i+(dauer ?? 16));
            assert.deepEqual(feld[j], {i,nr,bund,pegel,bis}, u.id);
            erwartet.push({zeit,griff:[[nr,bund]],bis:(16*bar+bis)*a.step,
              pegel:pegel/Math.sqrt(soll.length),anschlag:pegel,plektrum:solo});
          }
        }
      }
    }
    assert.deepEqual(a.ereignisse, erwartet, u.id);
    const pruefung = plan.pruefung(u,-1);
    assert.equal(pruefung.pattern, raster.join(''), u.id);
    assert.equal(pruefung.anzeige.felder.length,32);
    assert.deepEqual(pruefung.anzeige.takte,u.takte.map(t => t.akkord));
    assert.equal(pruefung.steps,16);
    assert.equal(pruefung.firstBar,1);
  }
});

test('Antwort spielt nur Klicks nach einem vollständigen Beispiel, auch für Takt 2 alleine', () => {
  for (const u of alle) for (const takt of [-1,0,1]) {
    const bpm = u.bpm, laenge = takt === -1 ? 32 : 16;
    const a = plan.ablauf(u,{bpm,takt,modus:'antwort'});
    assert.equal(a.vorlauf,16);
    assert.equal(a.dauer,(16+2*laenge)*a.step);
    assert.deepEqual(a.abschnitte.map(x => x.antwort), takt === -1 ? [false,false,true,true] : [false,true]);
    assert.deepEqual(a.abschnitte.map(x => x.bar), takt === -1 ? [0,1,0,1] : [takt,takt]);
    const start = 16+laenge;
    const musik = a.ereignisse.filter(e => !klick(e));
    assert.ok(musik.every(e => e.zeit >= 16*a.step && e.zeit < start*a.step && (!e.griff || e.bis <= start*a.step)),u.id);
    assert.deepEqual(a.ereignisse.filter(klick).map(e => platz(e.zeit,a.step)),
      Array.from({length:(16+2*laenge)/4}, (_,i) => 4*i));
    const probe = plan.pruefung(u,takt);
    assert.equal(probe.firstBar,takt === 1 ? 2 : 1);
    assert.equal(probe.pattern.length,laenge);
    const treffer = new Set(musik.map(e => platz(e.zeit,a.step) - 16));
    assert.deepEqual([...treffer], [...probe.pattern].flatMap((n,i) => n === '.' ? [] : [i]));
    if (takt === 1) assert.equal(probe.pattern,plan.pruefung(u,-1).pattern.slice(16));
  }
});

test('Drei Kicks und Snare auf Vier, Ghost Notes nur in der vollen zweiten Runde', () => {
  assert.equal(plan.pruefung(drei,-1).pattern,'K...K...K...N...K..gK.g.K..gN.g.');
  for (const u of StudienPercussion) {
    const spur = s => plan.ablauf(u,{bpm:80,klick:'aus',spur:s}).ereignisse;
    assert.deepEqual(spur('kern'),spur('alle').filter(e => e.schlag !== 'g'));
  }
  const a = plan.ablauf(drei,{bpm:80,spur:'kern',takt:1,klick:'aus'});
  assert.deepEqual(a.ereignisse.map(e => [platz(e.zeit,a.step),e.schlag]),[[0,'K'],[4,'K'],[8,'K'],[12,'N']]);
});

test('Wechselbass und Diskant trennen, gleichzeitige Anschläge und Ausklingzeiten erhalten', () => {
  for (const u of StudienFinger) {
    const spur = s => plan.ablauf(u,{bpm:80,klick:'aus',spur:s}).ereignisse;
    const noten = events => events.map(e => [e.zeit,e.griff,e.bis,e.anschlag]);
    for (const s of ['bass','hoch']) {
      const auswahl = spur(s);
      assert.ok(auswahl.length);
      assert.deepEqual(noten(auswahl),noten(spur('alle').filter(e => (e.griff[0][0] >= 4) === (s === 'bass'))));
    }
  }
});

test('Vier Schleifen, Einzählen und Klicklücken im gewählten Raster', () => {
  for (const bpm of [36,91,140]) {
    const runde = (klick,takt=1) => plan.ablauf(drei,{bpm,takt,klick,modus:'schleife'});
    const ticks = a => a.ereignisse.filter(klick).map(e => platz(e.zeit,a.step));
    assert.equal(runde('alle').dauer,80*15/bpm);
    assert.deepEqual(ticks(runde('aus')),[0,4,8,12]);
    assert.deepEqual(ticks(runde('eins')),[0,4,8,12,16,32,48,64]);
    assert.deepEqual(ticks(runde('24')),[0,4,8,12,20,28,36,44,52,60,68,76]);
    assert.deepEqual(ticks(runde('luecke')),[0,4,8,12,16,20,24,28,48,52,56,60]);
    assert.deepEqual(ticks(runde('luecke',-1)),[0,4,8,12,16,20,24,28,48,52,56,60,80,84,88,92,112,116,120,124]);
  }
  for (const bpm of [35,141,61.5,NaN]) assert.throws(() => plan.ablauf(drei,{bpm}));
});

test('onGrade bilanziert Zeitfenster, Aussetzer, Zusatzschläge, Takt und Tempogrenzen', () => {
  const bilanz = (deltas,extra=[],bpm=80,start=1) => plan.bilanziere({
    result:deltas.map((delta,i) => ({index:i*4,delta})),extra,exact:.05,bpm
  },start);
  const gut = bilanz([-.05,.05,0,0]);
  assert.ok(gut.sitzt && gut.messbar && gut.prozent === 100 && gut.tempo === 84);
  assert.equal(bilanz([0,0,0,0],[],138).tempo,140);
  assert.equal(bilanz([0,0,0,0],[.4]).prozent,80);
  assert.equal(bilanz([0,0,null,null]).messbar,false);
  assert.equal(bilanz([null,null,null,null]).sitzt,false);
  const ausfall = bilanz([0,0,0,0,0,null,.11,0],[],39);
  assert.equal(ausfall.bar,2);
  assert.match(ausfall.message,/Takt 2, Schlag 2 fehlt/);
  assert.equal(ausfall.tempo,36);
  assert.match(bilanz([0,0,-.09,.06],[],80,2).message,/Takt 2, Schlag 3 war 90 ms zu früh/);
  assert.match(bilanz([0,0,0,.075]).message,/Schlag 4 war 75 ms zu spät/);
});
