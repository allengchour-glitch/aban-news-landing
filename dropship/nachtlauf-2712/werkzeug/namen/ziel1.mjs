import {g} from '../tk/g.mjs';
for(const h of process.argv.slice(2)){const r=await g('query($q:String!){urlRedirects(first:3,query:$q){nodes{path target}}}',{q:'path:/products/'+h});console.log(h,JSON.stringify(r.urlRedirects.nodes))}
