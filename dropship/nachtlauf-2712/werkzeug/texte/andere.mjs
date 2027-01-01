// Sammlungen, Seiten, Ratgeber: Texte lesen (nur lesen) -> andere.jsonl
import {g} from '../tk/g.mjs';import fs from 'fs';const O=fs.createWriteStream('andere.jsonl');let n={};
const alle=async(art,feld,q)=>{let c=null;do{const r=await g(`query($c:String){x:${feld}(first:${art==='sammlung'?100:50},after:$c){pageInfo{hasNextPage endCursor} nodes{${q}}}}`,{c});for(const x of r.x.nodes){O.write(JSON.stringify({art,...x})+'\n');n[art]=(n[art]||0)+1}c=r.x.pageInfo.hasNextPage?r.x.pageInfo.endCursor:null}while(c)};
await alle('sammlung','collections','id handle title descriptionHtml seo{title description}');
await alle('seite','pages','id handle title body isPublished st:metafield(namespace:"global",key:"title_tag"){value} sd:metafield(namespace:"global",key:"description_tag"){value}');
await alle('artikel','articles','id handle title body summary isPublished st:metafield(namespace:"global",key:"title_tag"){value} sd:metafield(namespace:"global",key:"description_tag"){value}');
O.end();console.log(JSON.stringify(n));
