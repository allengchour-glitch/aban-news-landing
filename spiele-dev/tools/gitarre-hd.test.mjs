// node --test spiele-dev/tools/gitarre-hd.test.mjs
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';

function lade(name,fenster){
  const datei=new URL('../../gitarrenstudio-assets/'+name+'.js',import.meta.url);
  fenster.window=fenster;
  runInNewContext(readFileSync(datei,'utf8'),fenster,{filename:name+'.js'});
}

test('HD lässt sich teilen, dauerhaft wählen und auch ohne Speicher abschalten',()=>{
  const werte=new Map();
  const speicher={getItem:k=>werte.get(k),setItem:(k,v)=>werte.set(k,v)};
  function kamera(search,localStorage=speicher){
    const w={location:{search},URLSearchParams,localStorage};
    lade('nah',w);
    return w.Nah;
  }
  assert.equal(kamera('').hd,false);
  assert.equal(kamera('?hd=1').hd,true);
  assert.equal(werte.size,0);
  kamera('').setHD(true);
  assert.equal(kamera('').hd,true);
  assert.equal(kamera('?hd=0').hd,false);
  assert.equal(kamera('?hd=ungültig').hd,true);
  const privat=kamera('?hd=1',{setItem(){throw Error('Kein Speicher')}});
  privat.setHD(false);
  assert.equal(privat.hd,false);
  assert.equal(kamera('').hd,true);
});

test('Kamerawechsel ändert den Hinweis und lässt Anschlag und Griff unverändert',()=>{
  let zeit=0,info,bild;
  const element=()=>({classList:{add(){}},addEventListener(){},setAttribute(){}});
  const knoepfe=['links','rechts','lehrer'].map(cam=>({...element(),dataset:{cam}}));
  const w={
    document:{getElementById:element,querySelectorAll:()=>knoepfe,addEventListener(){}},
    matchMedia:()=>({matches:false}),cancelAnimationFrame(){},clearTimeout(){},addEventListener(){},
    Saitenanzeige:()=>({zeige:k=>{info=k},aus:()=>{info=null}}),
    Nah:{create:()=>({draw:(view,r,l,pose)=>{bild={view,r,l,anschlag:pose.impact}}})},
    Sound:{paused:()=>true,bewegungszeit:()=>zeit,audible:()=>zeit}, SAITE:[]
  };
  w.atob=atob;
  for(const datei of ['links','rechts','bewegung'])lade(datei,w);
  const takt=(muster,t)=>{
    zeit=t;
    w.Handbild.reset(muster,60,4,true);
    w.Handbild.run(muster,60,{start:0,interval:1,steps:4,now:()=>zeit},1);
  };
  for(const [muster,t,schlag,griff] of [['KKKN',0,'K','M'],['KTSK',1,'T','M'],['ETAT',1,'T','E'],['ETAT',3,'T','A']]){
    takt(muster,t);
    knoepfe[1].onclick();
    assert.equal(info,schlag);
    const {l,r}=bild;
    knoepfe[0].onclick();
    assert.equal(info,griff);
    assert.equal(bild.anschlag,schlag);
    assert.deepEqual(bild.l,l);
    assert.deepEqual(bild.r,r);
    knoepfe[2].onclick();
    assert.equal(info,schlag);
  }
  zeit=3.8;
  w.Handbild.wake();
  assert.equal(info,null);
});
