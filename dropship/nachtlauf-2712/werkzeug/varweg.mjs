// Ausfuehrungen entfernen (Lizenzfiguren, falsche Stecker): node varweg.mjs liste.json ; liste=[{h, weg:["Titel",…]} oder {h, wert:["Auswahlwert",…]}] ; LIVE=1 schreibt, sichert vorher nach varweg-vorher.jsonl
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
for(const j of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){
 const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id title variants(first:250){nodes{id title sku price compareAtPrice selectedOptions{name value} image{url}}}}}',{h:j.h});
 const wt=j.wert||[],wg=j.weg||[];const W=p.variants.nodes.filter(v=>wg.includes(v.title)||v.selectedOptions.some(o=>wt.includes(o.value)));const soll=wt.length?W.length:wg.length;console.log(j.h,'Ausfuehrungen',p.variants.nodes.length,'weg',W.length,'von',wt.length?wt.join('+'):wg.length);
 if(!W.length||W.length!==soll||W.length>=p.variants.nodes.length){console.log('  uebersprungen');continue}
 if(!LIVE)continue;fs.appendFileSync('varweg-vorher.jsonl',JSON.stringify({h:j.h,id:p.id,weg:W})+'\n');
 const r=(await g('mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){product{variantsCount{count}} userErrors{message}}}',{p:p.id,v:W.map(v=>v.id)})).productVariantsBulkDelete;
 console.log('  ',r.userErrors.length?r.userErrors[0].message:'jetzt '+r.product.variantsCount.count)}
