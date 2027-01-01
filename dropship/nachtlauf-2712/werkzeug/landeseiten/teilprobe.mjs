import {urteilTeile} from '../wtsg/automation/lib/nur_zubehoer.mjs';import fs from 'fs';import readline from 'readline';
const P=new Map(),V=new Map();for await(const l of readline.createInterface({input:fs.createReadStream('gewichte.jsonl')})){const d=JSON.parse(l);if(d.handle){P.set(d.id,d);continue}const w=d.inventoryItem?.measurement?.weight;d.gramm=(w?.value||0)*(w?.unit==='KILOGRAMS'?1000:1);if(!V.has(d.__parentId))V.set(d.__parentId,[]);V.get(d.__parentId).push(d)}
const O={};for(const [i,L] of V){const u=urteilTeile(L);if(!u||/kissen|bezug|hülle/i.test(P.get(i)?.title||''))continue;(O[u.art]??=[]).push({h:P.get(i)?.handle,t:P.get(i)?.title,...u})}
fs.writeFileSync('teilprobe.json',JSON.stringify(O));for(const [k,L] of Object.entries(O))console.log(k,L.length);
for(const x of O['hauptware-weg']||[])console.log('WEG',x.h.slice(0,50),'|',x.t.slice(0,36),'| kaufbar',x.kaufbar.slice(0,3).join(' ; ').slice(0,90),'| weg',x.weg.slice(0,2).join(' ; ').slice(0,80));
