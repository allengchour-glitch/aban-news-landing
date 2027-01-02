// aktuelle Texte und Preise je Ausführung der Liste, kurz
import fs from 'node:fs';import {g} from '../tk/g.mjs';
const H=JSON.parse(fs.readFileSync('na_a.json'));const aus=[];
for(let k=0;k<H.length;k+=12){const t=H.slice(k,k+12);
 const q='{'+t.map((h,i)=>`p${i}:productByIdentifier(identifier:{handle:"${h}"}){id title status descriptionHtml tags seo{title description} variants(first:60){nodes{title price availableForSale sku}}}`).join('\n')+'}';
 const d=await g(q);t.forEach((h,i)=>{const p=d['p'+i]||d.data?.['p'+i];aus.push({i:k+i,h,...(p||{})})});}
fs.writeFileSync('nb_live.json',JSON.stringify(aus));console.log(aus.length,aus.filter(x=>x.status!=='ACTIVE').map(x=>x.i+' '+x.status));
