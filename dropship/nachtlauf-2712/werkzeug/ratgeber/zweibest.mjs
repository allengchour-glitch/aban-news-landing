// Ratgeber Rizinusoel (Foto und Set-Link), Wickeltext, franzoesische Beschreibungen von Wickel und Lampe. [LIVE=1] node zweibest.mjs
import {g} from '../tk/g.mjs';import fs from 'fs';const LIVE=process.env.LIVE==='1';
const SET='66048961446279',BILDALT='8d4b2416-8822-40fa-814b-547bee2822ec.jpg?v=1790550857',BILDNEU='a83a61c4-9ccf-4671-9ea0-5cc6eb7bc693.jpg?v=1790550857';
const fehler=e=>e?.length?JSON.stringify(e):'ok';const sich=o=>fs.appendFileSync('zweibest-vorher.jsonl',JSON.stringify(o)+'\n');
const REG='mutation($i:ID!,$t:[TranslationInput!]!){r:translationsRegister(resourceId:$i,translations:$t){userErrors{message field}}}';
const digest=async id=>Object.fromEntries((await g('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}',{i:id})).t.translatableContent.map(x=>[x.key,x.digest]));
// 1 Ratgeber
const {a}=await g('query{a:article(id:"gid://shopify/Article/1002487841153"){id body translations(locale:"fr"){key value}}}');
const karte=(b,fr)=>{const p=fr?'/fr':'';const s=b.indexOf('<!--lx-produktkarte-rizinus-->'),e=b.indexOf('<!--lx-bestseller-rizinus-->');if(s<0||e<0)throw new Error('Karte fehlt');let k=b.slice(s,e);const L=`href="${p}/products/rizinusol-wickel-wiederverwendbar-bauch-nacken"`;const n=k.split(L).length-1,m=k.split(BILDALT).length-1;if(n!==2||m!==1)throw new Error(`Karte anders: Links ${n} Bild ${m}`);
 k=k.split(L).join(`href="${p}/products/rizinusol-wickel-wiederverwendbar-bauch-nacken?variant=${SET}"`).replace(BILDALT,BILDNEU).replace(/ alt="[^"]*"/,fr?' alt="Set kaki : enveloppement pour le ventre et enveloppement séparé pour le cou"':' alt="Khaki-Set mit Bauchwickel und separatem Nackenwickel"').replace('object-fit:cover','object-fit:contain;background:#fff');return b.slice(0,s)+k+b.slice(e)};
const frA=a.translations.find(t=>t.key==='body_html').value;const nDe=karte(a.body,false),nFr=karte(frA,true);
console.log('Ratgeber DE',a.body.length,'->',nDe.length,'FR',frA.length,'->',nFr.length);
if(LIVE){sich({id:a.id,de:a.body,fr:frA});const r=(await g('mutation($i:ID!,$a:ArticleUpdateInput!){r:articleUpdate(id:$i,article:$a){userErrors{message}}}',{i:a.id,a:{body:nDe}})).r;const d=await digest(a.id);const q=(await g(REG,{i:a.id,t:[{locale:'fr',key:'body_html',value:nFr,translatableContentDigest:d.body_html}]})).r;console.log('  geschrieben',fehler(r.userErrors),fehler(q.userErrors))}
// 2 Wickel
const W='gid://shopify/Product/16592643817863';const w=JSON.parse(fs.readFileSync('p_16592643817863.json','utf8'));const wj=(await g('query($i:ID!){p:product(id:$i){descriptionHtml}}',{i:W})).p.descriptionHtml;if(wj!==w.descriptionHtml)throw new Error('Wickeltext seit dem Lesen geaendert');
const alt='Das sind CHF 6 mehr als der Bauchwickel mit Klett allein (CHF 16.90) und CHF 5 mehr als der mit Knöpfen (CHF 17.90).';if(wj.split(alt).length!==2)throw new Error('Satz nicht gefunden');
const wn=wj.replace(alt,'Einzeln kostet der Bauchwickel je nach Verschluss und Farbe CHF 16.90 bis 18.90, der Nackenwickel CHF 16.90.');
const wf=fs.readFileSync('wickel_text_fr.html','utf8').trim(),lf=fs.readFileSync('lampe_text_fr.html','utf8').trim();
const o=(await g('query($i:ID!){p:product(id:$i){options{optionValues{id name}} translations(locale:"fr"){key value}}}',{i:W})).p;
if(LIVE){sich({id:W,de:wj,fr:o.translations});const r=(await g('mutation($p:ProductUpdateInput!){r:productUpdate(product:$p){userErrors{message}}}',{p:{id:W,descriptionHtml:wn}})).r;const d=await digest(W);const md='Enveloppement réutilisable pour huile de ricin : ventre ou cou dès CHF 16.90, set CHF 22.90. Boutons, scratch ou élastique. Livraison en Suisse dès CHF 4.90.';
 const q=(await g(REG,{i:W,t:[{locale:'fr',key:'body_html',value:wf,translatableContentDigest:d.body_html},{locale:'fr',key:'meta_description',value:md,translatableContentDigest:d.meta_description}]})).r;console.log('Wickel',fehler(r.userErrors),fehler(q.userErrors));
 for(const v of o.options.flatMap(x=>x.optionValues).filter(v=>/Klett/.test(v.name))){const dd=await digest(v.id);const z=(await g(REG,{i:v.id,t:[{locale:'fr',key:'name',value:v.name.startsWith('Set')?'Set ventre + cou · Scratch':'Enveloppement abdominal · Scratch',translatableContentDigest:dd.name}]})).r;console.log('  Auswahl',v.name,fehler(z.userErrors))}
 const L='gid://shopify/Product/15450836566401';const dl=await digest(L);const z=(await g(REG,{i:L,t:[{locale:'fr',key:'body_html',value:lf,translatableContentDigest:dl.body_html}]})).r;console.log('Lampe FR',fehler(z.userErrors))}
