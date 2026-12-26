/* Spielbare Etüden. Das Notenraster ist zugleich Anschlaghilfe und Zeitachse. */
(()=>{
'use strict';
const P=window.StudienPlan;
const gruppen=[
  ['Fingerstyle',window.StudienFinger],['Solo',window.StudienSolo],
  ['Akkorde',window.StudienHarmonie],['Percussion',window.StudienPercussion]
];
const katalog=gruppen.flatMap(([,items])=>items);
const key=window.Schueler.key('beatstudio.studien.1');
function laden(){
  try{
    const x=JSON.parse(localStorage.getItem(key));
    if(x&&typeof x==='object'&&!Array.isArray(x))return x;
  }catch{}
  return {};
}
function fortschritt(){
  const data=laden();
  return katalog.filter(u=>data[u.id]?.best>=u.bpm).length;
}
const dialog=document.createElement('dialog');
dialog.id='studien';
dialog.setAttribute('aria-labelledby','sdTitel');
dialog.innerHTML=`
 <div class="sdKopf">
  <div class="sdLogo" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M4 16v-5M9 21V5m6 12V3m5 11V8"/></svg></div>
  <div><small>Daniel · Fortgeschritten</small><h2 id="sdTitel">Etüden</h2></div>
  <span id="sdStand"></span>
  <button id="sdZu" type="button" aria-label="Etüden schliessen">×</button>
 </div>
 <div id="sdMain">
  <div id="sdGruppen" role="group" aria-label="Spielweise"></div>
  <div class="sdWechsel"><select id="sdWahl" aria-label="Etüde wählen"></select><button id="sdVor" aria-label="Vorige Etüde">‹</button><button id="sdNach" aria-label="Nächste Etüde">›</button></div>
  <div id="sdArt"></div>
  <div class="sdPult">
   <section id="sdKamera" aria-label="Daniel in 3D">
    <div id="sdBlick" role="group" aria-label="Kamera">
     <button data-sicht="lehrer" aria-pressed="true">Daniel</button>
     <button data-sicht="links" aria-pressed="false">Greifhand</button>
     <button data-sicht="rechts" aria-pressed="false">Anschlag</button>
     <button data-sicht="ich" aria-pressed="false" aria-label="Greifhand aus eigener Sicht">Ich</button>
    </div>
    <div id="sdBild"><canvas id="sdFilm" aria-label="Daniel spielt die Tabulatur"></canvas><div id="sdPunkte" aria-hidden="true"></div></div>
    <div id="sdErsatz" hidden>3D braucht WebGL 2. Ton, Fingersatz und Tabs bleiben verfügbar.</div>
    <div id="sdSchritte">
     <button id="sdFrueher" aria-label="Voriger Anschlag">‹</button>
     <div id="sdFinger" aria-label="Saite und Bund, Greifhand und Anschlag"></div>
     <button id="sdSpaeter" aria-label="Nächster Anschlag">›</button>
    </div>
   </section>
   <div class="sdNoten">
  <div id="sdPartitur">
    <div class="sdZeile"><b id="sdGriff"></b><span id="sdPhase"></span></div>
    <div id="sdRaster" role="group" aria-label="Anschlag anhören"></div>
    <div class="sdInfo" id="sdTon"></div>
  </div>
  <div class="sdReihe"><div id="sdTakte" role="group" aria-label="Takte wählen"><button>Beide</button><button>Takt 1</button><button>Takt 2</button></div>
    <select id="sdSpur" aria-label="Stimme zum Anhören"></select>
  </div>
  <div class="sdReihe sdSpiel">
    <button id="sdStart" class="sdGruen">Vorspielen</button>
    <select id="sdZeitlupe" aria-label="Zeitlupe für Bild und Ton"><option value="1">1×</option><option value=".5">½×</option><option value=".25">¼×</option></select>
    <div class="sdTempo"><button aria-label="Vier BPM langsamer" id="sdMinus">−</button><button id="sdBpm" aria-label="Originaltempo einstellen"></button><button aria-label="Vier BPM schneller" id="sdPlus">+</button></div>
  </div>
   </div>
  </div>
  <p id="sdZiel"></p>
  <div class="sdPaar">
    <label>Übeform<select id="sdModus"><option value="beispiel">Vorspiel</option><option value="antwort">Vor &amp; nach</option><option value="schleife">4 Runden</option></select></label>
    <label>Klick<select id="sdKlick"><option value="alle">Alle Viertel</option><option value="24">Nur 2 und 4</option><option value="eins">Nur die Eins</option><option value="luecke">Mit Lücke</option><option value="aus">Ohne Klick</option></select></label>
  </div>
  <p id="sdHinweis" role="status"></p>
  <div class="sdTipps">
    <div class="sdZeile"><b>Daniels Tipp</b><button id="sdSprechen">Anhören</button></div>
    <p id="sdTipp"></p>
    <details id="sdMehr"><summary>Fehler und Profi-Aufgabe</summary><p id="sdFehler"></p><p id="sdExtra"></p></details>
    <details id="sdHilfe"><summary>So liest du die Anzeige</summary><p></p></details>
  </div>
  <div id="sdBilanz">
    <strong>Timing-Test</strong><p id="sdBest"></p>
    <button id="sdTest">Mit Mikrofon üben</button>
  </div>
  <p id="sdSpeicher" role="status"></p>
 </div>
 <div id="sdMessung" hidden>
    <button id="sdZurueck">‹ Zur Etüde</button>
    <p>Mit Kopfhörern spielen. Der Test prüft die Einsätze aller Stimmen zusammen. Gleichzeitige Töne zählen als ein Anschlag. Tonhöhe und Griff bleiben offen.</p>
    <div id="sdCheck"></div>
 </div>`;
document.body.append(dialog);
const $=id=>dialog.querySelector('#sd'+id);
const start=$('Start'),raster=$('Raster'),wahl=$('Wahl'),spur=$('Spur'),modus=$('Modus'),klick=$('Klick');
let u,gruppe,position,bpm,wahlTakt=-1,bar=0,felder,lauf=0,aktiv=false,frame,stimme,messId=0;
const labels=['','e','H','G','D','A','E'];
function option(el,wert,text){el.add(new Option(text,wert))}
function druck(el,ja){el.setAttribute('aria-pressed',String(ja))}
const leiste=$('Blick'),leinwand=$('Film');
const linksName=['leer','Zeige','Mittel','Ring','Klein'];
const rechtsName={p:'Daumen',i:'Zeige',m:'Mittel',a:'Ring',d:'↓ Abschlag',u:'↑ Aufschlag'};
const schlagTipp={K:'Ballen am Steg',N:'Zwei Kuppen',g:'Leise antippen',T:'Heller Fingertipp',S:'Daumen auf die Saiten',X:'Tiefe E-Saite lösen'};
let breite=0,hoehe=0,blick='lehrer',szene,film,cursor=0,zeit=0,verdeckt=false,vorigeAnzeige='',fehler3D=false;
function ansicht(a){
  const id=a.map(n=>n.schlag||[n.nr,n.bund,n.d,n.finger].join('/')).join();
  const key=verdeckt?'blind':id||'pause';
  if(key===vorigeAnzeige)return;
  vorigeAnzeige=key;
  const host=$('Finger');host.replaceChildren();
  if(!a.length){host.textContent=verdeckt?'Du bist dran':zeit<0?'Bereit':'Kein neuer Anschlag';return}
  for(const n of a){
    const el=document.createElement('span'),k=document.createElement('strong'),v=document.createElement('small');
    if(n.schlag){k.textContent=P.klang[n.schlag];v.textContent=schlagTipp[n.schlag]}
    else{
      k.textContent=(a.length<=2?'Saite '+n.nr+' · ':'')+labels[n.nr]+(n.bund?' · Bund '+n.bund:' · leer');
      v.textContent=(a.length<=2?'L '+linksName[n.d]+'  ·  R '+rechtsName[n.finger]:(n.d?linksName[n.d]:'–')+' / '+rechtsName[n.finger]);
      el.title='Saite '+n.nr+' · '+(n.d?linksName[n.d]+'finger':'leer')+' · '+rechtsName[n.finger];
    }
    el.append(k,v);host.append(el);
  }
}
const punkte=$('Punkte');
const marken=Array.from({length:6},()=>{
  const el=document.createElement('i');el.hidden=true;punkte.append(el);return el;
});
function markieren(proj,treffer){
  let j=0;
  for(const {x,y,z,zeichen,leise} of treffer){
    const [u,v]=proj(x,y,z);
    if(u<.018||u>.982||v<.027||v>.973)continue;
    const el=marken[j++];
    el.style.left=(100*u)+'%';el.style.top=(100*v)+'%';
    el.hidden=false;el.classList.toggle('sdHalten',leise);
    if(el.textContent!==zeichen)el.textContent=zeichen;
  }
  while(j<marken.length)marken[j++].hidden=true;
}
function bild3d(t=zeit,blind=verdeckt){
  zeit=t;verdeckt=blind;
  if(!film||!dialog.open||$('Main').hidden)return;
  const an=blind?[]:film.noten.filter(n=>t>=n.zeit-1e-7&&t<n.zeit+film.step-1e-7);
  ansicht(an);
  if(fehler3D)return;
  try{
    szene??=window.Nah.create(leinwand);
    const {links,rechts,aktiv:klingend,aktuell,options}=window.StudienHand.haende(film,t,blind);
    options.continuous=aktiv;options.makro=blick!=='lehrer';
    if(blick==='rechts'&&film.solo)options.solo=false;
    punkte.hidden=blind||blick==='lehrer'||film.perc;
    if(!punkte.hidden)options.griffProjektion=proj=>markieren(proj,window.StudienHand.treffer(blick,links,klingend,aktuell));
    breite=leinwand.clientWidth;hoehe=leinwand.clientHeight;
    szene.draw(blick,rechts,links,options);
  }catch(e){
    console.warn('3D-Ansicht nicht verfügbar',e);
    fehler3D=true;leinwand.hidden=true;leiste.hidden=true;punkte.hidden=true;
    $('Ersatz').hidden=false;
  }
}
function bereit(i=0){
  if(aktiv||!u)return;
  film=window.StudienHand.planen(u,P.ablauf(u,{bpm,takt:wahlTakt,spur:spur.value,klick:'aus'}),spur.value);
  cursor=i;bild3d((i+(wahlTakt===-1?bar*16:0))*film.step,false);
}
function weiter(d){
  stop();
  const p=window.StudienHand.planen(u,P.ablauf(u,{bpm,takt:wahlTakt}),spur.value);
  const punkte=[...new Set(p.noten.map(n=>n.bar*16+n.i))];
  if(!punkte.length)return;
  const j=bar*16+cursor;
  const n=d>0?(punkte.find(x=>x>j)??punkte[0]):(punkte.reverse().find(x=>x<j)??punkte[0]);
  if(bar!==Math.floor(n/16))tafel(Math.floor(n/16),false);
  einzeln(n%16);
}
$('Frueher').onclick=()=>weiter(-1);
$('Spaeter').onclick=()=>weiter(1);
for(const btn of leiste.children)btn.onclick=()=>{
  blick=btn.dataset.sicht;
  for(const el of leiste.children)druck(el,btn===el);
  bild3d();
};
$('Zeitlupe').onchange=()=>{stop();bereit(cursor)};
if(window.ResizeObserver)new ResizeObserver(()=>{if(!aktiv&&!leinwand.hidden&&(breite!==leinwand.clientWidth||hoehe!==leinwand.clientHeight))bild3d()}).observe(leinwand);
function speichern(info){
  const data=laden();
  const pro={...data[u.id],...info};
  if(info.best)pro.best=Math.max(info.best,Number(data[u.id]?.best)||0);
  data[u.id]=pro;
  data.aktuell=u.id;
  try{localStorage.setItem(key,JSON.stringify(data));$('Speicher').textContent=''}
  catch{$('Speicher').textContent='Der Browser erlaubt gerade kein Speichern.'}
}
function bilanz(){
  const speicher=laden(),x=speicher[u.id]||{};
  gruppen[gruppe][1].forEach((et,j)=>{
    const geschafft=speicher[et.id]?.best>=et.bpm;
    wahl.options[j].text=(j+1)+' · '+et.titel+(geschafft?' ✓':'');
  });
  $('Stand').textContent=fortschritt()+' / '+katalog.length+' im Ziel';
  $('Best').textContent=(Number.isFinite(x.quote)?(x.takt===-1?'Beide Takte':'Takt '+(x.takt+1))+' · '+x.quote+' % bei '+x.tempo+' BPM. ':'')+
    (x.best?'Bestwert über beide Takte · '+x.best+' BPM. ':'')+
    (x.best>=u.bpm?'Timing-Ziel erreicht. Probiere die Profi-Aufgabe.':
     'Ziel sind 90 % über beide Takte bei mindestens '+u.bpm+' BPM. Zusätzliche Anschläge zählen als Fehler.');
}
function aufgabe(nr,index){
  stop();
  gruppe=nr;position=(index+gruppen[nr][1].length)%gruppen[nr][1].length;
  const stuecke=gruppen[nr][1];u=stuecke[position];
  wahl.replaceChildren();
  stuecke.forEach((x,j)=>option(wahl,j,(j+1)+' · '+x.titel));
  wahl.value=position;
  [...$('Gruppen').children].forEach((b,i)=>druck(b,i===nr));
  const data=laden()[u.id];
  bpm=Number.isInteger(data?.bpm)&&data.bpm>=36&&data.bpm<=140?data.bpm:u.bpm;
  $('Bpm').title='Zurück auf '+u.bpm+' BPM';
  $('Art').textContent=u.technik+' · '+u.tonart+' · Ziel '+u.bpm+' BPM';
  $('Ziel').textContent=u.ziel;
  $('Tipp').textContent=u.tipp;
  $('Fehler').textContent=u.fehler;$('Extra').textContent='Profi-Aufgabe · '+u.extra;
  $('Mehr').open=false;$('Hilfe').open=false;
  $('Hilfe').querySelector('p').textContent=gruppe===3?
    'K = Kick mit dem Handballen neben dem Steg. T = heller Tap, N = Snare mit zwei Kuppen, g = leiser Tap. S = Daumen-Slap, X = Snap an gedämpfter Saite. Tippe sanft aufs Schlagbrett oder auf den Oberschenkel.':
    'Die hohe e-Saite steht oben, die tiefe E-Saite unten. Grüne Zahlen sind betont. Zahlen geben den Bund an, 0 bedeutet leer. Übereinander stehende Zahlen erklingen zusammen. Jedes Feld dauert ein Sechzehntel. Unter dem 3D-Bild steht je Saite zuerst der Greiffinger, dann der Anschlagfinger oder die Plektrumrichtung. L und R stehen für linke und rechte Hand. Die Punkte zeigen links 1 bis 4 für Zeige-, Mittel-, Ring- und kleinen Finger. Rechts stehen p, i, m und a für Daumen, Zeige-, Mittel- und Ringfinger. Helle Punkte markieren neue Töne, dunkle stehen für gehaltene Finger. Die Pfeile führen zum nächsten oder vorigen Anschlag. Mit ½× und ¼× laufen Ton und Bewegung langsamer.';
  spur.replaceChildren();
  option(spur,'alle','Alle Stimmen');
  if(gruppe===0){option(spur,'bass','Bass · 4–6');option(spur,'hoch','Oben · 1–3')}
  if(gruppe===3&&u.takte.some(t=>t.noten.some(x=>x[1]==='g')))option(spur,'kern','Ohne Ghosts');
  spur.hidden=spur.length===1;
  wahlTakt=-1;
  speichern({bpm});bilanz();regler();tafel(0);
}
function regler(){
  $('Bpm').textContent=bpm+' BPM';
  $('Minus').disabled=bpm<=36;$('Plus').disabled=bpm>=140;
  [...$('Takte').children].forEach((b,i)=>druck(b,wahlTakt===i-1));
  const luecke=klick.querySelector('[value=luecke]');
  luecke.disabled=wahlTakt!==-1&&modus.value==='beispiel';
  if(luecke.disabled&&klick.value==='luecke')klick.value='alle';
  const text=modus.value==='antwort'?'Vier Klicks, dann Daniel. Du antwortest genauso lang.':
    modus.value==='schleife'?'Nach vier Klicks folgen vier Durchgänge.':'Tippe eine Spalte an, um den einzelnen Anschlag zu hören.';
  $('Hinweis').textContent=text+(klick.value==='luecke'?(wahlTakt===-1?' Takt 2 ohne Klick.':' Jeder zweite Durchgang ohne Klick.'):'');
  if(!aktiv)start.textContent=modus.value==='beispiel'?'Vorspielen':'Start';
}
function beschreibung(feld){
  return feld.length?feld.map(x=>x.schlag?P.klang[x.schlag]:labels[x.nr]+' '+(x.bund?'Bund '+x.bund:'leer')+' ('+P.ton(x.nr,x.bund)+')').join(' · '):'Kein neuer Anschlag';
}
function zeige(i,stumm=false){
  const alt=raster.querySelector('.sdAktiv');
  if(alt)alt.classList.remove('sdAktiv');
  if(i<0)return;
  cursor=i;
  raster.children[i+1].classList.add('sdAktiv');
  $('Ton').textContent=stumm?'Spiel aus dem Gedächtnis.':P.zaehlzeit(i)+' · '+beschreibung(felder[i].filter(n=>spur.value==='alle'||(spur.value==='kern'?n.schlag!=='g':spur.value==='hoch'?n.nr<4:n.nr>=4)));
}
function tafel(nr,zeichnen=true){
  bar=nr;felder=P.taktDaten(u,bar);
  raster.replaceChildren();
  const perc=gruppe===3;
  const zeilen=perc?['Hoch','Saite','Bass']:labels.slice(1);
  const spalte=document.createElement('div');
  spalte.className='sdRand';
  for(const text of ['',...zeilen]){const z=document.createElement('span');z.textContent=text;spalte.append(z)}
  raster.classList.toggle('sdDrums',perc);
  raster.append(spalte);
  felder.forEach((feld,i)=>{
    const btn=document.createElement('button');
    btn.type='button';
    btn.setAttribute('aria-label','Schlag '+P.zaehlzeit(i)+' · '+beschreibung(feld));
    const kopf=document.createElement('span');
    kopf.textContent=P.zahlen[i];btn.append(kopf);
    if(i%4===0)btn.className='sdViertel';
    zeilen.forEach((name,j)=>{
      const z=document.createElement('span');
      const ton=feld.find(x=>perc?(x.schlag==='K'?2:'SX'.includes(x.schlag)?1:0)===j:x.nr===j+1);
      if(ton){
        const b=document.createElement('b');b.textContent=perc?ton.schlag:ton.bund;
        if(perc)b.dataset.schlag=ton.schlag;
        else if(ton.pegel>=.95)b.className='sdBetont';
        if(spur.value==='kern'&&ton.schlag==='g'||spur.value==='hoch'&&ton.nr>=4||spur.value==='bass'&&ton.nr<4)b.className='sdLeise';
        z.append(b);
      }
      btn.append(z);
    });
    btn.onclick=()=>einzeln(i);
    raster.append(btn);
  });
  $('Griff').textContent='Takt '+(nr+1)+' · '+u.takte[nr].akkord;
  $('Phase').textContent='4/4';
  zeige(0);
  if(zeichnen)bereit();
}
function still(){
  if(stimme){stimme=null;window.speechSynthesis?.cancel()}
  $('Sprechen').textContent='Anhören';
}
function stop(){
  ++lauf;aktiv=false;
  cancelAnimationFrame(frame);
  still();window.Sound?.stop();
  if(raster.classList.contains('sdBlind')){
    raster.classList.remove('sdBlind');zeige(0);bereit();
  }
  $('Phase').textContent='4/4';
  regler();
}
function plan(){
  return P.ablauf(u,{bpm,takt:wahlTakt,spur:spur.value,modus:modus.value,klick:klick.value});
}
async function einzeln(i){
  stop();
  zeige(i);bereit(i);
  const token=lauf;
  const teil=P.ablauf(u,{bpm:60,takt:bar,spur:spur.value,klick:'aus'});
  const noten=teil.ereignisse.filter(x=>x.zeit===i*.25).map(x=>({...x,zeit:0,bis:.89}));
  if(!noten.length)return;
  try{await window.Sound.vorspiel(noten,[],null,{etude:true})}
  catch{if(token===lauf)$('Hinweis').textContent='Dieser Anschlag konnte nicht geladen werden.'}
}
async function spielen(){
  if(aktiv){stop();bereit(cursor);return}
  stop();aktiv=true;
  const id=lauf,ablauf=plan(),faktor=Number($('Zeitlupe').value);
  film=window.StudienHand.planen(u,ablauf,spur.value);
  const tonfolge=ablauf.ereignisse.map(n=>({...n,zeit:n.zeit/faktor,...(n.bis?{bis:n.bis/faktor}:{})}));
  start.textContent='Stopp';
  $('Phase').textContent='Lädt …';
  try{
    const ab=await window.Sound.vorspiel(tonfolge,[],null,{etude:true});
    if(id!==lauf)return;
    if(!Number.isFinite(ab))throw Error();
    let alt=-2,stelle=0;
    function bild(){
      if(id!==lauf)return;
      const t=(window.Sound.audible()-ab)*faktor;
      if(t>=ablauf.dauer){
        stop();bereit(cursor);$('Phase').textContent='Fertig';
        $('Hinweis').textContent='Vergleiche deinen Anschlag mit Daniels Tipp. Tippe auf die BPM-Zahl für das Originaltempo.';
        return;
      }
      const i=Math.floor(t/ablauf.step);
      if(i>=0&&i!==alt){
        alt=i;
        if(i<ablauf.vorlauf){
          $('Phase').textContent='Einzählen · '+(1+Math.floor(i/4));zeige(-1);
        }else{
          while(ablauf.abschnitte[stelle+1]?.offset<=i)stelle++;
          const teil=ablauf.abschnitte[stelle];
          if(bar!==teil.bar)tafel(teil.bar);
          raster.classList.toggle('sdBlind',teil.antwort);
          $('Phase').textContent=teil.antwort?'Du spielst':modus.value==='schleife'?teil.runde+' / 4':'Daniel';
          zeige(i-teil.offset,teil.antwort);
        }
      }
      bild3d(t,ablauf.abschnitte[stelle].antwort);
      frame=requestAnimationFrame(bild);
    }
    bild();
  }catch{if(id===lauf){stop();$('Hinweis').textContent='Audio konnte nicht gestartet werden. Bitte erneut versuchen.'}}
}
function testZu(){
  ++messId;window.Beatcheck?.close();$('Check').replaceChildren();
  $('Messung').hidden=true;$('Main').hidden=false;$('Titel').textContent='Etüden';
  bilanz();
}
function pruefen(){
  stop();
  const id=++messId,def=P.pruefung(u,wahlTakt);
  $('Main').hidden=true;$('Messung').hidden=false;$('Titel').textContent='Timing-Test';
  $('Zurueck').focus();dialog.scrollTop=0;
  window.Beatcheck.open($('Check'),{...def,bpm,title:u.titel,click:true,
    onGrade(d){
      if(!dialog.open||id!==messId)return;
      const x=P.bilanziere(d,def.firstBar);
      if(!x.messbar)return {message:x.message};
      const voll=wahlTakt===-1;
      speichern({quote:x.prozent,tempo:d.bpm,takt:wahlTakt,...(x.sitzt&&voll?{best:d.bpm}:{})});
      const bar=x.bar?x.bar-1:wahlTakt;
      const tempo=x.sitzt&&!voll?d.bpm:x.sitzt&&d.bpm<u.bpm?Math.min(x.tempo,u.bpm):x.tempo;
      bilanz();
      return {message:x.message+(x.sitzt&&voll&&d.bpm>=u.bpm?' Timing-Ziel erreicht.':''),
        knopf:x.sitzt?'Beide Takte · '+tempo+' BPM':(bar===-1?'Beide Takte':'Takt '+(bar+1))+' · '+tempo+' BPM',
        weiter(){
          if(!dialog.open||id!==messId)return;
          testZu();wahlTakt=x.sitzt?-1:bar;bpm=tempo;spur.value='alle';modus.value='beispiel';klick.value='alle';
          speichern({bpm});regler();$('Zeitlupe').value='1';tafel(Math.max(0,wahlTakt));dialog.scrollTop=0;start.focus({preventScroll:true});
        }};
    }
  });
}
function sprich(){
  if(stimme){still();return}
  stop();
  const s=new SpeechSynthesisUtterance(u.ziel+' '+u.tipp);
  s.lang='de-DE';s.rate=.94;
  const de=speechSynthesis.getVoices().filter(v=>v.lang.startsWith('de'));
  if(de.length)s.voice=de.find(v=>v.localService)||de[0];
  s.onend=()=>{if(stimme===s){stimme=null;$('Sprechen').textContent='Anhören'}};
  s.onerror=()=>{if(stimme===s){s.onend();$('Hinweis').textContent='Keine deutsche Stimme verfügbar. Der Tipp steht unter dem Notenbild.'}};
  stimme=s;$('Sprechen').textContent='Stopp';speechSynthesis.speak(s);
}
function oeffnen(){
  if(dialog.open)return;
  window.Studio?.stop();
  window.Studio?.mikroAus?.();
  window.Livebegleiter?.stoppen?.(true);
  window.DanielCoach?.ruhe?.();
  window.DanielCoach?.mikroAus?.();
  window.FragDaniel?.stumm?.();
  const data=laden(),wunsch=katalog.find(x=>x.id===data.aktuell)||katalog[0];
  const g=gruppen.findIndex(([,list])=>list.includes(wunsch));
  aufgabe(g,gruppen[g][1].indexOf(wunsch));
  dialog.showModal();dialog.scrollTop=0;bild3d();
}
gruppen.forEach(([name],i)=>{
  const b=document.createElement('button');
  b.textContent=name;b.onclick=()=>aufgabe(i,0);$('Gruppen').append(b);
});
[...$('Takte').children].forEach((b,i)=>b.onclick=()=>{stop();wahlTakt=i-1;regler();tafel(Math.max(0,wahlTakt))});
for(const [id,d] of [['Minus',-4],['Plus',4],['Bpm',0]])$(id).onclick=()=>{
  stop();bpm=d?Math.max(36,Math.min(140,bpm+d)):u.bpm;regler();speichern({bpm});bereit(cursor);
};
for(const el of [modus,spur,klick])el.onchange=()=>{stop();tafel(Math.max(0,wahlTakt))};
wahl.onchange=()=>aufgabe(gruppe,Number(wahl.value));
$('Vor').onclick=()=>aufgabe(gruppe,position-1);
$('Nach').onclick=()=>aufgabe(gruppe,position+1);
$('Start').onclick=spielen;
$('Sprechen').hidden=!window.speechSynthesis||!window.SpeechSynthesisUtterance;
$('Sprechen').onclick=sprich;
$('Test').onclick=pruefen;
$('Zurueck').onclick=()=>{testZu();dialog.scrollTop=0;$('Test').focus()};
$('Zu').onclick=()=>dialog.close();
dialog.addEventListener('cancel',e=>{if(!$('Messung').hidden){e.preventDefault();$('Zurueck').click()}});
dialog.addEventListener('close',()=>{stop();szene?.dispose();szene=null;if(!$('Messung').hidden)testZu();window.Handbild?.wake?.()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&dialog.open)stop()});
window.addEventListener('pagehide',()=>{if(dialog.open){stop();if(!$('Messung').hidden)testZu()}});
window.DanielStudien=Object.freeze({oeffnen,fortschritt});
document.addEventListener('DOMContentLoaded',()=>{
  for(const id of ['sdDirekt','sdKurs','sdMehrStart'])document.getElementById(id).onclick=oeffnen;
  if(new URLSearchParams(location.search).get('studien')==='1')window.addEventListener('load',oeffnen,{once:true});
});
})();
