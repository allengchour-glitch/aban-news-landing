// Fasnachts-Kategorien: wie viele der ersten 12 Artikel sind bestellbar, wie viele haben nur noch 1 Stück
import {g} from '../../tk/g.mjs';
const R=/kostüm|fasnacht|waggis|perücke|maske|pirat|hexe|clown|ritter|prinzessin|cowboy|tracht|schmink|helloween|halloween/i;let a=null;const A=[];
do{const d=await g('query($a:String){collections(first:250,after:$a){pageInfo{hasNextPage endCursor} nodes{id handle title sortOrder productsCount{count}}}}',{a});const c=(d.data||d).collections;A.push(...c.nodes);a=c.pageInfo.hasNextPage?c.pageInfo.endCursor:null}while(a);
const T=A.filter(c=>(R.test(c.title)||R.test(c.handle))&&c.productsCount.count>3);console.log(A.length,T.length);
for(const c of T){const d=await g('query($i:ID!){collection(id:$i){products(first:12){nodes{status totalInventory tracksInventory title variants(first:30){nodes{availableForSale}}}}}}',{i:c.id});const P=(d.data||d).collection.products.nodes.filter(p=>p.status==='ACTIVE');
const aus=P.filter(p=>!p.variants.nodes.some(v=>v.availableForSale)).length,eins=P.filter(p=>p.tracksInventory&&p.totalInventory<=1).length;console.log(c.handle,'|',c.title,'|',c.sortOrder,c.productsCount.count,'| aktiv',P.length,'ausverkauft',aus,'höchstens 1',eins)}
