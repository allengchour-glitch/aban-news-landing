// node hl/livetit.mjs liste.json aus.json   liest Titel, Status, Typ der Artikel frisch aus dem Shop
import fs from 'node:fs'; import {g} from '../../tk/g.mjs';
const L=JSON.parse(fs.readFileSync(process.argv[2])), H=[...new Set(L.map(x=>typeof x==='string'?x:x.h))], A={};
for(let i=0;i<H.length;i+=40){const T=H.slice(i,i+40);
  const q='query{'+T.map((h,k)=>`p${k}:productByIdentifier(identifier:{handle:${JSON.stringify(h)}}){id handle title status productType options{name optionValues{name}}}`).join(' ')+'}';
  const d=await g(q,{}); const D=d.data||d; for(const k in D)if(D[k])A[D[k].handle]=D[k]}
fs.writeFileSync(process.argv[3],JSON.stringify(A)); console.log(Object.keys(A).length,'von',H.length)
