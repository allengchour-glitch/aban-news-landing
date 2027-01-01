import {g} from '../tk/g.mjs';
const LIVE=process.env.LIVE==='1';const C='gid://shopify/Collection/763251097991';
if(process.env.ZEIG){const r=await g('query($h:String!){c:collectionByHandle(handle:$h){translations(locale:"fr"){key value}}}',{h:process.env.ZEIG});for(const t of r.c.translations)console.log(t.key,'|',t.value.slice(0,500));process.exit(0)}
const DE=`<p>Bis Freitag, 15. Januar bestellen, damit dein Geschenk am 14. Februar da ist. Hier findest du Geschenke für sie, für ihn und für euch beide: Halsketten und Ohrringe mit Herz, Schmuck mit Buchstaben, Partner-Armbänder, Rosen, die nicht verwelken, und fertige Geschenksets.</p>
<p><strong>Lieferzeit:</strong> Die meisten Artikel kommen direkt vom Hersteller und brauchen 10 bis 20 Werktage. Das voraussichtliche Lieferdatum steht auf jeder Produktseite. Der Valentinstag 2027 ist ein Sonntag, plane darum bis zum Freitag davor.</p>
<h3>So wählst du</h3>
<ul>
<li><strong>Für sie:</strong> eine Herzkette, ein Medaillon mit eurem Foto oder Kosmetiktaschen mit ihrem Buchstaben.</li>
<li><strong>Für ihn:</strong> ein Geschenkset mit Uhr, ein Portemonnaie aus Leder oder ein geflochtenes Armband.</li>
<li><strong>Für euch beide:</strong> Partner-Armbänder, ein Tassen-Set oder Klemmbausteine zum gemeinsamen Bauen.</li>
<li><strong>Selbst gestaltet:</strong> eine Tasse oder ein T-Shirt mit eurem Foto.</li>
</ul>
<p>Rund die Hälfte der Geschenke kostet weniger als CHF 20. Der Versand in der Schweiz kostet CHF 4.90, ab CHF 50 ist er gratis.</p>`;
const FR={title:'Cadeaux de Saint-Valentin',body_html:`<p>Commande jusqu’au vendredi 15 janvier pour que ton cadeau arrive avant le 14 février. Tu trouves ici des cadeaux pour elle, pour lui et pour vous deux : colliers et boucles d’oreilles en forme de cœur, bijoux avec initiale, bracelets pour couples, roses qui ne fanent pas et coffrets prêts à offrir.</p>
<p><strong>Livraison :</strong> la plupart des articles viennent directement du fabricant et arrivent en 10 à 20 jours ouvrables. La date de livraison prévue figure sur chaque page produit. En 2027, la Saint-Valentin tombe un dimanche : prévois donc le vendredi précédent.</p>
<h3>Comment choisir</h3>
<ul>
<li><strong>Pour elle :</strong> un collier cœur, un médaillon avec votre photo ou des trousses avec son initiale.</li>
<li><strong>Pour lui :</strong> un coffret avec montre, un portefeuille en cuir ou un bracelet tressé.</li>
<li><strong>Pour vous deux :</strong> des bracelets de couple, un duo de tasses ou des briques à assembler ensemble.</li>
<li><strong>Personnalisé :</strong> une tasse ou un t-shirt avec votre photo.</li>
</ul>
<p>Environ la moitié des cadeaux coûte moins de CHF 20. La livraison en Suisse coûte CHF 4.90, elle est offerte dès CHF 50.</p>`,meta_title:'Cadeaux de Saint-Valentin 2027 pour elle et lui | LuxeStyle',meta_description:'Idées cadeaux pour la Saint-Valentin : bijoux cœur, bracelets de couple, roses éternelles et coffrets pour lui. Commande jusqu’au 15 janvier, à temps pour le 14.'};
console.log(FR.meta_title.length,FR.meta_description.length);if(!LIVE)process.exit(0);
const u=await g('mutation($i:CollectionInput!){collectionUpdate(input:$i){userErrors{message}}}',{i:{id:C,descriptionHtml:DE}});console.log('DE',JSON.stringify(u.collectionUpdate.userErrors));
const {t}=await g('query($i:ID!){t:translatableResource(resourceId:$i){translatableContent{key digest}}}',{i:C});const T=Object.entries(FR).map(([key,value])=>({key,locale:'fr',value,translatableContentDigest:t.translatableContent.find(c=>c.key===key)?.digest}));console.log(T.map(x=>x.key+':'+!!x.translatableContentDigest).join(' '));
const r=await g('mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{message}}}',{i:C,t:T});console.log('FR',JSON.stringify(r.translationsRegister.userErrors));
const {p}=await g('query{p:productByHandle(handle:"herzanhanger-kette-470080"){id media(first:3){nodes{id}}}}');const m=await g('mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){mediaUserErrors{message}}}',{i:p.id,m:[{id:p.media.nodes[1].id,newPosition:'0'}]});console.log('Titelbild LOVE',JSON.stringify(m.productReorderMedia.mediaUserErrors));
