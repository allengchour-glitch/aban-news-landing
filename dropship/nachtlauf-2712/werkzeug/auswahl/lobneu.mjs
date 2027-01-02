// Neuer Textkopf ohne leere Werbesätze (Rechnung ohne Netz): node hl/lobneu.mjs texte.jsonl aus.jsonl   -> {h,id,alt,neu,rest?,w}
import {kopfteil} from '../kopfteil.mjs';import {LOB,putzW,klar,saetze} from '../lobputz.mjs';import {createReadStream} from 'fs';import {createInterface} from 'readline';import fs from 'fs';
const FAKT=/\d|polyester|baumwoll|silikon|kunststoff|\babs\b|edelstahl|messing|holz|glas|keramik|porzellan|legierung|aluminium|eisen|kupfer|leder|mesh|canvas|gummi|oxford|stroh|bambus|harz|viskose|leinen|nylon|plüsch|samt|satin|usb|akku|batterie|stecker|bluetooth|magnet|reissverschluss|klett|fächer|fach\b|taschen?\b|trage|riemen|gurt|waschbar|spülmaschin|enthält|lieferumfang|inklusive|ohne|nicht|farbe|grösse|gr[öo]ss|motiv|stück|teilig|höhe|breite|länge|durchmesser|gewicht|volumen|spannung|watt|led|ärmel|ausschnitt|kragen|knopf|taille|schnitt\b|bund|saum|futter|sohle|absatz|schnür|kapuze|zifferblatt|uhrwerk|armband|schnalle|verschluss|griff|deckel|lm\b/i;
const W=fs.createWriteStream(process.argv[3]);const st={n:0,aend:0,kurz:0,gleich:0};
for await(const l of createInterface({input:createReadStream(process.argv[2]),crlfDelay:Infinity})){const d=JSON.parse(l);st.n++;const [kopf,hin,rest]=kopfteil(d.d||'');const roh=klar(kopf);if(!roh){continue}
 const S=saetze(roh),B=[];let weg=0;for(const x of S){const m=x.match(new RegExp(LOB.source,'gi'))||[];if(m.length&&(!FAKT.test(x)||m.length>=2&&!/\d/.test(x))){weg++;continue}B.push(m.length?putzW(x):x)}
 if(!weg&&B.join(' ')===S.join(' ')){st.gleich++;continue}
 let R=B;if(R[0]&&R[0].replace(/[.!]$/,'').trim()===d.t.trim())R=R.slice(1);
 const neu=R.join(' ');st.aend++;if(neu.length<70)st.kurz++;W.write(JSON.stringify({h:d.h,id:d.id,t:d.t,ty:d.ty,alt:roh,neu,weg,hin:hin?1:0,o:d.o})+'\n')}
await new Promise(r=>W.end(r));console.log(JSON.stringify(st));
