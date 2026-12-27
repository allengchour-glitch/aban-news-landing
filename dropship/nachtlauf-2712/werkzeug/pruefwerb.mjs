// Welche der heute betroffenen Artikel stehen im Wegweiser (Social) oder in Startseiten-Pools? node pruefwerb.mjs liste.json...
import {g as g0} from '../tk/g.mjs';import {readFileSync} from 'fs';const g=async(q,v)=>{for(let i=0;i<60;i++)try{return await g0(q,v)}catch(e){if(!/THROTTLED|fetch failed/i.test(e.message))throw e;await new Promise(r=>setTimeout(r,1500))}};
const X=new Set(process.argv.slice(2).flatMap(f=>JSON.parse(readFileSync(f,'utf8')).map(a=>Array.isArray(a)?a[0]:a)));
const {c}=await g('{c:collections(first:60,query:"title:*Startseite* OR handle:startseite* OR handle:aus-tiktok-und-instagram OR handle:bestseller*"){nodes{handle title}}}');
const H=[...new Set([...c.nodes.map(x=>x.handle),'aus-tiktok-und-instagram','bestseller','bestseller-premium-heroes','neu-im-shop'])];
for(const h of H){let a=null,T=[];for(;;){const r=await g('query($h:String!,$a:String){c:collectionByHandle(handle:$h){products(first:250,after:$a){pageInfo{hasNextPage endCursor}nodes{handle status}}}}',{h,a});if(!r.c)break;for(const p of r.c.products.nodes)if(X.has(p.handle))T.push(p.handle+(p.status==='ACTIVE'?'':' ('+p.status+')'));if(!r.c.products.pageInfo.hasNextPage||T.length>200)break;a=r.c.products.pageInfo.endCursor;if((T.n=(T.n||0)+1)>8)break}
 console.log(h,T.length,T.slice(0,8).join(', '))}
