import {g} from '../tk/g.mjs';import fs from 'fs';const O=[];const L=fs.readFileSync('frbulk.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(d=>d.handle&&d.translations.some(t=>t.key==='body_html'));let i=0;
while(i<L.length){const t=L.slice(i,i+20);i+=20;const {n}=await g('query($i:[ID!]!){n:nodes(ids:$i){... on Product{id handle title tags descriptionHtml translations(locale:"fr"){key value outdated}}}}',{i:t.map(x=>x.id)});O.push(...n)}
fs.writeFileSync('frbody.json',JSON.stringify(O));console.log(O.length);
