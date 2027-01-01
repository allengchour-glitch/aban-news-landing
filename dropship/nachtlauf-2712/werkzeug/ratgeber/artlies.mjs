// Ratgeber roh lesen: node artlies.mjs handle -> body auf stdout
import {g} from '../tk/g.mjs';const r=await g('query($q:String!){articles(first:3,query:$q){nodes{id handle title body updatedAt seo:metafield(namespace:"global",key:"description_tag"){value}}}}',{q:'handle:'+process.argv[2]});for(const a of r.articles.nodes)if(a.handle===process.argv[2])process.stdout.write(a.body)
