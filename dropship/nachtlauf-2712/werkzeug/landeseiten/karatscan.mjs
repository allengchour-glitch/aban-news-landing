import fs from 'fs';import readline from 'readline';import {PRUEF} from '../wtsg/dropship/gold-bazg-1711/karat-werkzeug/regeln.mjs';
const O=[];const fertig=new Set(JSON.parse(fs.readFileSync('karatneu.json','utf8')));let n=0;
for await(const l of readline.createInterface({input:fs.createReadStream('frisch2.jsonl')})){const d=JSON.parse(l);if(!d.handle)continue;const c=d.category?.fullName||'';if(!/Jewelry|Watch|Cufflink|Accessories|Hair/.test(c)||/Pet|Phone|Computer|Electronics|Vehicle/.test(c))continue;n++;if(fertig.has(d.handle))continue;
 const s=d.title+' || '+(d.seo?.title||'')+' || '+(d.seo?.description||'')+' || '+(d.descriptionHtml||'').split(/🛡️|<!-- ls-xsell/)[0].replace(/<[^>]+>/g,' ').replace(/\s+/g,' ')+' || '+d.options.flatMap(o=>o.optionValues.map(v=>v.name)).join(' · ');
 const m=PRUEF.exec(s);if(m)O.push([d.handle,d.title,s.slice(Math.max(0,m.index-45),m.index+45)])}
console.log(n,O.length);for(const x of O.slice(0,90))console.log(x[0].slice(0,50),'|',x[1].slice(0,46),'|',x[2]);fs.writeFileSync('karatrest.json',JSON.stringify(O.map(x=>x[0])));
