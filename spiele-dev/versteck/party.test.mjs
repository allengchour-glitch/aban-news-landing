import test from 'node:test';
import assert from 'node:assert/strict';
import {auswahl,wertung} from '../../js/versteck/party.mjs';
import {karte} from '../../js/versteck/runde.mjs';
import {orte} from '../../js/versteck/stadt.mjs';

test("Zehn Runden mit je drei ungespielten Vorschlägen",()=>{
  const pool=Array.from({length:20},(_,i)=>i),bisher=[];
  for(let i=0;i<10;i++){
    const w=auswahl(pool,bisher);
    assert.equal(new Set(w).size,3);
    assert.ok(w.every(k=>!bisher.includes(k)));
    bisher.push(w[1]);
  }
});
test("Jeder Tisch zählt einmal, Gäste können keinen fremden Tisch werten",()=>{
  const ids=["host","a","b","c"];
  const f={fertig:[],rang:ids.map(id=>({id,punkte:0,rekord:0,serie:0,comeback:0}))};
  for(const [wer,n] of [["a",1],["fremd",1],["host",3],["b","2"]])assert.equal(wertung(f,ids,wer,n),false);
  assert.ok(wertung(f,ids,"host",2));
  assert.equal(wertung(f,ids,"host",1),false);
  assert.ok(wertung(f,ids,"b",0));
  assert.deepEqual(f.rang.map(p=>p.punkte),[0,3,1,1]);
  f.fertig=[];
  assert.ok(wertung(f,ids,"host",1));
  assert.equal(f.rang[0].comeback,1);
});
test("Die Hauptstraße und alle sechs Eingänge sind frei. Gebäude blockieren.",()=>{
  const {frei}=karte(6,11,true);
  for(let z=-9;z<10;z+=.1)assert.ok(frei(0,z));
  for(const [x,z] of orte){
    assert.ok(!frei(x,z));
    for(let i=0;i<=2;i+=.1)assert.ok(frei(Math.sign(x)*i,z));
  }
});

test("Nach einem App-Wechsel wartet der Gast auf eine Antwort, tote Kanäle werden ersetzt",async t=>{
  const {netz}=await import('../../js/versteck/netz.mjs');
  const {EventEmitter}=await import('node:events');
  let zeit=30000,pruefe,sichtbar,peer,aktiv,anfragen=0;
  const original=new Map();
  const set=(k,v)=>{original.set(k,globalThis[k]);globalThis[k]=v};
  t.after(()=>{for(const [k,v] of original)if(v===undefined)delete globalThis[k];else globalThis[k]=v});
  t.mock.method(Date,'now',()=>zeit);
  set('setInterval',fn=>{pruefe=fn});
  set('document',{hidden:false,addEventListener:(name,fn)=>sichtbar=fn});
  set('addEventListener',()=>{});
  set('Peer',class extends EventEmitter{
    constructor(){super();peer=this;this.open=true}
    connect(){
      aktiv=Object.assign(new EventEmitter(),{open:true,send:()=>anfragen++,close(){this.open=false}});
      return aktiv;
    }
  });
  const n=netz("test",false,()=>{},()=>{},()=>{},()=>{});
  peer.emit("open");aktiv.emit("open");
  document.hidden=true;zeit+=90000;pruefe();
  assert.equal(anfragen,0);
  document.hidden=false;sichtbar();
  assert.equal(anfragen,1);assert.ok(n.offen);
  aktiv.emit("data",{pong:true});zeit+=8000;pruefe();
  assert.equal(anfragen,1);assert.ok(n.offen);
  const alt=aktiv;
  zeit+=20000;pruefe();zeit+=8000;pruefe();
  assert.equal(alt.open,false);assert.notEqual(aktiv,alt);
});
