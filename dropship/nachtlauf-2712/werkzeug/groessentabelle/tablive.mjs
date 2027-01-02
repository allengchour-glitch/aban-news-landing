// Grössentabellen lesen, wie sie im Shop stehen: node hl/tablive.mjs ids.json ziel.jsonl
import {g} from '../../tk/g.mjs';import fs from 'fs';const I=JSON.parse(fs.readFileSync(process.argv[2])),Z=process.argv[3];fs.writeFileSync(Z,'');let k=0,n=0,t=0;const s=ms=>new Promise(r=>setTimeout(r,ms));
const G=async(q,v)=>{for(let i=0;i<20;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|Throttled|fetch failed|50[234]/i.test(e.message))throw e;await s(1500)}};
await Promise.all([1,2,3,4].map(async()=>{for(;;){const a=k;k+=50;if(a>=I.length)return;const d=await G('query($i:[ID!]!){nodes(ids:$i){... on Product{id handle title status descriptionHtml}}}',{i:I.slice(a,a+50)});
 for(const p of d.nodes){if(!p)continue;n++;const m=p.descriptionHtml.match(/<div class="lx-groesse"[\s\S]*?<\/table>/)||p.descriptionHtml.match(/<!-- lx-groesse-v1 -->[\s\S]*?<\/table>/);if(m)t++;fs.appendFileSync(Z,JSON.stringify({id:p.id,handle:p.handle,title:p.title,status:p.status,tab:m?m[0]:null})+'\n')}}}));
console.log(n,'gelesen',t,'mit Tabelle');
