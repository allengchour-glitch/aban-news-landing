// Ausführung mit dem Titelfoto nach vorn, damit die Seite mit dem angeklickten Foto und der passenden Auswahl öffnet.
// node erstwahl.mjs handles.json [LIVE=1] ; Sicherung erstwahl-vorher.jsonl ; ZURUECK=1 stellt die alte Reihenfolge her (aus der Sicherung)
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1',ZU=process.env.ZURUECK==='1',ZEIG=+(process.env.ZEIG||0),MEHR=+(process.env.MEHR||0);
const H=JSON.parse(fs.readFileSync(process.argv[2],'utf8')).map(x=>typeof x==='string'?x:x.h);const LG='erstwahl-ledger.txt';const F=new Set(fs.existsSync(LG)&&!ZU?fs.readFileSync(LG,'utf8').split('\n'):[]);const J=H.filter(h=>!F.has(h));
const nam=u=>(u||'').replace(/\?.*/,'').split('/').pop(),U='[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}';const wur=u=>{const n=nam(u).replace(/\.(jpe?g|png|webp|gif)$/i,'');return (n.match(new RegExp('^'+U))||n.match(/^\d{8,}/)||[n.replace(new RegExp('_'+U+'$'),'')])[0]};
const GR=/gr[öo]sse|menge|anzahl|stück|länge|breite|höhe|volumen|inhalt|leistung|speicher|kapazit|durchmesser|masse|stecker|packung|dicke/i;
const ZAHL=v=>/^(ca\.? )?\d|^(xs|s|m|l|xl|xxl|xxxl|[2-9]xl)\b|\bstück\b|\(nr\. ?\d|^nr\.? ?\d|^set \d|^\d+er|\b\d+ ?(cm|mm|ml|m|l|kg|g|w|v|zoll|gb|mah)\b/i.test(v);
const st={};const z=k=>{st[k]=(st[k]||0)+1};const M='mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){product{variants(first:100){nodes{availableForSale image{url}}}} userErrors{message code}}}';
const Q='query($h:String!){p:productByHandle(handle:$h){id title status featuredMedia{... on MediaImage{image{url}}} options{id name optionValues{id name}} variants(first:250){nodes{title availableForSale price selectedOptions{name value} image{url}}}}}';
const ALT=ZU?new Map(fs.readFileSync('erstwahl-vorher.jsonl','utf8').split('\n').filter(Boolean).map(l=>{const x=JSON.parse(l);return [x.h,x]})):null;const teuer=[];
let n=0,gez=0;await Promise.all([0,1,2,3].map(async()=>{while(n<J.length){const h=J[n++];try{const {p}=await g(Q,{h});if(!p||p.status!=='ACTIVE'){z('weg');continue}
 let opt;if(ZU){const a=ALT.get(h);if(!a){z('ohneSicherung');continue}opt=a.o.map(o=>{const x=p.options.find(y=>y.name===o.n);const rang=new Map(o.w.map((w,i)=>[w,i]));return {id:x.id,values:[...x.optionValues].sort((c,d)=>(rang.get(c.name)??999)-(rang.get(d.name)??999)).map(v=>({id:v.id}))}})}
 else{const f=p.featuredMedia?.image?.url,V=p.variants.nodes.filter(v=>v.availableForSale);if(!f||!V.length){z('ohne');continue}const e=V[0];if(!e.image){z('ersteOhneFoto');continue}if(nam(e.image.url)===nam(f)){z('schon');continue}
  let K=V.filter(v=>v.image&&nam(v.image.url)===nam(f));if(!K.length)K=V.filter(v=>v.image&&wur(v.image.url)===wur(f));if(!K.length){z('keine');continue}if(wur(e.image.url)===wur(f)&&nam(K[0].image.url)!==nam(f)){z('gleicheVorlage');continue}
  const gl=v=>v.selectedOptions.filter((o,i)=>o.value===e.selectedOptions[i].value).length;const t=K.map((v,i)=>[v,i]).sort((a,b)=>gl(b[0])-gl(a[0])||a[0].price-b[0].price||a[1]-b[1])[0][0];
  const D=t.selectedOptions.filter((o,i)=>o.value!==e.selectedOptions[i].value);if(!D.length){z('gleich');continue}
  if(D.some(o=>GR.test(o.name))){z('grösse');continue}const O=new Map(p.options.map(o=>[o.name,o]));
  if(D.some(o=>{const w=O.get(o.name).optionValues.map(v=>v.name);return w.filter(ZAHL).length>=w.length/2})){z('zahlen');continue}
  const fak=t.price/e.price;if(fak>1.0001+MEHR){z('teurer');teuer.push({h,fak:+fak.toFixed(2),von:e.title,zu:t.title});continue}
  const vorn=new Map(D.map(o=>[o.name,o.value]));opt=p.options.map(o=>({id:o.id,values:[...o.optionValues].sort((a,b)=>(b.name===vorn.get(o.name))-(a.name===vorn.get(o.name))).map(v=>({id:v.id}))}));
  if(gez<ZEIG){gez++;console.log(h.slice(0,46),'|',p.title.slice(0,40),'|',e.title.slice(0,34),'->',t.title.slice(0,34),'|',e.price,t.price)}
  if(LIVE)fs.appendFileSync('erstwahl-vorher.jsonl',JSON.stringify({h,id:p.id,o:p.options.map(o=>({n:o.name,w:o.optionValues.map(v=>v.name)}))})+'\n')}
 if(!LIVE){z('würde');continue}
 const r=(await g(M,{p:p.id,o:opt})).productOptionsReorder;if(r.userErrors.length){z('fehler');console.log(h,JSON.stringify(r.userErrors).slice(0,200));continue}
 if(!ZU){const e2=r.product.variants.nodes.find(v=>v.availableForSale);const ok=e2?.image&&wur(e2.image.url)===wur(p.featuredMedia.image.url);z(ok?'ok':'anders');if(!ok)console.log('ANDERS',h);fs.appendFileSync(LG,h+'\n')}else z('zurück')
 if((st.ok||0)%500===0&&st.ok)console.log(st.ok)}catch(e){z('ausnahme');console.log(h,'X',e.message.slice(0,140))}}}));
console.log(JSON.stringify(st));if(teuer.length)fs.writeFileSync('erstwahl-teurer.json',JSON.stringify(teuer));
