// Erste N Artikel einer Kategorie mit Bestand: node hl/katerste.mjs handle [n]
import {g} from '../../tk/g.mjs';
const [h,n]=process.argv.slice(2);
const d=await g(`query($h:String!,$n:Int!){collectionByHandle(handle:$h){title sortOrder productsCount{count} products(first:$n){nodes{handle title productType status totalInventory tags variants(first:20){nodes{availableForSale inventoryQuantity}}}}}}`,{h,n:+(n||24)});
const c=(d.data||d).collectionByHandle;console.log(c.title,c.sortOrder,c.productsCount.count);
c.products.nodes.forEach((p,i)=>console.log(i+1,p.handle,'|',p.title.slice(0,46),'|',p.productType,'|',p.status,p.variants.nodes.filter(v=>v.availableForSale).length+'/'+p.variants.nodes.length,p.totalInventory));
