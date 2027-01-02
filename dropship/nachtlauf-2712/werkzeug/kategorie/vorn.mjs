// Artikel in einer von Hand sortierten Kategorie nach vorn: [LIVE=1] node hl/vorn.mjs kategorie handle…
import {g} from '../../tk/g.mjs';const [k,...H]=process.argv.slice(2);const {c}=await g('query($h:String!){c:collectionByHandle(handle:$h){id sortOrder}}',{h:k});if(c.sortOrder!=='MANUAL'){console.log('nicht MANUAL',c.sortOrder);process.exit(1)}
const M=[];for(const h of H){const {p}=await g('query($h:String!,$c:ID!){p:productByHandle(handle:$h){id status inCollection(id:$c)}}',{h,c:c.id});if(p?.status==='ACTIVE'&&p.inCollection)M.push({id:p.id,newPosition:String(M.length)});else console.log('nicht dabei',h)}
if(process.env.LIVE!=='1'){console.log('Plan',M.length);process.exit(0)}
const r=(await g('mutation($i:ID!,$m:[MoveInput!]!){collectionReorderProducts(id:$i,moves:$m){job{id} userErrors{message}}}',{i:c.id,m:M})).collectionReorderProducts;console.log(JSON.stringify(r));await new Promise(r=>setTimeout(r,4000));
const d=await g('query($h:String!){c:collectionByHandle(handle:$h){products(first:12){nodes{handle}}}}',{h:k});console.log(d.c.products.nodes.map(x=>x.handle.slice(0,30)).join(' , '))
