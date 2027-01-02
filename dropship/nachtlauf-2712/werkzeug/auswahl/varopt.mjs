// Einzelne Ausführungen auf andere Werte setzen: node varopt.mjs liste.json (LIVE=1)   [{h,m:[{v:"alter Titel",o:{Farbe:"…",Grösse:"…"}}]}]
// Nötig, wenn der Lieferant Grösse und Farbe im falschen Feld führt. Sichert nach varopt-vorher.jsonl, liest danach zurück.
import {g} from '../tk/g.mjs';import {readFileSync,appendFileSync} from 'fs';
const LIVE=process.env.LIVE==='1',J=JSON.parse(readFileSync(process.argv[2],'utf8')),st={ok:0,fehler:0,nichts:0};
const Q='query($h:String!,$c:String){p:productByHandle(handle:$h){id handle options{id name optionValues{id name hasVariants}} variants(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id title sku selectedOptions{name value}}}}}';
const lies=async h=>{let r=await g(Q,{h}),p=r.p;if(!p)return r;let c=p.variants.pageInfo;while(c.hasNextPage){const d=(await g(Q,{h,c:c.endCursor})).p.variants;p.variants.nodes.push(...d.nodes);c=d.pageInfo}return r};
for(const j of J){const {p}=await lies(j.h);if(!p){console.log('fehlt',j.h);st.fehler++;continue}
 const V=p.variants.nodes,u=[];for(const m of j.m){const v=V.find(x=>x.title===m.v);if(!v){console.log('Ausführung fehlt',j.h,m.v);st.nichts++;continue}
  const neu=v.selectedOptions.map(o=>({optionName:o.name,name:m.o[o.name]??o.value}));const t=neu.map(x=>x.name).join(' / ');
  if(V.some(x=>x.id!==v.id&&x.title===t)){console.log('gibt es schon',j.h,t);st.fehler++;continue}u.push({id:v.id,optionValues:neu,t});console.log(j.h.slice(0,40),'|',m.v,'=>',t)}
 if(!LIVE||!u.length)continue;appendFileSync('varopt-vorher.jsonl',JSON.stringify(p)+'\n');
 const e=(await g('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}',{p:p.id,v:u.map(({id,optionValues})=>({id,optionValues}))})).productVariantsBulkUpdate;
 if(e.userErrors.length){console.log('FEHLER',j.h,JSON.stringify(e.userErrors).slice(0,300));st.fehler++;continue}
 const n=(await lies(j.h)).p;const gut=u.every(x=>n.variants.nodes.find(y=>y.id===x.id)?.title===x.t);console.log(gut?'gelesen gleich':'WEICHT AB',n.options.map(o=>o.name+': '+o.optionValues.map(v=>v.name+(v.hasVariants?'':' (leer)')).join(', ')).join(' | ').slice(0,400));gut?st.ok++:st.fehler++}
console.log(JSON.stringify(st));
