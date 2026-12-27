// Ansicht «luxe-gestalten» für die sechs Sammlungen. Rückweg: ZURUECK=1 (vorher war das Feld überall leer, siehe sicherung/texte.json)
import {g} from './g.mjs';const S=process.env.ZURUECK==='1'?'':'luxe-gestalten';
for(const h of ['selbst-gestalten-1','sg-bekleidung','sg-trinken','sg-accessoires','sg-wohnen','sg-taschen']){const c=(await g(`query($h:String!){collectionByHandle(handle:$h){id templateSuffix}}`,{h})).collectionByHandle;
const r=await g(`mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{templateSuffix} userErrors{message}}}`,{i:{id:c.id,templateSuffix:S}});console.log(h,JSON.stringify(c.templateSuffix),'→',JSON.stringify(r.collectionUpdate.collection?.templateSuffix),JSON.stringify(r.collectionUpdate.userErrors))}
