// Entwürfen Sperr-Tag und Umleitung nachtragen; entwurf:1 setzt vorher auf Entwurf. node sperrnach.mjs plan.json [{h,tag?,ziel,entwurf?}] LIVE=1
import { g } from '../tk/g.mjs'; import fs from 'fs'; const LIVE=process.env.LIVE==='1';
const s=ms=>new Promise(r=>setTimeout(r,ms)); const G=async(q,v)=>{for(let i=0;i<60;i++)try{return await g(q,v)}catch(e){if(!/THROTTLED|Throttled|fetch failed|50[234]/i.test(e.message))throw e;await s(1500)}throw Error('gedrosselt')};
const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),Z={tag:0,umleitung:0,hatSchon:0,entwurf:0,aktiv:0,fehler:0};const Zi=new Map();
for(const j of J){if(!Zi.has(j.ziel)){const {c}=await G('query($h:String!){c:collectionByHandle(handle:$h){productsCount{count}}}',{h:j.ziel.split('/').pop()});Zi.set(j.ziel,c?.productsCount.count||0)}if(!Zi.get(j.ziel)){console.log('Ziel leer',j.ziel);Z.fehler++;continue}
 const Q='query($h:String!){p:productByHandle(handle:$h){id title status tags}}';const {p}=await G(Q,{h:j.h});if(!p){console.log('fehlt',j.h);Z.fehler++;continue}
 if(p.status==='ACTIVE'&&!j.entwurf){console.log('ist aktiv',j.h);Z.aktiv++;continue}
 const r=await G('query($q:String!){urlRedirects(first:3,query:$q){nodes{path}}}',{q:'path:/products/'+j.h});const hat=r.urlRedirects.nodes.some(x=>x.path==='/products/'+j.h);
 if(!LIVE){if(j.tag&&!p.tags.includes(j.tag))Z.tag++;if(!hat)Z.umleitung++;else Z.hatSchon++;if(p.status==='ACTIVE')Z.entwurf++;continue}
 fs.appendFileSync('sperrnach-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),handle:j.h,...p})+'\n');
 if(p.status==='ACTIVE'){const u=await G('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{p:{id:p.id,status:'DRAFT'}});if(u.productUpdate.userErrors.length){Z.fehler++;console.log(j.h,u.productUpdate.userErrors[0].message);continue}Z.entwurf++}
 if(j.tag&&!p.tags.includes(j.tag)){const u=await G('mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}',{i:p.id,t:[j.tag]});if(u.tagsAdd.userErrors.length){Z.fehler++;console.log(j.h,u.tagsAdd.userErrors[0].message);continue}Z.tag++}
 if(!hat){const u=await G('mutation($u:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$u){userErrors{message}}}',{u:{path:'/products/'+j.h,target:j.ziel}});if(u.urlRedirectCreate.userErrors.length){Z.fehler++;console.log(j.h,u.urlRedirectCreate.userErrors[0].message);continue}Z.umleitung++}else Z.hatSchon++;
 const n=(await G(Q,{h:j.h})).p;if(n.status!=='DRAFT'||(j.tag&&!n.tags.includes(j.tag))){Z.fehler++;console.log('Rücklesen anders',j.h,n.status)}}
console.log(JSON.stringify(Z));
