// Titelsuche im Shop: node such.mjs "wort" …   und Kategorien: node such.mjs --kat wort
import {g} from '../tk/g.mjs';const A=process.argv.slice(2);
if(A[0]==='--kat'){for(const w of A.slice(1)){const d=await g('query($q:String!){c:collections(first:30,query:$q){nodes{handle title productsCount{count}}}}',{q:`title:*${w}*`});for(const c of (d.c||d.data.c).nodes)console.log(c.handle,'|',c.title,'|',c.productsCount.count)}}
else for(const w of A){const d=await g('query($q:String!){p:products(first:40,query:$q){nodes{handle title status tags}}}',{q:`title:*${w}*`});for(const p of (d.p||d.data.p).nodes)console.log(p.status[0],p.handle,'|',p.title)}
