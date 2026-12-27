// Raucherartikel: wer traegt die Kennzeichnung, wer nicht (nur lesen)
import {g} from '../tk/g.mjs';
const q=async s=>{let c=null,r=[];do{const d=await g('query($q:String!,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{handle title status tags resourcePublicationsV2(first:20){nodes{publication{catalog{title}} isPublished}}}}}',{q:s,c});r.push(...d.products.nodes);c=d.products.pageInfo.hasNextPage?d.products.pageInfo.endCursor:null}while(c);return r};
const A=await q('status:active tag:smoke-zubehoer');console.log('mit Tag',A.length);
for(const p of A.slice(0,4))console.log(p.handle,'|',p.title,'|',p.tags.filter(t=>/18|rauch|smoke|kiff|nicht/.test(t)).join(','),'|',p.resourcePublicationsV2.nodes.filter(x=>x.isPublished).map(x=>x.publication.catalog?.title).join(','));
const W=/zigarett|zigarr|tabak|shisha|wasserpfeif|bong|grinder|kr(ä|ae)uterm(ü|ue)hle|rauchzubeh|aschenbecher|drehmaschine|raucher|joint|pfeifenst/i;const S=new Set(A.map(p=>p.handle));
let N=[];for(const w of ['Zigarette','Zigaretten','Zigarre','Zigarren','Tabak','Shisha','Wasserpfeife','Grinder','Kräutermühle','Aschenbecher','Raucher','Pfeife','Pfeifen','Zigarettenstopfer','Zigarettenetui','Feuerzeug'])for(const p of await q('status:active title:*'+w+'*'))if(!S.has(p.handle)&&!N.some(x=>x.handle===p.handle))N.push(p);
console.log('ohne Tag',N.length);for(const p of N)console.log(p.handle,'|',p.title.slice(0,70),'|',p.resourcePublicationsV2.nodes.filter(x=>x.isPublished).length);
