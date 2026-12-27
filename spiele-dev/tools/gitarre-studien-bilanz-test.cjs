// node --test spiele-dev/tools/gitarre-studien-bilanz-test.cjs
'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const P=require('../../gitarrenstudio-assets/studien-plan.js');
globalThis.window=globalThis;
for(const name of ['finger','lieder','begleitung','musik'])
  require('../../gitarrenstudio-assets/studien-'+name+'.js');

const messung=(treffer,extra=[],bpm=80)=>({
  result:treffer.map(([index,delta=0])=>({index,delta})),extra,bpm,exact:.045
});

test('Freude · der einzelne Schlussanschlag zählt auch bei 93 % im Taktpaar',()=>{
  const lied=StudienMusik.arrangieren(StudienFinger[0],StudienLieder.find(l=>l.id==='freude'));
  const bars=[14,15],{pattern}=P.pruefung(lied,bars);
  const d=messung(Array.from(pattern,(x,i)=>x==='.'?null:[i,i===16?null:0]).filter(Boolean),[],lied.bpm);
  assert.equal(P.bilanziere(d).prozent,93);
  assert.deepEqual(P.taktBilanz(d,bars),{
    takte:[
      {bar:14,prozent:100,sitzt:true,gesamt:13,genau:13,extra:0},
      {bar:15,prozent:0,sitzt:false,gesamt:1,genau:0,extra:0}
    ],
    fokus:{bar:15,i:0,grund:'fehlt',delta:null},sitzt:false
  });
});

test('Kurze Takte teilen die Messsicherheit, nicht die Trefferquote',()=>{
  const bars=[9,10];
  const gut=P.taktBilanz(messung([[0],[16,.045],[20,-.045],[24]]),bars);
  assert.ok(gut.sitzt);
  assert.equal(gut.fokus,null);
  const unklar=P.taktBilanz(messung([[0],[16,null],[20,null],[24]]),bars);
  assert.ok(!unklar.sitzt&&unklar.takte.every(t=>!t.sitzt));
  assert.equal(unklar.fokus,null);
});

test('Schwächster Takt bestimmt den Fokus, danach die grösste Abweichung',()=>{
  const d=messung([[0],[4,null],[8],[12],[16],[21,.06],[27,-.08]]);
  const vorher=structuredClone(d);
  assert.deepEqual(P.taktBilanz(d,[9,10]).fokus,{bar:10,i:11,grund:'frueh',delta:-.08});
  assert.deepEqual(d,vorher);
  assert.deepEqual(P.taktBilanz(messung([[0],[2,.095],[4]]),[5]).fokus,
    {bar:5,i:2,grund:'spaet',delta:.095});
});

test('Zusatzschläge zählen in Sekunden ab dem Testbeginn und bleiben im Raster',()=>{
  const d=messung([[0],[4],[8],[16],[24],[28]],[18.8*15/120],120);
  const x=P.taktBilanz(d,[12,13]);
  assert.equal(x.takte[0].extra,0);
  assert.deepEqual(x.takte[1],{bar:13,prozent:75,sitzt:false,gesamt:3,genau:3,extra:1});
  assert.deepEqual(x.fokus,{bar:13,i:3,grund:'extra',delta:null});
  for(const [zeit,i] of [[-.09,0],[15.8*15/80,15]])
    assert.equal(P.taktBilanz(messung([[0],[4],[8]],[zeit]),[4]).fokus.i,i);
});

test('Neun von zehn reichen, weitere Zusatzanschläge mindern den Anteil',()=>{
  const treffer=Array.from({length:9},(_,i)=>[i]);
  const x=P.taktBilanz(messung(treffer,[1.98]),[0]);
  assert.equal(x.takte[0].prozent,90);
  assert.ok(x.sitzt&&x.fokus===null);
  assert.equal(P.taktBilanz(messung(treffer,[1.98,2.32]),[0]).sitzt,false);
});
