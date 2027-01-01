// Neue Beschreibungen samt Suchtext setzen: node textneu.mjs liste.json [{h,alt,neu}] LIVE=1 ; nur wenn der Text im Shop noch gleich «alt» ist; Suchtext = neue Einleitung
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';const J=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const st={ok:0,anders:0,fehler:0,fr:0};const A=[];
const kz=(s,n)=>{s=s.trim();if(s.length<=n)return s;const t=s.slice(0,n+1);const i=Math.max(t.lastIndexOf('. '),t.lastIndexOf('! '),t.lastIndexOf('? '));return i>70?t.slice(0,i+1):t.slice(0,t.lastIndexOf(' ')).replace(/[,;:–-]+$/,'')+'.'};
const klar=s=>s.replace(/<!--[\s\S]*?-->/g,'').replace(/<[^>]+>/g,' ').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/\s+/g,' ').trim();
let n=0;await Promise.all([0,1,2].map(async()=>{while(n<J.length){const j=J[n++];try{const {p}=await g('query($h:String!){p:productByHandle(handle:$h){id title status descriptionHtml seo{title description} translations(locale:"fr"){key}}}',{h:j.h});
 if(!p||p.descriptionHtml!==j.alt){st.anders++;A.push(j.h);continue}
 const ein=klar(j.neu.split(/<(?:h[2-5]|ul|div|table)\b/i)[0]);const sd=kz(ein,158);if(ein.length<50){st.fehler++;console.log('kurz',j.h);continue}
 if(!LIVE){st.ok++;if(n<6)console.log(p.title,'|',sd);continue}
 fs.appendFileSync('klein-vorher.jsonl',JSON.stringify({handle:j.h,...p})+'\n');const r=(await g('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}',{p:{id:p.id,descriptionHtml:j.neu,seo:{title:p.seo.title,description:sd}}})).productUpdate;if(r.userErrors.length){st.fehler++;console.log(j.h,r.userErrors[0].message);continue}
 const k=p.translations.map(x=>x.key).filter(x=>/^(body_html|meta_description)$/.test(x));if(k.length){await g('mutation($i:ID!,$k:[String!]!){translationsRemove(resourceId:$i,translationKeys:$k,locales:["fr"]){userErrors{message}}}',{i:p.id,k});st.fr++}
 st.ok++}catch(e){st.fehler++;console.log(j.h,e.message.slice(0,140))}}}));fs.writeFileSync(process.argv[2]+'.anders',JSON.stringify(A));console.log(JSON.stringify(st));
