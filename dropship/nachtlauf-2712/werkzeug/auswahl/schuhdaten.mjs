// Kurze Datenliste «Auf einen Blick» für Schuhe: node schuhdaten.mjs plan.json (LIVE=1) ; plan [{h,F:["Obermaterial laut Hersteller: …",…]}]. Sichert nach klein-vorher.jsonl.
import {g} from '../tk/g.mjs';import {readFileSync,appendFileSync} from 'fs';
const LIVE=process.env.LIVE==='1';const J=JSON.parse(readFileSync(process.argv[2],'utf8')).filter(j=>j.F.length);const st={ok:0,schon:0,fehler:0,fehlt:0};let n=0;
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
await Promise.all([0,1,2].map(async()=>{while(n<J.length){const j=J[n++];try{
 const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id handle title status productType tags descriptionHtml seo{title description}}}',{h:j.h});if(!p){st.fehlt++;continue}
 if(/Auf einen Blick<\/h\d>/.test(p.descriptionHtml)||!p.descriptionHtml.startsWith('<p>')){st.schon++;continue}
 const ob=j.F.find(x=>/^Obermaterial/.test(x));let d=p.descriptionHtml,i=d.indexOf('</p>')+4,a=d.slice(0,i),r=d.slice(i);let sd=p.seo.description||'';
 if(ob){a=a.replace(/ Material laut Hersteller: [^.<]+\./,'');sd=sd.replace(/Material laut Hersteller: [^.]+\./,ob+'.')}
 const wort=x=>x.split(': ').pop().toLowerCase();r=r.replace(/<li>([^<]*)<\/li>\s*/g,(m,x)=>/^(?:Material|Obermaterial|Sohle|Futter|Innenfutter)\b/i.test(x)&&ob?'':m).replace(/<h[34]>[^<]{3,40}<\/h[34]>\s*<ul>\s*<\/ul>\s*/g,'');
 d=a+'<h3>Auf einen Blick</h3><ul>'+j.F.map(x=>`<li>${esc(x)}</li>`).join('')+'</ul>'+r;
 if(!LIVE){if(st.ok<3)console.log(d.replace(/<[^>]+>/g,' ').slice(0,420));st.ok++;continue}
 appendFileSync('klein-vorher.jsonl',JSON.stringify(p)+'\n');const e=(await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id descriptionHtml} userErrors{message}}}',{p:{id:p.id,descriptionHtml:d,seo:{title:p.seo.title||p.title+' | LuxeStyle CH',description:sd}}})).productUpdate;
 if(e.userErrors.length||!/Auf einen Blick/.test(e.product?.descriptionHtml||'')){st.fehler++;console.log(j.h,JSON.stringify(e.userErrors));continue}st.ok++}catch(e){st.fehler++;console.log(j.h,e.message.slice(0,140))}}}));console.log(JSON.stringify(st));
