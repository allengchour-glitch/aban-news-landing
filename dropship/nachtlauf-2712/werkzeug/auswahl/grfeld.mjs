// Ausführungen, deren Grösse im Farbfeld steht: node hl/grfeld.mjs handle… > plan für varopt (Datei hl/vo2.json), Zuordnung über Name oder gleiches Foto
import {g} from '../../tk/g.mjs';import fs from 'fs';
const R=/^(.*?)[\s-]*\b(X{2,7}L|XL|[2-9]XL)\b\.?\s*(?:\(([^)]+)\))?$/,P=[];
for(const h of process.argv.slice(2)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id handle title status options{name optionValues{name}} variants(first:250){pageInfo{hasNextPage endCursor} nodes{id title sku price image{id url} selectedOptions{name value}}}}}',{h});
 if(!p||p.status!=='ACTIVE'){console.log('##',h,p?.status||'fehlt');continue}
 const gf=p.options.find(o=>/gr[öo]sse/i.test(o.name))?.name,ff=p.options.find(o=>o.name!==gf&&o.optionValues.some(v=>R.test(v.name)))?.name;console.log('##',h,'|',p.title,'|',ff,gf,p.options.find(o=>o.name===gf)?.optionValues.map(v=>v.name).join(' '));if(!ff||!gf)continue;
 let V=p.variants.nodes;for(let c=p.variants.pageInfo;c.hasNextPage;){const d=(await g('query($h:String!,$c:String){p:productByHandle(handle:$h){variants(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id title sku price image{id url} selectedOptions{name value}}}}}',{h,c:c.endCursor})).p.variants;V=V.concat(d.nodes);c=d.pageInfo}
 const W=v=>v.selectedOptions.find(o=>o.name===ff).value,S=v=>v.selectedOptions.find(o=>o.name===gf).value;const sauber=new Map(),namen=new Set();for(const v of V)if(!R.test(W(v))){namen.add(W(v));if(v.image)(sauber.get(v.image.id)||sauber.set(v.image.id,new Set()).get(v.image.id)).add(W(v))}
 const titel=new Set(V.map(v=>v.title)),m=[];for(const v of V){const x=R.exec(W(v));if(!x)continue;const grund=x[1].trim().replace(/-$/,''),code=x[3];let f=[...namen].find(n=>n.toLowerCase()===grund.toLowerCase())||(code&&[...namen].find(n=>n.includes('('+code+')')));let wie=f?'Name':'';
  if(!f&&v.image){const s=sauber.get(v.image.id);if(s&&s.size===1){f=[...s][0];wie='Foto'}}
  const t=p.options.map(o=>o.name===ff?f:o.name===gf?x[2]:v.selectedOptions.find(q=>q.name===o.name).value).join(' / ');console.log('  ',v.title,'=>',f?t:'?',wie,titel.has(t)?'BESTEHT':'',v.price);if(f&&!titel.has(t)){titel.add(t);m.push({v:v.title,o:{[ff]:f,[gf]:x[2]}})}}
 if(m.length)P.push({h,m})}
fs.writeFileSync('hl/vo2.json',JSON.stringify(P));console.log('Artikel',P.length,'Ausführungen',P.reduce((a,x)=>a+x.m.length,0));
