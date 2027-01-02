// erster Absatz, Auswahl und Datenpunkte der Artikel: node dmtext.mjs liste.json von bis
import {g} from '../../tk/g.mjs';import {readFileSync} from 'fs';const H=JSON.parse(readFileSync(process.argv[2],'utf8')).slice(+process.argv[3],+process.argv[4]);
const N=+(process.env.N||260);let i0=+process.argv[3];
for(let i=0;i<H.length;i+=20){const q='{'+H.slice(i,i+20).map((h,k)=>`a${k}:productByHandle(handle:${JSON.stringify(h)}){title descriptionHtml options{name optionValues{name}}}`).join(' ')+'}';const r=await g(q);H.slice(i,i+20).forEach((h,k)=>{const p=r['a'+k];if(!p){console.log(i0+i+k,'WEG',h);return}
 const t=p.descriptionHtml.replace(/<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();console.log(i0+i+k,p.title,'|',t.slice(0,N),'|',p.options.filter(o=>!/gr[öo]sse/i.test(o.name)).map(o=>o.name+': '+o.optionValues.map(v=>v.name).slice(0,9).join(', ')).join(' ; '))})}
