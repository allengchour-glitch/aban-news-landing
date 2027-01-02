// Titel, Status und Auswahl einer Adressliste als JSON: node optliste.mjs liste.json aus.json
import fs from 'node:fs';import {g} from '../tk/g.mjs';
const H=JSON.parse(fs.readFileSync(process.argv[2])).map(x=>x.h||x),aus=[];
for(let k=0;k<H.length;k+=15){const t=H.slice(k,k+15);
 const q='{'+t.map((h,i)=>`p${i}:productByIdentifier(identifier:{handle:"${h}"}){id title status productType tags options{name values} media(first:30){nodes{id}} variants(first:1){nodes{price sku}}}`).join('\n')+'}';
 const d=await g(q);t.forEach((h,i)=>{const p=d['p'+i]||d.data?.['p'+i];aus.push(p?{h,t:p.title,s:p.status,y:p.productType,g:p.tags.filter(x=>x.startsWith('sort-')),o:p.options.map(o=>({n:o.name,v:o.values})),m:p.media.nodes.map(x=>x.id.split('/').pop()),pr:p.variants.nodes[0]?.price}:{h,t:'',s:'FEHLT',o:[],m:[],g:[]})});}
fs.writeFileSync(process.argv[3],JSON.stringify(aus));console.log(aus.length,aus.filter(x=>x.s!=='ACTIVE').map(x=>x.h+' '+x.s).join(' ; '));
