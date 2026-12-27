import fs from 'fs';import readline from 'readline';import {goldAngabe,massivGold,istSchmuck} from '../wtsg/automation/lib/gold_angaben.mjs';
// 1. alte Stände von heute: findet das Modul sie, und wie klingt es?
let a=0,b=0;const M=[];for(const l of fs.readFileSync('karat27-vorher.jsonl','utf8').trim().split('\n')){const p=JSON.parse(l);p.productType='Schmuck';p.options=p.options.map(o=>({name:o.name,values:o.optionValues.map(v=>v.name)}));a++;const x=goldAngabe(p);if(x)b++;else M.push(p.title)}
console.log('alte Stände',a,'erkannt',b,'nicht erkannt:',M.join(' | ').slice(0,700));
// 2. ganzer Katalog (Stand vor heute Mittag)
let n=0,t=0;const O=[];for await(const l of readline.createInterface({input:fs.createReadStream('frisch2.jsonl')})){const p=JSON.parse(l);if(!p.handle||!istSchmuck(p))continue;n++;p.options=p.options.map(o=>({name:o.name,values:o.optionValues.map(v=>v.name)}));const x=goldAngabe(p),m=massivGold(p);if(x||m){t++;O.push((m?'GANZ ':'')+p.title.slice(0,50)+' => '+(x?.title||'')+' '+(x?.werte||[]).map(w=>w.alt+'→'+w.neu).slice(0,3).join(', '))}}
console.log(n,t);console.log(O.slice(0,75).join('\n'));
