// node --test spiele-dev/tools/gitarre-studien-training-test.cjs
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.window = globalThis;
for (const name of ['studien-plan', 'studien-finger', 'studien-solo', 'studien-harmonie',
  'studien-percussion', 'fingersatz-finger', 'fingersatz-solo', 'fingersatz-harmonie',
  'studien-3d', 'studien-lieder', 'studien-begleitung', 'studien-musik', 'studien-training']) {
  require('../../gitarrenstudio-assets/' + name + '.js');
}
const T = StudienTraining;
const tag = T.heute(new Date(2026, 11, 31, 23, 59));
const lied = (u, id) => StudienMusik.arrangieren(u, StudienLieder.find(l => l.id === id));
const wellerman = lied(StudienPercussion[0], 'wellerman');
const aura = lied(StudienSolo.find(u => u.id === 'solo-rauchblau'), 'aura');

test('Lokale Kalendertage wechseln auch über Jahreswechsel und Zeitumstellung nur einmal', () => {
  assert.equal(T.heute(new Date(2026, 11, 31)), tag);
  assert.equal(T.heute(new Date(2027, 0, 1)), tag + 1);
  for (const [m,d] of [[2,29],[9,25]]) {
    const start = T.heute(new Date(2026,m,d));
    assert.equal(T.heute(new Date(2026,m,d,23,59,59)), start);
    assert.equal(T.heute(new Date(2026,m,d+1)), start + 1);
  }
});

test('Sichere Tage verlängern die Abstände. Eine Zusatzrunde am selben Tag zählt nur einmal', () => {
  let jetzt = tag, alt;
  for (const [i, tage] of [1,3,7,14,30,30].entries()) {
    alt = T.wertung(alt, [2,3], 92, 92, true, jetzt);
    assert.equal(alt.termin, jetzt + tage);
    assert.equal(alt.stufe, Math.min(i,4));
    assert.deepEqual(T.wertung(alt, [2,3], 92, 92, true, jetzt), alt);
    const vorzeitig = T.wertung(alt, [2,3], 92, 92, true, alt.termin-1);
    assert.equal(vorzeitig.termin, alt.termin);
    assert.equal(vorzeitig.stufe, alt.stufe);
    jetzt = alt.termin;
  }
  const unsicher = T.wertung(alt, [2,3], 92, 92, false, jetzt);
  assert.equal(unsicher.termin, jetzt);
  assert.equal(unsicher.bpm, 86);
  assert.equal(unsicher.best, 92);
  assert.equal(T.wertung(unsicher, [2,3], 92, 92, true, jetzt).termin, jetzt+1);
});

test('Unter Zieltempo bleibt die Stelle fällig. Die Treppe hat höchstens drei Tempi', () => {
  const langsam = T.wertung(null,[1],72,92,true,tag);
  assert.equal(langsam.termin, tag);
  assert.equal(langsam.best,72);
  assert.equal(langsam.bpm,76);
  assert.equal(T.wertung(null,[0],37,92,false,tag).bpm,36);
  assert.equal(T.wertung(null,[1],91,92,true,tag).bpm,92);
  assert.deepEqual(T.tempostufen(76,92,true), [76,80,84]);
  assert.deepEqual(T.tempostufen(137,140,true), [137,140]);
  assert.deepEqual(T.tempostufen(92,92,true), [92]);
  assert.deepEqual(T.tempostufen(76,92,false), [76]);
});

test('Einstieg bleibt im gewählten Abschnitt, Wiederholung unterscheidet Lied und Taktbereich', () => {
  const a = lied(StudienPercussion[0],'aura');
  const angebote = [wellerman,a].map(u => ({id:u.id, n:u.takte.length}));
  const v = T.wertung(null,[2,3],72,92,false,tag-1);
  const w = T.wertung(null,[2,3],92,92,true,tag);
  const z = T.wertung(null,[3],76,92,true,tag);
  const x = {zuletzt:T.kennung([2,3]), stellen:{'2-3':w,'3-3':z,'99-99':{...v,von:99,bis:99}}};
  const data = {[wellerman.id]:x, [a.id]:{stellen:{'2-3':v}}, entfernt:{stellen:{'2-3':v}}};
  assert.deepEqual(T.bereich(2,4), [2,3,4]);
  assert.deepEqual(T.einstieg(x,[1,2,3,4],17),[2,3]);
  assert.deepEqual(T.einstieg(x,[3,4,5],17),[3,4]);
  assert.deepEqual(T.einstieg(null,[7],17),[7]);
  assert.deepEqual(T.auswahl(x,[2,3],17),w);
  assert.equal(T.auswahl(x,[2],17),null);
  assert.equal(T.auswahl(x,[99],17),null);
  const faellig = t => T.faellig(data,angebote,t).map(({a,t})=>[a.id,t.von,t.bis]);
  assert.deepEqual(faellig(tag), [[a.id,2,3],[wellerman.id,3,3]]);
  assert.deepEqual(faellig(tag+1), [...faellig(tag),[wellerman.id,2,3]]);
});

const nah = (a,b) => assert.ok(Math.abs(a-b)<1e-8, a+' statt '+b);
for (const [u,bars,mitBand] of [[StudienFinger[0],[1],false],[wellerman,[9,10],true],[aura,[1,2],true]]) {
  test(u.id+' · drei Tempi, saubere Tonenden und stumme Lernstimme in der Antwort', () => {
    const tempi = [67,71,75], s = T.serie(u,bars,tempi,mitBand);
    assert.deepEqual(s.runden.map(r=>r.bpm),tempi);
    let start = 0, index = 0;
    for (const {ab,bpm,plan} of s.runden) {
      nah(ab,start);
      const takt = 240/bpm, antwort = start+takt*(1+bars.length);
      const ende = start+takt*(1+2*bars.length);
      nah(plan.dauer,ende-start);
      const film = StudienHand.planen(u,plan);
      assert.deepEqual(plan.abschnitte.filter(a=>a.antwort).map(a=>a.bar),bars);
      assert.ok(film.noten.length && film.noten.every(n=>ab+n.zeit < antwort-1e-8));
      const vor = [], band = [], klick = [];
      for (const ton of plan.ereignisse) {
        const e = s.folge[index++];
        nah(e.zeit,ab+ton.zeit);
        if (ton.bis != null) {
          nah(e.bis,ab+ton.bis);
          assert.ok(e.bis>e.zeit && e.bis<=ende+1e-8);
        }
        if (['accent','click'].includes(e.schlag)) klick.push(e);
        else if (e.begleitung) band.push(e);
        else vor.push(e);
      }
      assert.equal(klick.length,4*(1+2*bars.length));
      klick.forEach((e,i)=>nah(e.zeit,start+i*60/bpm));
      assert.equal(vor.length,film.noten.length);
      vor.forEach((e,i)=>{
        nah(e.zeit,start+film.noten[i].zeit);
        if (e.griff) nah(e.bis,start+film.noten[i].ende);
      });
      assert.equal(band.some(n=>n.zeit<antwort-1e-8),mitBand);
      assert.equal(band.some(n=>n.zeit>=antwort-1e-8),mitBand);
      start = ende;
    }
    nah(s.dauer,start);
    assert.equal(index,s.folge.length);
  });
}

const bilanz = delta => StudienPlan.taktBilanz({
  result:[0,4,8,12,16,20,24,28].map(index=>({index,delta:index===20?delta:0})),
  extra:[], bpm:60, exact:.04
}, [9,10]);

test('Ein Messhinweis ist sofort fällig und verschwindet nach bestätigtem Kontrollspiel', () => {
  const bars = [9,10], ueber = T.wertung(null,bars,60,96,true,tag);
  const x = {stellen:{'9-10':ueber},zuletzt:'9-10'};
  const m = T.messung(x,bilanz(null),60,tag);
  assert.deepEqual(T.einstieg(m,bars,17),[10]);
  assert.equal(m.stellen['10-10'].bpm,54);
  assert.deepEqual(T.faellig({a:m},[{id:'a',n:17}],tag).map(o=>o.t.von),[10,9]);
  assert.equal(m.stellen['10-10'].best,undefined);
  const kontrolliert = T.messung(m,bilanz(0),60,tag);
  assert.deepEqual(kontrolliert.stellen,x.stellen);
  assert.equal(kontrolliert.zuletzt,undefined);
  assert.deepEqual(Object.keys(x.stellen),['9-10']);
});

test('Zwei Fehlversuche und ein guter Gegentest erhalten die frühere Selbsteinschätzung', () => {
  const sicher = T.wertung(null,[10],96,96,true,tag);
  const x = {stellen:{'10-10':sicher},zuletzt:'10-10'};
  const fehler = T.messung(x,bilanz(-.08),80,tag);
  assert.equal(fehler.stellen['10-10'].fokus.grund,'frueh');
  assert.equal(fehler.stellen['10-10'].best,96);
  const wieder = T.messung(fehler,bilanz(.07),70,tag);
  assert.equal(wieder.stellen['10-10'].fokus.grund,'spaet');
  assert.equal(wieder.stellen['10-10'].bpm,64);
  const geladen = JSON.parse(JSON.stringify(wieder));
  const gut = T.messung(geladen,bilanz(0),70,tag);
  assert.deepEqual(gut,x);
  assert.equal(gut.stellen['10-10'].termin,tag+1);
  assert.equal(gut.stellen['10-10'].bpm,96);
  assert.deepEqual(T.faellig({solo:gut},[{id:'solo',n:17}],tag),[]);
});
