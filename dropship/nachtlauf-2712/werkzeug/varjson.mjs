import {g} from '../tk/g.mjs';
const O=[];for(const h of process.argv.slice(2)){const {p}=await g(`query($h:String!){p:productByHandle(handle:$h){title variants(first:100){nodes{id title image{url}}} media(first:50){nodes{... on MediaImage{image{url}}}}}}`,{h});if(!p)continue;
const M=p.media.nodes.map(m=>(m.image?.url||'').split('?')[0]);O.push({h,t:p.title,v:p.variants.nodes.map(v=>({id:v.id,t:v.title,b:v.image?.url||'',i:v.image?M.indexOf(v.image.url.split('?')[0]):-1}))})}
process.stdout.write(JSON.stringify(O));
