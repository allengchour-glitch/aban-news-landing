// Letzte Ereignisse im Shop: node ereig.mjs "suche" anzahl   (nur lesend)
import {g} from '../tk/g.mjs';const [q,n]=process.argv.slice(2);
const r=await g('query($q:String,$n:Int!){e:events(first:$n,reverse:true,sortKey:CREATED_AT,query:$q){nodes{__typename id createdAt action message appTitle attributeToUser ... on BasicEvent{subjectId subjectType additionalContent}}}}',{q,n:+n||20}).catch(e=>({f:e.message.slice(0,500)}));
if(r.f)console.log(r.f);else for(const e of r.e.nodes)console.log(e.createdAt,e.action,e.subjectType,e.subjectId?.split('/').pop(),'|',e.appTitle,'|',(e.message||'').replace(/<[^>]+>/g,'').slice(0,140));
