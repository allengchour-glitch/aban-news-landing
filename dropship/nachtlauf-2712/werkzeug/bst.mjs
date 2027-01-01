import {g} from '../tk/g.mjs';
for(const h of process.argv.slice(2)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){handle title status options{name optionValues{name}} variants(first:60){nodes{title sku price}} media(first:12){nodes{... on MediaImage{image{url}}}}}}',{h});
console.log(p.handle,'|',p.title,'|',p.status,'|',p.variants.nodes.length,'|',p.variants.nodes.slice(0,2).map(v=>v.sku+' '+v.price+' '+v.title).join(' ; '),'|',p.media.nodes.length+' Bilder');}
