// Stichprobe: gibt es die Artikel noch? node stich.mjs anzahl  (nur lesend)
import {g} from '../tk/g.mjs';import fs from 'fs';const S=JSON.parse(fs.readFileSync('sku_index.json'));const H=[...new Set(S.map(x=>x[1]))];const n=+process.argv[2]||300,P=[];for(let i=0;i<n;i++)P.push(H[Math.floor(Math.random()*H.length)]);
const weg=[];const st={};for(let i=0;i<P.length;i+=50){const t=P.slice(i,i+50);const r=await g('{'+t.map((h,j)=>`a${j}:productByHandle(handle:${JSON.stringify(h)}){id status}`).join(' ')+'}');t.forEach((h,j)=>{const x=r['a'+j];if(!x)weg.push(h);else st[x.status]=(st[x.status]||0)+1})}
console.log(P.length,st,'nicht gefunden',weg.length,weg.slice(0,15));
const r=await g('{v:productVariants(first:3,query:"sku:CJBHNSNS00223-BLACK"){nodes{id title product{id handle status title}}}}');console.log(JSON.stringify(r.v.nodes));
