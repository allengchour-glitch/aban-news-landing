// Laedt zugeschnittene Bilder hoch, haengt sie an ihre Ausfuehrung und loest die
// Originale mit Werbetext vom Produkt. Die Dateien bleiben unter Inhalt > Dateien.
// node setzen.mjs pruefen|schreiben|zurueck
import {shopifyClientSecret} from '../../automation/lib/shopify_secret.mjs';
import fs from 'node:fs';import path from 'node:path';
const MODUS=process.argv[2]||'pruefen';
const HIER=path.dirname(new URL(import.meta.url).pathname);
const PLAN=JSON.parse(fs.readFileSync(path.join(HIER,process.env.PLAN||'plan.json'),'utf8'));
const SICHER=path.join(HIER,'sicherung.json');
const SHOP=process.env.SHOPIFY_SHOP||'au3j0y-hq.myshopify.com';
const T=(await(await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:process.env.SHOPIFY_CLIENT_ID,client_secret:shopifyClientSecret(),grant_type:'client_credentials'})})).json()).access_token;
// Drosselung: Shopify antwortet unter Last mit THROTTLED. Ohne Warteschleife
// bricht ein Lauf mitten in der Liste ab (gelernt in Runde 10).
const gql=async(q,v)=>{for(let i=0;i<8;i++){const r=await fetch(`https://${SHOP}/admin/api/2025-01/graphql.json`,{method:'POST',headers:{'X-Shopify-Access-Token':T,'Content-Type':'application/json'},body:JSON.stringify({query:q,variables:v})});const j=await r.json();if(j.errors){if(/hrottl/i.test(JSON.stringify(j.errors))){await new Promise(z=>setTimeout(z,8000));continue}throw new Error(JSON.stringify(j.errors).slice(0,400))}return j.data}throw new Error('8 mal gedrosselt, abgebrochen')};
const schlaf=ms=>new Promise(z=>setTimeout(z,ms));

async function zustand(p){
  const d=await gql(`query($id:ID!){product(id:$id){title media(first:40){nodes{id ... on MediaImage{image{url}}}}
    variants(first:50){nodes{id title media(first:3){nodes{id}}}}}}`,{id:p.id});
  return d.product;
}
if(MODUS==='pruefen'){
  for(const p of PLAN.produkte){
    const z=await zustand(p);
    const ids=z.media.nodes.map(m=>m.id);
    console.log('==',p.handle,'|',z.title,'| Bilder',ids.length);
    for(const n of p.neu) console.log('   soll weg:',n.ersetzt||'(nur neu)',n.ersetzt?(ids.includes(n.ersetzt)?'steht noch':'ERLEDIGT'):'');
    for(const l of p.loesen) console.log('   soll weg:',l,ids.includes(l)?'steht noch':'ERLEDIGT');
    for(const v of z.variants.nodes) console.log('   Ausf',v.title,'->',v.media.nodes.map(m=>m.id.split('/').pop()).join(',')||'KEIN BILD');
  }
  process.exit(0);
}
if(MODUS==='zurueck'){
  const s=JSON.parse(fs.readFileSync(SICHER,'utf8'));
  for(const e of s){
    if(e.wiederHinzu?.length){
      for(const m of e.wiederHinzu){
        const r=await gql(`mutation($id:ID!,$add:[ID!]){fileUpdate(files:{id:$id,referencesToAdd:$add}){userErrors{message}}}`,{id:m,add:[e.produkt]});
        console.log('zurueck',m,JSON.stringify(r.fileUpdate.userErrors));
      }
    }
    for(const v of e.varianten||[]) {
      const r=await gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}`,
        {p:e.produkt,v:[{id:v.id,mediaId:v.vorher}]});
      console.log('Ausf zurueck',v.id,JSON.stringify(r.productVariantsBulkUpdate.userErrors));
    }
  }
  process.exit(0);
}
// schreiben
const sicherung=[];
for(const p of PLAN.produkte){
  const vorher=await zustand(p);
  const eintrag={produkt:p.id,handle:p.handle,wiederHinzu:[],varianten:[],neueMedien:[]};
  // 1. neue Bilder hochladen
  for(const n of p.neu){
    const datei=path.join(HIER,n.datei);
    const name=path.basename(datei);
    const st=(await gql(`mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}`,
      {i:[{filename:name,mimeType:'image/jpeg',resource:'IMAGE',httpMethod:'POST'}]})).stagedUploadsCreate;
    if(st.userErrors.length){console.log('Upload-Ziel fehlgeschlagen',name,JSON.stringify(st.userErrors));continue}
    const ziel=st.stagedTargets[0];
    const form=new FormData();
    for(const par of ziel.parameters) form.append(par.name,par.value);
    form.append('file',new Blob([fs.readFileSync(datei)],{type:'image/jpeg'}),name);
    const up=await fetch(ziel.url,{method:'POST',body:form});
    if(!up.ok){console.log('Upload fehlgeschlagen',name,up.status);continue}
    const cm=(await gql(`mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$m){media{... on MediaImage{id status}} mediaUserErrors{message}}}`,
      {id:p.id,m:[{originalSource:ziel.resourceUrl,alt:n.alt,mediaContentType:'IMAGE'}]})).productCreateMedia;
    if(cm.mediaUserErrors.length){console.log('Anlegen fehlgeschlagen',name,JSON.stringify(cm.mediaUserErrors));continue}
    n.neueId=cm.media[0].id;eintrag.neueMedien.push(n.neueId);
    console.log('hochgeladen',name,'->',n.neueId);
  }
  // 2. warten, bis die Medien bereit sind
  for(let i=0;i<30;i++){
    const z=await zustand(p);
    const offen=p.neu.filter(n=>n.neueId&&!z.media.nodes.find(m=>m.id===n.neueId&&m.image?.url));
    if(!offen.length)break;
    await schlaf(4000);
  }
  // 3. Ausfuehrungen umhaengen
  const umzuhaengen=p.neu.filter(n=>n.variante&&n.neueId);
  if(umzuhaengen.length){
    const v=umzuhaengen.map(n=>{
      const alt=vorher.variants.nodes.find(x=>x.id===n.variante);
      eintrag.varianten.push({id:n.variante,vorher:alt?.media.nodes[0]?.id||null});
      return {id:n.variante,mediaId:n.neueId};
    });
    const r=await gql(`mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){productVariants{id media(first:2){nodes{id}}} userErrors{message field}}}`,{p:p.id,v});
    console.log('Ausfuehrungen',JSON.stringify(r.productVariantsBulkUpdate.userErrors));
  }
  // 4. alte Bilder loesen
  const weg=[...p.neu.filter(n=>n.ersetzt&&n.neueId).map(n=>n.ersetzt),...p.loesen];
  for(const m of weg){
    const r=await gql(`mutation($id:ID!,$rm:[ID!]){fileUpdate(files:{id:$id,referencesToRemove:$rm}){userErrors{message}}}`,{id:m,rm:[p.id]});
    const f=r.fileUpdate.userErrors;
    console.log('geloest',m,f.length?JSON.stringify(f):'ok');
    if(!f.length)eintrag.wiederHinzu.push(m);
  }
  // 5. Reihenfolge, wo gewuenscht
  const vorn=p.neu.find(n=>n.anPlatz===1&&n.neueId);
  if(vorn){
    const r=await gql(`mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){mediaUserErrors{message}}}`,
      {id:p.id,m:[{id:vorn.neueId,newPosition:"0"}]});
    console.log('nach vorn',JSON.stringify(r.productReorderMedia.mediaUserErrors));
  }
  sicherung.push(eintrag);
  fs.writeFileSync(SICHER,JSON.stringify(sicherung,null,1));
}
console.log('fertig');
