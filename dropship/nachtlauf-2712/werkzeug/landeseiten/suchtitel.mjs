import { g } from '../tk/g.mjs';
const r=await g('query($q:String!){products(first:20,query:$q){nodes{handle title status tags descriptionHtml variants(first:10){nodes{title price sku}}}}}',{q:process.argv[2]});
for(const p of r.products.nodes)console.log(p.handle,'|',p.title,'|',p.status,'|',p.tags.filter(t=>/^sort-|^kat-|nicht/.test(t)).join(','),'|',p.variants.nodes.map(v=>v.title+' '+v.price).join(' ; '),'\n   ',p.descriptionHtml.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').slice(0,700));
