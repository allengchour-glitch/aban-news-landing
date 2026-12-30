#!/usr/bin/env node
/* cj_category_fill.mjs — allgemeiner CJ-Import mit ECHTEN Produktnamen (Gemini→DE-Titel+Beschreibung).
 * CJ-Kategorie-Browse → product/query (echter Name, Bilder, Preis) → Gemini DE-Titel+Galaxus-Beschreibung
 * (grounded, nichts erfinden) → productSet+Media+Publish(6 Kanäle) → Ledger. Dedup dropship/cj_niche_done.txt.
 * ENV: CJ_TOKEN · SHOPIFY_CLIENT_ID/SECRET · GEMINI(/tmp/gemini_key) · GRP=nagel · CAP=40 · DRY=1
 */
import fs from 'node:fs';
import { nachlauf } from './eimer_etikette.mjs';   // 02.10.: Eimer-Boden für Massen-Schreiber
import { istKlinge, istHandklinge } from './klingenregel.mjs';
import { nurAltnetz, DRAFT_TAG as MOBILFUNK_TAG } from './mobilfunk.mjs';   // 10.10.2026: nur 2G/3G = in CH ohne Netz
import { schonBeansprucht } from './cj_claim.mjs';
import { produktSaeubern } from './marken_filter.mjs';
import { markeAlsWare } from './marke_als_ware.mjs';   // 10.10.2026: Fremdmarke als Ware («Harrods Keramik-Tasse», «iPhone 12» = Smartwatch)
import { echoVomLieferanten } from './titel_sprache.mjs';
import { technikWache } from './technik_plausibel.mjs';
import { teilAlsGeraet } from './teil_als_geraet.mjs';   // 16.12.2026: Teil als Gerät
import { gefahrgutSperre } from './gefahrgut_regel.mjs';   // 17.12.2026: Brennstoff-Feuerzeuge/Gas/Verbrenner (kein CH-Versand) + Lasergravierer
import { steckerTor } from './lib/stecker_ch.mjs';   // 22.12.2026: US/UK/AU/CN…-Stecker gar nicht anlegen, EU zuerst (data/stecker_ch_regel.json)
import { silberSperre } from './lib/silber_tor.mjs';   // 21.12.2026: Silber-Feingehalt («925», «S925», «Sterling») = nicht anlegen (dropship/SILBER-STAU-2112.md)
import { datenblattTor, melden as datenblattMelden } from './lib/datenblatt_tor.mjs';   // 22.12.2026: Gefahr, die nur im CJ-Datenblatt steht (Mithören, Sägeblatt am Winkelschleifer, Peroxid > 0,1 %, Kindersitz …) = nicht anlegen (data/datenblatt_regel.json, dropship/datenblatt-2212/)
import { bildFrage, bildFrei, bildTitelTor } from './lib/bild_frage.mjs';   // 22.12.2026: Bildfrage vor der Texterzeugung (Ware, fremde Marke, Tarnkamera), Titel gegen das Foto; aus mit BILD_FRAGE=0 oder dropship/_bild_frage_aus.txt
import { einwortTor, istEinwort, melden as einwortMelden } from './lib/einwort_tor.mjs';   // 22.12.2026: Ein-Wort-/Platzhalter-Titel → ein zweiter Text-Versuch mit Datenblatt, sonst überspringen
import { produktdetails } from './cj_specs.mjs';
import { grammatikTor, korrigieren as grammatikKorrigieren } from './lib/titel_grammatik_tor.mjs';   // 22.12.2026: Genus/Kasus + englischer Rest im Titel
import { copyPrompt, messSicher, wirkSicher, wahlSicher, textPolieren, fallenSicher } from './cj_copy_prompt.mjs';
import { textErzeugen, kontingentFrei } from './groq_text.mjs';
import { googleKategorie } from './google_kategorie.mjs';
import { typAusKategorie } from './produkttyp_aus_kategorie.mjs';   // 05.10.: Typ statt «Trend-Gadget»
import { seoTitel } from './seo_titel.mjs';   // 05.10.: SEO-Titel ≤ 70 ohne stille Kappung
const SHOP='au3j0y-hq.myshopify.com',API='2026-01';
const CID=process.env.SHOPIFY_CLIENT_ID,CSEC=process.env.SHOPIFY_CLIENT_SECRET;
const CJT=(process.env.CJ_TOKEN||'').trim();
const GK=(fs.existsSync('/tmp/gemini_key')?fs.readFileSync('/tmp/gemini_key','utf8'):process.env.GEMINI_API_KEY||'').trim();
const DRY=process.env.DRY==='1', CAP=parseInt(process.env.CAP||'40',10);
const LEDGER='dropship/cj_niche_done.txt';
// Publizieren + Quittung liegen seit 28.08.2026 in automation/cj_publish.mjs — es gab
// drei Fassungen dieser Funktion, und alle drei lasen nur die ANTWORT der Mutation
// statt des Zustands. Ergebnis: am 27./28.08. erneut Produkte in 5 von 6 Kanaelen.
import { publishVerified as _publishVerified, PUBS, GOOGLE_PUB, pubsNurLaden } from './cj_publish.mjs';
import { istRauchzubehoer, RAUCH_TAGS } from './rauchzubehoer.mjs';   // 19.12.2026: Rauchzubehör = nur Onlineshop + Shop
import { wimpernTor } from './lib/wimpernchemie_tor.mjs';   // 22.12.2026: Wimpernfarbe/-Dauerwelle nur für gewerbliche Verwendung → nicht anlegen (data/wimpernchemie_regel.json)
import { tierTyp } from './lib/tier_typ.mjs';   // 🐾 28.12.2026: «… für Hunde/Katzen» bekommt Haustierbedarf statt Sammeltyp (data/tier_typ_regel.json, Bestand: tier_typ_heilen.py)
import { rechtTor, textSauber } from './lib/neuware_tore.mjs';   // ⚖️ 27.12.2026: verbotene/nachweispflichtige Ware nicht anlegen, Lieferantentext säubern (Regeln wortgleich mit main)
import { istErotikCj, erotikTor } from './erotik_regel.mjs';   // 21.12.2026: Erotik-Ware wird NICHT angelegt (data/erotik_regel.json, dropship/EROTIK-TOR-2112.md)
import { istDesinfektion, DESINFEKTION_TAGS } from './cat_tags.mjs';   // 05.12.2026: Desinfektions-/Sterilisationsgeräte (data/desinfektion_regel.json)
// nurLaden = Desinfektions-/Sterilisationsgerät (Biozid-Aussage) → nur Onlineshop + Shop (cj_publish.pubsNurLaden; Klasse dropship/DESINFEKTION-KLASSE-0512.md)
const publishVerified = (tok, pid, klinge, nurLaden = false) => _publishVerified(
  sgql, tok, pid,
  nurLaden ? pubsNurLaden() : klinge ? PUBS.filter(x => !x.publicationId.endsWith(GOOGLE_PUB)) : PUBS);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
// ⚠️ 22.08.2026 — DIESER IMPORTER IGNORIERTE DAS GEWICHT und rechnete mit einer pauschalen
// Fracht-Lücke von CHF 8, also der Fracht eines LEICHTEN Artikels. Gemessen sind $6.34 ·
// $9.49 · $15.77 · $19.35 (Orders #1011, LX1013, LX1015) — die Fracht hängt am Gewicht.
// Dazu trug er noch den Aufschlag `landed+5`, der am 20.08. als 2 Franken UNTER den Kosten
// nachgewiesen wurde. Beides kommt jetzt aus cj_preis.mjs.
import { chf, kosten, gewicht, versandGewicht, spanneZuWeit } from './cj_preis.mjs';   // 07.12.2026: spanneZuWeit = Preis-Ausreisser-Filter (SPANNE_MAX, Standard 5, 0 = aus)

// ── Fashion-Modus (Zalando-Stil): CJ-Varianten "Farbe-Grösse" → Shopify Farbe+Grösse-Optionen ──
// Farbtabelle liegt seit 21.08.2026 in automation/farben_de.mjs — es gab drei
// Kopien, und die kleinste kannte «dark gray» nicht (51 Produkte mit «Dark Gray»
// im Farbwaehler). Neue Farben NUR dort nachtragen.
import { FARBEN as DECOLOR, deColor } from './farben_de.mjs';
import { titelMitMenge } from './stueckzahl.mjs';
import { SIZESET, SORDER, groesseName, istEinheitsgroesse } from './cj_groessen.mjs';
import { dubletteFinden, slugMerken } from './cj_dublette.mjs';
import { snippet } from './cj_snippet.mjs';   // Google-Suchergebnis-Text, EINE Quelle
import { codesNummerieren, kanarienGruen as farbcodeKanarien } from './farbcode_modell.mjs';   // 09.10.2026: Codes im Farbfeld → «Modell N»
import { praefixWeg, kanarienGruen as farbpraefixKanarien } from './farbcode_praefix.mjs';   // 10.10.2026: «2350 Black» → «Schwarz»
import { familienWerte, kanarienGruen as familiensetKanarien } from './familienset_werte.mjs';   // 10.10.2026: «Gray-Father S» → «Grau · Papa S»
import { akkuEinzeln } from './lib/akku_einzeln.mjs';   // 24.11.2026: Einzel-Akkus/Powerstations = kein CH-Versand
import { keyNorm, kanarienGruen as punktKanarien, dreiGroesse, dreiKanarienGruen } from './lib/punktgroesse.mjs';
import { ausfuehrungZuerst, gelieferteFarbe, mitFarbe } from './lib/eine_ausfuehrung.mjs';   // 29.12.2026: nur EINE CJ-Ausführung → ihr Bild vorn, ihre Farbe im Faktenblock
import { pelzTor } from './lib/pelz.mjs';   // 29.12.2026: «Pelzkragen» aus Polyester heisst Kunstpelz, echter Pelz kommt nicht in den Shop
import { fuellungTor, kunstfaserWort, istPpWatte } from './lib/fuellung.mjs';   // 29.12.2026: 棉服/«down cotton» ist Kunstfaser-Watte, weder Daune noch Baumwolle
import { laengeHeil } from './lib/laengenspanne.mjs';   // 29.12.2026: «Short (40cm<length≤50cm)» verlor beim Entfernen der Tags die obere Grenze → «Länge 40 cm»
import { wertDeListe } from './lib/wert_de_bruecke.mjs';   // 17.12.2026 Reste: «Black Sleeve» → «Schwarz Ärmel» schon beim Import   // 17.12.2026: «Yellow-36.» → Farbe + Grösse 36 (data/punktgroesse_regel.json)
const PUNKT_OK=punktKanarien(); if(!PUNKT_OK)console.error('punktgroesse: Kanarien rot — variantKey bleibt roh');
const DREI_OK=dreiKanarienGruen(); if(!DREI_OK)console.error('punktgroesse drei: Kanarien rot — dreistellige Grösse bleibt Farbe');
let PV_NAME='';   // 17.12.2026 Reste: Kontext für dreistellige Grösse, gesetzt in buildFashion
const FAMSET_OK=familiensetKanarien(); if(!FAMSET_OK)console.error('familienset_werte: Kanarien rot — Familien-Sets bleiben roh');
const FARBPRAEFIX_OK=farbpraefixKanarien(); if(!FARBPRAEFIX_OK)console.error('farbcode_praefix: Kanarien rot — Code vor Farbe bleibt');
const FARBCODE_OK=farbcodeKanarien(); if(!FARBCODE_OK)console.error('farbcode_modell: Kanarien rot — Codes bleiben unverändert');
// Grössen kommen aus automation/cj_groessen.mjs — dort und NUR dort ergänzen.
// ⚠️ CJ stellt der Farbe oft seinen Artikelcode voran: «A039 Black», «E7916 White»,
// «Ts3018 Pink» — und der stand danach im Farb-Dropdown, wo die Kundin ihn anklicken MUSS
// (2026-08-20, 151 aktive Produkte betroffen). `istCode` fing das nicht ab, weil es nur
// Werte prüft, die GANZ aus einem Code bestehen. Deshalb hier: Code-Token am Anfang oder
// Ende abschneiden, dann erst übersetzen.
// ⚠️ Kein Bindestrich im Token — «Beige-110v» (Spannung), «Yellow Bunny-100» (Grösse) und
// «Black-240D» sind Angaben, keine Artikelnummern. Kein Kleinbuchstaben-Start («tube24v»),
// keine Masseinheit hinter der Zahl, und der Buchstabenteil darf kein Farbwort sein.
const CODETOKEN=/^[A-Z][A-Za-z]{0,9}\d{2,7}[A-Za-z]?$/;
const CODEEINHEIT=/\d+(?:v|w|ml|cm|mm|kg|g|db|hz|mah|a|k)$/i;
const istCodeToken=t=>CODETOKEN.test(t)&&!CODEEINHEIT.test(t)
  &&!/^(?:UV\d{3}|TR\d{2}|RF\d{3}|SR\d{3,4}|IP\d{2}|CR\d{4}|LR\d{2,4}|AG\d{1,2}|20\d{2})$/i.test(t)
  &&!DECOLOR[(t.match(/^[A-Za-z]+/)||[''])[0].toLowerCase()];
const ohneCode=c=>{const p=(c||'').trim().split(/\s+/); if(p.length<2)return (c||'').trim();
  if(istCodeToken(p[0]))return p.slice(1).join(' ');
  if(istCodeToken(p[p.length-1]))return p.slice(0,-1).join(' ');
  return (c||'').trim();};
// Die Code-Entfernung darf nur greifen, wenn danach ALLE Farben verschieden bleiben:
// «A63 Black» und «A65 Black» würden sonst beide zu «Schwarz» — der Varianten-Dedup unten
// wirft eine der beiden weg, und ein kaufbarer Artikel verschwindet. Lieber der Code als
// eine verlorene Variante (dieselbe Regel wie im Bestandsreiniger: Kollision → gar nichts).
const codeMap=colors=>{const neu=colors.map(c=>deColor(ohneCode(c)));
  if(neu.some(x=>!x)||new Set(neu).size!==colors.length)return null;
  return neu.every((x,i)=>x===colors[i])?null:new Map(colors.map((c,i)=>[c,neu[i]]));};
const isSize=s=>{const u=(s||'').trim().toUpperCase();return SIZESET.has(u)||istEinheitsgroesse(u)||/^\d{1,2}$/.test(u)||/^(EU|US|UK)?\s?\d{2}$/.test(u);};

function parseVar(v){const k=PUNKT_OK?keyNorm(v.variantKey||''):(v.variantKey||'').trim();const i=k.lastIndexOf('-');let color=null,size=null;
 if(i>0){const a=k.slice(0,i).trim(),b=k.slice(i+1).trim();if(isSize(b)){color=a;size=groesseName(b.toUpperCase());}else if(DREI_OK&&dreiGroesse(b,PV_NAME)&&!/\d$/.test(a)){color=a;size=b;}else color=k;}
 else if(isSize(k))size=groesseName(k.toUpperCase());else color=k||null;
 return {color:color?deColor(color):null,size:size||null,price:v.variantSellPrice||v.variantSellPrice===0?v.variantSellPrice:v.sellPrice,sku:v.variantSku||'',weight:versandGewicht(v.variantWeight, v.packingWeight)};}
// 16.12.2026: Schweizer Shop — Auswahlwerte ohne «ß» (448 Bestandsprodukte hatten «Weiß», «Größe» …; Wächter variantennamen_korrigieren.py).
const ssCH=x=>x==null?x:String(x).replace(/ß/g,'ss').replace(/ẞ/g,'SS');
function buildFashion(d){
 PV_NAME=String(d.productNameEn||d.productName||'')+' '+String(d.categoryName||'');
 const vs=(d.variants||[]).map(parseVar).filter(v=>v.color||v.size); if(!vs.length)return null;
 const colors=[...new Set(vs.map(v=>v.color).filter(Boolean))];
 const sizes=[...new Set(vs.map(v=>v.size).filter(Boolean))].sort((a,b)=>{const ia=SORDER.indexOf(a),ib=SORDER.indexOf(b);if(ia>=0&&ib>=0)return ia-ib;return (parseInt(a)||99)-(parseInt(b)||99)||a.localeCompare(b);});
 const useC=colors.length>1||(colors.length===1&&!sizes.length), useS=sizes.length>0;
 const sMapC=useC?codeMap(colors):null;                // «A039 Black» → «Schwarz»
 // 10.10.2026: Code mit ZIFFER vorn vor der Farbe («2350 Black», «646 Schwarz») kennt ohneCode() nicht → data/farbcode_praefix_regel.json
 const prC=useC&&FARBPRAEFIX_OK?praefixWeg(colors.map(c=>sMapC?(sMapC.get(c)||c):c),d.productNameEn||''):null;
 const sMap0=prC?new Map(colors.map((c,i)=>[c,prC[i]])):sMapC;
 // 09.10.2026: Lieferantencodes im Farbfeld («QW121», «040401», gemischt mit «Blau») → «Modell N»; Regel = Bestand-Wächter
 // (data/farbcode_modell_regel.json). Die Option heisst hier immer «Farbe» (Dedup/Varianten unten hängen daran).
 const fcNeu=useC&&FARBCODE_OK?codesNummerieren(colors.map(c=>sMap0?(sMap0.get(c)||c):c)):null;
 const sMap1=fcNeu?new Map(colors.map((c,i)=>[c,fcNeu[i]])):sMap0;
 // 10.10.2026: Familien-/Partnerlook-Sets → «Grau · Papa S», Option «Ausführung & Grösse» (Regel = familienset_auswahl.py)
 const fam=useC&&FAMSET_OK?familienWerte(colors.map(c=>sMap1?(sMap1.get(c)||c):c),d.productNameEn||'','Farbe'):null;
 const sMap=fam?new Map(colors.map((c,i)=>[c,fam.werte[i]])):sMap1;
 const cName=fam?fam.name:'Farbe';
 const cVal0=c=>ssCH(sMap?(sMap.get(c)||c):c);
 // 17.12.2026 Reste: englische Farbphrasen Wort für Wort über die Tabelle (lib/wert_de_bruecke.mjs); nur Option «Farbe».
 const deMap=(useC&&cName==='Farbe')?(()=>{const a=[...new Set(colors.map(cVal0))],b=wertDeListe(a,d.productNameEn||'');return new Map(a.map((x,i)=>[x,ssCH(b[i])]));})():null;
 const cVal=c=>{const x=cVal0(c);return deMap?(deMap.get(x)||x):x;};
 const opts=[]; if(useC)opts.push({name:cName,values:[...new Set(colors.map(cVal))]}); if(useS)opts.push({name:'Grösse',values:sizes});
 if(!opts.length)return null;
 const seen=new Set(),variants=[];
 for(const v of vs){const ov=[]; if(useC)ov.push({optionName:cName,name:cVal(v.color||colors[0])}); if(useS)ov.push({optionName:'Grösse',name:v.size||sizes[0]});
  const key=ov.map(x=>x.name).join('|'); if(seen.has(key))continue; seen.add(key);
  variants.push({optionValues:ov,price:chf(v.price, v.weight||v.variantWeight),inventoryItem:{sku:('CJ-'+(v.sku||'')).slice(0,70),tracked:false,cost:kosten(v.price, v.weight||v.variantWeight),...gewicht(v.weight||v.variantWeight)},inventoryPolicy:'CONTINUE'});
  if(variants.length>=100)break;}
 return {productOptions:opts.map(o=>({name:o.name,values:o.values.map(x=>({name:x}))})),variants};
}

const GROUPS={
 nagel:{cats:[['9F96CE84-962D-4992-81DC-BF79A4A9002D','Nail Gel'],['E157D35B-156B-49F6-A678-7C55D4E81D6C','Nail Dryers'],['EADB666A-12A5-4FA1-AD1F-BC351A7E7AF5','Nail Art Kits'],['26F7660F-A00A-468A-BA29-E61A465C0D0B','Nail Decorations'],['1B1A9B82-1833-4721-88CA-86F5F542D7A5','Nail Glitters'],['25A6516D-3AE3-4207-BA00-6FD3CCE20201','Nail Stickers']],
   type:'Nageldesign', tags:['naegel','nagel','nageldesign','maniküre','beauty','cj-real','dropship','neuheit'], kat:'Nageldesign & Maniküre',
   ban:/wholesale|\bfor salon only\b/i, minImg:3, minP:2, maxP:70},
 makeup:{cats:[['A30E8F55-DC2C-4842-9372-91B96DEFDCC2','Makeup Brushes'],['426792A7-4906-403D-AD17-8293AFF00E66','Makeup Set'],['8FB2C16C-4C1B-4B5A-89F8-BC30FB2C442A','Eyeshadow'],['B68DF53F-4DD5-4659-A530-66D414CF2147','Lipstick'],['E31E5996-7B86-4FEC-B929-9AEB11E76853','False Eyelashes']],
   type:'Make-up', tags:['makeup','kosmetik','beauty','cj-real','dropship','neuheit'], kat:'Make-up & Kosmetik',
   ban:/wholesale|salon only|\bsample\b/i, minImg:3, minP:2, maxP:60},
 kueche:{cats:[['E448A723-43DC-4BD8-A9AD-2FB9699338B4','Cooking Tools'],['23ADD7CB-065A-4A02-B8E8-43D3F041B90B','Kitchen Knives'],['CF330457-0E5B-4FAF-9BAE-7D2C247BD8DE','Drinkware'],['BEDFD1CC-E7CC-438F-9050-D7737904203D','Barware']],
   type:'Küche & Bar', tags:['kueche','kochen','haushalt','cj-real','dropship','neuheit'], kat:'Küche, Bar & Kochen',
   ban:/wholesale|salon only/i, minImg:3, minP:3, maxP:60},
 skincare:{cats:[['EDE3FAD9-0E6C-4F7C-9016-A2299469AA7C','Facial Care'],['88AF62DE-5586-40E4-A287-864523D9AE50','Face Masks'],['E0238E88-0C63-427F-812E-BA1FCE4C67B4','Body Care'],['CB1A9CEF-8333-4D2F-B19A-418C6DE376C7','Essential Oil'],['B6A8B971-793B-4F9E-AA56-3A5D12F63827','Sun Care']],
   type:'Hautpflege', tags:['skincare','hautpflege','beauty','pflege','cj-real','dropship','neuheit'], kat:'Hautpflege & Gesichtspflege',
   ban:/wholesale|salon only|\bsample\b|injection|needle/i, minImg:3, minP:3, maxP:55},
 gaming:{cats:[['1F23F16D-0A39-4D38-AB9C-1F21EEDEBEDD','Gamepads'],['56892B7E-0C59-4DAB-8336-57C6CA548043','Video Game Consoles'],['A96C59E8-C39A-4C8E-BA75-5B4AA347FCCC','Joysticks'],['2F6CCFAA-853F-41EF-8B91-24028A333948','Handheld Game Players']],
   type:'Gaming-Zubehör', tags:['gaming','ps4','ps5','xbox','konsole','gadgets','cj-real','dropship','neuheit'], kat:'Gaming & Konsolen-Zubehör (PS4/PS5/Xbox)',
   ban:/wholesale|salon only|\bsample\b/i, minImg:3, minP:3, maxP:80},
 pet:{cats:[['2410110339451623300','Pet Chew Toys'],['2410110339311602900','Pet Chase Toys'],['2410110340161623400','Pet Sound Toys'],['2410110341061612000','Pet Bowls'],['2410110341451628800','Pet Feeding Tools']],
   type:'Haustierbedarf', tags:['haustier','hund','katze','pet','cj-real','dropship','neuheit'], kat:'Haustierbedarf für Hund & Katze',
   ban:/wholesale|human|for people/i, minImg:3, minP:2, maxP:50},
 sport:{cats:[['2410301013021610400','Scooters'],['3D0169CF-0F24-4EEA-948E-E48C3980862E','Bicycle Helmets'],['161FA128-487C-4451-8B49-CB81B5A30A54','Bicycle Lights'],['C20B25A2-348C-48C8-A2C8-FE33749A40DE','Fitness & Bodybuilding'],['EA851596-F20F-4AA5-8869-4BB5CA1968DC','Camping & Hiking']],
   type:'Sport & Outdoor', tags:['sport','outdoor','fitness','cj-real','dropship','neuheit'], kat:'Sport, Fitness & Outdoor',
   ban:/wholesale|\bsample\b/i, minImg:3, minP:3, maxP:90},
 storage:{cats:[['2502140315331600200','Storage Bags & Cases & Boxes'],['56845C3D-4D9E-4729-B5D4-6D7DE310C031','Kitchen Storage'],['B62EE40F-7650-4715-A7A5-BA227540593C','Bathroom Storage'],['A0E89009-FFD6-4B2E-906A-8076DF45B32C','Clothing & Wardrobe Storage'],['87CF251F-8D11-4DE0-A154-9694D9858EB3','Home Office Storage']],
   type:'Aufbewahrung & Organizer', tags:['aufbewahrung','organizer','wohnen','haushalt','cj-real','dropship','neuheit'], kat:'Aufbewahrung & Organizer',
   ban:/wholesale|\bsample\b|adult/i, minImg:3, minP:2, maxP:50},
 musik:{cats:[['2502140306571605000','Guitars'],['2502140307181607100','Violins'],['2603180848241600400','Steel Tongue Drum']],
   type:'Musikinstrumente', tags:['musik','instrument','hobby','cj-real','dropship','neuheit'], kat:'Musikinstrumente',
   ban:/wholesale|\bsample\b|zubehör.?set für/i, minImg:3, minP:5, maxP:120},
 cjelektronik:{cats:[['6DB79FAF-593D-4F52-B6FF-AB1D14331862','Charger'],['D8515A8C-ECAC-422B-9963-14D7B07E10DB','TV Sticks'],['11D33F89-9B90-4D1A-B977-DE229BAA7E86','Wearable Devices'],['895CF515-0F6B-481D-8A32-604EDCBEFBED','Smart Wristbands'],['C83EF2A0-8FA3-4713-9901-2FD6E4554D97','Smart Watches'],['AD21D6F7-42CB-44E7-89B2-542692C7D101','Action Cameras'],['0AC6B44A-12CC-456F-831F-54064C77D303','Projectors'],['C1AB7563-AED4-44D8-9F01-05BD91C65307','Speakers'],['DAECCC3B-13D8-4978-86A8-61D3DF186134','Earphones'],['8FD4CA46-AA88-4CDC-8EBA-EBD8412152E2','Microphones'],['491E5474-524C-4666-BDD7-4E35E38900EA','Power Bank'],['9170B3F9-5B9C-4C39-8CD6-7DC00E481D47','Holders & Stands'],['4D3B9582-E92E-46BF-B00E-715E70FB4742','SSD'],['591E8920-019B-42FA-AE0B-420052E6C4F0','USB Flash Drives'],['7E65A403-CF6E-4B55-96FF-B7C3C376A47A','Memory Cards'],['C62BC6BF-BA2B-41ED-AB12-599A6D7FCAA5','External Hard Drives'],['1F23F16D-0A39-4D38-AB9C-1F21EEDEBEDD','Gamepads'],['2F6CCFAA-853F-41EF-8B91-24028A333948','Handheld Game Players']],   // 07.12.2026: Kategorie «Batteries» (A0D39205…) aus der Rotation — Einzel-Akkus sind gesperrt (lib/akku_einzeln.mjs), jede Seite wäre nur Skip-Log + CJ-Punkte
   type:'Elektronik', tags:['elektronik','tech','gadget','cj-real','dropship','neuheit'], kat:'Elektronik & Technik',
   ban:/wholesale|\bsample\b|replacement part|ersatzteil|kinder|for kids/i, minImg:2, minP:2, maxP:120},
 cjgadgets:{cats:[['907BBB40-C131-4D3C-BA05-794D47EEBC90','Camera Drones'],['E95322D2-FF23-4837-A0C0-0CA686B9F062','Smart Remote Controls'],['36F73513-6A5A-445D-87F9-BF3D6629E649','Smart Home Appliances'],['599DFE31-C6AD-42D2-93AA-762126BBA475','Home Electronic Accessories'],['76B88FB8-9B37-4B55-AA09-082C5627DFE8','HDD Enclosures']],
   type:'Gadget', tags:['elektronik','gadget','tech','trend','cj-real','dropship','neuheit'], kat:'Coole Gadgets & Technik',
   ban:/wholesale|\bsample\b|replacement part|ersatzteil|kinder/i, minImg:2, minP:2, maxP:110},
 cj3d:{cats:[['C7365895-913A-4078-9946-681EFD45D2B8','3D Printers'],['D8BBE038-9ECD-4698-8CB1-DE63E27F33C7','3D Pens'],['874B7C94-D225-43FE-AB79-FFAF1B800651','Printer Supplies']],
   type:'3D-Druck', tags:['3d-druck','3d-drucker','filament','tech','cj-real','dropship','neuheit'], kat:'3D-Druck, 3D-Stifte & Filament',
   ban:/wholesale|\bsample\b|toner|\bink\b|tinte|etikett|thermodrucker|thermal|kartusche|cartridge|reispapier|prägefolie|label paper|entwicklereinheit/i, minImg:2, minP:3, maxP:200},
 cjschmuck:{cats:[['0615F8DB-C10F-4BEF-892B-1C5B04268938','Bracelets'],['56B4F8B6-8600-4A18-913E-53F2F693EC2C','Rings'],['95D9F317-1DB3-4E42-A031-02223215B9C5','Necklaces & Pendants'],['D28405AE-66C6-42E6-BFF0-D6FDCB5C083C','Earrings'],['2909669F-96C4-457A-A425-19799F2A47BF','Charms'],['84ED4B7F-D7C3-412F-AF18-04F25C91985C','Pearls']],
   // 21.12.2026: CJ-Kategorie «925 Silver» (552F095A-…) entfernt wie in cj_category_fill (dropship/SILBER-STAU-2112.md); das Silber-Tor sperrt solche Ware ohnehin, die Kategorie kostete nur CJ-Punkte
   type:'Schmuck', tags:['schmuck','damen','geschenk','cj-real','dropship','neuheit'], kat:'Schmuck & Accessoires',
   ban:/wholesale|\bsample\b|bridal set only/i, minImg:2, minP:2, maxP:70},
 cjuhren:{cats:[['1987B0AD-8C6A-4D02-B5B2-5D94E83B069F','Quartz Watches'],['369EB061-A5CD-4F1F-A105-6DAB1D520F49','Mechanical Watches'],['3D882765-B20E-4EFD-BFCC-136942A83C4C','Digital Watches'],['BF68CA3E-F698-475E-A1AD-C8E4C44D7C8D','Men Sports Watches']],
   type:'Uhren', tags:['uhren','accessoire','geschenk','cj-real','dropship','neuheit'], kat:'Armbanduhren',
   ban:/wholesale|\bsample\b|smart ?watch|wall clock/i, minImg:2, minP:3, maxP:90},
 cjdamen:{cats:[['D2432903-0D4E-4787-886F-D3D9DA7890D9','Lady Dresses'],['5A3E7341-18B5-4C61-BFCD-8965B3479A9A','Blouses & Shirts'],['5E656DFB-9BAE-44DD-A755-40AFA2E0E686','Woman Hoodies & Sweatshirts'],['DE9C662C-3F48-4855-87E7-E18733EFF6D2','Sweaters'],['3B8946E7-B608-4DAB-B2F0-C425B7875035','Skirts'],['396E962A-5632-49C2-B9BF-9529DE3B9141','Leggings'],['63584B9B-5275-4268-8BEA-7D3C7A7BB925','Woman Jeans'],['7B69E34F-43A3-4143-A22D-30786EE97998','Jumpsuits']],
   type:'Damenmode', tags:['damen','mode','cj-real','dropship','neuheit'], kat:'Damen-Mode & Kleider', fashion:true,
   ban:/wholesale|\bsample\b|wedding|bridal|bridesmaid|prom dress|flower girl|kinder|kids/i, minImg:2, minP:3, maxP:70},
 cjherren:{cats:[['2409230540121629100','Mens Shirts'],['2409230540351618000','Mens Jackets'],['976399B4-534B-46F0-B18A-62075824A717','Man Hoodies & Sweatshirts'],['1357252400104214528','Mens Sweaters'],['911754C0-443D-4ECF-9083-DF04C907BD81','Man Jeans'],['846D76D8-095D-4DD8-89DF-1E48D869F60C','Cargo Pants'],['BE11EEDB-B765-4A39-8A3D-F6015FC7A846','Print T-Shirts'],['655B8008-6BB9-4AA1-8025-6206ACFF018A','Solid T-Shirts']],
   type:'Herrenmode', tags:['herren','mode','cj-real','dropship','neuheit'], kat:'Herren-Mode', fashion:true,
   ban:/wholesale|\bsample\b|damen|women|kinder|kids/i, minImg:2, minP:3, maxP:70},
 cjtaschen:{cats:[['CDCCB9B1-D5DD-4C20-AF32-101FE427B63C','Backpacks'],['EA292A58-E696-428B-8BEB-DE105690DDB3','Crossbody Bags'],['E89AC661-0B9E-4967-A0A3-7B0C6DEDDC7D','Luggage & Travel Bags'],['B701FAC3-80F0-43B1-9EA5-2C05C55F582A','Waist Bags'],['F3F4B418-17DF-49A1-AD76-A436B7618FFC','Wallets']],
   type:'Taschen', tags:['tasche','accessoire','cj-real','dropship','neuheit'], kat:'Taschen & Rucksäcke',
   ban:/wholesale|\bsample\b|kinder|kids|school bag/i, minImg:2, minP:3, maxP:80},
 cjhome:{cats:[['300CC260-CF9D-4AEA-9FC2-6C8DB8A35B51','Cushion Covers'],['6939DA08-F7F8-48FB-A7E8-169AEAC92404','Pillows'],['1A9A9965-A914-46D7-B8E2-49AD256F2B6B','Curtains'],['496E6FFC-4BC4-4CA6-8225-5BC0D56E8E11','Bedding Sets'],['331F43CE-CA1D-45F2-BE2A-8AE62EC10251','Towels'],['0F4CFA22-8B97-4016-94A6-18066B9BD05C','Dinnerware']],
   type:'Wohnen & Deko', tags:['dekoration','wohnen','haushalt','cj-real','dropship','neuheit'], kat:'Wohnen, Textil & Deko',
   ban:/wholesale|\bsample\b|adult/i, minImg:2, minP:2, maxP:70},
 cjbeautytools:{cats:[['47D355FB-E6C1-4E0B-AE31-0B1696A4B68E','Straightening Irons'],['C75F27EE-695C-423E-BCB4-7CFE67221332','Curling Iron'],['D23FFB85-4185-4FA3-BAF0-224A4F516741','Facial Steamer'],['6D086E0D-8C3F-4B99-BA44-140F3F7C444E','Electric Face Cleanser'],['AB11F624-D292-4A8E-9284-BD368B893A2C','Face Skin Care Tools'],['2502140311201613700','Mirrors']],
   type:'Beauty-Tools', tags:['beauty','pflege','haarstyling','cj-real','dropship','neuheit'], kat:'Beauty-Geräte & Haarstyling',
   ban:/wholesale|\bsample\b|salon only/i, minImg:2, minP:3, maxP:90},
 cjhaustier:{cats:[['2410110356161627200','Cat Trees & Condos'],['2410110358051626100','Pet Beds'],['2410110340531618900','Pet Plush Toys'],['2410110352331629800','Pet Collars'],['2410110352471611400','Pet Leashes'],['2410110352591600400','Pet Harnesses'],['2410110345121610800','Fish Tanks'],['2410110349061619800','Pet Coats & Jackets']],
   type:'Haustierbedarf', tags:['haustier','hund','katze','pet','cj-real','dropship','neuheit'], kat:'Haustierbedarf',
   ban:/wholesale|\bsample\b|human|for people/i, minImg:2, minP:2, maxP:80},
};
// Externe Auto-Gruppen (Mega-Abdeckung aller CJ-Kategorien) mergen; ban-String → RegExp.
if(process.env.GROUPS_FILE && fs.existsSync(process.env.GROUPS_FILE)){
 const ext=JSON.parse(fs.readFileSync(process.env.GROUPS_FILE,'utf8'));
 for(const k in ext){const g=ext[k]; if(typeof g.ban==='string')g.ban=new RegExp(g.ban,'i'); GROUPS[k]=g;}
}
const GSLEEP=Number(process.env.GSLEEP||4200), CJSLEEP=Number(process.env.CJSLEEP||950);
const MAXPAGE=Number(process.env.MAXPAGE||5), PERCAT=Number(process.env.PERCAT||0); // tiefere Paginierung fürs „voll"-Füllen

async function cj(path){
 for(let a=0;a<7;a++){
  try{
   const r=await fetch('https://developers.cjdropshipping.com/api2.0/v1'+path,{headers:{'CJ-Access-Token':CJT}});
   const j=await r.json();
   if(j.code===1600200){await sleep(2600);continue;} // QPS — warten statt aufgeben
   return j;
  }catch{await sleep(2000);}
 }
 return {};
}
async function shTok(){const r=await fetch(`https://${SHOP}/admin/oauth/access_token`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({client_id:CID,client_secret:CSEC,grant_type:'client_credentials'})});return (await r.json()).access_token;}
// 02.10.2026: Eimer-Boden + THROTTLED wiederholen (wie cj_sku_import / cj_category_fill) — Grind-Importer liessen Tageswächter verhungern.
async function sgql(t,q,v){for(let i=0;i<4;i++){const r=await fetch(`https://${SHOP}/admin/api/${API}/graphql.json`,{method:'POST',headers:{'Content-Type':'application/json','X-Shopify-Access-Token':t},body:JSON.stringify({query:q,variables:v})});const j=await r.json();await nachlauf(j);if(!JSON.stringify(j?.errors||'').includes('THROTTLED'))return j;await new Promise(res=>setTimeout(res,4000*(i+1)));}return {};}
const SET=`mutation($i:ProductSetInput!){productSet(synchronous:true,input:$i){product{id}userErrors{message}}}`;
const MED=`mutation($id:ID!,$m:[CreateMediaInput!]!){productCreateMedia(productId:$id,media:$m){mediaUserErrors{message}}}`;
// CJ-Produktvideo via Staged-Upload anhängen (externe URLs nimmt Shopify nicht an) — 2026-07-06
async function attachVideo(st,productId,vurl,cjpid){
 try{
  const vr=await fetch(vurl,{signal:AbortSignal.timeout(90000)}); if(!vr.ok)return;
  const buf=Buffer.from(await vr.arrayBuffer()); if(buf.length>60*1024*1024)return;
  const stg=await sgql(st,`mutation($input:[StagedUploadInput!]!){stagedUploadsCreate(input:$input){stagedTargets{url resourceUrl parameters{name value}}userErrors{message}}}`,
   {input:[{resource:'VIDEO',filename:`cj-${cjpid}.mp4`,mimeType:'video/mp4',httpMethod:'POST',fileSize:String(buf.length)}]});
  const tgt=stg?.data?.stagedUploadsCreate?.stagedTargets?.[0]; if(!tgt)return;
  const form=new FormData(); for(const pp of tgt.parameters)form.append(pp.name,pp.value);
  form.append('file',new Blob([buf],{type:'video/mp4'}),`cj-${cjpid}.mp4`);
  const up=await fetch(tgt.url,{method:'POST',body:form}); if(up.status!==201&&up.status!==200)return;
  await sgql(st,MED,{id:productId,m:[{originalSource:tgt.resourceUrl,mediaContentType:'VIDEO'}]});
  console.log('  🎬 Video angehängt');
 }catch{}
}

const TRUST=`<div style="background:#f7faf7;border:1px solid #d9e7d9;border-radius:10px;padding:11px 14px;margin:12px 0;font-size:14px;line-height:1.5;"><strong>\u{1F6E1}️ Sorglos shoppen:</strong> ✅ Geprüfte Angaben · \u{1F69A} Lieferung 10–20 Werktage · \u{1F504} 30 Tage Rückgabe · \u{1F1E8}\u{1F1ED} Schweizer Shop · \u{1F4B3} TWINT, Karte & Klarna.</div>\n<p>Gratis-Versand ab CHF 50 · <strong>–10 % mit Code WELCOME10</strong></p>`;

async function gemini(nameEn,feats,kat){
 const prompt=copyPrompt({nameEn,feats,kat});   // EINE Quelle: automation/cj_copy_prompt.mjs (02.09.2026)
 // KOSTEN-REGEL (User 2026-07-06): Groq (gratis) ist PRIMÄR — Gemini (bezahlt) nur Fallback.
 // Die Kette Groq → DeepSeek → Gemini liegt seit 14.09.2026 EINMAL in groq_text.mjs (textErzeugen)
 // und meldet, wenn nicht Groq schreibt — neun Tage stummes Gemini waren der Anlass.
 const o=await textErzeugen(prompt); if(!o) return null;
 if(o._modell!=='groq') console.log('  ✍️ Text via',o._modell);
 return fallenSicher(textPolieren(wirkSicher(messSicher(o))), nameEn, feats);   // 17.12.: feats = Beleg für Ohrschmuck-Verschluss
}

// Groq/DeepSeek/Gemini-Kette: automation/groq_text.mjs → textErzeugen() (14.09.2026)

// ── TRENDING-Modus: Top-Produkte nach listedNum (CJ "Trending/Video Products") ──
// Mit Seiten-Cursor (dropship/_cj_all_page.txt) wird daraus der "CJ ALLES"-Sweep:
// jede Welle setzt dort fort, wo die letzte aufhörte → frisst sich durch den GANZEN Katalog
// (Popularität absteigend). Am Katalog-Ende springt der Cursor auf 1 zurück.
const CAPT=parseInt(process.env.CAP||'108',10);
const PAGES=parseInt(process.env.PAGES||'8',10);
const VIDEO_ONLY=process.env.VIDEO_ONLY==='1'; // «Video-Kategorie kopieren»: nur Produkte MIT CJ-Video
const CURF=VIDEO_ONLY?'dropship/_cj_video_page.txt':'dropship/_cj_all_page.txt';
const PSTART=parseInt(process.env.PSTART||(fs.existsSync(CURF)?fs.readFileSync(CURF,'utf8').trim():'')||'1',10)||1;
const BAN=/wholesale|\bsample\b|disney|marvel|frozen|spider|barbie|pokemon|nintendo|halloween|christmas|weihnacht|sex|adult|vibrat|cigarette|vape|hookah|shisha|knife|gun|weapon|swimming ring|swim ring|arm ?band.*swim/i;
const done=new Set(fs.existsSync(LEDGER)?fs.readFileSync(LEDGER,'utf8').split('\n').map(s=>s.replace('cj:','').trim()).filter(Boolean):[]);
const st=DRY?null:await shTok();

// 03.12.2026 (Groq-Vorsorge): Text-KI leer → die Welle gar nicht erst starten (die Listenabfragen kosten Punkte UND schieben den Seiten-Cursor weiter).
if(!bildFrei()){console.log('PAUSE: Text-KI wartet — kein Gratis-Bildmodell frei, Welle nicht gestartet');process.exit(0);}   // 👁️ 22.12.2026
if(!kontingentFrei()){console.log('PAUSE: Text-KI leer — Welle nicht gestartet, keine CJ-Abfrage');process.exit(0);}
// 1) Top-N nach listedNum einsammeln (ab Cursor-Seite PSTART)
const cand=[];
let lastPage=PSTART;
for(let page=PSTART;page<PSTART+PAGES;page++){
 const j=await cj(`/product/list?pageSize=50&pageNum=${page}&orderBy=listedNum`); await sleep(1100);
 const list=(j.data&&j.data.list)||[];
 if(!list.length){
  // 02.12.2026: 1600300 «the max offset is 6000» = Katalog-Ende (wie cj_category_fill.mjs seit 07.09.) — vorher «überspringe» × PAGES, Cursor seit 03.08. auf 122
  if(j.code===200||j.code===0||Number(j.code)===1600300){fs.writeFileSync(CURF,'1');console.log(`Katalog-Ende bei Seite ${page} — Cursor auf 1 zurückgesetzt.`);break;}
  console.log(`Seite ${page}: API-Fehler code=${j.code} — überspringe (Cursor bleibt).`);continue;
 }
 lastPage=page;
 for(const p of list){
  const nm=p.productNameEn||'';
  if(!nm||done.has(String(p.pid))||BAN.test(nm)||akkuEinzeln(nm,p.categoryName||''))continue;   // 07.12.2026: mit CJ-Kategorie
  { const eg=istErotikCj(nm,p.categoryName||''); if(eg){console.log(`  ⛔ erotik-tor pid=${p.pid} (${eg}) übersprungen: ${nm.slice(0,60)}`);continue;} }   // 🔞 21.12.2026: Erotik-Tor schon an der Liste (BAN «sex|adult|vibrat» kennt kein Bondage/Dildo/Butt Plug)
  { const wg=wimpernTor({cjName:nm}); if(wg){console.log(`  ⛔ wimpernchemie pid=${p.pid} (${wg}) übersprungen: ${nm.slice(0,60)}`);continue;} }   // 👁️ 22.12.2026: schon an der Liste (keine CJ-Punkte)
  const _pp=(''+p.sellPrice).split('--'); const _lo=parseFloat(_pp[0])||0, _hi=parseFloat(_pp[1]||_pp[0])||_lo; if(_hi<1.5||_lo>90)continue;
  // PREIS-SPANNE (07.12.2026, Auftrag preis_ausreisser_importer_filter): _hi/_lo sieht nur «a -- b» — «4.41-12.22» (ein Bindestrich) bliebe _hi=_lo. Darum die gemeinsame
  // Entscheidung aus cj_preis.mjs (beide Schreibweisen). chf() preist mit der OBEREN Zahl; ab Faktor SPANNE_MAX (Standard 5; 0 = aus) nicht anlegen.
  { const sp=spanneZuWeit(p.sellPrice); if(sp){console.log('  skip(preisspanne)',sp.toFixed(1)+'x',nm.slice(0,40));continue;} }
  cand.push(p);
 }
 fs.writeFileSync(CURF,String(page+1));
}
console.log(`Seiten ${PSTART}–${lastPage}: ${cand.length} Kandidaten nach Filter (Ziel: ${CAPT}). Nächste Welle ab Seite ${fs.existsSync(CURF)?fs.readFileSync(CURF,'utf8').trim():lastPage+1}.`);

// 2) Anlegen wie gehabt (fashion-aware)
let total=0;
for(const p of cand){
 if(total>=CAPT)break;
 if(!bildFrei()){console.log('PAUSE: Text-KI wartet — kein Gratis-Bildmodell frei, Welle endet');break;}   // 👁️ 22.12.2026
 if(!kontingentFrei()){console.log('PAUSE: Text-KI leer — Welle endet, keine weitere CJ-Abfrage');break;}   // 03.12.2026: die Detailabfrage unten kostet Punkte
 const nm=p.productNameEn||'';
 const dj=await cj(`/product/query?pid=${p.pid}`); await sleep(CJSLEEP);
 const d=dj.data||{}; let imgs=((d.productImageSet)||[]).filter(u=>/^https/.test(u)).slice(0,20);
 // 🔌 22.12.2026 Stecker-Tor (automation/lib/stecker_ch.mjs): Varianten mit US/UK/AU/CN-Stecker raus, EU zuerst; nur falsche Stecker → nicht anlegen.
 { const st=steckerTor([p.productNameEn,d.productNameEn].filter(Boolean).join(' | '), d.variants, d.categoryName||p.categoryName||'');
   if(st.sperre){ console.log('  ⛔ skip(stecker)', st.sperre, '|', String(p.productNameEn||'').slice(0,60)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; }
   if(st.weg){ console.log('  🔌 stecker:', st.weg, 'fremde Variante(n) nicht angelegt'); d.variants=st.varianten; d._steckerSku=st.einzelSku; } }
 imgs=ausfuehrungZuerst(imgs,d.variants);
 if(imgs.length<2){continue;}
 if(akkuEinzeln(d.productNameEn||nm,d.categoryName||p.categoryName||'',d.description||'')){console.log(`  ⛔ Einzel-Akku (Detail) übersprungen: ${nm.slice(0,60)}`);continue;}   // 07.12.2026: Gegenprüfung mit Name und Kategorie der Detailabfrage
 const feats=laengeHeil(d.description).replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
 // 📄 22.12.2026 Datenblatt-Tor (automation/lib/datenblatt_tor.mjs), wie in cj_category_fill.
 { const db=datenblattTor({name:[nm,d.productNameEn,d.productName].filter(Boolean).join(' | '), text:d.description||''});
   if(db){ console.log('  ⛔ skip(datenblatt)', db.regel, '|', nm.slice(0,60), '|', db.stelle.slice(0,90)); if(!DRY){ datenblattMelden('cj_trending_import',p.pid,db,nm); fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 if(VIDEO_ONLY&&!(d.productVideo&&/^https/.test(d.productVideo))){continue;} // ohne Video überspringen
 // 👁️ 22.12.2026 Bildfrage (automation/lib/bild_frage.mjs), wie in cj_category_fill.
 const bf=await bildFrage({imgs, nameEn:nm, d, kat:d.categoryName||p.categoryName||'', feats, importer:'cj_trending_import', pid:p.pid, dry:DRY});
 if(bf.status==='sperre'){ if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; }
 if(bf.status==='vertagt') continue;
 const katBild='Trend-Produkt (viral)'+bf.fakten;
 let g=await gemini(nm,feats,katBild); await sleep(GSLEEP);
 if(!g){console.log('  skip(copy)',nm.slice(0,30));continue;}
 // Marken-Filter (14.08.2026), siehe automation/marken_filter.mjs
 const ms=produktSaeubern(g.title, g.html);
 if(ms.verdacht){console.log('  skip(marke)',nm.slice(0,40));continue;}
 g.title=ms.title; g.html=ms.html;
 if(markeAlsWare(g.title)){console.log('  skip(marke-als-ware)',String(g.title).slice(0,40));continue;}
 // 🇩🇪 Titel-Sprachwache (20.08.2026), Begründung + Testfälle: automation/titel_sprache.mjs.
 if(echoVomLieferanten(g.title,nm)){
  const g2=await gemini(nm,feats,katBild); await sleep(GSLEEP);
  if(g2&&g2.title&&g2.html&&!echoVomLieferanten(g2.title,nm)){
   const m2=produktSaeubern(g2.title,g2.html);
   if(!m2.verdacht){ g.title=m2.title; g.html=m2.html; }
  }
  if(echoVomLieferanten(g.title,nm)){console.log('  skip(titel-nicht-uebersetzt)',String(g.title).slice(0,50));continue;}
 }
 // 🏷️ 22.12.2026 Einwort-Tor (automation/lib/einwort_tor.mjs), wie in cj_category_fill.
 { const et=await einwortTor({g, nameEn:nm, d, feats, kat:katBild, erzeugen:async(...a)=>{const x=await gemini(...a); await sleep(GSLEEP); return x;},
     saeubern:(x)=>{const m3=produktSaeubern(x.title,x.html); return m3.verdacht||markeAlsWare(m3.title)||echoVomLieferanten(m3.title,nm)?null:{...x,title:m3.title,html:m3.html};}});
   if(!et.ok){ console.log('  skip(einwort-titel)',et.titel.slice(0,40),'|',nm.slice(0,50)); if(!DRY&&einwortMelden(p.pid,et.titel,nm)){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; }
   if(et.nachgebessert){ console.log('  🏷️ einwort-titel nachgebessert:',String(g.title).slice(0,30),'→',String(et.g.title).slice(0,60)); g=et.g; } }
 // 🔤 22.12.2026 Grammatik-Tor (automation/lib/titel_grammatik_tor.mjs): sichere Genus-/Kasusfehler + englischer Rest; verwirft nie.
 g=await grammatikTor({g, nameEn:nm, feats, kat:katBild, erzeugen:async(...a)=>{const x=await gemini(...a); await sleep(GSLEEP); return x;}, gut:(x)=>!istEinwort(x),
   saeubern:(x)=>{const m4=produktSaeubern(x.title,x.html); return m4.verdacht||markeAlsWare(m4.title)||echoVomLieferanten(m4.title,nm)?null:{...x,title:m4.title,html:m4.html};}});
 // 👁️ 22.12.2026 Titel gegen das Foto, wie in cj_category_fill.
 { const bt=await bildTitelTor({bf, g, nameEn:nm, feats, kat:katBild, erzeugen:async(...a)=>{const x=await gemini(...a); await sleep(GSLEEP); return x;},
     saeubern:(x)=>{const m5=produktSaeubern(x.title,x.html); return m5.verdacht||markeAlsWare(m5.title)||echoVomLieferanten(m5.title,nm)||istEinwort(m5.title)?null:{...x,title:m5.title,html:m5.html};}});
   if(!bt.ok){ if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; }
   g=bt.g; }
 // ß→ss (15.08.2026): CH-Schreibung, Quelle-Fix wie in cj_category_fill
  // 📦 Stückzahl aus dem englischen Lieferantennamen mitnehmen — sonst sieht ein
  // Multipack aus wie ein Einzelstück (Regel vom 26.07.2026). Eine Quelle:
  // automation/stueckzahl.mjs.
 let title= titelMitMenge(g.title.replace(/ß/g,'ss').replace(/ẞ/g,'SS'), p.productNameEn, 70);
 title = grammatikKorrigieren(title);   // 22.12.2026 nach der Stückzahl noch einmal (regelbasiert)
 // 🧩 16.12.2026 Teil als Gerät (automation/teil_als_geraet.mjs): Titel behauptet ein Gerät, CJ-Name/Packliste ein Teil → nicht anlegen.
 { const tg=teilAlsGeraet(title, p.productNameEn||d?.productNameEn||'', d?.categoryName||p.categoryName||'', Number(d?.productWeight||p.productWeight)||null, d?.description||'');
   if(tg.stufe==='stark'){ console.log('  ⛔ skip(teil-als-geraet)', tg.klasse, tg.grund, '|', title.slice(0,40)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 // 🔥 17.12.2026 Gefahrgut (automation/gefahrgut_regel.mjs, Folgeaufgabe 34): Brennstoff-Feuerzeug, Gas-Nachfüllung, Benzin-Motorgerät, Lasergravierer → nicht anlegen.
 { const gg=gefahrgutSperre(title, p.productNameEn||d?.productNameEn||'', d?.description||'');
   if(gg){ console.log('  ⛔ skip(gefahrgut)', gg.klasse, gg.stufe, '|', title.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 // 🔞 21.12.2026 Erotik-Tor (automation/erotik_regel.mjs, Regel data/erotik_regel.json): deutscher Titel ODER englischer CJ-Name/-Kategorie trifft
 // → NICHT anlegen (Hausregel: keine Erotik-Ware). Vor dem DRY-Ausstieg; Ledger nur scharf.
 { const eg=erotikTor({titel:title, cjName:[p.productNameEn,d?.productNameEn].filter(Boolean).join(' | '), cjKategorie:d?.categoryName||p.categoryName||'', text:g.html||'', cjText:d?.description||''});
   if(eg){ console.log('  ⛔ skip(erotik-tor) pid='+p.pid, eg, '|', title.slice(0,50), '|', nm.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 // 👁️ 22.12.2026 Wimpernchemie (automation/lib/wimpernchemie_tor.mjs, VO (EG) 1223/2009 Anhang III): Wimpernfarbe/-Dauerwelle nur gewerblich → nicht anlegen.
 { const wg=wimpernTor({titel:title, text:g.html||'', cjName:[p.productNameEn,d?.productNameEn].filter(Boolean).join(' | '), cjText:d?.description||''});
   if(wg){ console.log('  ⛔ skip(wimpernchemie) pid='+p.pid, wg, '|', title.slice(0,50), '|', nm.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 // ⚖️ 27.12.2026 Rechts-Tor (automation/lib/neuware_tore.mjs → recht_sperre.mjs, gemeinsam mit main): verboten oder nur mit Nachweis verkäuflich → nicht anlegen. Danach Text säubern.
 { const rg=rechtTor({titel:title, text:g.html||'', cjName:p.productNameEn||d?.productNameEn||'', cjText:[d?.description,d?.materialNameEn].flat().filter(Boolean).join(' '), varianten:(d?.variants||[]).map(v=>v.variantNameEn||v.variantKey), cjChinesisch:d?.productName});
   if(rg){ console.log('  ⛔ skip(recht-tor) pid='+p.pid, rg.slice(0,110), '|', title.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 g={...g, html:textSauber(g.html,{typ:d?.categoryName||''})};
 { const pz=pelzTor({titel:title, html:g.html||'', quelle:[p.productNameEn,d?.productNameEn,d?.productName,d?.description,d?.materialNameEn].flat().filter(Boolean).join(' ')});
   if(pz?.sperre){ console.log('  ⛔ skip(pelz) pid='+p.pid, pz.grund, '|', title.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; }
   if(pz){ console.log('  🧥 pelz →', pz.stand, pz.titel.slice(0,60)); title=pz.titel; g={...g, html:pz.html}; } }
 { const fz=fuellungTor({titel:title, html:g.html||'', quelle:[p.productNameEn,d?.productNameEn,d?.productName,d?.description,d?.materialNameEn].flat().filter(Boolean).join(' ')});
   if(fz){ console.log('  🧶 füllung → Watte statt Daune/Baumwolle:', fz.titel.slice(0,60)); title=fz.titel; g={...g, html:fz.html}; } }
 { const pp=istPpWatte([p.productNameEn,d?.productNameEn,d?.productName,d?.description,d?.materialNameEn].flat().filter(Boolean).join(' '));   // 29.12.2026: «PP cotton» ist Kunstfaserwatte, keine Baumwolle
   title=kunstfaserWort(title,{pp}); g={...g, html:kunstfaserWort(g.html||'',{pp})}; }
 // Technik-Plausibilitaet — siehe automation/technik_plausibel.mjs (24.08.2026).
 { const tw=technikWache(title, g.html||'');
   if(tw.verwerfen){ console.log('  skip(technik)', tw.grund, title.slice(0,40)); continue; }
   if(tw.grund) console.log('  technik-korrigiert', tw.grund);
   title=tw.title; }
 if(istEinwort(title)){ console.log('  skip(einwort-titel nach technik)',title.slice(0,40)); if(!DRY&&einwortMelden(p.pid,title,nm)){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; }
 if(DRY){console.log(`  [DRY] CHF${chf(p.sellPrice, versandGewicht(p.productWeight, p.packingWeight, p.variantWeight, d?.productWeight, d?.packingWeight, ...((d?.variants)||[]).map(x=>x.variantWeight)))} | ${title} | listed ${p.listedNum}`);total++;continue;}
 const slug=title.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,46)+'-'+String(p.pid).slice(-6);
 const looksFashion=(d.variants||[]).some(v=>{const pv=parseVar(v);return pv.size||pv.color;});
 const fash=looksFashion?buildFashion(d):null;
 // ⚠️ 07.09.2026: Ohne `fash` entsteht EINE Variante «Standard» — dann darf der Text keine
 // Auswahl versprechen. Deterministisch statt als Prompt-Bitte (Lehre 04.09.); dieselbe
 // Pruefung steckt in cj_category_fill und cj_sku_import (Geschwister-Lehre 29.08.).
 // 09.10.2026: Platzhalter = Shopifys «Title / Default Title» (hasOnlyDefaultVariant) — «Variante / Standard» zeigte
   // der Kundin ein Wahlfeld mit einem Knopf (1'063 Produkte) und sperrte den Auswahl-Nachrüster aus.
   const productOptions=fash?fash.productOptions:[{name:'Title',values:[{name:'Default Title'}]}];
 const variants=fash?fash.variants:[{optionValues:[{optionName:'Title',name:'Default Title'}],price:chf(p.sellPrice, versandGewicht(p.productWeight, p.packingWeight, p.variantWeight, d?.productWeight, d?.packingWeight, ...((d?.variants)||[]).map(x=>x.variantWeight))),inventoryItem:{sku:('CJ-'+(d?._steckerSku||p.pid)).slice(0,70),tracked:false,cost:kosten(p.sellPrice, versandGewicht(p.productWeight, p.packingWeight, p.variantWeight, d?.productWeight, d?.packingWeight, ...((d?.variants)||[]).map(x=>x.variantWeight))),...gewicht(versandGewicht(p.productWeight, p.packingWeight, p.variantWeight, d?.productWeight, d?.packingWeight, ...((d?.variants)||[]).map(x=>x.variantWeight)))},inventoryPolicy:'CONTINUE'}];
 // ⛔ 08.09.2026 KORREKTUR: Das Tor hing an `!fash` — `buildFashion` liefert aber auch bei
 // EINER CJ-Variante ein Objekt. Gefragt wird jetzt die VARIANTENZAHL selbst.
 if(variants.length===1) g=wahlSicher(g);
 const html=`${g.html}\n${mitFarbe(produktdetails(d, title, variants), gelieferteFarbe(d.variants))}\n${TRUST}`.replace(/ß/g,'ss').replace(/ẞ/g,'SS'); // Faktenblock: cj_specs.mjs (02.09.2026)
 // 🥈 21.12.2026 Silber-Feingehalt (automation/lib/silber_tor.mjs): deutscher Text UND CJ-Quelle; Treffer = nicht anlegen (Grund «silber-feingehalt»).
 { const sv=silberSperre({title, html, quelleName:p.productNameEn||d?.productNameEn||'', quelleText:[d?.description||'', d?.materialNameEn||''].join('\n'), varianten:(d?.variants||[]).map(v=>v.variantNameEn||v.variantKey||'')});
   if(sv){ console.log('  ⛔ skip(silber-feingehalt)', sv.beleg.slice(0,80), '|', title.slice(0,50)); if(!DRY){ fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); } continue; } }
 // 🔪 16.09.2026, Bestellung #1017: CJ schickte die Sendung aus Shanghai als VERBOTENEN
 // ARTIKEL zurueck — es gibt keine Linie CN→CH fuer Klingen. Bis heute stand hier nur die
 // WERBE-Regel (Klingen raus aus dem Google-Kanal); verkaufen durfte der Shop sie weiter.
 // Ergebnis waren 95 Messer und Hackbeile im Katalog, die kein Lieferant je ausliefern
 // konnte. Eine Ware, die nicht ankommen kann, darf gar nicht erst entstehen — deshalb
 // steht die Sperre VOR dem Anlegen. Zubehoer ohne Klinge im Paket (Messerblock,
 // -schaerfer, Schwertgurt) bleibt erlaubt; das trennt istHandklinge.
 // 13.10.2026: auch den ENGLISCHEN CJ-Namen fragen — Groq machte aus «bone chopper/cleaver», «folding knife carabiner»
 // und «9 pcs knife set» die Titel «Knochenspalter», «5-in-1 Outdoor-Tool», «Küchenhelfer-Set»; 14 Klingen waren ACTIVE.
 // Bewusst in Kauf genommen: Zubehör mit «Knife» vorne («Knife Roll Bag») wird übersprungen — ein verlorener Import
 // kostet nichts, eine Klinge im Warenkorb eine Rücksendung aus Shanghai (#1017).
 if(istHandklinge(title)||istHandklinge(d.productNameEn||p.productNameEn||'')){
  console.log(`  ⛔ Handklinge — kein CH-Versand (Klasse #1017) uebersprungen: ${title.slice(0,60)}`);
  fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); continue;
 }
 // 📵 10.10.2026: Geräte mit SIM, die nur 2G/3G können (GSM/GPRS/WCDMA), funken in der Schweiz nicht — 2G seit 01/2023 aus,
 // 3G 2025/26. Ein 2G-Tracker ortet nichts, eine 2G-Kinderuhr setzt keinen Notruf ab. Regel data/mobilfunk_netz_regel.json
 // (= Bestand-Wächter mobilfunk_netz_pruefen.py); Urteil aus Titel + CJ-Name/-Beschreibung/-Varianten, 4G/LTE schlägt GSM.
 if(nurAltnetz(title, `${d.productNameEn||''} ${String(d.description||'').replace(/<[^>]+>/g,' ')} ${(d.variants||[]).map(v=>v.variantNameEn||'').join(' ')}`)){
   console.log(`  📵 nur 2G/3G — in der Schweiz ohne Netz, uebersprungen: ${title.slice(0,60)}`);
   fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid)); continue;
 }
 // 05.10.2026 (Plan Punkt 16): Typ aus der Google-Kategorie statt Sammeltyp «Trend-Gadget» (bleibt nur ohne Treffer).
 const gkatTrend=googleKategorie(title,['trend','viral','video-hit','cj-real'],'Trend-Gadget');
 const typTrend=typAusKategorie(gkatTrend,title)||'Trend-Gadget';
 // 🧴 05.12.2026: Desinfektions-/Sterilisationsgeräte (UV-C, Ozon, Keimtötung) = Biozid-Aussage → beide Tags schon beim Anlegen, nur Onlineshop + Shop (publishVerified unten).
 // Urteil aus Titel + englischem CJ-Namen wie in cj_sku_import; Regel EINMAL in data/desinfektion_regel.json.
 const desinfTags=istDesinfektion(`${title} ${p.productNameEn||''}`)?DESINFEKTION_TAGS:[];
 if(desinfTags.length)console.log(`  🧴 Desinfektion/Sterilisation → Tags ${desinfTags.join(', ')}, nur Onlineshop + Shop: ${title.slice(0,50)}`);
 const rauchTags=istRauchzubehoer(title)?RAUCH_TAGS:[];   // 🚬 19.12.2026: Tags raucher + smoke-zubehoer, nur Onlineshop + Shop
 if(rauchTags.length)console.log(`  🚬 Rauchzubehör → Tags ${rauchTags.join(', ')}, nur Onlineshop + Shop: ${title.slice(0,50)}`);
 const input={title,handle:slug,productType:typTrend,vendor:'LuxeStyle',status:'ACTIVE',
  tags:[...(VIDEO_ONLY?['trend','viral','video-hit','cj-video','cj-real','dropship','neuheit','neu']:['trend','viral','video-hit','cj-real','dropship','neuheit','neu']),...desinfTags,...bf.tags,...rauchTags],descriptionHtml:html,
  seo:{title:seoTitel(title),   // 05.10.: 70er-Grenze (seo_titel.mjs)
  description:snippet(html,title).slice(0,320)},
  // Google-Felder gehören in den Importer (15.08.2026, Muster «condition» vom 11.08.):
  // cj_sku_import hatte dieselbe Lücke — jeder Import ohne diese Felder senkt die
  // Feed-Abdeckung, die ein Backfill zuvor teuer gehoben hat.
  metafields:[
   ...(gkatTrend?[{namespace:'mm-google-shopping',key:'google_product_category',value:gkatTrend,type:'single_line_text_field'}]:[]),
   {namespace:'mm-google-shopping',key:'condition',value:'new',type:'single_line_text_field'},
   {namespace:'mm-google-shopping',key:'custom_product',value:'true',type:'boolean'},
   {namespace:'mm-google-shopping',key:'age_group',value:'adult',type:'single_line_text_field'},
  ],
  productOptions,variants,files:[{originalSource:imgs[0],contentType:'IMAGE',alt:(title+' | LuxeStyle').slice(0,120)}]};
 { const tier=tierTyp(title,input.productType,input.tags); input.productType=tier.type; input.tags=tier.tags; }   // 🐾 28.12.2026
 // Dubletten-Wache: gleicher Titel schon aktiv? → überspringen (Lieferant listet gleiche Artikel mehrfach)
 const dq=await sgql(st,`query($q:String!){products(first:1,query:$q){edges{node{id}}}}`,{q:`title:"${title.replace(/"/g,'')}" status:active`});
 if(dq.data?.products?.edges?.length){console.log('  skip(dup-titel)',title.slice(0,40));continue;}
 // ⚠️ HANDLE-WACHE (23.08.2026). Die exakte Titel-Suche darueber findet nur identische
 // Schreibweisen; «Make-up Pinselset, 10-teilig» und «Make-up Pinselset (10-teilig)» sind
 // fuer sie zwei Produkte. Der Handle-Stamm ist derselbe — automation/cj_dublette.mjs.
 const dublette=await dubletteFinden(sgql,st,title);
 if(dublette){console.log('  skip(dup-handle)',title.slice(0,40),'≈',String(dublette).slice(0,40));continue;}
 // ⚠️ SKU-WACHE (04.09.2026) — dieser Importer hatte als einziger KEINE, und genau er hat
 // die Zwillinge erzeugt: er schreibt die Varianten-SKU MIT Praefix («CJ-CJLY291739901AZ»),
 // cj_category_fill.mjs schreibt sie OHNE («CJLY291739901AZ»). Zwei Importer, zwei
 // Schreibweisen fuer dieselbe Lieferanten-SKU — der Bild-Hash-Waechter fand 13 solcher Paare
 // (dasselbe Kleid, CHF 39.90 und CHF 24.90, beide aktiv). Gesucht wird deshalb in BEIDEN
 // Formen; gemessen findet die kurze Form ohnehin beide (Shopify trennt am Bindestrich), die
 // lange nur sich selbst — deshalb war die Wache dort, wo es sie gab, blind fuer die Altware.
 const ersteSku=(variants[0]?.inventoryItem?.sku||'').replace(/"/g,'');
 if(ersteSku.length>8){
   const ohne=ersteSku.replace(/^CJ-/,'');
   const formen=[...new Set([ersteSku, ohne, 'CJ-'+ohne])];
   const sq=await sgql(st,`query($q:String!){products(first:1,query:$q){edges{node{id}}}}`,
                       {q:`(${formen.map(f=>`sku:"${f}"`).join(' OR ')}) AND status:active`});
   if(sq.data?.products?.edges?.length){console.log('  skip(dup-sku)',ersteSku.slice(0,30));continue;}
 }
 slugMerken(title);
 // Rennschutz (01.09.): siehe cj_claim.mjs.
 if(schonBeansprucht(p.pid)){console.log('  = Rennschutz: pid parallel in Arbeit —',title.slice(0,40));continue;}
 const r=await sgql(st,SET,{i:input}); const e=r.data?.productSet?.userErrors||[]; const pid=r.data?.productSet?.product?.id;
 if(e.length||!pid){console.log('  ✗',title.slice(0,30),JSON.stringify(e).slice(0,80));continue;}
 const media=imgs.slice(1).map((u,i)=>({originalSource:u,mediaContentType:'IMAGE',alt:(title+' – Bild '+(i+2)+' | LuxeStyle').slice(0,120)}));
 if(media.length)await sgql(st,MED,{id:pid,m:media});
 // Hausregel 12.08.: Klingen (auch Küchenmesser) nie in den Google-Kanal.
 // Regel seit 29.08.2026 EINMAL in klingenregel.json (vorher fuenf Kopien).
 const klinge=istKlinge(title);
 // ⚠️ MIT QUITTUNG (22.08.2026): Frueher wurde die Antwort nie gelesen — faellt eine
 // einzelne Publikation aus, fehlt das Produkt still in genau diesem Kanal. Belegt am
 // Polohemd 15508310557057: fuenf «included on»-Ereignisse, Google fehlt, kein «removed».
 await publishVerified(st, pid, klinge, input.tags.includes(DESINFEKTION_TAGS[0]) || rauchTags.length > 0);
 if(d.productVideo&&/^https/.test(d.productVideo))await attachVideo(st,pid,d.productVideo,p.pid);
 fs.appendFileSync(LEDGER,'cj:'+p.pid+'\n'); done.add(String(p.pid));
 total++; console.log(`✅ [${p.listedNum}] ${title} → ${pid.split('/').pop()}`);
 await sleep(300);
}
console.log(`\nFERTIG: ${total} Trending-Produkte${DRY?' [DRY]':''}.`);
