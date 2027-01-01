import fs from 'fs';import {html,setzeUml} from './vokabel_regeln.mjs';
setzeUml(JSON.parse(fs.readFileSync('umlaut.json','utf8')));
const A=new Map(fs.readFileSync('../bildmodell/aktiv.jsonl','utf8').split('\n').filter(Boolean).map(l=>{const p=JSON.parse(l);return[p.id,p]}));
let n=0,ge=0;const P=new Map();const zahl=new Map();
for(const l of fs.readFileSync('texte.jsonl','utf8').split('\n')){if(!l)continue;const p=JSON.parse(l);const a=A.get(p.id);if(!a)continue;n++;
 const kind=/baby|kinder|m[aä]dchen|jungen/i.test(a.title+' '+(a.productType||''));const neu=html(p.descriptionHtml,a.productType||'',kind);if(neu===p.descriptionHtml)continue;ge++;
 // Textknoten vergleichen
 const T=s=>[...s.matchAll(/>([^<]+)</g)].map(m=>m[1]);const x=T(p.descriptionHtml),y=new Set(T(neu)),x0=new Set(x);
 for(const t of T(neu))if(!x0.has(t)){const alt=x[T(neu).indexOf(t)];const k=t.trim().slice(0,150);zahl.set(k,(zahl.get(k)||0)+1);if(!P.has(k))P.set(k,[a.handle,(alt||'').trim().slice(0,150)])}}
console.log({n,ge,knoten:P.size});
const K=[...P.entries()];const s=+(process.argv[2]||1);let r=s;const rnd=()=>(r=(r*1103515245+12345)&0x7fffffff)/0x7fffffff;
for(let i=0;i<+(process.argv[3]||45);i++){const [k,[h,alt]]=K[Math.floor(rnd()*K.length)];console.log('A:',alt.slice(0,130));console.log('N:',k.slice(0,130))}
