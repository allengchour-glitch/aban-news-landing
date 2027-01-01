// Wortweise Unterschiede alt -> neu ueber alle Texte, gezaehlt, mit Umgebung
import fs from 'fs';import {html,setzeUml} from './vokabel_regeln.mjs';
setzeUml(JSON.parse(fs.readFileSync('umlaut.json','utf8')));
const A=new Map(fs.readFileSync('../bildmodell/aktiv.jsonl','utf8').split('\n').filter(Boolean).map(l=>{const p=JSON.parse(l);return[p.id,p]}));
const C=new Map();const T=s=>[...s.matchAll(/>([^<]+)</g)].map(m=>m[1]).join(' ¶ ').split(/\s+/).filter(Boolean);
function diff(a,b){let i=0;const out=[];let j=0;
 while(i<a.length||j<b.length){if(a[i]===b[j]){i++;j++;continue}
  // naechste gemeinsame Stelle suchen
  let f=null;for(let d=1;d<40&&!f;d++)for(let x=0;x<=d;x++){const y=d-x;if(a[i+x]!==undefined&&a[i+x]===b[j+y]&&(a[i+x+1]===b[j+y+1])){f=[x,y];break}}
  if(!f)f=[a.length-i,b.length-j];
  out.push([a.slice(Math.max(0,i-2),i).join(' '),a.slice(i,i+f[0]).join(' '),b.slice(j,j+f[1]).join(' '),a.slice(i+f[0],i+f[0]+2).join(' ')]);i+=f[0];j+=f[1]}
 return out}
for(const l of fs.readFileSync('texte.jsonl','utf8').split('\n')){if(!l)continue;const p=JSON.parse(l);const a=A.get(p.id);if(!a)continue;
 const kind=/baby|kinder|m[aä]dchen|jungen/i.test(a.title+' '+(a.productType||''));const neu=html(p.descriptionHtml,a.productType||'',kind);if(neu===p.descriptionHtml)continue;
 for(const [v,x,y,n] of diff(T(p.descriptionHtml),T(neu))){const k=x+' => '+y;const c=C.get(k)||{n:0,b:[],h:a.handle};c.n++;if(c.b.length<2)c.b.push(v+' ['+y+'] '+n);C.set(k,c)}}
const L=[...C.entries()].sort((a,b)=>b[1].n-a[1].n);fs.writeFileSync('vokdiff.json',JSON.stringify(L));
const f=process.argv[2]?new RegExp(process.argv[2]):null;const ohne=process.argv[4]?new RegExp(process.argv[4]):null;
const S=L.filter(([k])=>(!f||f.test(k))&&(!ohne||!ohne.test(k)));console.log(L.length,S.length);for(const [k,c] of S.slice(0,+(process.argv[3]||80)))console.log(c.n+'x',k.slice(0,150),'|',c.b[0].slice(0,120));
