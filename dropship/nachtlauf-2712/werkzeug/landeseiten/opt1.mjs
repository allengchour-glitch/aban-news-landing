// Eine erfundene zweite Auswahl entfernen und die erste benennen: node opt1.mjs plan.json  (LIVE=1)
// plan: {handle, haupt:"Farbe", neu:"Motiv", weg:"Grösse", v:{sku:[neuerName, …]}, reihe:"preis"}
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const P=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const lies=async()=>(await g('query($h:String!){p:productByHandle(handle:$h){id title options{id name position optionValues{id name}} variants(first:100){nodes{id sku price selectedOptions{name value}}}}}',{h:P.handle})).p;
let p=await lies();fs.appendFileSync('opt1-vorher.jsonl',JSON.stringify({t:new Date().toISOString(),p})+'\n');
const N=p.variants.nodes.map(v=>P.v[v.sku]?.[0]);if(N.some(n=>!n)||new Set(N).size!==N.length){console.log('Namen fehlen oder doppelt');process.exit(1)}
console.log(p.title,p.options.map(o=>o.name+':'+o.optionValues.length).join(' / '),'→',P.neu,N.length);if(!LIVE)process.exit(0);
const fehl=r=>{if(r.userErrors.length){console.log(JSON.stringify(r.userErrors).slice(0,500));process.exit(2)}};
// 1) jeder Ausführung ihren eigenen Namen geben
if(p.options.some(o=>o.name===P.haupt))fehl((await g('mutation($i:ID!,$v:[ProductVariantsBulkInput!]!){r:productVariantsBulkUpdate(productId:$i,variants:$v){userErrors{message field}}}',{i:p.id,v:p.variants.nodes.map(v=>({id:v.id,optionValues:[{optionName:P.haupt,name:P.v[v.sku][0]},...v.selectedOptions.filter(o=>o.name!==P.haupt).map(o=>({optionName:o.name,name:o.value}))]}))})).r);
p=await lies();
// 2) überflüssige Auswahl entfernen, nur wenn dabei keine Ausführung verloren geht
const w=p.options.find(o=>o.name===P.weg);if(w)fehl((await g('mutation($i:ID!,$o:[ID!]!){r:productOptionsDelete(productId:$i,options:$o,strategy:NON_DESTRUCTIVE){userErrors{message field}}}',{i:p.id,o:[w.id]})).r);
p=await lies();const h=p.options.find(o=>o.name===P.haupt);
if(h&&P.neu!==P.haupt)fehl((await g('mutation($i:ID!,$o:OptionUpdateInput!){r:productOptionUpdate(productId:$i,option:$o){userErrors{message field}}}',{i:p.id,o:{id:h.id,name:P.neu}})).r);
p=await lies();
if(P.reihe==='preis'){const pr=Object.fromEntries(p.variants.nodes.map(v=>[v.selectedOptions[0].value,+v.price]));const o=p.options[0];const W=[...o.optionValues].filter(v=>pr[v.name]!==undefined).sort((a,b)=>(/ \+ /.test(a.name)-/ \+ /.test(b.name))||pr[a.name]-pr[b.name]);
 fehl((await g('mutation($i:ID!,$o:[OptionReorderInput!]!){r:productOptionsReorder(productId:$i,options:$o){userErrors{message field}}}',{i:p.id,o:[{id:o.id,values:W.map(v=>({id:v.id}))}]})).r)}
p=await lies();console.log(p.options.map(o=>o.name+': '+o.optionValues.map(v=>v.name).join(' | ')).join('\n'));console.log('Ausführungen',p.variants.nodes.length,'| erste',p.variants.nodes[0].selectedOptions[0].value,p.variants.nodes[0].price,'| Namen richtig',p.variants.nodes.filter(v=>v.selectedOptions[0].value===P.v[v.sku][0]).length);process.exit(0)
