// Aktive, im Onlineshop sichtbare Artikel je Menü-Kategorie, frisch aus Shopify -> aktivfrisch.json {handle: zahl}
import { g } from '../tk/g.mjs'; import fs from 'fs';
const s=ms=>new Promise(r=>setTimeout(r,ms)); const G=async(q,v)=>{for(let i=0;i<60;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|Throttled|fetch failed|50[234]/i.test(e.message))throw e;await s(1500)}throw Error('gedrosselt')};
const {O}=JSON.parse(fs.readFileSync('guidecheck.json')); const hs=Object.keys(O).filter(h=>!O[h].fehlt); const ID={},N={};
for(let i=0;i<hs.length;i+=50){const t=hs.slice(i,i+50);const r=await G('{'+t.map((h,j)=>`a${j}:collectionByHandle(handle:"${h}"){id}`).join(' ')+'}');t.forEach((h,j)=>ID[h]=r['a'+j]?.id.split('/').pop())}
for(let i=0;i<hs.length;i+=20){const t=hs.slice(i,i+20);const r=await G('{'+t.map((h,j)=>`a${j}:productsCount(limit:null,query:"collection_id:${ID[h]} AND status:active AND published_status:published"){count precision}`).join(' ')+'}');t.forEach((h,j)=>N[h]=r['a'+j].count)}
fs.writeFileSync('aktivfrisch.json',JSON.stringify(N)); const a=hs.map(h=>[h,N[h],O[h].productsCount.count]).sort((x,y)=>x[1]-y[1]);
console.log('unter 12 aktive:'); for(const x of a.filter(x=>x[1]<12)) console.log(x.join(' '),'|',O[x[0]].pfad,O[x[0]].pub?'':'(nicht veröffentlicht)');
