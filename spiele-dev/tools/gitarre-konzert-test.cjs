const assert=require('node:assert/strict'),base='../../gitarrenstudio-assets/';
global.window=global;
for (const name of ['akkordohr','fokus-technik','fokus-plan','fokus-lieder','studien-lieder'])require(base+name+'.js');
const {liste,plan}=DanielLieder;
const ton=h=>[null,64,59,55,50,45,40][h.griff[0][0]]+h.griff[0][1];
const dauer=[16,8,8,32,16,24,8,32,24],final=[60,55,60,55,60,60,55,52,55];
assert.equal(liste.length,dauer.length);
assert.equal(new Set(liste.map(s=>s.id)).size,liste.length);
assert.equal(new Set(liste.map(s=>s.title)).size,liste.length);
assert.equal(plan({title:'unbekannt'}),null);
const nr=x=>Math.round(x*1e5)/1e5;
let bars=0,hits=0,mel=0,vergleiche=0;
for(const [j,lied] of liste.entries()){
 assert(lied.title&&lied.aliases.length>0&&lied.tip&&lied.section);
 assert.equal(lied.chords.length,dauer[j]);
 const original=JSON.stringify(lied);
 for(const tempo of [40,lied.bpm,156]){
  const p=plan({...lied},tempo);
  assert.deepEqual(p.bars,lied.chords);
  assert.deepEqual(p.hits,FokusPlan.plan(lied,0,tempo,lied.chords.length).hits);
  assert.equal(nr(p.dauer),nr(240*dauer[j]/tempo));
  assert.equal(p.teile.length,dauer[j]);
  assert.equal(ton(p.melodie.at(-1)),final[j]);
  for(const t of p.teile)assert.equal(typeof t,'string');
  for(const h of p.hits){
   assert(FokusPlan.fingerbild(h.chord));
   assert.equal(h.chord,p.bars[Math.floor(nr(h.zeit/p.step)/8)]);
   for(const [saite,bund] of h.griff){
    assert.equal(''+bund,FokusPlan.tab[h.chord][6-saite]);
    assert(h.enden[saite]>h.zeit);
   }
  }
  let t=-1;
  for(const m of p.melodie){
   assert(m.zeit>=t&&m.bis>m.zeit&&m.bis<=p.dauer+1e-9);
   assert.equal(m.griff.length,1);
   assert(m.pegel>0&&m.pegel<1.2);
   const [n,f]=m.griff[0];
   assert(n>=1&&n<=6&&f>=0&&f<=5);
   assert(Number.isInteger(nr(m.zeit/p.step))&&Number.isInteger(nr(m.bis/p.step)));
   t=m.bis;
  }
 }
 assert.equal(original,JSON.stringify(lied));
 const p=plan({title:lied.title});
 assert.deepEqual(p,plan({id:lied.id}));
 bars+=p.bars.length;mel+=p.melodie.length;hits+=p.hits.length;
 const platz=StudienLieder.find(t=>t.id===lied.id);
 if(platz){
  const source=platz.teile.flatMap(x=>x.takte).flatMap((x,i)=>x.melodie.map(([n,t,d])=>[i*8+n/2,d/2,t-(lied.id==='jingle'?5:0)]));
  assert.deepEqual(p.melodie.map(h=>[nr(h.zeit/p.step),nr((h.bis-h.zeit)/p.step),ton(h)]),source);
  vergleiche+=source.length;
 }
 console.log(lied.title,p.bars.length,p.hits.length,p.melodie.length,p.teile.at(-1),p.dauer.toFixed(1)+'s');
}
console.log({bars,hits,mel,vergleiche});

// Ein Griff muss beim nächsten Anschlag in jeder Geschwindigkeit
// dieselbe Endlage erreichen. Em hat zwei mögliche Fingersätze.
for(const name of ['links','rechts','fokus-bild'])require(base+name+'.js');
const names=[...Object.keys(FokusPlan.tab),'Em12'];
const c=k=>k==='Em12'?'Em':k;
function pose(k){
 const form=k==='Em12'?'EmZeige':k==='Em'?'EmFrei':FokusPlan.formen[k]||k;
 return Links.pose(form,form,1);
}
let draw,arm,info,t=0,ms=0,zeit=0;
global.addEventListener=global.removeEventListener=global.cancelAnimationFrame=()=>{};
global.document={getElementById:()=>({})};
global.matchMedia=()=>({matches:false});
global.requestAnimationFrame=f=>{draw=f;return 1};
global.Handbild={griffplatz:()=>({stunde:(camera,hand,v,opt)=>{arm=v;info=opt.griffInfo},freigeben(){}})};
global.Sound={audible:()=>zeit};
global.performance={now:()=>ms};
const bild=FokusBild.start();
const offen=a=>{ms+=a;draw(ms);};
let u=0;
for(const a of names)for(const b of names){
 if(c(a)===c(b))continue;
 bild.emZeige(a==='Em12'||b==='Em12');
 bild.griff(c(a));offen(400);assert.deepEqual(arm,pose(a));
 bild.griff(c(b));offen(170);assert.deepEqual([info.name,info.naechster,info.anteil],[c(a),c(b),.5]);
 offen(170);assert.deepEqual(arm,pose(b));
 for(const bpm of [55,156]){
   const p=FokusPlan.plan({pattern:'pop',chords:[c(a),c(b)]},0,bpm,2);
   bild.spielen(p,0);
   const beginn=p.hits.find(h=>h.chord===c(b)).zeit;
   const vorher=p.hits.filter(h=>h.zeit<beginn).at(-1);
   zeit=vorher.zeit;offen(20);assert.deepEqual(arm,pose(a));
   zeit=beginn-.080;offen(20);assert.equal(info.name,c(a));assert.equal(info.naechster,c(b));
   assert(info.anteil>0&&info.anteil<1);
   zeit=beginn;offen(20);assert.deepEqual(arm,pose(b));
   assert.equal(info.name,c(b));assert.equal(info.anteil,0);
   for(let d=0;d<4;d++){
    const [x,y,z]=Links.druckstelle(arm,d);
    assert([x,y,z].every(Number.isFinite));
    assert.equal(x,Links.druckpunkt(arm,d));
   }
   bild.spielen(null);offen(500);u++;
 }
}
console.log(u,'Griffwechselfolgen mit 55 und 156 BPM + manuelle Übergänge, GriffInfo und exakte Geometrie auf der Eins');
for(const zeige of [true,false]){
 bild.emZeige(zeige);bild.griff('frei');offen(400);
 bild.griff('A2');offen(120);assert.equal(info.name,'frei');assert.equal(info.naechster,'A2');offen(400);
 const h={griff:[[5,2]],chord:'A2',finger:'p'};
 bild.markiere(h,true);offen(100);
 assert.equal(info.string,5);assert.equal(info.fret,2);assert.equal(info.finger,zeige?1:2);
}
bild.aus();
for(const reduziert of [false,true]){
 global.matchMedia=()=>({matches:reduziert});
 let opts;
 Handbild.griffplatz=()=>({stunde:(kamera,hand,v,o)=>{assert(v.every(Number.isFinite));assert(hand.every(Number.isFinite));opts=o},freigeben(){}});
 const b=FokusBild.start();
 for(const tech of ['tap','bend','vibrato']){
   const tip=tech==='tap';
   const h={zeit:0,chord:'D',pegel:1,griff:[tip?[4,2]:[2,3]],bis:1.5,enden:{4:1.5,2:1.5},finger:'i',farbton:tip?null:tech};
   const plan={step:.4,bars:['D'],hits:[h],technik:tech,typ:'zupfen'};
   b.griff('D',tech);b.spielen(plan,0);
   for(zeit=-.1;zeit<=1.5;zeit+=.025){
     offen(25);assert.equal(opts.griffInfo,null);
     assert(opts.saitenzug>=0&&opts.saitenzug<=.63);
     if(reduziert||tip)assert.equal(opts.saitenzug,0);
   }
   b.spielen(null);offen(400);
 }
 b.aus();
}
console.log('Tapping, Bending, Vibrato mit und ohne reduzierte Bewegung geprüft');
