// Welche Kategorien füllen sich nach dem Titel? Und welche umbenannten Artikel sind dadurch herausgefallen?
// node titelregel.mjs regeln  -> titelregeln.json ; python prüft danach
import {g} from '../tk/g.mjs';import fs from 'fs';
let c=null,R=[];do{const d=await g('query($c:String){collections(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title ruleSet{appliedDisjunctively rules{column condition relation}}}}}',{c});
for(const n of d.collections.nodes)if(n.ruleSet)R.push({h:n.handle,t:n.title,o:n.ruleSet.appliedDisjunctively,r:n.ruleSet.rules.map(x=>[x.column,x.relation,x.condition])});c=d.collections.pageInfo.hasNextPage?d.collections.pageInfo.endCursor:null}while(c);
fs.writeFileSync('titelregeln.json',JSON.stringify(R));const S={};for(const x of R)for(const y of x.r)S[y[0]]=(S[y[0]]||0)+1;console.log(R.length,S,'mit Titelregel',R.filter(x=>x.r.some(y=>y[0]==='TITLE')).length);
