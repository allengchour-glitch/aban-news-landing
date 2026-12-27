// Regeln aller Sammlungen frisch lesen -> regeln.json
import {g} from '../tk/g.mjs';import fs from 'fs';let c=null,R=[];
do{const r=await g('query($c:String){collections(first:100,after:$c){pageInfo{hasNextPage endCursor}nodes{id handle title templateSuffix productsCount{count} ruleSet{appliedDisjunctively rules{column relation condition}}}}}',{c});R.push(...r.collections.nodes);c=r.collections.pageInfo.hasNextPage?r.collections.pageInfo.endCursor:null}while(c);
fs.writeFileSync('regeln.json',JSON.stringify(R));console.log(R.length);process.exit(0)
