import {test} from 'node:test'
import assert from 'node:assert/strict'
import {Spiel,hash,oeffne} from './server.mjs'
import {openLand,originWorld,naechsterPlatz,validWorld} from './regeln.mjs'
import {Runde} from './raum.mjs'
const chef={nr:0,code:await hash('Leitung')},gast={nr:1,code:await hash('Gast')}
const jetzt=1711168000000
async function anfang(){
 const store={
  schreiben(d,termin){this.d=d;this.termin=termin},
  lesen(){return this.d}
 }
 const s=new Spiel(store)
 const w=originWorld(7171)
 openLand(w.cities[0]).auto=false
 assert.ok(await s.gruenden(w,chef.code,15,jetzt))
 const r=await s.auftrag(chef,{v:1,art:'sitz',ziel:1,code:gast.code},jetzt)
 assert.ok(!r.error)
 return {s,store}
}
test('Ohne Browser über Mitternacht, Weckruf doppelt, Neustart, Pause und Fortsetzung',async()=>{
 const {s,store}=await anfang()
 const t=store.termin
 assert.ok(t>jetzt&&t<=jetzt+900000)
 const neu=new Spiel(store)
 await neu.laden()
 assert.ok(await neu.tick(t))
 assert.equal(neu.w.day,s.w.day+1)
 assert.equal(store.termin,t+900000)
 assert.equal(await neu.tick(t),false)
 assert.ok(validWorld(await oeffne(store.d.paket)))
 assert.equal(neu.platz(gast.code),1)
 assert.ok(!(await neu.auftrag(chef,{art:'tempo',v:3,min:0},t)).error)
 assert.equal(store.termin,null)
 assert.ok(!await neu.tick(t+86400000))
 assert.ok(!(await neu.auftrag(chef,{art:'tempo',v:4,min:5},t+86400000)).error)
 assert.equal(store.termin,t+86400000+300000)
})
test('Ein Bauplatz und zwei Aufträge derselben Version, Kosten genau einmal',async()=>{
 const {s,store}=await anfang()
 const alt=s.w.cities[0],{x,z}=naechsterPlatz(structuredClone(alt))
 const a={art:'stadt',v:2,m:{a:'farmstead',city:0,x,z,v:''}}
 const gast2={nr:2,code:await hash('Gast2')}
 await s.auftrag(chef,{v:2,art:'sitz',ziel:2,code:gast2.code},jetzt)
 a.v=3
 assert.ok(!(await s.auftrag(gast,a,jetzt)).error)
 assert.ok((await s.auftrag(gast2,a,jetzt)).error)
 assert.ok((await s.auftrag(gast2,{...a,v:4},jetzt)).error)
 const neu=new Spiel(store)
 await neu.laden()
 const c=neu.w.cities[0]
 assert.equal(c.frontier.lots.length,1)
 assert.equal(c.origin.wood,alt.origin.wood-4)
 assert.equal(c.origin.stone,alt.origin.stone-2)
 assert.equal(neu.m.v,4)
})
test('Fremde Plätze, Tempo, Austausch der Welt, gelöschter Zugang',async()=>{
 const {s}=await anfang()
 for(const d of [{art:'sitz',ziel:2,code:await hash('neu')},{art:'tempo',min:0},{art:'stadt',m:{city:0,a:'speed',v:'0'}},{art:'laden',m:{welt:{}}}]){
  assert.ok((await s.auftrag(gast,{...d,v:2},jetzt)).error)
 }
 assert.equal(s.m.v,2)
 await s.auftrag(chef,{art:'sitz',v:2,ziel:1,code:null},jetzt)
 assert.equal(s.platz(gast.code),-1)
 assert.ok((await s.auftrag(gast,{art:'stadt',v:3,m:{city:0,a:'pioneers',v:'on'}},jetzt)).error)
})
test('Speicherfehler erteilt keine Quittung und verändert nichts',async()=>{
 const {s,store}=await anfang()
 store.schreiben=()=>{throw Error('voll')}
 await assert.rejects(s.auftrag(gast,{art:'stadt',m:{a:'pioneers',v:'on',city:0},v:2},jetzt))
 assert.equal(s.w.cities[0].frontier.auto,false)
 assert.equal(s.m.v,2)
})
test('Koop unter Gästen mit eigenem Hof und bestätigter Speicherung vor der Antwort',async()=>{
 const {s}=await anfang()
 const daten=[],c={send(d){daten.push(typeof d==='string'?JSON.parse(d):d)},deserializeAttachment(){return gast}}
 const r=new Runde(s,()=>[c])
 r.eintritt(c,gast,jetzt)
 for(let k=0;k<36&&!s.w.cities[0].heime?.length;k++){
  await r.nachricht(c,{t:'auftrag',id:k+1,v:2,art:'arbeit',m:{art:'heim',city:0,was:'beziehen',k,v:-1}},jetzt+500*k)
 }
 const h=s.w.cities[0].heime[0]
 assert.equal(h.id,s.m.leute[1].heim)
 assert.equal(daten.at(-1).t,'antwort')
 assert.equal(daten.at(-1).v,3)
 assert.equal((await oeffne(daten.at(-2))).cities[0].heime[0].id,h.id)
})
