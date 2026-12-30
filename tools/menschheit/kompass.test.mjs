import test from 'node:test'
import assert from 'node:assert/strict'
import {pruefeOrt,auswahl,anordnung} from '../../assets/menschheit/v19/kompass.js'

const ort={art:'ego',city:0,x:-2.47,y:1.7,z:25}
test('Nur gerundete Koordinaten in der Spielwelt und bekannte Ansichten',()=>{
 assert.deepEqual(pruefeOrt({...ort,name:'fremd',nr:0,darf:true}),{...ort,x:-2.5})
 for(const art of ['innen','pause'])assert.deepEqual(pruefeOrt({...ort,art}),{city:0,art})
 for(const v of [{city:-1},{city:'0'},{art:'constructor'},{art:'__proto__'},{y:NaN},{z:1e10},{x:Infinity},{x:null}]){
  assert.equal(pruefeOrt({...ort,...v}),null)
 }
})
test('Kampagne am echten Ort, ältere Gäste auch ohne Ort',()=>{
 const alt={city:0,art:'geschichte'}
 assert.deepEqual(pruefeOrt(alt),alt)
 assert.deepEqual(pruefeOrt({...ort,...alt,id:26,name:'nicht übernehmen'}),{...ort,...alt,x:-2.5,id:26})
 assert.equal(pruefeOrt({...ort,...alt,z:Infinity}),null)
})
test('Eigener Platz und doppelte oder unbekannte Gäste erscheinen nie',()=>{
 const p=nr=>({nr,name:'Frieda',ort})
 assert.deepEqual(auswahl([p(0),p(1),p(2),p(2),p(7)],1).map(p=>p.nr),[0,2])
 assert.equal(auswahl(Array(6).fill(p(1)),0).length,0)
 assert.equal(auswahl([{nr:4,name:'x'.repeat(100),ort}],0)[0].name.length,24)
 assert.deepEqual(auswahl([p(0),p(1),p(2),p(3),p(4)],0).map(p=>p.nr),[1,2,3,4])
})
test('Vier Personen am gleichen Ort bleiben getrennt und erreichbar',()=>{
 for(const [w,h] of [[320,568],[390,740],[740,360],[1280,720]]){
  for(const sichtbar of [true,false]){
   const pins=[]
   for(let i=0;i<4;i++){
    const a=anordnung({visible:sichtbar,x:w/2,y:h/2,winkel:Math.PI},w,h,pins)
    assert.ok(a.x>50&&a.x<w-50&&a.y>57&&a.y<h-57)
    for(const p of pins.slice(0,-1))assert.ok(Math.abs(p.y-a.y)>=40||Math.abs(p.x-a.x)>=100)
   }
  }
 }
})
test('Richtung hinter der Kamera bleibt im Blickfeld',()=>{
 for(const [winkel,x,y] of [[0,0,-1],[Math.PI,0,1],[-Math.PI/2,-1,0],[Math.PI/2,1,0]]){
  const p=anordnung({visible:false,winkel},390,780,[])
  assert.ok(x?p.x*x>195*x:p.y*y>390*y)
 }
})

test('Stadtfigur hat dieselbe Position und Kennung wie in der Ego-Perspektive',()=>{
 const p={city:0,art:'figur',x:3.122,z:7.043,y:1.78,boden:.15,a:3.14,k:2,id:34}
 assert.deepEqual(pruefeOrt(p),{...p,x:3.1,z:7,y:1.8,boden:.2,a:3.1})
 const ohne={city:0,art:'figur',x:3.1,z:7,y:1.8}
 assert.deepEqual(pruefeOrt({...p,boden:999,a:NaN,id:'Fremd',k:-1}),ohne)
 assert.deepEqual(pruefeOrt({...p,art:'karte'}),{...ohne,art:'karte'})
 assert.deepEqual(auswahl([{nr:1,name:'Ada',ort:p}],0)[0].ort,pruefeOrt(p))
})

test('Nur Handhaltung und Fortschritt reisen mit, keine Aufträge, Mengen oder fremden Ziele',()=>{
 const hand={art:'holz',t:42,bau:true,ablegen:false}
 const quelle={...ort,hand:{...hand,ziel:17,was:'bauen',menge:9}}
 const gast=auswahl([{nr:2,name:'Anne',ort:quelle}],0)[0]
 assert.deepEqual(gast.ort.hand,hand)
 assert.deepEqual(pruefeOrt(gast.ort).hand,hand)
 for(const a of [{t:-1},{t:101},{t:1.2},{art:'sonstiges'},{bau:false,ablegen:true},{ablegen:1}])
  assert.equal(pruefeOrt({...ort,hand:{...hand,...a}}).hand,undefined)
 for(const a of [{art:'karte'},{art:'geschichte'},{pferd:0,hof:2},{boot:1,hof:1}])
  assert.equal(pruefeOrt({...quelle,...a}).hand,undefined)
})
