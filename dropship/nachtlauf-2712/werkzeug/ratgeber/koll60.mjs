// Veroeffentlichte Kategorien ohne sichtbaren Artikel finden: erste 60 Artikel je Kategorie
import {g} from '../tk/g.mjs';import fs from 'fs';let c=null,O=[],n=0;
do{const r=await g('query($c:String){k:collections(first:20,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title updatedAt productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}} onl:publishedOnPublication(publicationId:"gid://shopify/Publication/'+process.env.PUB+'") products(first:60){nodes{handle title status}}}}}',{c});
 for(const k of r.k.nodes){n++;const a=k.products.nodes.filter(p=>p.status==='ACTIVE').length;O.push({h:k.handle,id:k.id,t:k.title,n:k.productsCount.count,onl:k.onl,a,erste:k.products.nodes.slice(0,6).map(p=>p.status[0]+' '+p.title.slice(0,30)),regel:(k.ruleSet?.rules||[]).slice(0,4).map(q=>q.column+' '+q.relation+' '+q.condition)})}
 c=r.k.pageInfo.hasNextPage?r.k.pageInfo.endCursor:null}while(c);
fs.writeFileSync('koll60.json',JSON.stringify(O));const L=O.filter(k=>k.onl&&k.a===0);console.log(n,'online',O.filter(k=>k.onl).length,'online ohne aktive (erste 60)',L.length);
for(const k of L)console.log(k.h,'|',k.t.slice(0,40),'|',k.n,'|',k.regel.join(','));
