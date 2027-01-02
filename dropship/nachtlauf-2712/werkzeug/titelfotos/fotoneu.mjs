// Eigene Bilddatei an einen Artikel hängen und auf Platz 1 setzen: node fotoneu.mjs liste.json [{h,datei,alt}]  LIVE=1
import {g} from '../tk/g.mjs';import {hochladen} from '../tk/hoch.mjs';import fs from 'fs';import {basename} from 'path';
const L=JSON.parse(fs.readFileSync(process.argv[2])),LIVE=process.env.LIVE==='1',s=ms=>new Promise(r=>setTimeout(r,ms));const Z={ok:0,fehler:0};
const P='query($h:String!){p:productByHandle(handle:$h){id status media(first:60){nodes{id status alt}}}}';
for(const {h,datei,alt} of L){const {p}=await g(P,{h});if(!p){console.log('fehlt',h);Z.fehler++;continue}if(!fs.existsSync(datei)){console.log('Datei fehlt',datei);Z.fehler++;continue}
 if(p.media.nodes.some(m=>m.alt===alt)){console.log('Bild mit diesem Alternativtext ist schon da',h);continue}
 if(!LIVE){console.log('würde anhängen',h,p.media.nodes.length,'Bilder');continue}
 const A=await hochladen([datei]);const r=await g('mutation($p:ProductUpdateInput!,$m:[CreateMediaInput!]){productUpdate(product:$p,media:$m){product{media(first:60){nodes{id status alt}}}userErrors{message}}}',{p:{id:p.id},m:[{originalSource:A[basename(datei)],alt,mediaContentType:'IMAGE'}]});
 if(r.productUpdate.userErrors.length){console.log(h,r.productUpdate.userErrors[0].message);Z.fehler++;continue}
 let n;for(let i=0;i<20;i++){await s(2000);n=(await g(P,{h})).p.media.nodes.find(m=>m.alt===alt&&!p.media.nodes.some(x=>x.id===m.id));if(n&&n.status==='READY')break;if(n&&n.status==='FAILED')break}
 if(!n||n.status!=='READY'){console.log('Bild nicht fertig',h,n?.status);Z.fehler++;continue}
 const o=await g('mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){mediaUserErrors{message}}}',{id:p.id,m:[{id:n.id,newPosition:'0'}]});if(o.productReorderMedia.mediaUserErrors.length){console.log(h,o.productReorderMedia.mediaUserErrors[0].message);Z.fehler++;continue}
 await s(2500);const e=(await g(P,{h})).p.media.nodes[0];if(e.id===n.id){Z.ok++;console.log('ok',h,n.id)}else{Z.fehler++;console.log('Reihenfolge anders',h)}}
console.log(JSON.stringify(Z));
