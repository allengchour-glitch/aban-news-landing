// alle aktiven Artikel einer Kategorie mit Preis: node aktivliste.mjs handle...
import { g } from '../tk/g.mjs';
for(const h of process.argv.slice(2)){let c=null,A=[];for(let i=0;i<8;i++){const r=await g('query($h:String!,$c:String){c:collectionByHandle(handle:$h){title products(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{title handle status priceRangeV2{minVariantPrice{amount}}}}}}',{h,c});A.push(...r.c.products.nodes.filter(p=>p.status==='ACTIVE'));if(!r.c.products.pageInfo.hasNextPage)break;c=r.c.products.pageInfo.endCursor}
console.log('\n##',h,A.length);for(const p of A.slice(0,70))console.log('  ',p.title,'|',p.priceRangeV2.minVariantPrice.amount)}
