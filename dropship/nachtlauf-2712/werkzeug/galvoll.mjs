// ganze Galerie(n) mit Index als JSON: node galvoll.mjs handle … > datei
import {g} from '../tk/g.mjs';const O=[];for(const h of process.argv.slice(2)){const {p}=await g('query($h:String!){p:productByHandle(handle:$h){title media(first:60){nodes{id ... on MediaImage{image{url}}}}}}',{h});O.push({h,t:p.title,b:p.media.nodes.map(m=>m.image?.url||'')})}process.stdout.write(JSON.stringify(O));
