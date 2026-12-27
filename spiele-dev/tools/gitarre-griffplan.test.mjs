// Verteiltes und gemischtes Üben der Akkorde, ohne Browser.
import fs from 'node:fs';import '../../gitarrenstudio-assets/griffplan.js';
const P=globalThis.GriffPlan;let ok=0,fehl=0;
const t=(n,b)=>{if(b)ok++;else{fehl++;console.log('FEHLER',n)}};
const spiele=(e,folge,tag)=>[...folge].reduce((a,x)=>P.notieren(a,x==='1',tag),e);
let e=spiele(null,'1',100);
t('ein Treffer genügt nicht',P.faellig(e,100));
e=spiele(e,'1',100);
t('zwei Treffer: morgen wieder',e.faellig===101&&!P.faellig(e,100)&&P.faellig(e,101));
t('mehr Treffer am selben Tag schieben nicht weiter',spiele(e,'111111',100).faellig===101);
let tag=101;const weg=[];
for(let i=0;i<5;i++){e=spiele(e,'11',tag);weg.push(e.faellig-tag);tag=e.faellig}
t('danach 3, 7, 14, 14 Tage',weg.join()==='3,7,14,14,14');
t('ein Fehltreffer kippt nichts',!P.faellig(spiele(e,'0',tag-5),tag-5));
const f=spiele(e,'00',tag-5);
t('zwei Fehltreffer: heute und von vorn',P.faellig(f,tag-5)&&f.stufe===0);
t('Fehler von gestern zählt heute nicht mit',spiele(spiele(e,'0',tag-5),'0',tag-4).stufe===4);
t('Treffer unterbricht die Fehler',spiele(e,'010',tag-5).stufe===4);
t('Treffer von gestern bestätigt heute nicht',P.faellig(spiele(spiele(null,'1',5),'1',6),6));
t('zurückgestellte Uhr sperrt nicht',P.faellig({...e,faellig:500},100));
t('kaputter Eintrag wird verworfen',P.lesen({stufe:'x'})===null&&P.lesen(null)===null&&P.lesen({...e,stufe:9})===null);
t('Eingabe bleibt unverändert',(()=>{const a=Object.freeze({...e});P.notieren(a,false,tag);return true})());
t('Text',P.wann({...e,faellig:101},100)==='morgen wieder'&&P.wann({...e,faellig:107},100)==='in 7 Tagen wieder'&&P.wann({...e,faellig:99},100)==='heute dran'&&P.wann(null,100)==='');
t('Tag ist der Kalendertag vor Ort',P.tag(new Date(2026,11,22,0,5))===P.tag(new Date(2026,11,22,23,55))&&P.tag(new Date(2026,11,23,0,5))===P.tag(new Date(2026,11,22,12))+1);
let gut=true,verschieden=new Set();
for(let i=0;i<400;i++){
  const r=P.runde([['C'],['G','D'],['Em','Am','D','G','C']][i%3],['E'],['Em','Am','D'],'Em');
  const arten=new Set(r);verschieden.add(r.join());
  if(r[0]==='Em'||r.some((k,j)=>k===r[(j+1)%r.length])||r.length!==arten.size*2||arten.size<3||arten.size>4)gut=false;
}
t('Runde ohne Doppel, je Griff zweimal, 3 bis 4 Griffe',gut);
t('Runden wechseln',verschieden.size>30);
t('fällige Griffe sind dabei',['C','G'].every(k=>P.runde(['C','G'],['E','A'],['Em','Am','D']).includes(k)));
const fest=P.runde([],[],['Em','Am','D'],'Em',()=>0);
t('auch mit festem Zufall gültig',fest[0]!=='Em'&&fest.every((k,j)=>k!==fest[(j+1)%fest.length]));
const lies=n=>fs.readFileSync(new URL('../../'+n,import.meta.url),'utf8');
const html=lies('gitarrenstudio.html');
t('griffplan lädt vor grifftrainer',html.indexOf('/griffplan.js?')>0&&html.indexOf('/griffplan.js?')<html.indexOf('/grifftrainer.js?'));
console.log(ok+' ok, '+fehl+' Fehler');process.exit(fehl?1:0);
