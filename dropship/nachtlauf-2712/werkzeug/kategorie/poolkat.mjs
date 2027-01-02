// Technische Kategorien (Pools) und ob sie vor Google versteckt sind
import {g} from '../../tk/g.mjs';let a=null;const A=[];
do{const d=await g('query($a:String){collections(first:200,after:$a){pageInfo{hasNextPage endCursor} nodes{id handle title productsCount{count} m:metafield(namespace:"seo",key:"hidden"){value} resourcePublicationsCount{count}}}}',{a});A.push(...d.collections.nodes);a=d.collections.pageInfo.hasNextPage?d.collections.pageInfo.endCursor:null}while(a);
for(const c of A.filter(c=>/pool|^test|entwurf|intern|^lx-|startseite|bundle-|merchant|google|feed|sperr/i.test(c.handle+' '+c.title)))console.log(c.handle,'|',c.title,'|',c.productsCount.count,'| hidden',c.m?.value??'-','| Kanäle',c.resourcePublicationsCount.count,c.id.split('/').pop());
console.log('versteckt gesamt',A.filter(c=>c.m?.value==='1').length);
