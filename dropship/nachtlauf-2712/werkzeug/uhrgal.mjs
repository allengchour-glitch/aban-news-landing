// Galerie-Adressen der Uhren holen: node uhrgal.mjs handles.json ziel.jsonl
import {g} from '../tk/g.mjs';import fs from 'fs';
const L=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),Z=process.argv[3];const F=new Set(fs.existsSync(Z)?fs.readFileSync(Z,'utf8').split('\n').filter(Boolean).map(x=>JSON.parse(x).h):[]);const R=L.filter(h=>!F.has(h));let n=0;
for(let i=0;i<R.length;i+=20){const t=R.slice(i,i+20);const q='{'+t.map((h,k)=>`p${k}:productByHandle(handle:${JSON.stringify(h)}){handle status media(first:5){nodes{... on MediaImage{id image{url}}}}}`).join(' ')+'}';const d=await g(q,{});
for(const k in d){const p=d[k];if(p&&p.status==='ACTIVE'){fs.appendFileSync(Z,JSON.stringify({h:p.handle,m:p.media.nodes.filter(m=>m.image).map(m=>m.image.url)})+'\n');n++}}}
console.log(n);
