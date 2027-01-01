// Welche Artikel ohne Auswahl haben beim Lieferanten mehrere Ausführungen? node mehrlive.mjs quelle.jsonl ziel.json
import {g} from '../tk/g.mjs';import fs from 'fs';const A=fs.readFileSync(process.argv[2],'utf8').split('\n').filter(Boolean).map(l=>JSON.parse(l)).filter(d=>d.v&&d.v.length>1);const O=[];
for(const d of A){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title status tags variantsCount{count} variants(first:1){nodes{sku price}}}}',{h:d.h});if(!p||p.status!=='ACTIVE')continue;const n=p.variantsCount.count;
 const werte=[...new Set(d.v.map(v=>v[1]))];const ohneStecker=new Set(werte.map(w=>w.replace(/[- ]?\b(EU|US|UK|AU|AUS|CN|JP)\b( plug)?|(European|American|British|Australian) (standard|Standard|regulation)s?|(EU|US|UK|AU) standard/g,'').trim()));
 O.push({h:d.h,t:p.title,n,cj:d.v.length,echt:ohneStecker.size,sku:p.variants.nodes[0].sku,preis:p.variants.nodes[0].price,k:d.k,b:werte.slice(0,5)})}
fs.writeFileSync(process.argv[3],JSON.stringify(O));for(const o of O)console.log(o.n===1?(o.echt>1?'FEHLT':'nur Stecker'):'hat Auswahl',o.n,'von',o.cj,'|',o.h,'|',o.t,'|',o.preis,'|',o.k,'|',o.b.join('; ').slice(0,120));
