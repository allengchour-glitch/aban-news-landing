import { g } from '../tk/g.mjs'; import fs from 'fs';
const {O}=JSON.parse(fs.readFileSync('guidecheck.json'));
for(const h of process.argv.slice(2)){const r=await g('query($q:String!,$h:String!){urlRedirects(first:5,query:$q){nodes{path target}} c:collectionByHandle(handle:$h){id title updatedAt productsCount{count} ruleSet{rules{column relation condition}}}}',{q:'path:/collections/'+h,h});
 console.log(h,'|',O[h]?.pfad||'nicht im Menü','|',r.c?`${r.c.title} ${r.c.productsCount.count} ${r.c.updatedAt} ${JSON.stringify(r.c.ruleSet?.rules||[]).slice(0,160)}`:'keine Sammlung','| Umleitung',r.urlRedirects.nodes.filter(x=>x.path==='/collections/'+h).map(x=>x.target).join(','));}
