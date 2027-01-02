// Doppelten Artikel auf Entwurf setzen und auf den gleichen Artikel umleiten: node doppelweg.mjs plan.json [{h, ziel:"/products/…"}] LIVE=1
// FOTO=1: gleiche Fotos selbst verglichen, Nummer darf abweichen (beim Lieferanten doppelt angelegt)
// Schutz: Ziel muss aktiv sein und mindestens eine gleiche Lieferantennummer führen. Rücknahme: Tags entfernen, aktivieren, Weiterleitung löschen (doppelweg-vorher.jsonl)
import { g } from '../tk/g.mjs'; import fs from 'fs'; const LIVE=process.env.LIVE==='1';const Z={ok:0,hatSchon:0,fehler:0};const N=s=>String(s||'').replace(/^CJ-(?=CJ)/,'');
const Q='query($h:String!){p:productByHandle(handle:$h){id title status tags variants(first:250){nodes{sku price}} resourcePublicationsV2(first:20){nodes{publication{id}}}}}';
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8')).filter(x=>x.ziel.startsWith('/products/'))){const {p}=await g(Q,{h:j.h});const b=(await g(Q,{h:j.ziel.split('/').pop()})).p;
 if(!p||!b||b.status!=='ACTIVE'||p.id===b.id){console.log('Ziel nicht aktiv',j.h);Z.fehler++;continue}const S=new Set(b.variants.nodes.map(v=>N(v.sku)));const gl=p.variants.nodes.filter(v=>S.has(N(v.sku))).length;if(!gl&&process.env.FOTO!=='1'){console.log('keine gleiche Nummer',j.h);Z.fehler++;continue}
 if(!LIVE){console.log(p.status,gl+'/'+p.variants.nodes.length,p.variants.nodes[0].price,'→',b.variants.nodes[0].price,'|',p.title.slice(0,50),'→',b.title.slice(0,50));Z.ok++;continue}
 fs.appendFileSync('doppelweg-vorher.jsonl',JSON.stringify({z:new Date().toISOString(),handle:j.h,ziel:j.ziel,...p})+'\n');
 const M=async(q,v,f)=>{const r=(await g(q,v))[f];if(r.userErrors.length)throw Error(r.userErrors[0].message)};
 try{await M('mutation($i:ID!,$t:[String!]!){tagsAdd(id:$i,tags:$t){userErrors{message}}}',{i:p.id,t:['dublette-cjpraefix','dublette-original-'+b.id.split('/').pop()]},'tagsAdd');
  if(p.status==='ACTIVE')await M('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{p:{id:p.id,status:'DRAFT'}},'productUpdate');
  const r=await g('query($q:String!){urlRedirects(first:3,query:$q){nodes{path}}}',{q:'path:/products/'+j.h});if(r.urlRedirects.nodes.some(x=>x.path==='/products/'+j.h))Z.hatSchon++;else await M('mutation($u:UrlRedirectInput!){urlRedirectCreate(urlRedirect:$u){userErrors{message}}}',{u:{path:'/products/'+j.h,target:j.ziel}},'urlRedirectCreate');
  const n=(await g(Q,{h:j.h})).p;if(n.status!=='DRAFT')throw Error('Rücklesen '+n.status);Z.ok++}catch(e){Z.fehler++;console.log(j.h,e.message)}}
console.log(JSON.stringify(Z));
