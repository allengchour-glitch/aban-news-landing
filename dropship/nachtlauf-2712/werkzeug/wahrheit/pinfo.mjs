// Kurzinfo zu Adressen: Titel, Auswahl, Preis, Text gekürzt: node pinfo.mjs liste.json länge
import fs from 'node:fs';import {g} from '../tk/g.mjs';
const H=JSON.parse(fs.readFileSync(process.argv[2])).map(x=>x.h||x);const N=+process.argv[3]||260;
for(let k=0;k<H.length;k+=15){const t=H.slice(k,k+15);
 const q='{'+t.map((h,i)=>`p${i}:productByIdentifier(identifier:{handle:"${h}"}){title status productType descriptionHtml options{name values} variants(first:3){nodes{title price sku}}}`).join('\n')+'}';
 const d=await g(q);t.forEach((h,i)=>{const p=d['p'+i]||d.data?.['p'+i];if(!p){console.log(k+i,h,'FEHLT');return}
  const x=p.descriptionHtml.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').split('🛡')[0];
  console.log(k+i,h.slice(-44),'|',p.status==='ACTIVE'?'':p.status,p.title,'|',p.options.filter(o=>o.name!=='Title').map(o=>o.name+'='+o.values.join('/')).join(';').slice(0,120),'|',p.variants.nodes[0]?.price,'|',x.slice(0,N))});}
