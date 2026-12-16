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
    val=einheiten(val);
    if(!/\d/.test(val)) continue;
    if(!nurMass(val)) continue;      // 14.09.: «Regular style (50cm < length ≤ 65cm)», «US Size 5, US Size 6» — Englisch in der deutschen Tabelle
    if(/color|colour/i.test(key)) continue;
    if(/[一-鿿]/.test(val)) continue;      // chinesische Zeichen: nicht in die Tabelle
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
const MAT_ALIAS={'edelstahl':['edelstahl','titanstahl','stahl'],'kunststoff':['kunststoff','abs-kunststoff','pvc','pet','polypropylen','tpu','pu','pu-leder','eva-schaum','acryl','silikon'],'metall':['metall','metall-legierung','zinklegierung','eisen','aluminium','aluminium-legierung','edelstahl','kupfer','messing','titan','titanstahl'],'holz':['holz','bambus','kork'],'leder':['leder','pu-leder'],'stein':['stein','marmor','kristall'],'polyester':['polyester','oxford-gewebe','mesh-gewebe','fleece','mikrofaser']};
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
    if(!v && i+1<z.length && z[i+1] && !KEY.test(z[i+1])){ v=z[i+1]; i++; }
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
  'charging cable':'Ladekabel', 'usb cable':'USB-Kabel', charger:'Ladegerät' };
// «Watch*1», «Quartz watch x1», «1X Quartz watch», «1* Bracelet / 1* Necklace» → «1 × Uhr». Ein unbekanntes Wort → KEINE Zeile (nie die halbe Packliste).
export function lieferumfang(desc){
  for(const [k,v] of datenblattPaare(desc)){
    if(!/^(?:packing list|packaging list|package list|package contents?|package includes?|packing includes?|packing contents?)$/.test(k)) continue;
    const teile=v.split(/\s*(?:[,;+\/]|\band\b)\s*/i).filter(Boolean); if(!teile.length||teile.length>6) return null;
    const out=[];
    for(const t of teile){
      let n, nom, m=t.match(/^(\d{1,2})\s*[*x×]\s*(.+)$/i);
      if(m){ n=Number(m[1]); nom=m[2]; }
      else { m=t.match(/^(.+?)\s*[*x×]\s*(\d{1,2})\s*(?:pcs?|pieces?|stk\.?)?$/i); if(!m) return null; nom=m[1]; n=Number(m[2]); }
      const de=PACK_DE[norm(nom)]; if(!de||n<1) return null;
      out.push(`${n} × ${de}`);
    }
    return ['Lieferumfang', out.join(', ')];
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
  let mats=[...new Set(liste(d?.materialNameEn).map(deMat).filter(Boolean))];
  // «Leather» bei CJ ist fast immer PU: steht «PU» im Namen oder Text, heisst die Zeile PU-Leder (keine Echtleder-Behauptung).
  const txt=String(d?.productNameEn||'')+' '+String(d?.description||'');
  if(mats.includes('Leder') && /\bPU\b|\bfaux\b|synthetic leather|vegan leather/i.test(txt)) mats=[...new Set(mats.map(m=>m==='Leder'?'PU-Leder':m))];
  if(mats.length && !materialWiderspruch(titel, mats)) rows.push(['Material', mats.join(', ')]);
  const specs=extractSpecs(d?.description);
  const gw=gewichtText(d?.productWeight, alleCjVarianten(d?.variants, shopVarianten));
  if(gw && !specs.some(([k])=>k==='Gewicht')) rows.push(['Gewicht', gw]);
  for(const r of specs) rows.push(r);
  for(const r of textMerkmale(d?.description)) if(!rows.some(([k])=>k===r[0])) rows.push(r);
  // 27.11.2026: BATTERY ist bei CJ ein VERSANDmerkmal («enthält Batterie») — keine Stromzeile, wenn der Text das ausdrücklich
  // verneint oder eine Automatik-/mechanische Uhr vorliegt (harte Widersprüche). USB/Netz allein ist KEIN Widerspruch (eingebauter Akku).
  const stromTxt=`${titel||''} ${txt}`;
  const stromWiderspruch=/without batter|no batter|ohne (akku|batterie)|batter(y|ies) (is |are )?not included/i.test(stromTxt)
    || (/\b(uhr|watch)/i.test(stromTxt) && /\b(automatic|mechanical|automatik|mechanisch|self-winding)/i.test(stromTxt));
  if(liste(d?.productProEn).includes('BATTERY') && !stromWiderspruch && !rows.some(([k])=>k==='Stromversorgung')) rows.push(['Stromversorgung','Batterie/Akku']);
  // 05.12.2026: Packliste (alle Produkte) und Uhren-Datenblatt (nur Uhren) — fail-closed, siehe oben.
  const pack=lieferumfang(d?.description);
  if(pack && !rows.some(([k])=>k===pack[0])) rows.push(pack);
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
