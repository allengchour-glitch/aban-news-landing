// cj_specs.mjs — EINE Quelle fuer den Faktenblock «Produktdetails» aller CJ-Importer (02.09.2026).
//
// Anlass (Betreiber 02.09.2026): «spezifikation besser beschreiben vertiefen». Die Produktseite
// zeigt seit dem 02.09. eine Tabelle «Spezifikationen & Details» (templates/product.json,
// Block lux_spezifikationen) und liest dafuer zur Laufzeit die Liste
// <div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Schluessel:</strong> Wert</li>…
// aus dem Beschreibungstext. Die drei CJ-Importer schrieben diese Liste bisher NICHT — Material,
// Gewicht und Masse stehen bei CJ (materialNameEn, productWeight, «Size: …»-Zeilen), wurden gelesen
// und weggeworfen (dieselbe Klasse wie Einkaufspreis und Gewicht vor dem 20./22.08.).
//
// Regeln: NUR belegte Werte (Material nur, wenn die Tabelle es kennt — kein englisches Wort in
// einer deutschen Tabelle; Masse nur mit Ziffer; Gewicht nur > 0). Fehlt alles, kommt KEIN Block —
// eine leere Ueberschrift ist schlimmer als keine. Schluessel-Form muss zur Theme-Parserei passen:
// <li><strong>K:</strong> V</li>. Herkunft der Muster: cj_variant_backfill.mjs (buildDetails), das
// jetzt ebenfalls von hier liest.

import {lederListe} from './lib/leder.mjs';
export const MAT_DE = { plastic:'Kunststoff', metal:'Metall', glass:'Glas', 'stainless steel':'Edelstahl',
  cotton:'Baumwolle', polyester:'Polyester', 'polyester fiber':'Polyester', wood:'Holz', ceramic:'Keramik',
  silicone:'Silikon', 'silica gel':'Silikon', leather:'Leder', 'pu leather':'PU-Leder', pu:'PU-Leder',
  alloy:'Metall-Legierung', 'zinc alloy':'Zinklegierung', copper:'Kupfer', acrylic:'Acryl', nylon:'Nylon',
  canvas:'Canvas', latex:'Latex', resin:'Harz', bamboo:'Bambus', linen:'Leinen', velvet:'Samt', tpu:'TPU',
  abs:'ABS-Kunststoff', pvc:'PVC', sponge:'Schaumstoff', iron:'Eisen', rubber:'Gummi', paper:'Papier',
  crystal:'Kristall', pearl:'Perle', zircon:'Zirkonia', flannel:'Flanell', 'oxford cloth':'Oxford-Gewebe',
  oxford:'Oxford-Gewebe', spandex:'Elasthan', silk:'Seide', wool:'Wolle', aluminum:'Aluminium',
  aluminium:'Aluminium', 'aluminum alloy':'Aluminium-Legierung', 'carbon fiber':'Carbon', eva:'EVA-Schaum',
  pp:'Polypropylen', pet:'PET', lace:'Spitze', denim:'Denim', chiffon:'Chiffon', cashmere:'Kaschmir',
  'stainless':'Edelstahl', 'titanium steel':'Titanstahl', titanium:'Titan', brass:'Messing', '925 silver':'925er Silber',
  'sterling silver':'925er Silber', 'plush':'Pluesch', fleece:'Fleece', 'faux fur':'Kunstfell', 'microfiber':'Mikrofaser',
  'polyurethane':'PU', 'tempered glass':'Gehaertetes Glas', 'stone':'Stein', 'marble':'Marmor', 'cork':'Kork',
  'rattan':'Rattan', 'jute':'Jute', 'felt':'Filz', 'mesh':'Mesh-Gewebe', 'knitted':'Strick', 'viscose':'Viskose' };

// 22.12.2026: CJ führt Keramik, Porzellan und Steingut unter dem Material «Stone» — 102 aktive Produkte zeigten «Material: Stein»
// (dropship/keramik-stein-2212). «Keramik» nur, wenn CJ-Name ODER Titel Keramik sagt UND keiner von beiden echten Stein nennt; reine Optik
// («marble pattern», «Steinoptik») zählt nicht als Stein. Gleiche Regel in Python und Wächter: keramik_stein_wache.py.
const KERAMIK_NAME=/\b(?:ceramics?|porcelain|stoneware|bone china|pottery)\b/i;
const KERAMIK_TITEL=/keramik|keramisch|porzellan|steingut|steinzeug|bone china/i;
const NUR_OPTIK=/\b(?:marbled?|stone|granite)[ -]?(?:pattern|texture|grain|look|style|effect)\b|(?:marmor|stein|granit)-?(?:optik|look|muster|design|struktur)/gi;
const ECHTER_STEIN=/\b(?:stones?|gemstones?|marble|granite|slate|agate|jade|onyx|terrazzo|cement|concrete|soapstone|limestone|sandstone|lava|rose quartz)\b|(?<!liechten)stein(?!gut|zeug|grau)|marmor|granit(?!grau)|achat|schiefer|zement|beton|rosenquarz/i;
export function steinIstKeramik(nameEn, titel){
  const n=String(nameEn||''), t=String(titel||'');
  if(!KERAMIK_NAME.test(n) && !KERAMIK_TITEL.test(t)) return false;
  return !ECHTER_STEIN.test(`${n} | ${t}`.replace(NUR_OPTIK,' '));
}
// CJs eigene Angabe im Text («Material: Ceramic», «Material: Purple Sand») schlägt das Sammelwort «Stone» (22.12., 44 weitere Produkte:
// Tassen, Näpfe, Yixing-Töpfe ohne Keramik-Wort im Namen). Nur der ANFANG des Werts zählt; nennt der Wert echten Stein → kein Ersatz.
const MATERIAL_WERT=/\bmaterial(?: type)?\s*[:：]\s*([^\n]{2,60})/i;
const WERT_TON=/^(?:purple (?:sand|clay)|yixing|zisha|clay\b)/i;
const WERT_KERAMIK=/^(?:(?:high|low|temperature|quality|strengthened|reinforced|white|fine|glazed)[ -]){0,4}(?:ceramics?|porcelain|stoneware|bone china|pottery)\b/i;
export function steinErsatz(nameEn, titel, beschreibung){
  if(steinIstKeramik(nameEn, titel)) return 'Keramik';
  const x=String(beschreibung||'').replace(/<[^>]+>/g,'\n').replace(/&nbsp;/gi,' ').replace(/[ \t\u00a0]+/g,' ').replace(/([:：])\s+/g,'$1 ');
  const w=((MATERIAL_WERT.exec(x)||[])[1]||'').split(/ [A-Z][A-Za-z ]*[:：]/)[0].trim();
  if(!w || ECHTER_STEIN.test(w.replace(NUR_OPTIK,' '))) return null;
  return WERT_TON.test(w) ? 'Ton' : WERT_KERAMIK.test(w) ? 'Keramik' : null;
}

// Uebersetzt ein CJ-Materialwort; unbekannt → null (nichts Englisches in die Tabelle).
export function deMat(m){ const k=String(m||'').toLowerCase().trim(); if(!k) return null; return MAT_DE[k] || null; }

const MAP={ size:'Masse', dimensions:'Masse', 'product size':'Masse', 'item size':'Masse', 'package size':'Verpackungsmasse',
  thickness:'Dicke', length:'Länge', width:'Breite', height:'Höhe', diameter:'Durchmesser', capacity:'Fassungsvermögen',
  voltage:'Spannung', power:'Leistung', 'battery capacity':'Akku-Kapazität', 'cable length':'Kabellänge',
  'net weight':'Gewicht', weight:'Gewicht', 'screen size':'Bildschirmgrösse', 'input':'Eingang', 'output':'Ausgang',
  'wattage':'Leistung', 'charging time':'Ladezeit', 'working time':'Laufzeit', 'usage time':'Laufzeit' };

// Englische Einheitenwoerter → deutsche Kurzform («5 watts» → «5 W», «2 hours» → «2 h»); Zahl bleibt.
export function einheiten(v){
  return String(v).replace(/\bwatts?\b/gi,'W').replace(/\bvolts?\b/gi,'V').replace(/\bamps?\b/gi,'A')
    .replace(/\binch(?:es)?\b/gi,'Zoll').replace(/\bhours?\b/gi,'h').replace(/\bminutes?\b/gi,'Min.').replace(/\bseconds?\b/gi,'s')
    .replace(/\b(pcs|pieces?)\b/gi,'Stk.').replace(/\bliters?\b/gi,'l').replace(/\bgrams?\b/gi,'g').replace(/\bkilograms?\b/gi,'kg')
    .replace(/\bmeters?\b/gi,'m').replace(/\bcentimeters?\b/gi,'cm').replace(/\bmillimeters?\b/gi,'mm').replace(/\bapprox\.?\b/gi,'ca.').replace(/\babout\b/gi,'ca.');
}
// Ein Masswert darf nur Zahlen, Einheiten und Trennzeichen tragen. Gemessen 14.09.2026 an 300
// Importen: 26 Faktenblock-Zeilen trugen englische Restworte («Mid-length (65 cm < length ≤ 80 cm)»,
// «One Size (80–140 jin)», «218g(including sleeve)») — die Ziffernpruefung allein liess sie durch.
// Erlaubte Woerter sind Einheiten und «ca.»; jedes andere Wort ab 2 Buchstaben verwirft die Zeile.
const MASS_WORT_OK=/^(?:cm|mm|m|km|g|kg|ml|l|w|v|a|mah|ah|wh|kwh|h|min|s|ms|zoll|stk|ca|hz|khz|db|lm|lux|mpa|bar|psi|gb|mb|tb|px|dpi|nm|µm|oz|lbs?|ft|rpm|kb|k|x|je|nach|variante|bis|und|oder)$/i;
export function nurMass(v){
  const woerter=String(v).replace(/[\d.,:;()\[\]×*\/–\-~≤≥<>%°"'′″+±]/g,' ').split(/\s+/).filter(w=>w.length>=2);
  return woerter.every(w=>MASS_WORT_OK.test(w.replace(/\.$/,'')));
}
const EINHEIT_PFLICHT={ 'Akku-Kapazität':/mAh|\bWh\b/i, 'Bildschirmgrösse':/Zoll|\b(?:cm|mm)\b/i, 'Fassungsvermögen':/\b(?:ml|cl|l|mAh|Wh|g|kg|Stk\.)(?=\s|$|[,;)])/i,
  'Leistung':/\d\s*W\b|\dW\b/, 'Spannung':/\dV|\d\s*V\b/, 'Eingang':/\d\s*[VAW]|\d[VAW]/, 'Ausgang':/\d\s*[VAW]|\d[VAW]/, 'Ladezeit':/\b(?:h|Min\.)(?=\s|$|[,;)])/, 'Laufzeit':/\b(?:h|Min\.)(?=\s|$|[,;)])/,
  'Kabellänge':/\b(?:m|cm|mm)\b/ };
// 16.12.2026 (Prüfung Elektronik-Specs Lauf 2): «Masse: 17.5 × 13.5 × 6.5» (Switch-Gamepad) stand ohne Einheit im Block — cm oder mm weiss niemand → Zeile weg.
// Längenmasse brauchen cm/mm/m/Zoll oder ein Zollzeichen; «23CM»/«80MM» (Grossschreibung von CJ) werden vorher zu «23cm»/«80mm».
const LAENGE_PFLICHT=/(?:\d|\s|^)(?:cm|mm|m)(?=$|[^A-Za-z])|Zoll|["″”‘’]/;
for(const k of ['Masse','Verpackungsmasse','Durchmesser','Länge','Breite','Höhe','Dicke']) EINHEIT_PFLICHT[k]=LAENGE_PFLICHT;
// Liest «Size: 20*30cm»-Zeilen aus der CJ-Beschreibung. Nur Werte mit Ziffer, max 4 Zeilen.
export function extractSpecs(desc){
  const t=String(desc||'').replace(/<br\s*\/?\s*>/gi,'\n').replace(/<\/(p|li|div|tr)>/gi,'\n').replace(/<[^>]+>/g,' ');
  const rows=[]; const seen=new Set();
  for(const line of t.split('\n')){
    const m=line.match(/^\s*([A-Za-z][A-Za-z ]{2,20})\s*[:：]\s*([^:：]{2,60}?)\s*$/);
    if(!m) continue;
    const key=m[1].trim().toLowerCase();
    if(!(key in MAP)||seen.has(MAP[key])) continue;
    // 19.10.2026 (Spähtrupp katalog K4): `.replace(/\s*x\s*/gi,' × ')` machte JEDES x zum Malzeichen — «S,M,L,XL,2XL» wurde «S,M,L, × L,2 × L» (220 aktive Produkte, ~5 neue/Tag).
    // Malzeichen nur ZWISCHEN Ziffern; eine reine Kleidergrössen-Liste ist keine Masszeile (Grössen gehören in die Option «Grösse»).
    let val=m[2].trim().replace(/\s+/g,' ');
    if(/[SMLX]/i.test(val) && /^(?:\s*(?:XXS|XS|[SML]|\d{0,2}X{1,4}L)\s*[,\/–-]?)+$/i.test(val)) continue;
    // Prüfung 19.10. (cj_specs F1): «*» war immer ein Malzeichen (wie vor dem Umbau); das «x» nur nach Ziffer/Einheit/Klammer und vor einer Ziffer — «40cmx30cm» und
    // «30cm x 20cm» bleiben Masse, «2XL»/«XL» (x vor Buchstaben) bleiben unberührt.
    val=val.replace(/\s*\*\s*/g,' × ').replace(/(?<=\d|cm|mm|m|"|\))\s*[x×]\s*(?=\d)/gi,' × ');
    val=einheiten(val).replace(/(\d)\s*(CM|MM|M)(?![A-Za-z])/g,(_,d,e)=>d+e.toLowerCase());
    if(!/\d/.test(val)) continue;
    if(!nurMass(val)) continue;      // 14.09.: «Regular style (50cm < length ≤ 65cm)», «US Size 5, US Size 6» — Englisch in der deutschen Tabelle
    if(/color|colour/i.test(key)) continue;
    if(/[一-鿿]/.test(val)) continue;      // chinesische Zeichen: nicht in die Tabelle
    // 16.12.2026 (Elektronik-Specs): Zahl ohne Einheit («Bildschirmgrösse: 1.28», «Akku-Kapazität: 25+250», «Fassungsvermögen: 50») sagt nichts → Zeile weg.
    val=val.replace(/(\d)\s*mah\b/gi,'$1 mAh');
    if(EINHEIT_PFLICHT[MAP[key]] && !EINHEIT_PFLICHT[MAP[key]].test(val)) continue;
    seen.add(MAP[key]); rows.push([MAP[key], val]);
    if(rows.length>=4) break;
  }
  return rows;
}

function fmtG(w){ return w>=1000 ? `${(w/1000).toFixed(1).replace('.0','')} kg` : `${Math.round(w)} g`; }
// CJ liefert bei Mehr-Varianten-Produkten SPANNEN («350.00-512.00», Lehre 27.08.) — beide Enden zeigen.
export function gewichtText(g, spanneErlaubt = true){
  const s=String(g??'').trim(); if(!s) return null;
  const m=s.match(/^(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)$/);
  if(m){
    const a=Number(m[1]), b=Number(m[2]);
    if(!spanneErlaubt || a<=0 || b>50000 || b<=a) return null;
    // 16.12.2026: 1370–1450 g rundet beidseitig auf «1.4 kg» → «ca. 1.4 kg – 1.4 kg» stand auf 64 Seiten. Gleiche Enden = ein Wert.
    if(fmtG(a)===fmtG(b)) return `ca. ${fmtG(a)}`;
    return `ca. ${fmtG(a)} – ${fmtG(b)} (je nach Variante)`;
  }
  const w=Number(s)||0; if(w<=0||w>50000) return null;
  return `ca. ${fmtG(w)}`;
}
// 16.12.2026 (Elektronik-Specs Lauf 2, Prüfbefund YG300/X2000): productWeight ist bei CJ manchmal eine GEWICHTSKLASSE
// («Empty weight: 0-1.5kg» → productWeight 1500 bei einer Drohne mit Abfluggewicht 0–250 g) oder widerspricht dem eigenen
// Fliesstext («weight just 300g» bei productWeight 100). Dann keine Gewicht-Zeile — welcher Wert stimmt, weiss von hier niemand.
// Regeln: (1) Steht in einer Gewichtszeile eine Spanne ab 0 («0-250g», «0–1.5 kg»), ist das eine Klasse → keine Zeile.
// (2) Nennt der Text ein Produktgewicht (Zeile mit weigh/Gewicht/wiegt, ohne Verpackung/Brutto/Last/Tragkraft/max) und liegt
// productWeight (bzw. die Spanne) nicht innerhalb ±25 % eines genannten Werts → keine Zeile. Ohne Gewicht im Text bleibt alles wie bisher.
const GW_ZAHL=/(\d+(?:[.,]\d+)?(?:\s*\/\s*\d+(?:[.,]\d+)?)*)\s*(?:[-–~]\s*(\d+(?:[.,]\d+)?)\s*)?\(?\s*(kg|g|gramm|grams?)\b/gi;   // «0.2 (KG)» zählt mit
const GW_ZEILE=/weigh|gewicht|wiegt/i;
const GW_FREMD=/pack|packag|gross|brutto|verpack|load|bearing|capacity|tragkraft|belast|max|batter|akku|chime|remote|fernbedien/i;   // Bauteil-Gewichte (Akku, Gong, Fernbedienung) sind nicht das Produktgewicht
export function gewichtBelegt(d){
  const pw=String(d?.productWeight??'').trim();
  const pm=pw.match(/^(\d+(?:\.\d+)?)(?:\s*-\s*(\d+(?:\.\d+)?))?$/); if(!pm) return true;
  const lo=Number(pm[1]), hi=Number(pm[2]||pm[1]);
  const zeilen=textZeilen(d?.description).flatMap(z=>z.split(/(?<=[.;])\s+/)).filter(z=>GW_ZEILE.test(z));
  const werte=[];
  for(const z of zeilen){
    if(GW_FREMD.test(z)) continue;                            // Verpackung/Last zählt nicht als Produktgewicht
    for(const m of z.matchAll(GW_ZAHL)){
      const f=/^k/i.test(m[3])?1000:1, liste=m[1].split('/').map(x=>Number(x.trim().replace(',','.'))*f);
      const b=m[2]!=null?Number(m[2].replace(',','.'))*f:null;
      if(b!=null && liste[0]===0) return false;              // Klasse «0-1.5kg»
      werte.push(b!=null?[liste[0],b]:[Math.min(...liste),Math.max(...liste)]);   // «25/36/36g» = Variantenliste
    }
  }
  if(!werte.length) return true;
  return werte.some(([a,b])=>lo>=a*0.75 && hi<=b*1.25);
}
// Textmerkmale aus «Product information»-Zeilen: nur Schluessel UND Werte, die die Tabelle kennt —
// nichts Englisches, nichts Geratenes. Unbekannter Wert → Zeile faellt weg.
const TEXTKEYS={ 'sleeve length':['Ärmellänge',{'long sleeve':'Langarm','short sleeve':'Kurzarm','sleeveless':'Ärmellos','three quarter sleeve':'¾-Arm','3/4 sleeve':'¾-Arm','half sleeve':'Halbarm'}],
  'sleeve':['Ärmellänge',{'long sleeve':'Langarm','short sleeve':'Kurzarm','sleeveless':'Ärmellos'}],
  'thickness':['Stoffdicke',{'regular':'normal','thin':'dünn','thick':'dick','medium':'mittel','standard':'normal'}],
  'collar':['Kragen',{'o-neck':'Rundhals','round neck':'Rundhals','crew neck':'Rundhals','v-neck':'V-Ausschnitt','hooded':'Kapuze','turtleneck':'Rollkragen','polo collar':'Polokragen','stand collar':'Stehkragen','lapel':'Revers','square neck':'Karree-Ausschnitt','halter':'Neckholder','off shoulder':'Schulterfrei'}],
  'neckline':['Ausschnitt',{'o-neck':'Rundhals','round neck':'Rundhals','v-neck':'V-Ausschnitt','square neck':'Karree','halter':'Neckholder','off shoulder':'Schulterfrei','boat neck':'U-Boot-Ausschnitt'}],
  'closure':['Verschluss',{'zipper':'Reissverschluss','zip':'Reissverschluss','button':'Knöpfe','buttons':'Knöpfe','pullover':'zum Überziehen','elastic waist':'Gummibund','lace-up':'Schnürung','lace up':'Schnürung','hook':'Haken','velcro':'Klettverschluss','snap':'Druckknöpfe','drawstring':'Kordelzug','none':'ohne'}],
  'closure type':['Verschluss',{'zipper':'Reissverschluss','button':'Knöpfe','lace-up':'Schnürung','lace up':'Schnürung','velcro':'Klettverschluss','slip-on':'zum Hineinschlüpfen','buckle':'Schnalle','hook and loop':'Klettverschluss'}],
  'pattern':['Muster',{'solid':'Uni','solid color':'Uni','print':'Print','printed':'Print','floral':'Blumen','striped':'Gestreift','stripe':'Gestreift','plaid':'Karo','dot':'Punkte','polka dot':'Punkte','geometric':'Geometrisch','letter':'Schriftzug','animal':'Tiermotiv','camouflage':'Camouflage','tie dye':'Batik','leopard':'Leopard'}],
  'fit':['Passform',{'loose':'locker','slim':'schmal','regular':'normal','oversized':'Oversize','straight':'gerade','skinny':'eng'}],
  'fit type':['Passform',{'loose':'locker','slim':'schmal','regular':'normal','oversized':'Oversize','straight':'gerade'}],
  'waist':['Bund',{'high waist':'hohe Taille','mid waist':'mittlere Taille','low waist':'niedrige Taille','elastic waist':'Gummibund'}],
  'waistline':['Bund',{'high waist':'hohe Taille','mid waist':'mittlere Taille','low waist':'niedrige Taille','natural':'natürliche Taille'}],
  'elasticity':['Dehnbarkeit',{'high elasticity':'hoch','micro elastic':'leicht','micro-elastic':'leicht','medium elasticity':'mittel','no elasticity':'keine','non-elastic':'keine','none':'keine'}],
  'season':['Saison',{'spring':'Frühling','summer':'Sommer','autumn':'Herbst','fall':'Herbst','winter':'Winter','spring/autumn':'Frühling/Herbst','spring and autumn':'Frühling/Herbst','four seasons':'ganzjährig','all season':'ganzjährig','all seasons':'ganzjährig'}],
  'style':['Stil',{'casual':'Casual','sport':'Sport','sports':'Sport','sporty':'Sport','elegant':'Elegant','vintage':'Vintage','retro':'Retro','boho':'Boho','bohemian':'Boho','street':'Streetwear','business':'Business','minimalist':'Minimalistisch','sexy':'Figurbetont','sweet':'Verspielt','classic':'Klassisch','modern':'Modern','nordic':'Nordisch','european':'Europäisch','japanese':'Japanisch','korean':'Koreanisch','simple':'Schlicht'}],
  'heel height':['Absatzhöhe',{'flat':'flach','low':'niedrig','medium':'mittel','high':'hoch','flat heel':'flach'}],
  'toe':['Zehenform',{'round toe':'rund','pointed toe':'spitz','square toe':'eckig','open toe':'offen'}],
  'toe shape':['Zehenform',{'round':'rund','pointed':'spitz','square':'eckig','open':'offen','round toe':'rund','pointed toe':'spitz'}],
  'gender':['Für',{'women':'Damen','men':'Herren','unisex':'Unisex','female':'Damen','male':'Herren','kids':'Kinder','children':'Kinder','girls':'Mädchen','boys':'Jungen','baby':'Baby'}],
  'power source':['Stromversorgung',{'battery':'Batterie','usb':'USB','rechargeable':'Akku (aufladbar)','rechargeable battery':'Akku (aufladbar)','solar':'Solar','electric':'Netzstrom','plug in':'Netzstrom','plug-in':'Netzstrom','lithium battery':'Lithium-Akku'}],
  'power supply':['Stromversorgung',{'battery':'Batterie','usb':'USB','rechargeable':'Akku (aufladbar)','solar':'Solar'}],
  'waterproof':['Wasserdicht',{'yes':'ja','no':'nein','waterproof':'ja','ipx7':'IPX7','ipx6':'IPX6','ipx5':'IPX5','ipx4':'IPX4','ip67':'IP67','ip68':'IP68','ip65':'IP65'}],
  // 05.12.2026 (CJ-Datenblatt-Abgleich Uhren): «Water resistance: Not waterproof» stand in 4 von 22 Uhren-Datensätzen und blieb unübersetzt.
  'water resistance':['Wasserdicht',{'not waterproof':'nein','not water-resistant':'nein','not water resistant':'nein','waterproof':'ja'}],
  'washing':['Pflege',{'machine wash':'Maschinenwäsche','hand wash':'Handwäsche','hand wash only':'nur Handwäsche','dry clean':'Reinigung','machine washable':'Maschinenwäsche'}],
  'care':['Pflege',{'machine wash':'Maschinenwäsche','hand wash':'Handwäsche','hand wash only':'nur Handwäsche','machine washable':'Maschinenwäsche'}],
  'shape':['Form',{'round':'rund','square':'eckig','oval':'oval','rectangular':'rechteckig','rectangle':'rechteckig','heart':'Herz','star':'Stern'}],
};
export function textMerkmale(desc){
  const t=String(desc||'').replace(/<br\s*\/?\s*>/gi,'\n').replace(/<\/(p|li|div|tr)>/gi,'\n').replace(/<[^>]+>/g,' ');
  const rows=[]; const seen=new Set();
  for(const line of t.split('\n')){
    const m=line.match(/^\s*([A-Za-z][A-Za-z \/-]{2,20})\s*[:：]\s*([^:：]{2,40}?)\s*$/); if(!m) continue;
    const key=m[1].trim().toLowerCase(); const def=TEXTKEYS[key]; if(!def) continue;
    const [de,dict]=def; if(seen.has(de)) continue;
    const val=m[2].trim().toLowerCase().replace(/\s+/g,' ');
    const parts=val.split(/\s*[,\/]\s*/).map(v=>dict[v]).filter(Boolean);
    if(!parts.length||parts.length<val.split(/\s*[,\/]\s*/).length) continue;   // ein unbekannter Teil → ganze Zeile weg
    seen.add(de); rows.push([de,[...new Set(parts)].join(', ')]);
    if(rows.length>=6) break;
  }
  return rows;
}

// Zeilen [Schluessel, Wert] aus dem CJ-Produktobjekt (product/query → data).
// CJ liefert materialNameEn/productProEn mal als Array, mal als String («Polyester» oder '["Polyester"]') —
// ein .map auf einem String warf beim ersten echten Aufruf (02.09.2026) und haette JEDEN Import gestoppt.
export function liste(x){
  if(Array.isArray(x)) return x.map(String);
  if(x==null) return [];
  const s=String(x).trim(); if(!s) return [];
  if(s.startsWith('[')){ try{ const j=JSON.parse(s); if(Array.isArray(j)) return j.map(String); }catch{} }
  return s.split(/[,;\/]/).map(t=>t.trim()).filter(Boolean);
}
// Materialwoerter, die ein deutscher Titel nennen kann — steht eines im Titel und NICHT in CJs
// Materialliste, widerspricht die Tabelle dem Titel («Futterbar aus Bambus und Keramik» mit
// «Material: Kunststoff», 03.09.2026). Dann faellt die Material-Zeile weg — die Tabelle darf dem
// Titel nicht widersprechen, und welcher von beiden recht hat, weiss von hier niemand.
const TITEL_MATERIAL=/\b(Bambus|Keramik|Edelstahl|Glas|Holz|Leder|Baumwolle|Leinen|Silikon|Kunststoff|Metall|Aluminium|Kupfer|Messing|Titan|Marmor|Rattan|Jute|Kork|Wolle|Seide|Samt|Leinen|Porzellan|Stein|Gummi|Filz|Acryl|Harz|Papier|Karton|Nylon|Polyester|Kaschmir|Denim|Canvas|Latex)\b/gi;
const MAT_ALIAS={'edelstahl':['edelstahl','titanstahl','stahl'],'kunststoff':['kunststoff','abs-kunststoff','pvc','pet','polypropylen','tpu','pu','pu-leder','eva-schaum','acryl','silikon'],'metall':['metall','metall-legierung','zinklegierung','eisen','aluminium','aluminium-legierung','edelstahl','kupfer','messing','titan','titanstahl'],'holz':['holz','bambus','kork'],'leder':['leder','pu-leder'],'stein':['stein','marmor','kristall'],'porzellan':['porzellan','keramik'],'polyester':['polyester','oxford-gewebe','mesh-gewebe','fleece','mikrofaser']};
export function materialWiderspruch(titel, mats){
  const im=[...String(titel||'').matchAll(TITEL_MATERIAL)].map(m=>m[1].toLowerCase());
  if(!im.length||!mats.length) return false;
  const have=new Set(mats.map(m=>m.toLowerCase()));
  return im.some(w=>{ const ok=[w,...(MAT_ALIAS[w]||[])]; return !ok.some(x=>have.has(x)); });
}
// productWeight umfasst das ganze CJ-Angebot. Eine Spanne passt nur, wenn
// jede Lieferanten-SKU genau einmal in der übernommenen Auswahl vorkommt.
function alleCjVarianten(cjVarianten, shopVarianten) {
  if (!Array.isArray(shopVarianten) || shopVarianten.length < 2 ||
      !Array.isArray(cjVarianten) || cjVarianten.length !== shopVarianten.length) return false;

  const shopSkus = new Set(shopVarianten.map(v => v?.inventoryItem?.sku));
  return cjVarianten.every(v =>
    typeof v?.variantSku === 'string' && v.variantSku.trim() !== '' &&
    shopSkus.delete('CJ-' + v.variantSku)
  );
}

// ============================================================================================================
// 05.12.2026 — Uhren-Datenblatt + Lieferumfang (Betreiber «cj details in unseren shop auch gleich oder besser»).
// GEMESSEN an 22 Uhren der Anzeigen-Testliste mit tools/cj_details_vergleich.py: CJ nennt Gehäusedurchmesser, Armband- und Gehäusematerial,
// Uhrwerk, Uhrglas, Wasserdichtigkeit in Metern und eine Packliste — der Faktenblock führte nichts davon (19 von 24 Blöcken ohne Datenblatt-Zeilen),
// weil nur Schlüssel MIT Wörterbuch eine Zeile bekommen. Regeln bleiben fail-closed: unbekannter Wert → die Zeile fällt weg, nie ein englisches
// Wort in der deutschen Tabelle. Uhren-Schlüssel gelten nur für Uhren (Unterkategorie «…Watches»; ohne Kategorie der Produktname), sonst würde «Case material» einer Handyhülle
// zum «Gehäusematerial», «Band width» eines Haarbands zur «Armbandbreite».
// ============================================================================================================
const norm=s=>String(s||'').toLowerCase().replace(/[-_]/g,' ').replace(/\s+/g,' ').trim();
function textZeilen(desc){
  return String(desc||'').replace(/<br\s*\/?\s*>/gi,'\n').replace(/<\/(p|li|div|tr|h[1-6])>/gi,'\n').replace(/<[^>]+>/g,' ')
    .replace(/&nbsp;/gi,' ').replace(/&amp;/gi,'&').replace(/&quot;/gi,'"').replace(/&#0?39;/g,"'")
    .split('\n').map(z=>z.replace(/[ \t ]+/g,' ').trim());
}
// «Schlüssel: Wert»-Paare der CJ-Beschreibung; «Schlüssel:» ohne Wert nimmt die nächste Zeile (Packliste steht oft so).
export function datenblattPaare(desc){
  const z=textZeilen(desc), out=[]; const KEY=/^([A-Za-z][A-Za-z0-9 \-\/()&']{1,48}?)\s*[:：]\s*(.*)$/;
  for(let i=0;i<z.length;i++){
    const m=z[i].match(KEY); if(!m) continue;
    const k=norm(m[1]); let v=m[2].trim();
    // 16.12.2026: zwischen «<b>Packing list:</b>» und «Camera*1» stehen bei CJ oft Leerzeilen (Zeilenumbruch im HTML) — die nächste NICHT leere Zeile zählt.
    if(!v){ let j=i+1; while(j<z.length && j<=i+3 && !z[j]) j++; if(j<z.length && z[j] && !KEY.test(z[j])){ v=z[j]; i=j; } }
    if(v) out.push([k,v]);
  }
  return out;
}
export function istUhr(d){
  // Nur die Unterkategorien zählen: «Jewelry & Watches > Fashion Jewelry > Bracelets» trägt «Watches» schon im Kopf und ist keine Uhr.
  // Der Produktname entscheidet NUR ohne Kategorie («Watch Winder Box» in «Home Storage» ist keine Uhr).
  const teile=String(d?.categoryName||'').split(/\s*[>\/]\s*/).filter(Boolean);
  if(teile.length>1) return /watch/i.test(teile.slice(1).join(' '));
  return !teile.length && /\bwatch(?:es)?\b/i.test(String(d?.productNameEn||''));
}
export function normMass(v){ return String(v).replace(/(\d)\s*(mm|cm|m|g|kg)\b/gi,(_,n,u)=>`${n} ${u.toLowerCase()}`); }

const UHR_MASS={ 'dial diameter':['Gehäusedurchmesser',15,70], 'case diameter':['Gehäusedurchmesser',15,70], 'case width':['Gehäusebreite',15,70],
  'strap width':['Armbandbreite',8,35], 'band width':['Armbandbreite',8,35], 'width of alloy strap (near the dial)':['Armbandbreite',8,35], 'strap length':['Armbandlänge',90,300], 'band length':['Armbandlänge',90,300],
  'dial thickness':['Dicke',3,30], 'case thickness':['Dicke',3,30] };   // 05.12.2026: «Dial thickness» + «Width of alloy strap (near the dial)» aus herrenuhr-executive-business-quarz (CJ-Text)
// Wert → Millimeter-Spanne; nur mit Einheit (ohne Einheit weiss niemand, ob mm oder cm gemeint ist).
function mmWerte(v){
  const w=[...einheiten(v).matchAll(/(\d+(?:[.,]\d+)?)\s*(mm|cm)\b/gi)].map(m=>Number(m[1].replace(',','.'))*(m[2].toLowerCase()==='cm'?10:1));
  return w;
}
const UHR_MAT={ 'case material':'Gehäusematerial', 'strap material':'Armbandmaterial', 'band material':'Armbandmaterial', 'buckle material':'Schliessenmaterial' };
const UHR_MAT_EXTRA={ 'genuine leather':'Leder', 'real leather':'Leder', steel:'Stahl', 'environmentally friendly alloy':'Metall-Legierung', 'eco friendly alloy':'Metall-Legierung' };
function uhrMat(v){
  const teile=String(v).split(/\s*(?:,|;|\/|&|\band\b)\s*/i).map(norm).filter(Boolean); if(!teile.length) return null;
  const de=teile.map(t=>UHR_MAT_EXTRA[t]||deMat(t)); if(de.some(x=>!x)) return null;
  return [...new Set(de)];
}
const UHR_GLAS={ 'mineral strengthened glass mirror':'Mineralglas (gehärtet)', 'mineral strengthened glass':'Mineralglas (gehärtet)', 'mineral glass':'Mineralglas', 'mineral glass mirror':'Mineralglas',
  'plexiglass mirror':'Acrylglas', 'plexiglass':'Acrylglas', 'acrylic mirror':'Acrylglas', 'acrylic':'Acrylglas', 'sapphire glass':'Saphirglas', 'sapphire crystal':'Saphirglas', 'sapphire mirror':'Saphirglas',
  'tempered glass mirror':'Gehärtetes Glas', 'tempered glass':'Gehärtetes Glas', 'hardened glass':'Gehärtetes Glas' };
function uhrwerk(v){
  const s=norm(v);
  if(/quartz/.test(s) && !/automatic|mechanical|self winding/.test(s)) return 'Quarz';
  if(/^(?:automatic|self winding)(?: mechanical)?(?: movement)?$/.test(s)) return 'Automatik';
  if(/^mechanical(?: movement)?$/.test(s)) return 'Mechanisch';
  if(/^electronic(?: movement)?$/.test(s)) return 'Elektronisch';
  return null;
}
const UHR_ANZEIGE={ pointer:'Analog (Zeiger)', analog:'Analog', analogue:'Analog', digital:'Digital', 'pointer + digital':'Analog + Digital', 'analog + digital':'Analog + Digital', 'dual display':'Analog + Digital' };
const UHR_FUER={ men:'Herren', male:'Herren', man:'Herren', women:'Damen', female:'Damen', woman:'Damen', general:'Unisex', unisex:'Unisex', 'general men and women':'Unisex', 'men and women':'Unisex' };
const UHR_FORM={ round:'rund', square:'quadratisch', rectangle:'rechteckig', rectangular:'rechteckig', oval:'oval', tonneau:'Tonneau' };
// «30M» / «30 meters» / «3 ATM» → Tiefe in Metern. Bis 30 m heisst das nach üblicher Deutung (3 bar, ISO 22810) Spritzwasser, nicht Schwimmen.
export function wasserTiefe(v){
  const s=norm(v); let m=s.match(/^(\d{1,3})\s*(?:m|meters?|metres?)(?: waterproof| deep)?$/), n=m?Number(m[1]):null;
  if(n==null){ m=s.match(/^(\d{1,2})\s*atm$/); if(m) n=Number(m[1])*10; }
  if(n==null||n<=0||n>300) return null;
  return n<=30 ? `${n} m (nur spritzwassergeschützt, nicht zum Schwimmen)` : `${n} m (Herstellerangabe)`;
}
const PACK_DE={ watch:'Uhr', 'quartz watch':'Quarzuhr', 'mechanical watch':'Mechanische Uhr', 'automatic watch':'Automatikuhr', 'smart watch':'Smartwatch', smartwatch:'Smartwatch',
  wristwatch:'Armbanduhr', 'wrist watch':'Armbanduhr', bracelet:'Armband', necklace:'Halskette', ring:'Ring', 'watch box':'Uhrenbox', 'gift box':'Geschenkbox', box:'Box',
  'watch strap':'Uhrenarmband', strap:'Armband', 'instruction manual':'Anleitung', 'operation manual':'Anleitung', 'user manual':'Anleitung', manual:'Anleitung',
  'charging cable':'Ladekabel', 'usb cable':'USB-Kabel', charger:'Ladegerät',
  // 16.12.2026 (Elektronik, Betreiber «spezifikationen zu wenig bei elektronik»): Gegenstände aus echten CJ-Packlisten von Drohnen, Kameras, Audio, Ladegeräten.
  'aerial drone':'Drohne', drone:'Drohne', quadcopter:'Drohne', uav:'Drohne', aircraft:'Drohne', 'remote control':'Fernbedienung', remote:'Fernbedienung',
  'remote controller':'Fernbedienung', screwdriver:'Schraubendreher', 'storage bag':'Aufbewahrungstasche', 'storage box':'Aufbewahrungsbox', 'data cable':'Datenkabel',
  'usb charging cable':'USB-Ladekabel', 'type-c cable':'USB-C-Kabel', 'type c cable':'USB-C-Kabel', 'power adapter':'Netzteil', 'charging case':'Ladecase',
  'charging box':'Ladecase', 'charging compartment':'Ladecase', earphones:'Ohrhörer', earphone:'Ohrhörer', earbuds:'Ohrhörer', headphones:'Kopfhörer', headset:'Headset',
  speaker:'Lautsprecher', projector:'Projektor', camera:'Kamera', 'action camera':'Action-Kamera', 'waterproof case':'wasserdichtes Gehäuse', 'waterproof shell':'wasserdichtes Gehäuse',
  bracket:'Halterung', tripod:'Stativ', 'lens cloth':'Reinigungstuch', 'cleaning cloth':'Reinigungstuch', lanyard:'Trageband', 'power bank':'Powerbank', powerbank:'Powerbank',
  'wireless charger':'kabelloses Ladegerät', mouse:'Maus', keyboard:'Tastatur', 'usb receiver':'USB-Empfänger', receiver:'Empfänger', gamepad:'Controller', controller:'Controller',
  'smart bracelet':'Fitnessarmband', 'mp3 player':'MP3-Player', 'vr glasses':'VR-Brille', 'color box':'Verpackungsbox', 'packing box':'Verpackungsbox',
  'lithium battery':'Lithium-Akku', 'rechargeable battery':'Akku' };
// Nur im Drohnen-Zusammenhang eindeutig («battery» einer Fernbedienung kann eine AAA-Batterie sein, «fan blade» gehört sonst zu einem Ventilator).
const PACK_DROHNE={ battery:'Akku', batteries:'Akku', 'drone battery':'Akku', propeller:'Ersatzpropeller', propellers:'Ersatzpropeller', 'spare propeller':'Ersatzpropeller',
  'spare propellers':'Ersatzpropeller', 'fan blade':'Ersatzpropeller', 'spare fan blade':'Ersatzpropeller', 'spare fan blades':'Ersatzpropeller', 'spare blades':'Ersatzpropeller', blade:'Ersatzpropeller', blades:'Ersatzpropeller' };
// «Watch*1», «Quartz watch x1», «1X Quartz watch», «1* Bracelet / 1* Necklace» → «1 × Uhr». Ein unbekanntes Wort → KEINE Zeile (nie die halbe Packliste).
export function lieferumfang(desc, ctx={}){
  const drohne=!!ctx.drohne;
  for(const [k,v] of datenblattPaare(desc)){
    if(!/^(?:packing list|packaging list|package list|package contents?|package includes?|packing includes?|packing contents?)$/.test(k)) continue;
    let teile=v.split(/\s*(?:[,;+\/]|\band\b)\s*/i).filter(Boolean);
    // 16.12.2026: CJ schreibt Packlisten auch ohne Trennzeichen («Remote control * 1 storage bag * 1 screwdriver * 1 …», M22-Drohne).
    // Nur wenn die GANZE Zeile aus «Name * Zahl»-Paaren besteht, wird sie zerlegt — sonst bleibt es bei der alten Regel (keine Zeile).
    if(teile.length===1 && /^(?:\s*[A-Za-z][A-Za-z \-]*?\s*[*x×]\s*\d{1,2}\s*(?:pcs?|pieces?)?\s*){2,}$/i.test(teile[0]))
      teile=[...teile[0].matchAll(/([A-Za-z][A-Za-z \-]*?)\s*[*x×]\s*(\d{1,2})\s*(?:pcs?|pieces?)?(?=\s|$)/gi)].map(m=>`${m[1].trim()}*${m[2]}`);
    // 16.12.2026: Steht vor der Packliste eine zweite, ungezählte Inhaltszeile («Package Contents: Camera, accessories, packaging» der Action-Kamera),
    // gab die Funktion beim ersten Treffer auf. Jetzt: jede Inhaltszeile einzeln prüfen, die erste vollständig lesbare gilt (eine unlesbare bleibt verworfen).
    const zeile=(()=>{
      if(!teile.length||teile.length>8) return null;
      const out=[];
      for(const t of teile){
        let n, nom, m=t.match(/^(\d{1,2})\s*[*x×]\s*(.+)$/i);
        if(m){ n=Number(m[1]); nom=m[2]; }
        else { m=t.match(/^(.+?)\s*[*x×]\s*(\d{1,2})\s*(?:pcs?|pieces?|stk\.?)?$/i); if(!m) return null; nom=m[1]; n=Number(m[2]); }
        const key=norm(nom), de=PACK_DE[key] || (drohne ? PACK_DROHNE[key] : null); if(!de||n<1) return null;
        out.push(`${n} × ${de}`);
      }
      // Drohnen: eine Packliste ohne die Drohne selbst (M22: nur Fernbedienung, Akku, Propeller …) liesse glauben, es komme keine Drohne;
      // und wenn die Varianten die Akku-Zahl ändern («dual-electric», «two batteries»), stimmt «1 × Akku» nur für eine Variante → keine Zeile.
      if(drohne && !out.some(x=>/× Drohne$/.test(x))) return null;
      if(drohne && ctx.akkuVariiert && out.some(x=>/× (?:Akku|Lithium-Akku)$/.test(x))) return null;
      return ['Lieferumfang', out.join(', ')];
    })();
    if(zeile) return zeile;
  }
  return null;
}
// Uhren-Zeilen aus dem Datenblatt der CJ-Beschreibung, in Tabellenreihenfolge. mats = Material-Wörter der allgemeinen Zeile (für den Titelabgleich).
export function uhrZeilen(desc, titel, mats=[]){
  const rows=[], seen=new Set(); const add=(k,v)=>{ if(v && !seen.has(k)){ seen.add(k); rows.push([k,v]); } };
  const matRows=[], allMats=[...mats];
  for(const [k,v] of datenblattPaare(desc)){
    if(k in UHR_MASS){
      const [de,lo,hi]=UHR_MASS[k]; let val=einheiten(v).replace(/\s*\*\s*/g,' × ').replace(/\s+/g,' ').trim();
      const mm=mmWerte(val);
      if(!/\d/.test(val)||!nurMass(val)||/[一-鿿]/.test(val)||!mm.length||mm.some(x=>x<lo||x>hi)) continue;   // Einheit Pflicht, Spanne plausibel (Tippfehler wie «460mm» fallen weg)
      add(de,normMass(val));
    } else if(k in UHR_MAT){
      const p=uhrMat(v); if(p){ matRows.push([UHR_MAT[k],p.join(', ')]); allMats.push(...p); }
    } else if(k==='mirror material'||k==='glass material'||k==='mirror'){ add('Uhrglas',UHR_GLAS[norm(v)]);
    } else if(k==='movement type'||k==='watch movement'||k==='movement'||k==='caliber'){ add('Uhrwerk',uhrwerk(v));
    } else if(k==='display type'){ add('Anzeige',UHR_ANZEIGE[norm(v)]);
    } else if(k==='dial shape'){ add('Zifferblattform',UHR_FORM[norm(v)]);
    } else if(k==='applicable people'||k==='applicable gender'){ add('Für',UHR_FUER[norm(v)]);   // «general» = Unisex; nur bei Uhren — bei Tierbedarf wäre «Für: Unisex» Unsinn
    } else if(k==='waterproof performance'||k==='waterproof depth'||k==='water resistance depth'||k==='waterproof level'){ add('Wasserdichtigkeit',wasserTiefe(v));
    }
  }
  // Ein Titel, der ein Material nennt, das keine der Zeilen kennt, schlägt jede Material-Zeile (wie bei der allgemeinen Material-Zeile).
  // Deutsche Uhrentitel sind Komposita («Edelstahlarmband», «Holzuhr»): die Wortgrenze von materialWiderspruch sähe «Edelstahl» darin nicht.
  const titelGetrennt=String(titel||'').replace(/(Edelstahl|Leder|Silikon|Holz|Nylon|Gummi|Keramik|Kunststoff|Titan|Metall|Stahl)(?=[a-zäöü]{3,})/gi,'$1 ');
  if(!materialWiderspruch(titelGetrennt, allMats)) for(const [k,v] of matRows) add(k,v);
  const ORDER=['Gehäusedurchmesser','Gehäusebreite','Dicke','Armbandbreite','Armbandlänge','Gehäusematerial','Armbandmaterial','Schliessenmaterial','Uhrglas','Uhrwerk','Anzeige','Zifferblattform','Wasserdichtigkeit','Für'];
  return rows.sort((a,b)=>ORDER.indexOf(a[0])-ORDER.indexOf(b[0]));
}
// ============================================================================================================
// 16.12.2026 — Elektronik-Datenblatt (Betreiber «spezifikationen zu wenig bei elektronik»).
// GEMESSEN (automation/elektronik_specs_1612.py): 5'718 aktive Elektronik-Produkte, nur 2'198 mit Faktenblock, Median 3 Zeilen
// (Material, Gewicht, «Stromversorgung: Batterie/Akku»). URSACHE: extractSpecs kennt 20 Schlüssel, nimmt nur Schlüssel ohne Klammer/Komma
// («Remote control distance (no interference, no obstruction): 1000 meters» fiel durch) und nur Werte, deren Wörter Einheiten sind
// («about 120 minutes», «folded 12.8*10*5.5cm», «21 days or more»); Akku, Flugzeit, Reichweite, Bluetooth, Auflösung, Schutzklasse,
// Anschluss hatten gar keinen Schlüssel. Regeln wie überall: NUR belegte Werte aus der CJ-Beschreibung, je Feld eine Pflicht-Einheit und eine
// Plausibilitätsspanne, unbekannte Wörter → Zeile weg (fail-closed). Reichweite/Flugzeit/Flughöhe tragen «Herstellerangabe» (kein Werbeversprechen).
// ============================================================================================================
// 16.12.2026: CJ-Packlisten nennen manchmal nur das Zubehör («Bracket * 1» beim «Regenschirm mit Handy-Halterung», dessen Farbvarianten
// «umbrella+clip holder» heissen). Mindestens EIN Gegenstand der Liste muss im Kopf des Titels stehen (vor «mit/für/und/–/,/(»), sonst keine Zeile.
// Ohne Titel (Aufruf ohne Kontext) bleibt die Zeile. Teilwort ab 4 Buchstaben zählt («Fitnessarmband» ↔ «Fitness-Smart-Armband»).
export function packPasst(wert, titel){
  const t=String(titel||'').toLowerCase(); if(!t.trim()) return true;
  const kopf=t.split(/\s+(?:mit|für|und|inkl\.?|aus|in)\s+|\s+[–-]\s+|[,(·|:]/)[0];
  return String(wert).split(/\s*,\s*/).some(x=>{ const w=x.replace(/^\d+ × /,'').toLowerCase();
    if(kopf.includes(w)) return true;
    for(let i=1;i<=w.length-4;i++) if(kopf.includes(w.slice(i))) return true;
    return false; });
}
export function istDrohne(d, titel=''){
  return /drone|quadcopter|\buav\b|rc helicopter|aircraft/i.test(String(d?.categoryName||'')+' '+String(d?.productNameEn||'')) || /drohne|quadrocopter|quadcopter/i.test(String(titel||''));
}
// Schlüssel (klein, ohne Klammer) → [Etikett, Art]. Art bestimmt Pflicht-Einheit und Normalisierung.
const EL_KEYS={
  'battery':['Akku','akku'], 'battery capacity':['Akku','akku'], 'battery specification':['Akku','akku'], 'battery specifications':['Akku','akku'], 'built-in battery':['Akku','akku'],
  'drone battery':['Akku','akku'], 'aircraft battery':['Akku','akku'], 'body battery':['Akku','akku'], 'lithium battery capacity':['Akku','akku'], 'battery voltage':['Akku','akku'],
  'remote control battery':['Akku Fernbedienung','akku'], 'remote controller battery':['Akku Fernbedienung','akku'],
  'capacity':['Kapazität','kap'], 'rated capacity':['Kapazität','kap'], 'battery type':['Akkutyp','akkutyp'],
  'charging time':['Ladezeit','zeit'], 'charge time':['Ladezeit','zeit'], 'full charge time':['Ladezeit','zeit'], 'charging duration':['Ladezeit','zeit'],
  'flight time':['Flugzeit','zeit'], 'flying time':['Flugzeit','zeit'], 'flight duration':['Flugzeit','zeit'], 'single flight time':['Flugzeit','zeit'],
  'remote control time':['Flugzeit','zeit-drohne'], 'endurance':['Laufzeit','zeit'], 'battery life':['Laufzeit','zeit'], 'usage time':['Laufzeit','zeit'], 'use time':['Laufzeit','zeit'],
  'working time':['Laufzeit','zeit'], 'work time':['Laufzeit','zeit'], 'continuous working time':['Laufzeit','zeit'], 'battery endurance':['Laufzeit','zeit'],
  'playback time':['Wiedergabezeit','zeit'], 'play time':['Wiedergabezeit','zeit'], 'playing time':['Wiedergabezeit','zeit'], 'music time':['Wiedergabezeit','zeit'], 'music playback time':['Wiedergabezeit','zeit'],
  'talk time':['Gesprächszeit','zeit'], 'call time':['Gesprächszeit','zeit'], 'standby time':['Standby-Zeit','zeit'], 'standby':['Standby-Zeit','zeit'],
  'remote control distance':['Reichweite','weite'], 'control distance':['Reichweite','weite'], 'remote distance':['Reichweite','weite'], 'transmission distance':['Reichweite','weite'],
  'transmission range':['Reichweite','weite'], 'wireless distance':['Reichweite','weite'], 'bluetooth distance':['Reichweite','weite'], 'effective distance':['Reichweite','weite'],
  'remote control range':['Reichweite','weite'], 'image transmission distance':['Bildübertragung','weite'],
  'remote control altitude':['Flughöhe','hoehe'], 'flight altitude':['Flughöhe','hoehe'], 'flight height':['Flughöhe','hoehe'], 'flying height':['Flughöhe','hoehe'],
  'bluetooth version':['Bluetooth','bt'], 'bluetooth':['Bluetooth','bt'], 'bt version':['Bluetooth','bt'], 'version':['Bluetooth','bt-nur-version'],
  'wifi':['WLAN','wifi'], 'wi-fi':['WLAN','wifi'], 'wifi frequency':['WLAN','wifi'],
  'resolution':['Auflösung','aufl'], 'display resolution':['Auflösung','aufl'], 'screen resolution':['Auflösung','aufl'], 'physical resolution':['Native Auflösung','aufl'],
  'original resolution':['Native Auflösung','aufl'], 'native resolution':['Native Auflösung','aufl'], 'standard resolution':['Native Auflösung','aufl'],
  'supported resolution':['Unterstützte Auflösung','aufl'], 'maximum supported resolution':['Unterstützte Auflösung','aufl'], 'max resolution':['Unterstützte Auflösung','aufl'],
  'video resolution':['Video-Auflösung','aufl'], 'camera resolution':['Kamera-Auflösung','aufl'], 'camera pixels':['Kamera-Auflösung','aufl'], 'pixels':['Kamera-Auflösung','aufl'],
  'pixel':['Kamera-Auflösung','aufl'], 'photo resolution':['Foto-Auflösung','aufl'], 'camera':['Kamera-Auflösung','aufl'],
  'power':['Leistung','watt'], 'rated power':['Leistung','watt'], 'output power':['Leistung','watt'], 'max power':['Leistung','watt'], 'maximum power':['Leistung','watt'],
  'power consumption':['Leistungsaufnahme','watt'], 'speaker power':['Leistung','watt'], 'horn power':['Leistung','watt'], 'wattage':['Leistung','watt'],
  'input':['Eingang','elek'], 'input voltage':['Eingang','elek'], 'charging input':['Eingang','elek'], 'rated input':['Eingang','elek'],
  'output':['Ausgang','elek'], 'output voltage':['Ausgang','elek'], 'rated output':['Ausgang','elek'], 'voltage':['Spannung','elek'], 'rated voltage':['Spannung','elek'],
  'working voltage':['Spannung','elek'], 'operating voltage':['Spannung','elek'], 'charging voltage':['Ladespannung','elek'],
  'waterproof grade':['Schutzklasse','ip'], 'waterproof level':['Schutzklasse','ip'], 'waterproof rating':['Schutzklasse','ip'], 'protection level':['Schutzklasse','ip'],
  'protection grade':['Schutzklasse','ip'], 'ip rating':['Schutzklasse','ip'], 'ip grade':['Schutzklasse','ip'], 'ip level':['Schutzklasse','ip'], 'waterproof':['Schutzklasse','ip-nur-code'],
  'charging interface':['Anschluss','port'], 'charging port':['Anschluss','port'], 'interface':['Anschluss','port'], 'interface type':['Anschluss','port'], 'port':['Anschluss','port'],
  'charging method':['Laden','port'], 'charging mode':['Laden','port'], 'connection':['Verbindung','port'], 'connection method':['Verbindung','port'], 'connection type':['Verbindung','port'],
  'screen size':['Bildschirmgrösse','zoll'], 'display size':['Bildschirmgrösse','zoll'], 'lcd screen size':['Bildschirmgrösse','zoll'],
  'projection size':['Projektionsgrösse','zoll'], 'projection screen size':['Projektionsgrösse','zoll'], 'projection screen':['Projektionsgrösse','zoll'],
  'light source life':['Lampen-Lebensdauer','stunden'], 'lamp life':['Lampen-Lebensdauer','stunden'], 'led life':['Lampen-Lebensdauer','stunden'],
  'brightness':['Helligkeit','lumen'], 'luminous flux':['Helligkeit','lumen'], 'projection system':['Projektionstechnik','projtech'], 'display technology':['Projektionstechnik','projtech'],
  'speaker unit':['Treibergrösse','mm'], 'horn size':['Treibergrösse','mm'], 'driver unit':['Treibergrösse','mm'], 'speaker size':['Treibergrösse','mm'], 'horn diameter':['Treibergrösse','mm'],
  'frequency response':['Frequenzbereich','hz'], 'memory card':['Speicherkarte','karte'], 'tf card':['Speicherkarte','karte'], 'support memory card':['Speicherkarte','karte'], 'expansion card':['Speicherkarte','karte'],
  'storage capacity':['Speicher','speicher'], 'memory':['Speicher','speicher'], 'storage':['Speicher','speicher'],
  'product dimensions':['Masse','masse'], 'product size':['Masse','masse'], 'dimensions':['Masse','masse'], 'size':['Masse','masse'], 'body size':['Masse','masse'], 'item size':['Masse','masse'],
  'unfolded size':['Masse (aufgeklappt)','masse'], 'folded size':['Masse (gefaltet)','masse'], 'expanded size':['Masse (aufgeklappt)','masse'],
};
// Schlüssel: «Wort (Klammer): Wert» — Komma in der Klammer erlaubt (datenblattPaare lässt solche Zeilen fallen).
export function elektroPaare(desc){
  const out=[]; const z=textZeilen(desc);
  for(let i=0;i<z.length;i++){
    const m=z[i].replace(/^\d{1,2}[.)]\s*/,'').match(/^([A-Za-z][A-Za-z0-9 \-\/&'.]{0,40}?)\s*(?:[（(]([^)）]{1,70})[)）])?\s*[:：]\s*(.*)$/);
    if(!m) continue;
    let v=m[3].trim(); if(!v){ let j=i+1; while(j<z.length && j<=i+3 && !z[j]) j++; if(j<z.length && z[j] && !/[:：]/.test(z[j])){ v=z[j]; i=j; } }
    if(v) out.push([norm(m[1]).replace(/\.$/,''), (m[2]||'').toLowerCase().trim(), v]);
  }
  return out;
}
const EL_WORT_OK=/^(?:cm|mm|m|km|g|kg|ml|l|w|v|a|ma|mah|ah|wh|kwh|h|min|s|zoll|ca|hz|khz|ghz|db|lm|gb|mb|tb|tage|bis|zu|oder|mehr|und|dc|ac|max|je|nach|variante)$/i;
export function elWert(v){
  let s=String(v).replace(/&nbsp;/gi,' ').replace(/\s+/g,' ').trim();
  s=s.replace(/\bmilliamp(?:ere)?s?\s*hours?\b/gi,'mAh').replace(/\bdays?\b/gi,'Tage').replace(/\bor more\b/gi,'oder mehr').replace(/\bor above\b/gi,'oder mehr')
     .replace(/\bup to\b/gi,'bis zu').replace(/\blumens?\b/gi,'lm').replace(/\bmins?\b/gi,'minutes').replace(/\bhrs?\b/gi,'hours').replace(/\bmeter\b/gi,'meters');
  s=s.replace(/\(\s*(m|cm|mm|km|h|min|s|w|v)\s*\)/gi,'$1');   // «12 (m)» → «12 m»
  s=einheiten(s);
  s=s.replace(/(\d)\s*(?=(?:mAh|Wh|kWh|mA|V|W|A|h|Min\.|km|m|cm|mm|Zoll|Tage|GHz|kHz|Hz|lm|dB|kg|g|GB|MB|TB|s)\b)/gi,'$1 ')
     .replace(/\b(mah)\b/gi,'mAh').replace(/\b(wh)\b/gi,'Wh').replace(/\b(ghz)\b/gi,'GHz').replace(/\b(khz)\b/gi,'kHz').replace(/\b(hz)\b/gi,'Hz').replace(/(\d )v\b/g,'$1V').replace(/(\d )w\b/g,'$1W').replace(/(\d )a\b/g,'$1A')
     .replace(/(\d)\s*[-~]\s*(\d)/g,'$1–$2').replace(/\s*\*\s*/g,' × ').replace(/(?<=\d)\s*[x×]\s*(?=\d)/gi,' × ').replace(/\s+/g,' ').trim();
  return s;
}
function elOk(s){ const w=s.replace(/[\d.,:;()\[\]×*\/–\-~≤≥<>%°"'′″+±]/g,' ').split(/\s+/).filter(x=>x.length>=1&&!/^\d/.test(x)); return w.every(x=>EL_WORT_OK.test(x.replace(/\.$/,''))); }
const zahlen=s=>[...String(s).matchAll(/(\d+(?:\.\d+)?)/g)].map(m=>Number(m[1]));
function zeitWert(v){
  const s=elWert(v).replace(/^0\s*–\s*(?=\d)/,'bis ');   // «0-4 hours» = bis 4 h (eine Spanne ab 0 liest sich wie ein Fehler)
  if(!/\b(?:h|Min\.|Tage|s)(?=\s|$|[,;)])/.test(s)||!elOk(s)) return null;
  return s;
}
const AKKUTYP={ 'lithium battery':'Lithium-Akku', 'lithium-ion battery':'Lithium-Ionen-Akku', 'lithium ion battery':'Lithium-Ionen-Akku', 'li-ion':'Lithium-Ionen-Akku', 'li-ion battery':'Lithium-Ionen-Akku',
  'polymer lithium battery':'Lithium-Polymer-Akku', 'lithium polymer battery':'Lithium-Polymer-Akku', 'li-polymer':'Lithium-Polymer-Akku', 'lipo':'Lithium-Polymer-Akku', 'polymer battery':'Lithium-Polymer-Akku',
  'ni-mh':'NiMH-Akku', 'aaa battery':'AAA-Batterien', 'aa battery':'AA-Batterien', 'button battery':'Knopfzelle', 'built-in lithium battery':'eingebauter Lithium-Akku', '18650':'18650-Akku', '18650 lithium battery':'18650-Akku' };
const PORT={ 'type-c':'USB-C', 'type c':'USB-C', 'typec':'USB-C', 'usb-c':'USB-C', 'usb c':'USB-C', 'usb type-c':'USB-C', 'usb type c':'USB-C', 'micro usb':'Micro-USB', 'micro-usb':'Micro-USB',
  'android':'Micro-USB', 'usb':'USB', 'usb charging':'USB', 'usb charge':'USB', 'lightning':'Lightning', '3.5mm':'3,5-mm-Klinke', '3.5 mm':'3,5-mm-Klinke', 'aux':'3,5-mm-Klinke', 'wireless charging':'kabelloses Laden',
  'magnetic charging':'magnetisches Laden', 'magnetic':'magnetisch', 'bluetooth':'Bluetooth', 'wired':'Kabel', 'wireless':'kabellos', '2.4g':'2,4-GHz-Funk', '2.4ghz':'2,4-GHz-Funk', '2.4g wireless':'2,4-GHz-Funk',
  'hdmi':'HDMI', 'tf card':'TF-Karte', 'dc':'DC-Buchse', 'solar':'Solar', 'solar charging':'Solar' };
const PROJTECH={ 'lcd':'LCD', 'lcd + led':'LCD + LED', 'lcd+led':'LCD + LED', 'led':'LED', 'dlp':'DLP', 'lcos':'LCoS', 'led+lcd':'LCD + LED' };
function auflWert(v){
  const teile=String(v).split(/\s*[,;\/]\s*|\s+(?:and|or)\s+/i).filter(Boolean), out=[];
  for(const t0 of teile){
    const t=t0.trim().replace(/^(?:about|approx\.?|max\.?|up to)\s*/i,'');
    let m;
    if((m=t.match(/^(\d{3,4})\s*[x×*]\s*(\d{3,4})(?:\s*(?:p|pixels?))?$/i))) out.push(`${m[1]} × ${m[2]}`);
    else if((m=t.match(/^(\d{3,4})\s*p$/i))) out.push(`${m[1]}p`);
    else if((m=t.match(/^(\d{1,2})\s*k(?:\s*(?:hd|uhd))?$/i))&&[2,4,5,6,8].includes(Number(m[1]))) out.push(`${m[1]}K`);
    else if((m=t.match(/^(\d{1,3}(?:\.\d)?)\s*(?:mp|megapixels?|million pixels?|w pixels?)$/i))) out.push(/w pixel/i.test(t)?`${Number(m[1])/100} MP`:`${m[1]} MP`);
    else if(/^(?:full\s*hd|fhd)$/i.test(t)) out.push('Full HD');
    else return null;
  }
  return out.length ? [...new Set(out)].join(', ') : null;
}
function teileDict(v, dict){
  const teile=String(v).toLowerCase().replace(/&nbsp;/g,' ').split(/\s*(?:,|;|\/|\+|&|\band\b|\bor\b)\s*/).map(x=>x.trim().replace(/\s*(?:interface|port|charging port)$/,'').trim()).filter(Boolean);
  if(!teile.length) return null;
  const de=teile.map(t=>dict[t]); if(de.some(x=>x==null)) return null;
  return [...new Set(de)].join(', ');
}
export function elektroZeilen(d, titel=''){
  const desc=d?.description, drohne=istDrohne(d,titel), uhr=istUhr(d);
  const rows=[], seen=new Set(); const add=(k,v)=>{ if(v&&!seen.has(k)){ seen.add(k); rows.push([k,v]); } };
  for(const [k,klammer,v0] of elektroPaare(desc)){
    const def=EL_KEYS[k]; if(!def) continue;
    let [label,art]=def; const v=String(v0).replace(/&nbsp;/gi,' ').trim();
    if(/[一-鿿]/.test(v)) continue;
    const s=elWert(v), z=zahlen(s);
    if(art==='akku'||art==='kap'){
      if(!/\b(?:mAh|Wh|V)\b/.test(s)||!elOk(s.replace(/\bLi(?:thium)?\b/gi,''))) continue;
      const mah=[...s.matchAll(/(\d+(?:\.\d+)?) mAh/g)].map(m=>Number(m[1]));
      if(mah.some(x=>x<20||x>60000)) continue;
      if(art==='kap'&&!mah.length&&!/\bWh\b/.test(s)) continue;          // «Capacity: 500 ml» eines Bechers ist keine Akkuzeile
      add(art==='kap'?'Akku-Kapazität':label, s.replace(/(\d) (V|W|A) (\d)/g,'$1 $2, $3'));
    } else if(art==='akkutyp'){ add(label, AKKUTYP[norm(v)]);
    } else if(art==='zeit'||art==='zeit-drohne'){
      if(art==='zeit-drohne'&&!drohne) continue;
      if(label==='Flugzeit'&&!drohne) continue;
      const t=zeitWert(v); if(!t) continue;
      if(label==='Ladezeit'&&!(z.length&&Math.max(...z)<=(/Min\./.test(t)?1440:48))) continue;
      add(label, label==='Flugzeit' ? `${t} (Herstellerangabe)` : t);
    } else if(art==='weite'){
      if(!/\b(?:m|km)\b/.test(s)||!elOk(s)) continue;
      const meter=z.map(x=>/\bkm\b/.test(s)?x*1000:x); if(!meter.length||meter.some(x=>x<=0||x>20000)) continue;
      add(label, `${s} (${/interfer|obstruct|obstacle|open|unobstructed|barrier/i.test(klammer)?'ohne Hindernisse, ':''}Herstellerangabe)`);
    } else if(art==='hoehe'){
      if(!drohne||!/\bm\b/.test(s)||!elOk(s.replace(/\(.*\)/,''))) continue;
      const h=zahlen(s.replace(/\(.*\)/,'')); if(!h.length||h.some(x=>x<=0||x>120)) continue;   // CH: über 120 m nicht erlaubt — keine solche Werbung
      add(label, `${s.replace(/\s*\(.*\)/,'')} (Herstellerangabe)`);
    } else if(art==='bt'||art==='bt-nur-version'){
      if(art==='bt-nur-version'&&!/bluetooth/i.test(k+v)) continue;
      const m=v.match(/^(?:bluetooth\s*)?v?\s*(\d\.\d)\s*(?:version)?$/i)||(k!=='version'?v.match(/^(?:bluetooth\s*)?(\d\.\d)\b/i):null); if(!m) continue;
      const n=Number(m[1]); if(n<1||n>6) continue;
      add('Bluetooth', m[1]);
    } else if(art==='wifi'){
      const w=String(v).toLowerCase().replace(/\s+/g,''); const ok={'2.4g':'2,4 GHz','2.4ghz':'2,4 GHz','5g':'5 GHz','5ghz':'5 GHz','2.4g/5g':'2,4 + 5 GHz','2.4g+5g':'2,4 + 5 GHz','2.4ghz/5ghz':'2,4 + 5 GHz','dualband':'2,4 + 5 GHz'}[w];
      add(label, ok);
    } else if(art==='aufl'){
      if(label==='Kamera-Auflösung'&&k==='camera'&&!/\d/.test(v)) continue;
      let lab=label;
      if(lab==='Auflösung'&&/projector|beamer|projektor/i.test(String(d?.categoryName||'')+' '+titel)) lab='Auflösung (laut Lieferant)';
      add(lab, auflWert(v));
    } else if(art==='watt'){
      if(!/\bW\b/.test(s)||!elOk(s)) continue; if(z.some(x=>x>5000)) continue; add(label, s);
    } else if(art==='elek'){
      const s2=s.replace(/\bType[- ]?C\b/gi,'').replace(/\bUSB\b/gi,'').trim();
      if(!/\b(?:V|A|W)\b/.test(s2)||!elOk(s2)) continue; add(label, s.replace(/\bType[- ]?C\b/gi,'USB-C'));
    } else if(art==='ip'||art==='ip-nur-code'){
      if(uhr) continue;
      const m=v.trim().match(/^(?:waterproof\s*)?(?:grade\s*|level\s*|rating\s*)?(IP[X\d]\d)(?:\s*(?:waterproof|level|grade|rating))?$/i); if(!m) continue;
      add('Schutzklasse', m[1].toUpperCase());
    } else if(art==='port'){ add(label, teileDict(v, PORT));
    } else if(art==='zoll'){ if(k==='lcd screen size'&&/projector|beamer|projektor/i.test(String(d?.categoryName||'')+' '+titel)) label='LCD-Panel';
      if(!/\bZoll\b/.test(s)||!elOk(s)) continue; if(z.some(x=>x<=0||x>400)) continue; add(label, s);
    } else if(art==='stunden'){ if(!/\bh\b/.test(s)||!elOk(s)) continue; add(label, s);
    } else if(art==='lumen'){ if(!/\blm\b/.test(s)||!elOk(s)) continue; add(label, s);
    } else if(art==='projtech'){ add(label, PROJTECH[norm(v).replace(/\s*\+\s*/,' + ')]||PROJTECH[norm(v).replace(/\s+/g,'')]);
    } else if(art==='mm'){ if(!/\b(?:mm|cm)\b/.test(s)||!elOk(s)) continue; add(label, s);
    } else if(art==='hz'){ if(!/\b(?:Hz|kHz)\b/.test(s)||!elOk(s)) continue; add(label, s);
    } else if(art==='karte'){
      const m=v.match(/^(?:supports?\s*)?(?:up to\s*|max\.?\s*|maximum\s*)?(\d{1,4})\s*G(?:B)?\b(?:\s*(?:tf|micro\s*sd|sd)?\s*(?:card)?)?\s*(?:\(not included\)|not included)?$/i); if(!m) continue;
      add(label, `max. ${m[1]} GB${/not included/i.test(v)?' (nicht enthalten)':''}`);
    } else if(art==='speicher'){
      const m=v.match(/^(\d{1,4})\s*(GB|G|MB|M|TB)$/i); if(!m) continue; add(label, `${m[1]} ${m[2].toUpperCase().replace(/^G$/,'GB').replace(/^M$/,'MB')}`);
    } else if(art==='masse'){
      let lab=label, w=v.trim();
      const fm=w.match(/^(folded|unfolded|expanded|folding|deployed)\s*(?:size|state)?\s*[:：]?\s*(.+)$/i);
      if(fm){ lab=/^(folded|folding)$/i.test(fm[1])?'Masse (gefaltet)':'Masse (aufgeklappt)'; w=fm[2]; }
      const sm=elWert(w); if(!/\b(?:cm|mm)\b/.test(sm)||!elOk(sm)||!/×/.test(sm)) continue;
      add(lab, sm);
    }
  }
  // Freitext (nummerierte «Features»-Sätze): nur zwei eindeutige Muster — Bluetooth-Version und EINE Akku-Kapazität im Satz mit «battery».
  const txt=textZeilen(desc).join('\n');
  if(!seen.has('Bluetooth')){
    const bt=[...new Set([...txt.matchAll(/\bbluetooth\s*(?:v|version\s*)?(\d\.\d)\b/gi)].map(m=>m[1]))];
    if(bt.length===1&&Number(bt[0])>=1&&Number(bt[0])<=6) add('Bluetooth', bt[0]);
  }
  if(!seen.has('Akku')&&!seen.has('Akku-Kapazität')){
    const alle=[...new Set([...txt.matchAll(/(\d{2,5})\s*mAh/gi)].map(m=>m[1]))];
    const satz=[...txt.matchAll(/[^.\n]*\b(\d{2,5})\s*mAh[^.\n]*/gi)].filter(m=>/batter/i.test(m[0])&&!/remote|controller|fernbed/i.test(m[0]));
    if(alle.length===1&&satz.length>=1&&Number(alle[0])>=20&&Number(alle[0])<=60000) add('Akku', `${alle[0]} mAh`);
  }
  return rows;
}
export const EL_REIHE=['Material','Masse','Masse (gefaltet)','Masse (aufgeklappt)','Gewicht','Bildschirmgrösse','LCD-Panel','Projektionsgrösse','Native Auflösung','Auflösung','Auflösung (laut Lieferant)',
  'Unterstützte Auflösung','Kamera-Auflösung','Video-Auflösung','Foto-Auflösung','Projektionstechnik','Helligkeit','Lampen-Lebensdauer','Treibergrösse','Frequenzbereich','Leistung','Leistungsaufnahme',
  'Akku','Akku-Kapazität','Akkutyp','Akku Fernbedienung','Ladezeit','Laufzeit','Flugzeit','Wiedergabezeit','Gesprächszeit','Standby-Zeit','Reichweite','Bildübertragung','Flughöhe',
  'Bluetooth','WLAN','Verbindung','Anschluss','Laden','Eingang','Ausgang','Spannung','Ladespannung','Schutzklasse','Speicherkarte','Speicher','Stromversorgung','Lieferumfang'];
export const UHR_WASSER_JA='spritzwassergeschützt im Alltag (kein Prüfwert angegeben)';
// 16.12.2026: Analoge Quarzuhr ohne Hinweis auf Akku-Technik? (gleiche Wörter wie AKKU_HINWEIS in automation/uhr_stromzeile.py)
const AKKU_HINWEIS=/\b(?:smart\w*|solar\w*|\w*aufladbar\w*|usb|lade\w*|lädt|aufladen|bluetooth|digital\w*|led|fitness\w*|schrittz\w*|herzfrequenz\w*|elektronisch\w*|kinetic|rechargeable|charging|electronic|step\w*|heart\s*rate)\b/i;
export function quarzBatterie(text, werk, zeilen=[]){
  if(zeilen.some(([k,v])=>k==='Anzeige'&&/digital/i.test(v))) return false;
  if(!(werk==='Quarz' || (!werk && /quarz|quartz/i.test(text)))) return false;
  return !AKKU_HINWEIS.test(text);
}
const UHR_REIHE=['Gehäusedurchmesser','Gehäusebreite','Dicke','Armbandbreite','Armbandlänge','Gehäusematerial','Armbandmaterial','Schliessenmaterial','Material','Uhrglas','Uhrwerk','Anzeige','Zifferblattform',
  'Wasserdichtigkeit','Wasserdicht','Gewicht','Masse','Stil','Für','Stromversorgung','Lieferumfang'];

export function specZeilen(d, titel, shopVarianten){
  const rows=[];
  const ersatz=steinErsatz(d?.productNameEn, titel, d?.description);
  let mats=[...new Set(liste(d?.materialNameEn).map(m=>ersatz && String(m).toLowerCase().trim()==='stone' ? ersatz : deMat(m)).filter(Boolean))];
  // «Leather» ist bei CJ ein Sammelwort und belegt allein nichts (30.12.2026, lib/leder.mjs): Tierart oder «leather» im Text → Leder, PU → PU-Leder, sonst keine Angabe.
  const txt=String(d?.productNameEn||'')+' '+String(d?.description||'');
  mats=lederListe(mats, txt+' '+[d?.productName].flat().filter(Boolean).join(' '));
  if(mats.length && !materialWiderspruch(titel, mats)) rows.push(['Material', mats.join(', ')]);
  const specs=extractSpecs(d?.description);
  const gw=gewichtText(d?.productWeight, alleCjVarianten(d?.variants, shopVarianten));
  if(gw && !specs.some(([k])=>k==='Gewicht') && gewichtBelegt(d)) rows.push(['Gewicht', gw]);
  for(const r of specs) rows.push(r);
  for(const r of textMerkmale(d?.description)) if(!rows.some(([k])=>k===r[0])) rows.push(r);
  // 27.11.2026: BATTERY ist bei CJ ein VERSANDmerkmal («enthält Batterie») — keine Stromzeile, wenn der Text das ausdrücklich
  // verneint oder eine Automatik-/mechanische Uhr vorliegt (harte Widersprüche). USB/Netz allein ist KEIN Widerspruch (eingebauter Akku).
  const stromTxt=`${titel||''} ${txt}`;
  const stromWiderspruch=/without batter|no batter|ohne (akku|batterie)|batter(y|ies) (is |are )?not included/i.test(stromTxt)
    || (/\b(uhr|watch)/i.test(stromTxt) && /\b(automatic|mechanical|automatik|mechanisch|self-winding)/i.test(stromTxt));
  if(liste(d?.productProEn).includes('BATTERY') && !stromWiderspruch && !rows.some(([k])=>k==='Stromversorgung')) rows.push(['Stromversorgung','Batterie/Akku']);
  // 16.12.2026: Elektronik-Datenblatt (alle Produkte; jede Zeile braucht ihre Einheit) — vor Packliste, siehe elektroZeilen.
  const el=elektroZeilen(d, titel);
  // Gleiche Sache unter zwei Etiketten («Akku-Kapazität: 400mAh» aus extractSpecs + «Akku: 400 mAh» aus dem Datenblatt) → nur die erste Zeile.
  const GRUPPE={ 'Akku':'akku', 'Akku-Kapazität':'akku', 'Masse':'masse', 'Masse (gefaltet)':'masse', 'Masse (aufgeklappt)':'masse', 'Leistung':'watt', 'Spannung':'volt', 'Eingang':'ein' };
  const gleich=(a,b)=>a===b || (GRUPPE[a] && GRUPPE[a]===GRUPPE[b] && !(GRUPPE[a]==='masse' && a!=='Masse' && b!=='Masse'));
  for(const r of el) if(!rows.some(([k])=>gleich(k,r[0]))) rows.push(r);
  // 05.12.2026: Packliste (alle Produkte) und Uhren-Datenblatt (nur Uhren) — fail-closed, siehe oben.
  const akkuVariiert=(d?.variants||[]).some(v=>/\b(?:dual|double|two|three|2|3)[- ]?(?:electric|power|batter|akku)|(?:dual|double|three|triple|multi)[- ](?:electric|power|batter)|\b\d\s*batter/i.test(String(v?.variantKey||'')+' '+String(v?.variantNameEn||'')));
  const pack=lieferumfang(d?.description, { drohne: istDrohne(d, titel), akkuVariiert });
  if(pack && !rows.some(([k])=>k===pack[0]) && packPasst(pack[1], titel)) rows.push(pack);
  if(el.length && !istUhr(d)){
    const rang=k=>{ const i=EL_REIHE.indexOf(k); return i<0 ? EL_REIHE.indexOf('Stromversorgung')-0.5 : i; };
    return rows.map((r,i)=>[r,i]).sort((a,b)=>rang(a[0][0])-rang(b[0][0])||a[1]-b[1]).map(x=>x[0]);
  }
  if(istUhr(d)){
    const uhr=uhrZeilen(d?.description, titel, mats);
    for(const r of uhr) if(!rows.some(([k])=>k===r[0])) rows.push(r);
    // Neben dem Gehäusematerial ist die allgemeine «Material»-Zeile doppelt (nur das Armband allein ersetzt sie nicht: «Metall» + «Armband: Holz»);
    // «Wasserdicht: ja» widerspräche einer Tiefe «nur Spritzwasser».
    let out=rows;
    if(uhr.some(([k])=>k==='Gehäusematerial')) out=out.filter(([k])=>k!=='Material');
    if(uhr.some(([k])=>k==='Wasserdichtigkeit')) out=out.filter(([k,v])=>!(k==='Wasserdicht'&&v==='ja'));
    // Sagt CJ im selben Datenblatt «Waterproof: No» UND «30M», steht der Widerspruch nicht in unserer Tabelle: keine positive Wasseraussage.
    if(out.some(([k,v])=>k==='Wasserdicht'&&v==='nein')) out=out.filter(([k])=>k!=='Wasserdichtigkeit');
    // 16.12.2026 (#114): «Waterproof: Yes» ohne Tiefe ist kein Prüfwert — bei Uhren heisst «wasserdicht» für Kundinnen «zum Schwimmen».
    // Dieselbe Formulierung schreibt der Bestandslauf automation/uhren_wasser_beleg.py (JA_BLOCK).
    out=out.map(([k,v])=>(k==='Wasserdicht'&&v==='ja') ? [k, UHR_WASSER_JA] : [k,v]);
    // 16.12.2026 (Landeseiten 17–32, automation/uhr_stromzeile.py = dieselbe Regel für den Bestand): «Batterie/Akku» bei einer
    // analogen Quarzuhr verspricht ein Ladekabel, das es nicht gibt → «Batterie»; Automatik/Mechanisch → keine Stromzeile.
    const werk=(out.find(([k])=>k==='Uhrwerk')||[])[1];
    if(out.some(([k,v])=>k==='Stromversorgung'&&v==='Batterie/Akku')){
      if(werk==='Automatik'||werk==='Mechanisch') out=out.filter(([k])=>k!=='Stromversorgung');
      else if(quarzBatterie(`${titel||''} ${txt}`, werk, out)) out=out.map(([k,v])=>k==='Stromversorgung'?[k,'Batterie']:[k,v]);
    }
    const MASSLABEL=new Set(['Dicke','Masse','Gehäusedurchmesser','Gehäusebreite','Armbandbreite','Armbandlänge']);
    const rang=k=>{ const i=UHR_REIHE.indexOf(k); return i<0 ? UHR_REIHE.indexOf('Masse')+0.5 : i; };
    return out.map(([k,v])=>[k, MASSLABEL.has(k)?normMass(v):v]).sort((a,b)=>rang(a[0])-rang(b[0]));
  }
  return rows;
}

// Zeilen [Schluessel, Wert] aus einem gespeicherten Block <div class="ls-produktdetails">…</div> (Shopify speichert <li> und <strong> mit Zeilenumbruechen).
export function blockZeilen(html){
  return [...String(html||'').matchAll(/<li>\s*<strong>([^<]*?)\s*<\/strong>\s*([^<]*?)\s*<\/li>/g)]
    .map(m=>[m[1].trim().replace(/:$/,'').trim(), m[2].replace(/&lt;/g,'<').replace(/&amp;/g,'&').trim()]);
}
// Darf ein vorhandener, von uns geschriebener Block durch den neuen ersetzt werden? Nur wenn nichts verloren geht:
// jede alte Zeile steht unveraendert (Leerzeichen/Gross-Klein egal) im neuen Block — ausser den zwei Zeilen, die der neue Block
// absichtlich verdraengt (allgemeines «Material» durch «Gehäusematerial», «Wasserdicht: ja» durch eine «Wasserdichtigkeit» in Metern) —
// UND der neue Block hat mindestens eine Zeile mehr. Alles andere bleibt unangetastet (kein Raten, kein stilles Ueberschreiben).
export function upgradeErlaubt(alt, neu){
  const nv=v=>String(v).toLowerCase().replace(/\s+/g,'');
  const neuKeys=new Set(neu.map(([k])=>k));
  for(const [k,v] of alt){
    const gleich=neu.find(([nk,nvv])=>nk===k && nv(nvv)===nv(v));
    if(gleich) continue;
    if(k==='Material' && neuKeys.has('Gehäusematerial')) continue;
    if(k==='Wasserdicht' && nv(v)==='ja' && neuKeys.has('Wasserdichtigkeit')) continue;
    if(k==='Wasserdicht' && nv(v)==='ja' && neu.some(([nk,nvv])=>nk==='Wasserdicht' && nvv===UHR_WASSER_JA)) continue;   // 16.12.: ehrliche Formulierung ersetzt «ja»
    return { ok:false, grund:`Zeile «${k}» würde sich ändern oder fehlen — nicht angefasst` };
  }
  const altKeys=new Set(alt.map(([k])=>k));
  if(!neu.some(([k])=>!altKeys.has(k))) return { ok:false, grund:'nichts Neues' };
  return { ok:true };
}

// HTML-Block fuer den Beschreibungstext — leer, wenn es nichts Belegtes gibt.
export function blockHtml(rows){
  if(!rows.length) return '';
  const li=rows.map(([k,v])=>`<li><strong>${k}:</strong> ${String(v).replace(/</g,'&lt;')}</li>`).join('');
  // <!--ls-feed-details-->: hält den PC-Enricher (prüft nur includes('ls-feed-details')) davon ab, einen zweiten Block anzuhängen (02.10.)
  return `<div class="ls-produktdetails"><!--ls-feed-details--><h4>Produktdetails</h4><ul>${li}</ul></div>`;
}
export function produktdetails(d, titel, shopVarianten){
  return blockHtml(specZeilen(d, titel, shopVarianten));
}
// Neuer Block fuer ein Produkt, das schon einen eigenen Block traegt: die neuen Zeilen, dahinter alle alten Zeilen, die der neue Block nicht kennt
// (z. B. «Farbe», «Versand» aus aelteren Schreibern) — ausser den zwei absichtlich verdraengten (siehe upgradeErlaubt). Gleicher Schluessel: der neue Wert gilt.
export function zusammenfuehren(alt, neu){
  const neuKeys=new Set(neu.map(([k])=>k));
  const ersetzt=(k,v)=>(k==='Material'&&neuKeys.has('Gehäusematerial'))||(k==='Wasserdicht'&&String(v).toLowerCase().replace(/\s+/g,'')==='ja'&&neuKeys.has('Wasserdichtigkeit'));
  return [...neu, ...alt.filter(([k,v])=>!neuKeys.has(k)&&!ersetzt(k,v))];
}
