// Veröffentlichte Kategorien ohne einen einzigen aktiven Artikel: node hl/leerkat.mjs aus.json
import {g} from '../../tk/g.mjs';import fs from 'fs';const O=[];let c=null,n=0;
do{const r=await g('query($c:String){collections(first:60,after:$c){pageInfo{hasNextPage endCursor} nodes{handle title productsCount{count} publishedOnCurrentPublication:resourcePublicationsV2(first:12){nodes{isPublished publication{catalog{title}}}} p:products(first:40,sortKey:COLLECTION_DEFAULT){nodes{status}}}}}',{c});
for(const x of r.collections.nodes){n++;const a=x.p.nodes.filter(p=>p.status==='ACTIVE').length;if(a===0){const on=x.publishedOnCurrentPublication.nodes.filter(y=>y.isPublished).map(y=>y.publication?.catalog?.title||'?');O.push({h:x.handle,t:x.title,n:x.productsCount.count,on})}}
c=r.collections.pageInfo.hasNextPage?r.collections.pageInfo.endCursor:null}while(c);fs.writeFileSync(process.argv[2],JSON.stringify(O));console.log(n,'Kategorien,',O.length,'ohne aktiven Artikel unter den ersten 40')
