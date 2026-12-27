// Ausfuehrungen, die nur Verpackung oder Zubehoer sind: deutlich billiger als alle anderen und Name nach Verpackung/Teil. Nur lesen.
import {g} from '../tk/g.mjs';import fs from 'fs';
const R=/\b(box|karton|schachtel|verpackung|packaging|beutel|tasche|etui|sack|tüte|dose|kiste|hülle|geschenkbox|farbbox|zubehör|ersatz\w*|kabel|adapter|batterie\w*|akku|fernbedienung|ladegerät|netzteil|stecker|halterung|ständer|deckel|only|nur|ohne\b.*)\b/i;
const L=[];for(const l of fs.readFileSync('frisch4.jsonl','utf8').split('\n')){if(!l)continue;const d=JSON.parse(l);if(!d.handle)continue;const V=d.options.flatMap(o=>o.optionValues.map(v=>v.name));if(V.length>1&&V.some(v=>R.test(v)))L.push(d)}
console.log('Artikel',L.length);const O=[];
for(let i=0;i<L.length;i+=40){const {n}=await g('query($i:[ID!]!){n:nodes(ids:$i){... on Product{id handle title variants(first:100){nodes{id title price position availableForSale}}}}}',{i:L.slice(i,i+40).map(x=>x.id)});for(const p of n){if(!p)continue;const V=p.variants.nodes;if(V.length<2)continue;const P=V.map(v=>+v.price).sort((a,b)=>a-b);const m=P[Math.floor(P.length/2)];for(const v of V)if(R.test(v.title)&&+v.price<=0.72*m)O.push({h:p.handle,t:p.title,v:v.title,preis:+v.price,mitte:m,pos:v.position,id:v.id.split('/').pop(),n:V.length})}}
fs.writeFileSync('nurbox.json',JSON.stringify(O));console.log('Verdacht',O.length,'Artikel',new Set(O.map(o=>o.h)).size);
const G=new Map();for(const o of O){if(!G.has(o.h))G.set(o.h,[]);G.get(o.h).push(o)}
for(const [h,v] of [...G].sort((a,b)=>Math.min(...a[1].map(x=>x.pos))-Math.min(...b[1].map(x=>x.pos))))console.log(h.slice(0,42),'|',v[0].t.slice(0,40),'| Mitte',v[0].mitte,'|',v.map(x=>x.pos+':'+x.v.slice(0,40)+' '+x.preis).slice(0,4).join(' ; '));
process.exit(0)
