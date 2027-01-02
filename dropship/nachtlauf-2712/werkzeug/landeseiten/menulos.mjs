// Welche Artikel (Liste von Adressen) stehen in keiner Kategorie, die im Menü ist?  node menulos.mjs liste.json menu.json aus.json
import {g} from '../tk/g.mjs';import fs from 'fs';
const H=[...new Set(JSON.parse(fs.readFileSync(process.argv[2],'utf8')))];const s=fs.readFileSync(process.argv[3],'utf8');const M=new Set([...s.matchAll(/\/collections\/([a-z0-9-]+)/g)].map(x=>x[1]));
const P=[];for(let i=0;i<H.length;i+=20)P.push(H.slice(i,i+20));const R=[];
async function eins(p){const q='query{'+p.map((h,i)=>`a${i}:productByHandle(handle:${JSON.stringify(h)}){handle title status productType tags collections(first:60){nodes{handle}}}`).join(' ')+'}';
for(let v=0;v<8;v++){try{const d=await g(q,{});for(const k in d)if(d[k])R.push(d[k]);return}catch(e){await new Promise(r=>setTimeout(r,2500*(v+1)))}}console.log('FEHLER',p[0])}
for(let i=0;i<P.length;i+=3)await Promise.all(P.slice(i,i+3).map(eins));
const A=R.filter(x=>x.status==='ACTIVE').map(x=>({h:x.handle,t:x.title,ty:x.productType,tags:x.tags,k:x.collections.nodes.map(c=>c.handle),m:x.collections.nodes.map(c=>c.handle).filter(c=>M.has(c))}));
fs.writeFileSync(process.argv[4],JSON.stringify(A));console.log('gelesen',R.length,'aktiv',A.length,'ohne Menü-Kategorie',A.filter(x=>!x.m.length).length,'mit genau einer',A.filter(x=>x.m.length===1).length);
