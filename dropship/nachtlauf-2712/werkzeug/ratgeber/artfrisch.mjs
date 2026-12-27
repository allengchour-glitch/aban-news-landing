// Aktuelle Texte aller Artikel und Seiten holen -> artfrisch.json
import {g} from '../tk/g.mjs';import fs from 'fs';const O=[];
for(const [a,f] of [['article','articles'],['page','pages']]){let c=null;do{const r=await g(`query($c:String){x:${f}(first:50,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle title isPublished body}}}`,{c});for(const n of r.x.nodes)O.push({art:a,...n});c=r.x.pageInfo.hasNextPage?r.x.pageInfo.endCursor:null}while(c)}
fs.writeFileSync('artfrisch.json',JSON.stringify(O));console.log(O.length);
