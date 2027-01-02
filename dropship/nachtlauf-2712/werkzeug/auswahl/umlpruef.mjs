// Gibt es eine Weiterleitung? node umlpruef.mjs handles.json aus.json
import {g} from '../../tk/g.mjs';import fs from 'fs';const H=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const O={};let n=0;
await Promise.all([0,1,2,3].map(async()=>{while(n<H.length){const h=H[n++];const r=await g('query($q:String!){u:urlRedirects(first:3,query:$q){nodes{path target}}}',{q:`path:/products/${h}`});const u=r.u.nodes.find(x=>x.path===`/products/${h}`);O[h]=u?u.target:null}}));fs.writeFileSync(process.argv[3],JSON.stringify(O));console.log(H.length,'ohne',Object.values(O).filter(x=>!x).length);
