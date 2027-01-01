// Erste Artikel vieler Kategorien in der Reihenfolge des Shops: N=24 node katvorn.mjs kategorien.txt aus.json   (nur lesend)
import {g} from '../tk/g.mjs';import fs from 'fs';const s=ms=>new Promise(r=>setTimeout(r,ms));const N=+process.env.N||24;
const K=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(l=>l.split('|')[0].trim().replace(/^.*\/collections\//,'')).filter(Boolean),O={};
for(let i=0;i<K.length;i+=5){let r;for(let j=0;j<40;j++)try{r=await g('{'+K.slice(i,i+5).map((h,j)=>`a${j}:collectionByHandle(handle:${JSON.stringify(h)}){handle products(first:${N}){nodes{handle status}}}`).join(' ')+'}');break}catch(e){if(!/THROTTLED|Throttled|fetch failed|50[234]/i.test(e.message))throw e;await s(1500)}
 for(const c of Object.values(r))if(c)O[c.handle]=c.products.nodes.filter(p=>p.status==='ACTIVE').map(p=>p.handle)}
fs.writeFileSync(process.argv[3],JSON.stringify(O));const A=new Set(Object.values(O).flat());console.log('Kategorien',Object.keys(O).length,'Artikel',Object.values(O).flat().length,'verschiedene',A.size);
