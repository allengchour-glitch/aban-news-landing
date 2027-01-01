// Grösse aus dem Farbwert in die Grössen-Auswahl holen («Weiss-5XS / XS» → «Weiss / 5XS»).
// node mischfix.mjs mischvar.json [LIVE=1]  ·  MAP={"Meerblau":"Seeblau"} für abweichende Farbnamen
import {g} from '../tk/g.mjs';import fs from 'fs';
const LIVE=process.env.LIVE==='1',MAP=JSON.parse(process.env.MAP||'{}'),NUR=(process.env.NUR||'').split(',').filter(Boolean),OHNE=/^(hip-hop-cuban|fitnessreifen|modell-soft-velvet|moskitonetz)/;
const ORD=['5XS','4XS','3XS','2XS','XXS','XS','S','M','L','XL','2XL','XXL','3XL','XXXL','4XL','5XL','6XL','7XL','8XL','9XL'];
const rang=v=>{const i=ORD.indexOf(v);if(i>=0)return 1000+i;const n=parseFloat(v.replace(',','.'));return isNaN(n)?5000:n};
const D=JSON.parse(fs.readFileSync(process.argv[2]));const S={artikel:0,varianten:0,konflikt:0,fehler:0,offen:0};
for(const x of D){if(OHNE.test(x.h)||(NUR.length&&!NUR.some(n=>x.h.startsWith(n))))continue;
  const val=v=>Object.fromEntries(v.selectedOptions.map(o=>[o.name,o.value]));const M=Object.fromEntries(x.misch.map(([v,b,s])=>[v,[b.replace(/[-,·/ ]+$/,''),s]]));
  const Z=x.V.filter(v=>M[val(v)[x.opt]]);if(!Z.length)continue;
  const da=new Set(x.V.filter(v=>!M[val(v)[x.opt]]).map(v=>val(v)[x.opt]+'|'+val(v)[x.gr]));const farben=new Set(x.V.filter(v=>!M[val(v)[x.opt]]).map(v=>val(v)[x.opt]));
  const U=[];for(const v of Z){let [b,s]=M[val(v)[x.opt]];b=MAP[x.h+'|'+b]||MAP[b]||b;if(!farben.has(b)){S.offen++;console.log('OFFEN',x.h.slice(0,40),'| Farbe fehlt:',b,'| da:',[...farben].slice(0,14).join(', '));continue}
    if(da.has(b+'|'+s)){S.konflikt++;console.log('KONFLIKT',x.h.slice(0,40),b,s);continue}da.add(b+'|'+s);U.push({id:v.id,optionValues:x.o.map(o=>({optionName:o.name,name:o.name===x.opt?b:o.name===x.gr?s:val(v)[o.name]}))})}
  if(!U.length)continue;S.artikel++;S.varianten+=U.length;if(!LIVE)continue;
  let r=await g('mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{field message}}}',{p:x.id,v:U});let e=r.productVariantsBulkUpdate.userErrors;if(e.length){S.fehler++;console.log('FEHLER',x.h,JSON.stringify(e).slice(0,300));continue}
  const {product:p}=await g('query($i:ID!){product(id:$i){options{id name optionValues{id name hasVariants}}}}',{i:x.id});
  const go=p.options.find(o=>o.name===x.gr),W=go.optionValues.filter(v=>v.hasVariants).sort((a,b)=>rang(a.name)-rang(b.name));
  const weg=p.options.find(o=>o.name===x.opt).optionValues.filter(v=>!v.hasVariants).map(v=>v.id);
  r=await g('mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{field message}}}',{p:x.id,o:p.options.map(o=>({name:o.name,values:(o.name===x.gr?W:o.optionValues.filter(v=>v.hasVariants)).map(v=>({name:v.name}))}))});e=r.productOptionsReorder.userErrors;if(e.length)console.log('REIHE',x.h,JSON.stringify(e).slice(0,200));
  if(weg.length){r=await g('mutation($p:ID!,$o:OptionUpdateInput!,$d:[ID!]){productOptionUpdate(productId:$p,option:$o,optionValuesToDelete:$d,variantStrategy:LEAVE_AS_IS){userErrors{field message}}}',{p:x.id,o:{id:p.options.find(o=>o.name===x.opt).id},d:weg});e=r.productOptionUpdate.userErrors;if(e.length)console.log('REST',x.h,JSON.stringify(e).slice(0,160))}
  const n=await g('query($i:ID!){product(id:$i){options{name values} variantsCount{count}}}',{i:x.id});const t=n.product;console.log(x.h.slice(0,46),'|',t.variantsCount.count===x.V.length?'gleich viele':'ANZAHL '+t.variantsCount.count+'/'+x.V.length,'|',t.options.map(o=>o.name+': '+o.values.join(' ')).join(' || ').slice(0,230))}
console.log(JSON.stringify(S));
