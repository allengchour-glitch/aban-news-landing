import assert from 'node:assert/strict';
import { pinPreis, pinPreisBestaetigt, pinBildpreis, pinGeldImText } from './pin_preis.mjs';

// Nachgestellte Preisstaffel vom 15.12.2026 mit synthetischen IDs. Kein Netz oder Publisher.
const shirt = {
  pageInfo: { hasNextPage: false },
  nodes: ['Weiss', 'Beige', 'Aprikose'].flatMap((farbe, f) => ['S', 'M', 'L', 'XL'].map((groesse, g) => ({
    id: 'gid://shopify/ProductVariant/' + (1 + 4*f + g), price: g ? '22.90' : '21.90',
    availableForSale: true, title: farbe + ' / ' + groesse,
  }))),
};
const spanne=(a,b,c='CHF',d=c)=>({minVariantPrice:{amount:a,currencyCode:c},maxVariantPrice:{amount:b,currencyCode:d}});
const amounts=shirt.nodes.map(x=>Number(x.price));
const range=spanne(Math.min(...amounts).toFixed(2),Math.max(...amounts).toFixed(2));
const alt = pinPreis(range);
let anzahl=0;
function check(label,erg,soll){
  assert.deepEqual(erg,soll,label);
  anzahl++;
}
check('zwölf Ausführungen',shirt.nodes.length,12);
check('vollständige Seite',shirt.pageInfo.hasNextPage,false);
check('alle kaufbar',shirt.nodes.every(n=>n.availableForSale===true),true);
check('jede Farbe in S',shirt.nodes.filter(n=>n.price==='21.90').map(n=>n.title),['Weiss / S','Beige / S','Aprikose / S']);
check('neun teurere Ausführungen',shirt.nodes.filter(n=>n.price==='22.90').length,9);
check('bisheriger Ausdruck',`CHF ${parseFloat(range.minVariantPrice.amount).toFixed(2)}`,'CHF 21.90');
check('Preis nach Änderung',alt?.text,'ab CHF 21.90');
check('gleich',pinPreis(spanne('21.90','21.9')).text,'CHF 21.90');
check('ganze Franken',pinPreis(spanne('20','20.000')).text,'CHF 20.00');
check('Rappendifferenz',pinPreis(spanne('21.90','21.91')).text,'ab CHF 21.90');
check('exakte Schwelle',pinPreis(spanne('19','20.00')).von,1900);
for(const r of [undefined,null,{},spanne(undefined,'21.90'),spanne('21.90',null),spanne('21.90','21.90','EUR'),spanne('21.90','21.90','CHF','USD'),spanne('21','21',''),spanne('20','19.99')]){
 check('Spanne oder Währung unklar',pinPreis(r),null);
}
for(const a of ['0','0.00','-12','','NaN','21.901','21.90 CHF','21,90',21.90,'1e2','1.',' 21.00']){
 check('ungültiger Betrag',pinPreis(spanne(a,a)),null);
}
const frisch=(variants=shirt,priceRangeV2=range)=>pinPreisBestaetigt(alt,{priceRangeV2,variants});
check('Preis bestätigt',frisch(),true);
check('fehlende Freigabe',pinPreisBestaetigt(null,{priceRangeV2:range,variants:shirt}),false);
check('Preisänderung',frisch(shirt,spanne('21.90','23.90')),false);
check('nur Mindestpreis geändert',frisch(shirt,spanne('20.90','22.90')),false);
check('Währung geändert',frisch(shirt,spanne('21.90','22.90','EUR')),false);
check('aktuelle Preise fehlen',frisch(shirt,null),false);
for(const variants of [null,{}, {nodes:shirt.nodes},{...shirt,pageInfo:{hasNextPage:true}}, {...shirt,nodes:[]}]){
 check('Seite unvollständig',frisch(variants),false);
}
for(const feld of ['price','id','availableForSale']){
 let v=structuredClone(shirt);delete v.nodes[0][feld];
 check('fehlendes Feld '+feld,frisch(v),false);
}
for(const [label,fn,soll] of [
 ['Doppelte ID',v=>v.nodes[1].id=v.nodes[0].id,false],
 ['Günstigste nicht kaufbar',v=>v.nodes.filter(n=>n.price==='21.90').forEach(n=>n.availableForSale=false),false],
 ['Nur eine Farbe S nicht kaufbar',v=>v.nodes[0].availableForSale=false,true],
 ['Abweichendes Minimum',v=>v.nodes[0].price='19.90',false],
 ['Abweichendes Maximum',v=>v.nodes[2].price='25.90',false],
 ['Leere Variante',v=>v.nodes[3]=null,false],
]){
 let v=structuredClone(shirt);fn(v);check(label,frisch(v),soll);
}

const bild = { preis_min: '21.90', preis_max: '22.90', preis_text: 'ab CHF 21.90' };
check('Manifest stimmt',pinBildpreis(alt,bild),true);
check('Manifest fehlt',pinBildpreis(alt,null),false);
check('ab fehlt',pinBildpreis(alt,{...bild,preis_text:'CHF 21.90'}),false);
check('Obergrenze im Manifest veraltet',pinBildpreis(alt,{...bild,preis_max:'23.90'}),false);
check('Bild-Erzeuger rundet den Abstand falsch',pinBildpreis(pinPreis(spanne('39.90','39.91')),
  {preis_min:'39.90',preis_max:'39.91',preis_text:'CHF 39.90'}),false);
check('Apostroph wie im Bild',pinBildpreis(pinPreis(spanne('1234','1234')),
  {preis_min:'1234.00',preis_max:'1234.00',preis_text:"CHF 1'234.00"}),true);
for (const id of ['abc', ' ', 'gid://shopify/Product/555', 'gid://shopify/ProductVariant/0']) {
 const v=structuredClone(shirt);
 v.nodes[0].id=id;
 check('Ungültige Varianten-ID',frisch(v),false);
}
for (const s of ['Jetzt CHF 18.90', 'Schon ab Fr. 18.–', 'Preis 21.00', '21,90CHF', '5 Franken', '79€', 'statt 21,00', 'CHF21.90'])
 check('zusätzliche Preisangabe '+s,pinGeldImText(s),true);
for (const s of ['Totenkopf-Shirt aus Europa', 'Lederarmband 20 cm', 'Neue Freiheiten', 'In Weiss, Beige und Aprikose'])
 check('keine Preisangabe '+s,pinGeldImText(s),false);
console.log(anzahl+' ok, 0 Fehler');
