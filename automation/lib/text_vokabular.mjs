// Fehluebersetzungen des Lieferanten -> verstaendliches Deutsch. Nur in Textknoten. Reihenfolge zaehlt.
const MODE=/mode|schuh|tasche|schmuck|wohnen|accessoire|baby|kinder/i;
export const REGELN=[
 [/\bLieferanten-Packliste\b/g,'Packliste'],[/\s?\((?:aus )?Terylene?\)/g,''],[/\bPolyester[ -–]*Terylene?\b/g,'Polyester'],[/\bTerylene?\b/g,'Polyester'],
 [/\bZertifikat(?:s|e)?[- ‑]?(?:fach|position)\b/g,'Ausweisfach'],[/\bZertifikat(?:s|e)?[- ‑]?(?:fächer|positionen)\b/g,'Ausweisfächer'],[/\bZertifikat(?:s|e)?[- ‑]?tasche(n?)\b/g,'Ausweistasche$1'],[/\bZertifikat(?:s|e)?[- ‑]?beutel\b/g,'Ausweisbeutel'],
 [/\bSandwich[- ‑]?Reissverschluss-?tasche(n?)\b/g,'Zwischentasche$1 mit Reissverschluss'],[/\bSandwich[- ‑]?Reissverschluss-?fach\b/g,'Zwischenfach mit Reissverschluss'],[/\bSandwich[- ‑]?Reissverschluss-?fächer\b/g,'Zwischenfächer mit Reissverschluss'],[/\bSandwich[- ‑]?Tasche(n?)\b/g,'Zwischentasche$1'],[/\bSandwich[- ‑]?[Ff]ach\b/g,'Zwischenfach'],
 [/\bAuto-?[Nn]aht\b/g,'Ziernaht'],[/\bAuto-?[Nn]ähte(n?)\b/g,'Ziernähte$1'],[/\bAuto-?[Nn]aht-/g,'Ziernaht-'],
 [/\b(?:Freischnitt|Freigrösse|Freie Grösse|Uniforme Grösse|Einheitliche Grösse|Gleichmässige Grösse|Durchschnittsgrösse)\b/g,'Einheitsgrösse'],
 ...[['[Hh]orizontal','Querformat','quer'],['[Vv]ertikal','Hochformat','hoch']].flatMap(([v,n,k])=>[
  [new RegExp('\\b([Ee])ine '+v+'e,? [Qq]uadratische Form\\b','g'),(m,a)=>(a==='E'?'Ein ':'ein ')+n],
  [new RegExp('\\b([Dd])ie '+v+'e,? [Qq]uadratische Form\\b','g'),(m,a)=>(a==='D'?'Das ':'das ')+n],
  [new RegExp('\\b([Ii]n |[Mm]it )einer '+v+'en,? [Qq]uadratischen Form\\b','g'),(m,a)=>/in /i.test(a)?a[0]+'m '+n:a+'einem '+n],
  [new RegExp('\\b(im|Im|dem|Dem|einem) '+v+'en,? [Qq]uadrat(?:[-‑](?:Form|Design|Stil|Format))?\\b','g'),'$1 '+n],
  [new RegExp('\\b(ein|Ein|das|Das) '+v+'es,? [Qq]uadrat(?:[-‑](?:Form|Design|Stil|Format))?\\b','g'),'$1 '+n],
  [new RegExp('^(\\s*)'+v+'(?:e|es)?,? [Qq]uadrat(?:ische)?(?:[-‑ ]Form)?(?= |$|\\.|,)(?! [A-ZÄÖÜ])','g'),'$1'+n],
  [new RegExp('(: ?)'+v+'(?:e|es)?,? [Qq]uadrat(?:ische?)?(?:[-‑ ]Form)?(?=$|\\.|,|;| \\()','g'),'$1'+n],
  [new RegExp('\\b'+v+'(?:e[nrsm]?)?,? [Qq]uadratisch(e[nrsm]?)?\\b','g'),(m,e,o,str)=>(o===0||/[.:!?|]\s*$/.test(str.slice(0,o))?k[0].toUpperCase()+k.slice(1):k)+'formatig'+(e||'')],
  [new RegExp('\\b'+v+'(?:e[nrsm]?)?,? [Qq]uadrat(?:[-‑](?:Form|Design|Stil|Format))?\\b','g'),n]]),
 [/\bFischma(?:u|h)l[- ‑]?[Ff]orm\b/g,'Peeptoe-Form'],[/\bFischmund[- ‑]?[Ff]orm\b/g,'Peeptoe-Form'],[/\boffene[nrs]? Fischma(?:u|h)l[-‑]Zehen/g,m=>m.replace(/Fischma(?:u|h)l[-‑]Zehen/,'Zehen')],[/\bFischma(?:u|h)l[-‑]/g,'Peeptoe-'],[/\bFischm(?:aul|ahl|und)\b/g,'Peeptoe'],
 [/\b(?:Zehen|Schuh)kopf\b/g,'Zehenbereich'],[/\bPatentleder\b/g,'Lackleder'],
 [/\baus (?:der )?erste[rn] Schicht (Rinds?leder|Kuhleder|Leder)\b/g,'aus $1 (oberste Lederschicht)'],[/\b(Rinds?leder|Kuhleder|Leder) (?:der|aus der|aus) erste[rn] Schicht\b/g,'$1 (oberste Lederschicht)'],
 [/\b(?:Elektro|Electro|Elektro-|Electro-)plat(?:tierungs?|ing|ting|ierungs?)[- ‑]?(?:Verfahren|verfahren|Technik|technik|Prozess|prozess|Technologie)\b/g,m=>/echnik$/.test(m)?'Beschichtungstechnik':/rozess$/.test(m)?'Beschichtungsprozess':/logie$/.test(m)?'Beschichtungstechnik':'Beschichtungsverfahren'],
 [/\b(?:Elektro|Electro)plat(?:tierung|ing|ting|ierung)-(?:Beschichtung|Finish)\b/g,'Metallbeschichtung'],[/\b(?:Elektro|Electro)plat(?:tierung|ing|ting|ierung)-Verarbeitungstechnik\b/g,'Beschichtungstechnik'],[/\b(?:Elektro|Electro)plat(?:tierung|ing|ting|ierung)\b/g,'Metallbeschichtung'],[/\b([Ee])le[kc]troplat(?:t)?iert(e[mnrs]?)?\b/g,(m,a,b)=>(a==='E'?'M':'m')+'etallbeschichtet'+(b||'')],
 [/\b(?:[Pp]opuläre?|[Bb]eliebte|[Tt]rendige|[Mm]odische) Elemente:/g,'Details:'],
 [/\b(?:Anwendbares |Geeignetes |Zutreffendes )?Geschlecht: ?(?:Neutral|Unisex)? ?\((?:für )?([^)]+)\)/g,'Für: $1'],[/\b(?:Anwendbares |Geeignetes |Zutreffendes )?Geschlecht: ?(?:Männlich|Männer|Herren)\b/g,'Für: Herren'],[/\b(?:Anwendbares |Geeignetes |Zutreffendes )?Geschlecht: ?(?:Weiblich|Frauen|Damen)\b/g,'Für: Damen'],[/\b(?:Anwendbares |Geeignetes |Zutreffendes )?Geschlecht: ?(?:Universal|Unisex|Neutral|Geschlechtsneutral)\b/g,(m,o,s,k)=>'Für: Damen und Herren'],[/\b(?:Anwendbares |Geeignetes )Geschlecht:/g,'Für:'],
 [/\bFarbe: ?(?:Solid Color|Solide Farbe|Reine Farbe|Feste Farbe)\b/g,'Farbe: einfarbig'],[/\bMuster: ?(?:Solid Color|Solide Farbe|Reine Farbe|Feste Farbe)\b/g,'Muster: einfarbig'],[/^(\s*)(?:Solid Color|Solide Farbe|Reine Farbe|Feste Farbe): ?einfarbig\b/gi,'$1Einfarbig'],[/^(\s*)(?:Solid Color|Solide Farbe|Reine Farbe|Feste Farbe)[- ](Design|Muster|Styling)\b/g,(m,a,b)=>a+'Einfarbiges '+b],[/^(\s*)(?:Solid Color|Solide Farbe|Reine Farbe|Feste Farbe)\b/g,'$1Einfarbig'],[/\bin (?:Solid Color|solider Farbe|reiner Farbe)\b/g,'in Uni'],
 [/\bSolidfarben(e[mnrs]?)\b/g,'Einfarbig$1'],[/\bsolidfarben(e[mnrs]?)\b/g,'einfarbig$1'],[/\bKasual(e[mnrs]?)\b/g,'Lässig$1'],[/\bDunkelkaki\b/g,'Dunkelkhaki'],[/\bAkryl/g,'Acryl'],[/\bOutift/g,'Outfit'],[/\bAbnetzungs/g,'Abnutzungs'],[/\bCubic Zirconia\b/g,'Zirkonia'],[/\bZirconia\b/g,'Zirkonia'],[/\bMoissanite\b/g,'Moissanit'],[/\bKisseninlet\b/g,'Kisseninlett'],[/\bEpoxyharz/g,'Epoxidharz'],[/\bJaquard/g,'Jacquard'],[/\bKamouflage/g,'Camouflage'],[/\bKorduroy/g,'Cord'],
 [/(: |^\s*)Sequins\b/g,'$1Pailletten'],[/(: |^\s*)Rivets\b/g,'$1Nieten'],[/(: |^\s*)Embroidery\b/g,'$1Stickerei'],[/(: |^\s*)Pleated hem\b/gi,'$1Plissierter Saum'],[/(: |^\s*)Pleated\b/g,'$1Plissee'],[/\b[Ss]leeveless[- ](?=Design|Oberteil|Top|Kleid|Shirt|Hemd)(Design|Oberteil|Top|Kleid|Shirt|Hemd)/g,(m,x,o,str)=>(/^\s*$/.test(str.slice(0,o))?'Ä':'ä')+'rmelloses '+x],[/^(\s*)[Ss]leeveless\b/g,'$1Ärmellos'],[/(: )[Ss]leeveless\b/g,'$1ärmellos'],[/(: |^\s*)Woven\b/g,'$1Gewebt'],[/(: |^\s*)Knitted\b/g,'$1Gestrickt'],[/(: |^\s*)Quilted\b/g,'$1Gesteppt'],[/(: |^\s*)Thickened\b/g,'$1Verdickt'],[/(: |^\s*)Seamless\b/g,'$1Nahtlos'],[/(: |^\s*)Colorful\b/g,'$1Bunt'],[/(: |^\s*)Lapel(?:-Kragen)?\b/g,'$1Reverskragen'],[/(: |^\s*)Moisturizing\b/g,'$1Feuchtigkeitspflege'],[/(: |^\s*)Exfoliation\b/g,'$1Peeling'],
 [/\bCross[- ‑][Bb]order[- ‑](?:Fashion[- ‑])?(?=Stil|Design|Look)/g,'Trend-'],[/\bCross[- ‑][Bb]order[- ‑]?/g,''],
];
export const NURMODE=[[/\bSpleissungen\b/g,'Nahtdetails'],[/\bSpleissung\b/g,'Patchwork-Verarbeitung'],[/\bSpleiss(?:technik|verarbeitung|verfahren)\b/g,m=>m.endsWith('verfahren')?'Patchwork-Verfahren':'Patchwork-Verarbeitung'],[/\bSpleiss-?[Dd]esign\b/g,'Patchwork-Design'],[/\bSpleissen\b/g,'Patchwork'],[/\bPatchwork(?:\/|- und |-, )(?:Splicing|Spleiss)\b/g,'Patchwork'],[/\bSpleiss-/g,'Patchwork-'],[/\b[Ss]plicing\b/g,'Patchwork'],[/\bPatchwork(?:\/| und )Patchwork\b/g,'Patchwork'],[/\bgespleisst(e[mnrs]?)?\b/g,'zusammengesetzt$1']];
export const SATZWEG=/grenzüberschreitend|Handelsplattformen wie|Plattformen wie (?:eBay|Wish|Amazon, Wish)|[Uu]nterstützt Dropshipping|CJ[-‑ ]Kategorie|Exklusiver Lieferant|Custom processing|ohne Mindestbestellmenge|Mindestbestellmenge|Cross[- ‑][Bb]order (?:E-Commerce|Export|Handel)|Hauptabsatzmarkt|Quelle der Inspiration: Null/;
// Falsche Umlaute einer frueheren Automatik: «länge Haltbarkeit», «höhe Taille», «wärme Tage», «stärke Magnete» (kleingeschrieben gibt es sie nicht), am Zeilenanfang «Länge Ärmel»
const MASS='Oberteil|Hose|Katzenwedel|Armband|Oberkante|Krone|Schale|Länge|Kette|N52';
export const UMLAUTFALSCH=[
 [/\b(Schaft|Absatz|Sohlen|Bund) höhe(?![\p{L}\d\u00ad-])/gu,'$1höhe'],[/(?<![\p{L}\d\u00ad\u2011-])stärke(?= [a-zäöü]+e [A-ZÄÖÜ])/gu,'starke'],[/(?<![\p{L}\d\u00ad\u2011-])wärme(?= [a-zäöü]+e [A-ZÄÖÜ])/gu,'warme'],
 [/(?<![\p{L}\d\u00ad\u2011-])länge(?![\p{L}\d\u00ad-])/gu,'lange'],[/(?<![\p{L}\d\u00ad\u2011-])höhe(?![\p{L}\d\u00ad-])/gu,'hohe'],
 [/(?<![\p{L}\d\u00ad\u2011-])wärme(?= [A-ZÄÖÜ]| und (?:kalte|weiche|bequeme|sonnige|trockene) | oder kalte |, )/gu,'warme'],[/(?<![\p{L}\d\u00ad\u2011-])stärke(?= [A-ZÄÖÜ])/gu,'starke'],
 [new RegExp('(^\\s*|[.!?•] )(Länge|Höhe|Stärke|Wärme)(?= (?!(?:'+MASS+')(?![\\p{L}-]))[A-ZÄÖÜ][\\p{L}])','gu'),(m,a,b)=>a+({Länge:'Lange',Höhe:'Hohe',Stärke:'Starke',Wärme:'Warme'})[b]],
 [/^(\s*)Stärke N52 Magnete/,'$1Starke N52-Magnete'],[/^(\s*)Höher (?=Bund|Taillenansatz)/,'$1Hoher '],[/^(\s*)Grösser (?=Stickbereich|Format)/,'$1Grosser '],[/\bein grösser Schmetterling/g,'ein grosser Schmetterling'],[/kühler\/wärmer Luftregelung/g,'kühler und warmer Luft'],[/\bmit grössem Fassung/g,'mit grossem Fassung'],
 [/\bdu Wären mit\b/g,'du Waren mit'],[/\bDas bläue\b/g,'Das blaue'],[/\bJede Tübe\b/g,'Jede Tube'],[/\bdes Röcks\b/g,'des Rocks'],[/\bDie Hälter\b/g,'Die Halter'],[/\bdie Nährung und\b/g,'die Ernährung und'],[/\bgefältet\b/g,'gefaltet'],[/\beinfärbig/g,'einfarbig'],[/\bgleichmässige Wärte\b/g,'gleichmässige Wärme'],
];
let UML={};export const setzeUml=x=>{UML=x};
export function text(t,typ='',kind=false){
 let s=t;for(const [a,b] of UMLAUTFALSCH)s=s.replace(a,b);for(const [a,b] of REGELN)s=s.replace(a,b);if(MODE.test(typ))for(const [a,b] of NURMODE)s=s.replace(a,b);
 s=s.replace(/Für: Unisex\b/g,'Für: Damen und Herren');if(kind)s=s.replace(/Für: Damen und Herren/g,'Für: Mädchen und Jungen');
 s=s.replace(/(?<![\p{L}\d])\p{L}*(?:ae|oe|ue|Ae|Oe|Ue)\p{L}*/gu,w=>UML[w]??w);s=s.replace(/ {2,}/g,' ');
 return s}
export function html(h,typ='',kind=false){
 // ganze Listenpunkte und Saetze ohne Nutzen entfernen
 let s=h.replace(/<li>(?:(?!<\/li>)[\s\S])*<\/li>\s*/g,m=>{const q=m.replace(/<[^>]+>/g,'').trim();return SATZWEG.test(q)||/^(?:Stil:? ?)?Cross[- ‑][Bb]order(?:[- ‑](?:Stil|Fashion|Design))?\.?$/i.test(q)?'':m});
 s=s.replace(/>([^<]+)</g,(m,t)=>{if(SATZWEG.test(t)&&t.length>60)t=t.split(/(?<=[.!?])\s+(?=[A-ZÄÖÜ])/).filter(x=>!SATZWEG.test(x)).join(' ');return '>'+text(t,typ,kind)+'<'});
 return s}
