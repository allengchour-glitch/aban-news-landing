// node --test spiele-dev/tools/gitarre-schlagmuster.test.mjs
import { readFileSync } from 'node:fs';
import { createContext, runInContext } from 'node:vm';
import assert from 'node:assert/strict';
import test from 'node:test';
const ordner=new URL('../../gitarrenstudio-assets/',import.meta.url);
const w={atob,document:{},addEventListener(){}};w.window=w;createContext(w);
for(const f of ['links','rechts','beatcheck','schlagmuster'])runInContext(readFileSync(new URL(f+'.js',ordner),'utf8'),w);
const S=w.Schlagmuster,flach=x=>JSON.parse(JSON.stringify(x));
const C='x32010',G='320003',D='xx0232';

test('Jedes Muster hat acht Achtel, auf der Zählzeit ab, auf dem Und auf',()=>{
  for(const [name,m] of Object.entries(S.muster)){
    assert.match(m,/^D[DU.]{7}$/,name);
    [...m].forEach((z,i)=>assert.ok(z==='.'||(z==='D')===(i%2===0),name+' '+i));
  }
  assert.equal(S.zaehlzeit(0),'1');assert.equal(S.zaehlzeit(5),'3 und');
});

test('Abschlag von der tiefsten Saite des Griffs, Aufschlag nur auf den dünnen',()=>{
  assert.deepEqual(flach(S.griff(C,false)),[[5,3],[4,2],[3,0],[2,1],[1,0]]);
  assert.deepEqual(flach(S.griff(G,true)),[[1,3],[2,0],[3,0],[4,0]]);
  assert.deepEqual(flach(S.griff(D,true)),[[1,2],[2,3],[3,2],[4,0]]);
});

test('Zeiten und Zahl der Schläge stimmen über mehrere Takte',()=>{
  const n=S.noten([C,G],.5,'pop');
  assert.deepEqual(flach(n.map(x=>x.zeit)),[0,.5,.75,1.25,1.5,1.75,2,2.5,2.75,3.25,3.5,3.75]);
  assert.equal(S.noten([C,G],1,'achtel').length,16);
  assert.equal(S.noten([C],1,'zupfen').length,0);
  assert.ok(n.every(x=>x.pegel>0&&x.pegel<=1&&x.plektrum));
  assert.ok(n.filter(x=>x.auf).every(x=>x.pegel<.8));
});

test('Eine Saite klingt bis zum nächsten Anschlag, Bässe über den Aufschlag hinweg',()=>{
  const n=S.noten([C,G],1,'achtel');
  assert.equal(n[0].enden[5],1);      // Bass erst beim nächsten Abschlag
  assert.equal(n[0].enden[1],.5);     // hohe e schon beim Aufschlag
  assert.equal(n[7].enden[1],4);      // Griffwechsel beendet alles
  assert.equal(n[6].enden[5],4);
  assert.equal(n[15].enden[1],8);     // am Ende der Folge
  assert.equal(S.noten([C],1,'schlag')[0].enden[5],2.7);
  for(const x of n)assert.equal(x.bis,Math.max(...Object.values(x.enden)));
});

test('Beim Griffwechsel verstummen auch Saiten, die der neue Griff nicht spielt',()=>{
  const n=S.noten([C,D],1,'viertel');
  assert.equal(n[3].enden[5],4);
  // Bei schnellem Tempo endet der einzelne Schlag vor der Anzeigegrenze.
  const s=S.noten([C],.2,'schlag');
  assert.equal(S.klang(s,.5).length,5);
  assert.equal(S.klang(s,.6).length,0);
});

test('Sichtbar klingende Saiten folgen Durchgang und Ende',()=>{
  const n=S.noten([C,G],1,'achtel');
  assert.deepEqual(flach(S.klang(n,.02).map(k=>k.nr)),[5,4]);
  const auf=flach(S.klang(n,.6));
  assert.deepEqual(auf.map(k=>k.nr).sort(),[1,2,3,4,5]);
  assert.ok(Math.abs(auf.find(k=>k.nr===1).alter-.1)<1e-9);
  assert.ok(Math.abs(auf.find(k=>k.nr===5).alter-.6)<1e-9);
  assert.ok(S.klang(n,4.2).every(k=>+G[6-k.nr]===k.bund));
});

test('Die Plektrumspitze trifft auch im schnellsten Muster jede Saite',()=>{
  const n=S.noten([C,G],60/112,'achtel');
  for(let i=0;i<n.length-1;i++){
    const luecke=n[i+1].zeit-n[i].zeit;
    n[i].griff.forEach(([nr],j)=>{
      const [x,y,z]=w.Rechts.plektrum(n[i].strich,n[i+1].strich,j*.015,luecke-j*.015).plektrum.spitze;
      assert.ok(Math.abs(y-(nr-3.5)*(1.10-.40*x/64.8))<.03&&z<1.1,`Schlag ${i}, Saite ${nr}`);
    });
  }
});

test('Trainer kennt genau die Muster, die im Menü stehen',()=>{
  const html=readFileSync(new URL('../gitarrenstudio.html',ordner),'utf8');
  const wahl=html.match(/<select id="gArt"[\s\S]*?<\/select>/)[0];
  const werte=[...wahl.matchAll(/value="(\w+)"/g)].map(m=>m[1]);
  assert.deepEqual(werte,['zupfen','plektrum',...Object.keys(S.muster),'lupe']);
  assert.ok(html.indexOf('schlagmuster.js')<html.indexOf('assets/grifftrainer.js'));
});

// Zwei Takte Pop bei 60 BPM, je Schlag eine Abweichung in Sekunden, null = ausgelassen.
const step=.5;
function hoeren(name,{ab={},extra=[],bpm=60}={}){
  const form=S.muster[name].repeat(2),hits=[...extra];
  [...form].forEach((z,i)=>{if(z!=='.'&&ab[i]!==null)hits.push(i*step+(ab[i]||0))});
  const m=w.Beatcheck.evaluate(form,step,hits.sort((a,b)=>a-b));
  return S.urteil(name,{...m,step,bpm});
}
const alle=(d,form='pop')=>Object.fromEntries([...S.muster[form].repeat(2)].map((z,i)=>[i,d(z,i)]));

test('Urteil: alles im Takt gibt Lob und fünf Schläge mehr',()=>{
  const u=hoeren('pop');
  assert.equal(u.stimme,36);assert.equal(u.nextBpm,65);assert.equal(u.langsamer,undefined);
  assert.match(u.message,/^Alle 12 Schläge/);
  const schnell=hoeren('pop',{bpm:138});
  assert.equal(schnell.nextBpm,undefined);assert.equal(schnell.stimme,undefined);
});

test('Urteil: nennt den fehlenden Schlag mit Platz und Takt',()=>{
  const eins=hoeren('pop',{ab:{11:null}});
  assert.match(eins.message,/^Der Aufschlag auf «2 und» fehlt im zweiten Takt\. Streif/);
  assert.equal(eins.stimme,40);assert.equal(eins.langsamer,52);assert.equal(eins.nextBpm,undefined);
  assert.match(eins.message,/11 von 12/);
  assert.match(hoeren('pop',{ab:{2:null,10:null,5:.09}}).message,/^Der Abschlag auf «2» fehlt in beiden Takten/);
  assert.match(hoeren('viertel',{ab:{4:null}}).message,/^Der Abschlag auf «3» fehlt im ersten Takt/);
});

test('Urteil: früh und spät mit Millisekunden',()=>{
  const f=hoeren('pop',{ab:{6:-.09}});
  assert.match(f.message,/«4» kommt rund 90 ms zu früh im ersten Takt\. Warte/);
  assert.equal(f.stimme,38);assert.equal(f.langsamer,60);
  const s=hoeren('pop',{ab:{2:.08,10:.1}});
  assert.match(s.message,/«2» kommt rund 90 ms zu spät in beiden Takten\. Hol/);assert.equal(s.stimme,39);
  assert.match(hoeren('pop',{ab:{3:.1,5:.1}}).message,/zu langsam um/);
  assert.match(hoeren('pop',{ab:{3:-.1,5:-.1}}).message,/zu schnell um/);
  assert.doesNotMatch(hoeren('pop',{ab:{2:.1,5:.1}}).message,/kehrt/);
  assert.equal(hoeren('pop',{ab:{0:.1,2:-.1,3:.1,4:0,5:.1}}).langsamer,52);
});

test('Urteil: der schwächste Platz zählt, dann der fehlende Schlag',()=>{
  assert.match(hoeren('pop',{ab:{2:null,5:.1,13:.1}}).message,/«3 und» kommt.*in beiden/);
  assert.match(hoeren('pop',{ab:{2:.1,5:null}}).message,/«3 und» fehlt/);
  // Am selben Platz einmal früh, einmal spät: nicht zusammenzählen.
  assert.match(hoeren('pop',{ab:{2:.1,10:-.1}}).message,/100 ms zu spät im ersten Takt/);
  assert.doesNotMatch(hoeren('pop',{ab:{3:.1,11:.1,2:.1}}).message,/kehrt/);
});

test('Urteil: überall gleich weit daneben ist kein Fehler im Muster',()=>{
  const u=hoeren('pop',{ab:alle(()=>.08)});
  assert.match(u.message,/gleichmässig.*80 ms hinter.*Bluetooth/);assert.equal(u.stimme,39);assert.equal(u.langsamer,undefined);
  assert.match(hoeren('pop',{ab:alle(()=>-.08)}).message,/80 ms vor dem Klick\. Warte/);
  assert.doesNotMatch(hoeren('pop',{ab:alle(z=>z==='U'?.15:.06)}).message,/gleichmässig/);
  assert.doesNotMatch(hoeren('pop',{ab:{...alle(()=>.08),7:null}}).message,/gleichmässig/);
});

test('Urteil: Schlag in der Lücke, doppelter Anschlag, fast nichts gehört',()=>{
  const l=hoeren('pop',{extra:[4*step,12*step+.02]});
  assert.match(l.message,/Auf «3» höre ich aber einen Schlag zu viel/);assert.equal(l.stimme,37);assert.equal(l.nextBpm,undefined);
  assert.match(hoeren('achtel',{extra:[2*step+.2]}).message,/einen weiteren Anschlag/);
  const stumm=hoeren('pop',{ab:alle(()=>null)});
  assert.match(stumm.message,/keinen Schlag gehört/);assert.equal(stumm.stimme,undefined);assert.equal(stumm.nextBpm,undefined);
  const w1=hoeren('pop',{ab:alle((z,i)=>i>6?null:0)});
  assert.match(w1.message,/nur 5 von 12/);assert.equal(w1.langsamer,50);
  assert.equal(hoeren('pop',{ab:alle(()=>null),extra:[0],bpm:36}).langsamer,30);
});

test('Urteil kommt ohne Eszett aus',()=>assert.doesNotMatch(readFileSync(new URL('schlagmuster.js',ordner),'utf8'),/\u00df/));
