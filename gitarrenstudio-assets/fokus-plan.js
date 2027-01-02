window.FokusPlan=(()=>{
'use strict';
// Eigene vereinfachte Begleitungen zu gemeinfreien Melodien. Ein Griff je 4/4-Takt.
// Die Tempi sind Übetempi. Ein Auftakt steht vor dem ersten Takt.
const LIEDER = [
  {
    title: 'Ode an die Freude',
    aliases: ['Freude schöner Götterfunken', 'Ode to Joy', 'Beethoven', 'Europahymne'],
    section: 'Thema in C · erste 8 Takte',
    chords: ['C', 'G7', 'C', 'G7', 'C', 'G7', 'C', 'C'],
    bpm: 76, pattern: 'easy',
    tip: 'Wechsle zwischen C und G7. Lass zum Schluss C zwei Takte stehen. Hörst du, wie die Melodie zur Ruhe kommt?'
  },
  {
    title: 'Bruder Jakob',
    aliases: ['Frère Jacques', 'Frere Jacques', 'Brother John', 'Are You Sleeping', 'Bruder Jacob'],
    section: 'Kanon in G · 8 Takte mit einem Griff',
    chords: ['G', 'G', 'G', 'G', 'G', 'G', 'G', 'G'],
    bpm: 80, pattern: 'pop',
    tip: 'Halte G durchgehend. Auf der Drei schwingt die Hand leer abwärts. Streif beim nächsten «und» nur die drei dünnen Saiten.'
  },
  {
    title: 'London Bridge',
    aliases: ['London Bridge Is Falling Down', 'Die Londonbrücke'],
    section: 'Strophe in C · 8 Takte',
    chords: ['C', 'C', 'G7', 'C', 'C', 'C', 'G7', 'C'],
    bpm: 84, pattern: 'easy',
    tip: 'Beginne C auf der A-Saite und G7 auf der tiefen E-Saite. Wiederhole nur den Wechsel von Takt drei zu vier.'
  },
  {
    title: 'Jingle Bells',
    aliases: ['One Horse Open Sleigh', 'Jingle Bells Refrain'],
    section: 'Refrain in G · 16 Takte',
    chords: ['G', 'G', 'G', 'G', 'C', 'G', 'A', 'D',
             'G', 'G', 'G', 'G', 'C', 'G', 'D7', 'G'],
    bpm: 88, pattern: 'pop',
    tip: 'Übe die beiden Schlüsse getrennt. Zuerst G–A–D, dann G–D7–G. Bei D und D7 beginnt der Abschlag auf der D-Saite.'
  },
  {
    title: 'When the Saints Go Marching In',
    aliases: ['Oh When the Saints Go Marching In', 'O When the Saints Go Marching In', 'Oh When the Saints', 'The Saints', 'When the Saints'],
    section: 'Strophe in C · 16 Takte ab der ersten vollen Eins',
    chords: ['C', 'C', 'C', 'C', 'C', 'C', 'G', 'G',
             'C', 'C', 'F', 'F', 'C', 'G7', 'C', 'C'],
    bpm: 92, pattern: 'off',
    tip: 'Die ersten drei Melodietöne sind der Auftakt. Auf dem vierten Ton beginnt Takt eins. Zähle die Eins laut, auch wenn der erste Anschlag erst auf «und» kommt.'
  },
  {
    title: 'Twinkle, Twinkle, Little Star',
    aliases: ['Twinkle Twinkle Little Star', 'Twinkle Twinkle', 'Ah vous dirai-je maman', 'ABC Song', 'Morgen kommt der Weihnachtsmann'],
    section: 'Anfang in C · 8 Takte mit Melodie in halben Noten',
    chords: ['C', 'C', 'F', 'C', 'F', 'C', 'G7', 'C'],
    bpm: 96, pattern: 'easy',
    tip: 'Sing die ersten beiden Töne auf Eins und Drei. Halte den Ton in Takt vier und acht jeweils vier Schläge lang. Die Hand bleibt im Viertelpuls.'
  },
  {
    title: 'Mary Had a Little Lamb',
    aliases: ['Marys Lämmchen', 'Mary hatte ein Lamm', 'Mary Had a Little'],
    section: 'Strophe in G · 8 Takte',
    chords: ['G', 'G', 'D7', 'G', 'G', 'G', 'D7', 'G'],
    bpm: 72, pattern: 'easy',
    tip: 'Auf D7 lässt du die beiden dicken Saiten aus. Triff beim Wechsel zurück zu G gleich auf der Eins die tiefe E-Saite.'
  }
];
// Schätzt nur den Beginn deutlicher Klangänderungen. Auch Stimmen können auslösen.
function findAttacks(samples, rate) {
  if (!samples || !Number.isFinite(rate) || rate < 8000 || rate > 96000) return [];
  const hop = Math.round(rate * .004);
  const n = Math.ceil(samples.length / hop);
  if (n < 4) return [];

  // Energie im Bass, in den Mitten und im Anschlagsgeräusch getrennt messen.
  const bands = Array.from({length: 4}, () => new Float32Array(n));
  const a = 1 - Math.exp(-2 * Math.PI * 240 / rate);
  const b = 1 - Math.exp(-2 * Math.PI * 1900 / rate);
  let low = 0, smooth = 0, previous = 0, slope = 0;
  for (let i = 0; i < samples.length; i++) {
    const x = Number.isFinite(samples[i]) ? samples[i] : 0;
    low += a * (x - low);
    smooth += b * (x - smooth);
    const j = Math.floor(i / hop);
    bands[0][j] += low * low;
    bands[1][j] += (smooth - low) ** 2;
    bands[2][j] += (x - smooth) ** 2;
    // Die zweite Differenz betont das kurze Streifgeräusch eines leisen
    // Aufschlags, auch wenn die Basssaiten vom vorigen Griff noch klingen.
    const change = x - previous;
    bands[3][j] += (change - slope) ** 2;
    previous = x;
    slope = change;
  }
  const rises = new Float32Array(n);
  for (const band of bands) {
    const top = Math.max(...band);
    if (top < hop * 1e-7) continue;
    for (let i = 0; i < n; i++) {
      let prev = 0, peak = 0;
      for (let j = Math.max(0, i - 9); j < i; j++) {
        prev += band[j];
        peak = Math.max(peak, band[j]);
      }
      const before = Math.sqrt((.7 * prev / Math.max(1, Math.min(i, 9)) + .3 * peak) / top);
      const after = Math.sqrt((band[i] + (band[i+1] || 0) + (band[i+2] || 0)) / (3 * top));
      const rise = Math.max(0, after - 1.35 * before - .012);
      rises[i] += rise / Math.sqrt(.04 + after);
    }
  }

  // Lokale Schwelle gegen Rauschen. Nahe Spitzen eines Anschlags zusammenfassen.
  const max = Math.max(...rises);
  if (max < .1) return [];
  const hits = [];
  for (let i = 0; i < n; i++) {
    const score = rises[i];
    if (score < Math.max(.085, max * .065) || score < rises[i-1] || score <= rises[i+1]) continue;
    // Eine hart abgeschnittene Note erzeugt ebenfalls eine kurze Spitze.
    // Ist der Klang anschliessend stark abgefallen, war es ein Tonende.
    if (i >= 3 && i + 6 <= n) {
      let left = 0, right = 0;
      for (let j = 1; j <= 3; j++) {
        for (let k = 0; k < 3; k++) {
          left += bands[k][i-j];
          right += bands[k][i+2+j];
        }
      }
      if (left > 36 * right + hop * 1e-8) continue;
    }
    let sum = 0;
    const start = Math.max(0, i - 40), end = Math.min(n, i + 41);
    for (let j = start; j < end; j++) sum += rises[j];
    if (score < 2.6 * sum / (end - start)) continue;
    const hit = {time: i * hop / rate, strength: score / max};
    const last = hits[hits.length - 1];
    if (last && hit.time - last.time < .060) {
      if (last.strength < hit.strength) hits[hits.length - 1] = hit;
    } else hits.push(hit);
  }
  return hits;
}

const formen={Em:'E',Am:'A',E:'EDur',A:'ADur',C:'C',G:'G',D:'D'};
const tab={...AkkordOhr.griffe,F:'xx3211',G7:'320001',D7:'xx0212'};
function fingerbild(g,zeige=false){
 return {Em:zeige?'012000':'023000',Am:'002310',D:'000132',C:'032010',G:'210004',E:'023100',
  A:'001230',F:'003211',G7:'320001',D7:'000213'}[g];
}
// Ein gemeinsamer Ton ist nur dann ein Anker, wenn auch der Fingersatz gleich bleibt.
function wechsel(von,nach,zeige=false){
 const a=fingerbild(von,zeige),b=fingerbild(nach,zeige);
 const bleibt=[...b].map((f,i)=>f!=='0'&&f===a[i]&&tab[von][i]===tab[nach][i]);
 const start=tab[nach].startsWith('xx')?'D':tab[nach][0]==='x'?'A':'tiefen E';
 const tipps={
   EmAm:zeige?'Der Mittelfinger bleibt auf D. Setz den Zeigefinger auf H im ersten Bund und den Ringfinger auf G im zweiten.':
     'Schieb Mittel- und Ringfinger zusammen eine Saite Richtung hohes E. Setz den Zeigefinger auf H im ersten Bund.',
   AmEm:zeige?'Der Mittelfinger bleibt auf D. Heb den Ringfinger an und setz den Zeigefinger auf A im zweiten Bund.':
     'Hebe den Zeigefinger. Rücke Mittel- und Ringfinger zusammen eine Saite Richtung tiefes E.',
   AmC:'Zeige- und Mittelfinger bleiben liegen. Nur der Ringfinger wechselt von G auf A in den dritten Bund.',
   CAm:'Zeige- und Mittelfinger bleiben liegen. Der Ringfinger wechselt von A auf G in den zweiten Bund.',
   EmE:zeige?'Setz Mittel- und Ringfinger auf A und D im zweiten Bund. Der Zeigefinger greift G im ersten Bund.':
     'Mittel- und Ringfinger bleiben liegen. Setz den Zeigefinger auf G im ersten Bund.',
   EEm:zeige?'Setz Zeige- und Mittelfinger auf A und D im zweiten Bund. Lass die G-Saite frei.':
     'Mittel- und Ringfinger bleiben liegen. Heb nur den Zeigefinger und hör auf die offene G-Saite.'
 };
 const namen=['','Zeigefinger','Mittelfinger','Ringfinger','kleine Finger'];
 let tipp=tipps[von+nach];
 if(!tipp){
   const fest=bleibt.indexOf(true),i=[...b].findIndex((f,i)=>f!=='0'&&!bleibt[i]);
   const ziel=nach==='F'?'Leg den Zeigefinger flach über H und hohes E im ersten Bund.':
     i<0?'Lass die offenen Saiten frei klingen.':
     'Der '+namen[b[i]]+' landet auf der '+(i===0?'tiefen E':i===5?'hohen E':'EADGHe'[i])+'-Saite im '+tab[nach][i]+'. Bund.';
   tipp=(fest<0?'Löse den Druck auf der Vier. ':'Der '+namen[b[fest]]+' bleibt liegen. ')+ziel;
 }
 return {bleibt,tipp:tipp+' Schlag ab der '+start+'-Saite an.'};
}
function wechselPaar(chords,takt){
 for(let i=takt;i<chords.length-1;i++)if(chords[i]!==chords[i+1])return chords.slice(i,i+2);
 for(let i=takt-1;i>=0;i--)if(chords[i]!==chords[i+1])return chords.slice(i,i+2);
 const g=chords[takt];
 return [g,({Am:'C',C:'Am',G:'C',D:'G',E:'Em',A:'D',F:'C',G7:'C',D7:'G'})[g]||'Am'];
}
// Ein Feld pro Achtel. Bei den Zupfübungen sind Finger und Saite unabhängig.
// Die 0 steht für die tiefste klingende Saite des aktuellen Griffs.
const saitenwechsel={griffe:['Em'],bpm:50,saiten:[3,3,2,2,1,1,2,2],pegel:[.93,.83,.92,.84,.96,.87,.89,.82]};
const bogen={griffe:['C','G','Am','Em'],bpm:58,saiten:[0,3,2,1,2,3,2,3],pegel:[.83,.77,.86,1.04,.85,.72,.86,.68]};
const spielarten={
 ...(window.FokusTechnik||{}),
 zupfen:{titel:'Fingerstyle',griffe:['Em'],bpm:56,muster:'p.i.m.a.'},
 wechselbass:{titel:'Wechselbass',griffe:['Em','Am'],bpm:52,muster:'pipmpipa',
   saiten:[0,3,4,2,0,3,4,1],pegel:[.94,.80,.72,.89,.90,.79,.73,1]},
 wechselschlag:{...saitenwechsel,titel:'Wechselschlag',muster:'imimimim'},
 ballade:{...bogen,titel:'Zupfballade',muster:'pimamimi'},
 pedalton:{titel:'Pedalton',griffe:['Em','C','Am','Em'],bpm:52,muster:'paiamaia',
   pegel:[1,.72,.92,.71,.96,.72,.87,.68]},
 ruecklauf:{titel:'Rückwärts zupfen',griffe:['Am','C','G','Em'],bpm:54,muster:'pamipami',
   saiten:[0,1,2,3,4,1,2,3],pegel:[.88,1,.86,.74,.83,.95,.80,.70]},
 plektrum:{...saitenwechsel,titel:'Plektrum',muster:'DUDUDUDU'},
 plektrumballade:{...bogen,titel:'Plektrum-Ballade',muster:'DUDUDUDU'},
 saitensprung:{titel:'Saitensprünge',griffe:['Em','Am'],bpm:48,muster:'DUDUDUDU',
   saiten:[3,1,3,1,4,2,4,2],pegel:[1,.82,.91,.76,.98,.81,.89,.75]},
 bassmelodie:{titel:'Bass und Melodie',griffe:['C','G','Am','Em'],bpm:54,muster:'D.DUD.DU',
   saiten:[0,null,3,2,4,null,2,1],pegel:[.96,0,.82,.91,.88,0,.84,1]},
 folk:{titel:'Folk-Schlag',griffe:['G','D','Em','C'],bpm:66,muster:'D.DUD.DU',
   pegel:[1,0,.84,.58,.94,0,.87,.62]},
 backbeat:{titel:'Backbeat',griffe:['Em'],bpm:62,muster:'K.N.KgN.',
   pegel:[.95,0,1.06,0,.91,.35,1.06,0]},
 antwort:{titel:'Frage und Antwort',griffe:['Em'],bpm:56,muster:'K.TgT.Kg',
   pegel:[1,0,.83,.34,.98,0,.87,.32]}
};
const istZupfen=k=>Object.hasOwn(spielarten,k)&&/[pima]/.test(spielarten[k].muster);
const istPlektrum=k=>!!spielarten[k]?.saiten&&!istZupfen(k);
const muster={einmal:'D.......',easy:'D.D.D.D.',pop:'D.DU.UDU',off:'.U.U.U.U',funk:'D..U.UD.',beat:'K.K.K.N.',holz:'K.T.K.gT',spanisch:'D.TU.UDU'};
const namen={einmal:'Erster Akkord',easy:'Grundpuls',pop:'Pop-Strumming',off:'Offbeat',funk:'Synkopen',beat:'Drei Kicks, eine Snare',holz:'Leise Zwischenschläge',spanisch:'Spanischer Rhythmus'};
for(const [k,z] of Object.entries(spielarten)){
 muster[k]=z.muster;
 namen[k]=z.titel;
}
const folge=[
 ['E-Moll entdecken','Em','einmal',56],['Vier ruhige Abschläge','Em','easy',60],
 ['Dein erster Wechsel','Em Am','easy',60],['Pop ohne Stopp','Am Em','pop',62],
 ['Vom Bass zur Melodie','Em C','zupfen',60],['Drei Kicks, eine Snare','Em','beat',64],
 ['Zwischen den Schlägen','Am','holz',68],['Kleine Ballade','Em C G D','pop',68],
 ['Am Abend','Am G F E','spanisch',70],['Nur auf «und»','C G','off',74],
 ['Akzente verschieben','Em D C Am','funk',84]
];
const normal=s=>s.normalize('NFD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]/g,'');
const lektion=(n=0)=>{
 const [title,s,pattern,bpm]=folge[n];
 return {title,chords:s.split(' '),pattern,bpm,n};
};
const song=s=>LIEDER.find(a=>[a.title,...a.aliases].some(t=>normal(t)===normal(s)));
const istBeat=k=>k==='beat'||k==='holz'||k==='backbeat'||k==='antwort'||spielarten[k]?.gruppe==='beat';
function lesen(s){
 const t=s.trim().replace(/[.!?]+$/,'');
 const lied=song(t)||song(t.replace(/^(?:ich (?:möchte|will)|spiel(?:e)?(?: mir)?|zeig mir|lerne?)\s+/i,'').replace(/\s+(?:spielen|lernen|üben|spielen lernen)$/i,''));
 if(lied)return {...lied};
 const w=t.toLowerCase();
 const gewuenscht=Object.entries(window.FokusTechnik||{}).find(([id,z])=>[normal(z.titel),id,...(z.woerter||[]).map(normal)].includes(normal(t.replace(/\d+\s*bpm/i,''))))?.[0];
 const griffe=t.replace(/\ba (?=(?:ballad|pick|plectrum|fingerstyle|pedal|folk)\b)/g,'')
   .replace(/\b([ae])[- ]?moll\b/ig,'$1m').replace(/\b([acdegf])[- ]?dur\b/ig,'$1')
   .replace(/\b(\d+)\s*bpm\b/i,'').split(/[\s,;→|–-]+/).map(x=>Object.keys(tab).find(k=>k.toLowerCase()===x.toLowerCase())).filter(Boolean).slice(0,32);
 const ohnePick=/\b(?:ohne|without|kein) (?:a |ein )?(?:ple[ck]tr|pick)/.test(w);
 const pick=!ohnePick&&/ple[ck]tr(?:on|um|en)|alternat(?:e|ing)[- ]?pick|\bpick\b/.test(w);
 const ballade=/ballad(?:e|en)?\b/.test(w);
 let pattern=gewuenscht?gewuenscht:/pedal[- ]?(?:ton|point|note)|hohes? e als pedal/.test(w)?'pedalton':
  /r(?:ü|ue|u)ck[- ]?(?:lauf|w(?:ä|ae|a)rts ?zupf)|abwärts zupf|descending arpeggio/.test(w)?'ruecklauf':
  /saiten[- ]?spr(?:u|ü|ue)ng|string[- ]?skip/.test(w)?'saitensprung':
  /bass(?:[- ]?(?:und|and|&)?)?[- ]?melod/.test(w)?'bassmelodie':
  /\bfolk(?:[- ]?(?:schlag|strum(?:ming)?|rhythmus))?\b/.test(w)?'folk':
  /back[- ]?beat/.test(w)?'backbeat':
  /^antwort\b|frage[- ]?(?:und|&)[- ]?antwort|call[- ]?(?:and|&)[- ]?response/.test(w)?'antwort':
  pick?(ballade?'plektrumballade':'plektrum'):
  /wechsel[- ]?bass|alternat(?:e|ing)[- ]bass|travis[- ]?pick/.test(w)?'wechselbass':
  /wechsel[- ]?schlag|finger[- ]?wechsel|alternat(?:e|ing)[- ]finger(?:s|[- ]?picking)?\b/.test(w)?'wechselschlag':
  ballade?'ballade':ohnePick?'zupfen':
  /flamenco|spanisch|rumba/.test(w)?'spanisch':/finger[- ]?style|zupf|arpeggio|finger[- ]?pick/.test(w)?'zupfen':
  /ghost|zwischenschlag|leise(r)? tap/.test(w)?'holz':/perkussion|percussion|drumm|snare|kick|korpus/.test(w)?'beat':
  /offbeat/.test(w)?'off':/synkop|funk|schwer|profi/.test(w)?'funk':/pop|strum|schlagmuster|rhythmus/.test(w)?'pop':
  /abschl|viertel|einfach|anfänger/.test(w)||griffe.length>1?'easy':null;
 if(!pattern&&!griffe.length)return null;
 pattern=pattern||'einmal';
 const tempo=w.match(/(\d+)\s*bpm/);
 const art=spielarten[pattern];
 const chords=griffe.length?griffe:art?art.griffe.slice():pattern==='spanisch'?['Am','G','F','E']:['Em'];
 return {title:griffe.length===1&&pattern==='einmal'?(AkkordOhr.name(chords[0])==='?'?chords[0]:AkkordOhr.name(chords[0])):namen[pattern],
  pattern,chords,bpm:tempo?Math.min(156,Math.max(40,+tempo[1])):art?.bpm??(pattern==='einmal'?56:68)};
}
function plan(song,bar,bpm,anzahl=1){
 const step=30/bpm,hits=[],bars=[];
 const pat=song.eigen||muster[song.pattern];
 const art=!song.eigen&&spielarten[song.pattern];
 for(let n=0;n<anzahl;n++){
   const chord=song.chords[(bar+n)%song.chords.length];
   const saiten=Array.from(tab[chord],(bund,j)=>[6-j,bund==='x'?null:+bund]).filter(e=>e[1]!==null);
   const saite=nr=>nr?saiten.find(a=>a[0]===nr):saiten[0];
   bars.push(chord);
   for(let i=0;i<8;i++){
     const c=pat[i];if(c==='.')continue;
     const zeit=(8*n+i)*step,hit={zeit,c,chord,pegel:i===0?1:.84,bis:zeit+(8-i)*step};
     if('KTNgS'.includes(c)){hit.schlag=c;hit.pegel=c==='g'?.37:.96}
     else if('pima'.includes(c)){
       hit.griff=[saite(art?.saiten?.[i]??'pami'.indexOf(c))];
       hit.finger=c;
       // Beim Wechselbass löst der nächste Daumenton den bisherigen ab.
       // Die hohen Saiten klingen unabhängig davon weiter.
       if(c==='p'&&song.pattern==='wechselbass')hit.bis=zeit+2*step;
     }else{
       hit.auf=c==='U';hit.plektrum=true;
       hit.griff=art?.saiten?[saite(art.saiten[i])]:hit.auf?saiten.slice(-3).reverse():saiten;
       hit.strich={von:hit.griff[0][0],bis:hit.griff.at(-1)[0],auf:hit.auf};
       if(hit.auf)hit.pegel=.62;
     }
     if(art?.pegel)hit.pegel=art.pegel[i];
     hits.push(hit);
   }
 }
 const prev={};
 for(const h of hits){
   if(h.griff)for(const [nr] of h.griff){
     h.enden??={};h.enden[nr]=h.bis;
     if(prev[nr])prev[nr].enden[nr]=Math.min(prev[nr].bis,h.zeit);
     prev[nr]=h;
   }
 }
 return {step,hits,bars,pat,dauer:anzahl*8*step,typ:istZupfen(song.pattern)?'zupfen':song.pattern};
}
// Eigene Gitarrenaufnahme. Nur eindeutige Akkorde übernehmen. Die Zeit
// entsteht aus den Abständen der Akzente, die Schlagrichtung ist ein Vorschlag.
function clip(buffer){
 const rate=buffer.sampleRate,pcm=buffer.getChannelData(0).subarray(0,Math.round(30*rate));
 const zeiten=findAttacks(pcm,rate).map(p=>p.time);
 return hoerprobe(zeiten,(t,bis)=>AkkordOhr.analyse(pcm.subarray(Math.floor(t*rate),Math.floor(bis*rate)),rate));
}
function hoerprobe(zeiten,griff){
 if(zeiten.length<2)return null;
 const diffs=zeiten.slice(1).map((t,i)=>t-zeiten[i]).filter(t=>t>.16&&t<1.5).sort((a,b)=>a-b);
 if(!diffs.length)return null;
 const beat=diffs[Math.floor((diffs.length-1)/2)],step=beat<.54?beat:beat/2;
 // Lange, regelmässige Abstände auf mehrere Achtel verteilen. Ein einzelner
 // vorgezogener Aufschlag verfälscht so das Tempo weniger stark.
 const schritte=diffs.map(t=>[t,Math.round(t/step)]).filter(([t,n])=>n>0&&Math.abs(t/step-n)<.16);
 const summe=schritte.reduce(([s,n],[t,i])=>[s+t,n+i],[0,0]);
 const bpm=Math.min(150,Math.max(42,Math.round(30/(summe[0]/summe[1]||step))));
 const felder=Array(8).fill('.'),alle=[];
 for(let i=0;i<zeiten.length;i++){
   const t=zeiten[i],j=Math.round((t-zeiten[0])*bpm/30);
   if(j>=8)break;
   felder[j]=j%2?'U':'D';
   const chord=griff(t,zeiten[i+1]??t+.5,i);
   if(Object.hasOwn(formen,chord))alle.push(chord);
 }
 const k=alle.length>=2&&alle.every(x=>x===alle[0])?alle[0]:null;
 return {title:'Dein erster Takt',chords:[k||'Em'],pattern:'pop',eigen:felder.join(''),bpm,
  tip:k?'Mein Griffvorschlag ist '+AkkordOhr.name(k)+'. Ich habe die Einsätze auf Achtel gerundet.':
        'Der Griff klingt für mich unklar. Wir üben den geschätzten Rhythmus mit E-Moll.'};
}
function stilwahl(select){
 const arten=['schlag','finger','plektrum','beat'];
 for(const [id,z] of Object.entries(window.FokusTechnik||{})){
   const index=arten.indexOf(z.gruppe);
   if(index>=0)select.querySelectorAll('optgroup')[index]?.append(new Option(z.titel,id));
 }
}
return {stilwahl,lesen,normal,fingerbild,wechsel,wechselPaar,tab,formen,muster,istBeat,istZupfen,istPlektrum,lektion,plan,clip,hoerprobe,lieder:LIEDER,anzahl:folge.length};
})();
