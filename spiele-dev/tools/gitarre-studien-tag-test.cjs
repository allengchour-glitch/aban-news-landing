// node --test spiele-dev/tools/gitarre-studien-tag-test.cjs
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
globalThis.window = globalThis;
for (const name of ['finger', 'solo', 'harmonie', 'percussion', 'lieder', 'training', 'tag']) {
  require('../../gitarrenstudio-assets/studien-' + name + '.js');
}
const {bauen, stabilisieren, abschliessen} = StudienTag;
const T = StudienTraining;
const tag = T.heute(new Date(2026, 11, 31));
const gruppen = [StudienFinger, StudienSolo, StudienHarmonie, StudienPercussion];
const angebote = gruppen.flatMap((items,g) => items.flatMap((e,j) =>
  [null,...StudienLieder].map(song => ({
    g,j,song,id:e.id+(song?'--'+song.id:''),name:(song?song.titel+' · ':'')+e.titel,
    n:song?song.teile.reduce((sum,t)=>sum+t.takte.length,0):e.takte.length
  }))));
const angebot = id => angebote.find(a => a.id === id);
const lied = 'perc-drei--wellerman';
const bekannt = (von,bis,termin) => ({von,bis,termin,bpm:72});
const laden = p => JSON.parse(JSON.stringify(p));

test('Alle 24 Etüden und 144 Liedfassungen bleiben in der gewählten Spielweise', () => {
  assert.equal(angebote.length,168);
  for (const a of angebote) {
    const plan = bauen({},angebote,a.id,tag);
    assert.ok(stabilisieren(laden(plan),angebote,tag),a.id);
    const [start,mitte,ende] = plan.aufgaben;
    assert.ok(plan.aufgaben.every(s => s.fertig === false && angebot(s.id).g === a.g));
    assert.equal(angebot(start.id).j,a.j);
    assert.equal(start.von,start.bis);
    assert.notEqual(start.id,mitte.id);
    assert.equal(angebot(ende.id).j,a.j);
    if (a.song) assert.equal(ende.id,a.id);
    assert.deepEqual(plan,bauen({},angebote,a.id,tag));
  }
});

test('Tageswechsel bringt Abwechslung, der alte Plan ist dann abgelaufen', () => {
  const heute = bauen({},angebote,'perc-drei',tag);
  const morgen = bauen({},angebote,'perc-drei',tag+1);
  assert.notEqual(heute.aufgaben[1].id,morgen.aufgaben[1].id);
  assert.notEqual(heute.aufgaben[2].id,morgen.aufgaben[2].id);
  assert.equal(stabilisieren(heute,angebote,tag+1),false);
  assert.ok(stabilisieren(morgen,angebote,tag+1));
  assert.equal(bauen({aktuell:'perc-drei'},angebote,'veraltet',tag).aufgaben[0].id,'perc-drei');
});

test('Ein fälliger Timingfehler wird wiederholt, der nächste Liedabschnitt bleibt frei davon', () => {
  const data = {
    'perc-drei':{stellen:{'1-1':bekannt(1,1,tag)}},
    [lied]:{stellen:{'0-0':{...bekannt(0,0,tag),fokus:{i:12}}}}
  };
  const vorher = laden(data);
  const plan = bauen(data,angebote,lied,tag);
  assert.deepEqual(plan.aufgaben[1],{id:lied,von:0,bis:0,art:'Wiederholen',fertig:false});
  assert.equal(plan.aufgaben.filter(s=>s.art==='Wiederholen').length,1);
  assert.equal(plan.aufgaben[2].von,2);
  assert.deepEqual(vorher,data);
  assert.ok(stabilisieren(plan,angebote,tag));
});

test('Einzeltakt, ganze Etüde und langes Lied ergeben je drei verschiedene Stationen', () => {
  for (const [id,bis] of [['perc-drei',0],['perc-drei',1],[lied,16]]) {
    const data = {[id]:{stellen:{['0-'+bis]:bekannt(0,bis,tag-1)}}};
    const plan = bauen(data,angebote,lied,tag);
    assert.equal(plan.aufgaben[1].bis,bis);
    assert.ok(stabilisieren(plan,angebote,tag));
  }
});

test('Sichere und noch nicht fällige Stellen überspringen, letzten Einzeltakt erhalten', () => {
  const treffer = Object.fromEntries(Array.from({length:16},(_,i)=>[i,108]));
  const data = {[lied]:{treffer,stellen:{'0-1':bekannt(0,1,tag+1)}}};
  delete treffer[0];
  const plan = bauen(data,angebote,lied,tag);
  assert.equal(plan.aufgaben[1].art,'Technik');
  assert.deepEqual(plan.aufgaben[2],{id:lied,von:16,bis:16,art:'Im Lied',fertig:false});
});

test('Geübt zählt genau einmal und nur für die gewählten Takte in der richtigen Reihenfolge', () => {
  const alt = bauen({},angebote,lied,tag);
  for (const bars of [[],[0],[0,0],[1,0],[0,1,2],new Array(2)]) {
    assert.equal(abschliessen(alt,lied,bars),alt);
  }
  assert.equal(abschliessen(alt,'perc-drei',[0,1]),alt);
  const neu = abschliessen(alt,lied,[0,1]);
  assert.deepEqual(alt.aufgaben.map(a=>a.fertig),[false,false,false]);
  assert.deepEqual(neu.aufgaben.map(a=>a.fertig),[false,false,true]);
  assert.equal(abschliessen(neu,lied,[0,1]),neu);
  let fertig = neu;
  for (const a of neu.aufgaben) fertig = abschliessen(fertig,a.id,T.bereich(a.von,a.bis));
  assert.ok(fertig.aufgaben.every(a=>a.fertig));
  assert.ok(stabilisieren(laden(fertig),angebote,tag));
});

test('Unbekannte, unvollständige und manipulierte Speicherstände werden verworfen', () => {
  const plan = bauen({},angebote,lied,tag);
  for (const x of [null,{},[],{tag,aufgaben:[]},{tag,aufgaben:new Array(3)}]) {
    assert.equal(stabilisieren(x,angebote,tag),false);
  }
  for (const feld of [{von:-1},{von:.5},{bis:17},{von:1,bis:0},{id:'unbekannt'},
    {art:'etwas anderes'},{fertig:1},{id:'perc-drei'}]) {
    const p = laden(plan);
    Object.assign(p.aufgaben[2],feld);
    assert.equal(stabilisieren(p,angebote,tag),false,JSON.stringify(feld));
  }
  plan.aufgaben[1] = {...plan.aufgaben[0],art:'Wiederholen'};
  assert.equal(stabilisieren(plan,angebote,tag),false);
});
