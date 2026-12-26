/* Lokale Bedienung. Nur vollständige Äusserungen mit bekannten Zielen lösen
   Aktionen aus. Fragen, fremde URLs und unbekannte Titel bleiben beim Gespräch. */
window.DanielSteuerung=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const coach=()=>window.DanielCoach;
  const info=text=>coach()?.hinweis(text);
  const normal=text=>String(text||'').normalize('NFKC').toLowerCase()
    .replaceAll('ä','ae').replaceAll('ö','oe').replaceAll('ü','ue').replaceAll('ß','ss')
    .replaceAll('+',' plus ').replace(/[.,:;!?…„“”"'«»–—-]/gu,' ').trim().replace(/\s+/g,' ');
  const kurse=()=>({gitarre:window.KURS,perc:window.PERCUSSION,pro:window.MEISTER,reise:window.REISE});
  const bereiche=new Map([['gitarre','gitarre'],['gitarrenkurs','gitarre'],['percussion','perc'],
    ['perkussion','perc'],['profi','pro'],['profikurs','pro'],['profi studio','pro'],
    ['uebungsreise','reise'],['reise','reise']]);
  const zahlen='null eins zwei drei vier fuenf sechs sieben acht neun zehn elf zwoelf dreizehn vierzehn fuenfzehn sechzehn siebzehn achtzehn neunzehn'.split(' ');
  for(const z of ['zwanzig','dreissig','vierzig','fuenfzig','sechzig','siebzig','achtzig','neunzig']){
    zahlen.push(z,...zahlen.slice(1,10).map(n=>(n==='eins'?'ein':n)+'und'+z));
  }
  function zahl(s){
    if(/^\d{1,3}$/.test(s))return Number(s);
    if(s==='hundert'||s==='einhundert')return 100;
    if(s==='zwo')return 2;
    return zahlen.indexOf(s);
  }
  const griffe=new Map([['em','Em'],['e moll','Em'],['am','Am'],['a moll','Am']]);
  for(const k of 'ACDEG')for(const ende of ['',' dur'])griffe.set(k.toLowerCase()+ende,k);
  const kamera=new Map([['ich sicht','ich'],['ich perspektive','ich'],['aus meiner sicht','ich'],
    ['greifhand','links'],['griffhand','links'],['linke hand','links'],['von vorn','links'],
    ['zupfhand','rechts'],['schlaghand','rechts'],['rechte hand','rechts'],
    ['lehrer','lehrer'],['ganzer lehrer','lehrer'],['ganzer koerper','lehrer']]);
  const kurz=new Map();
  for(const [k,texte] of Object.entries({
    pause:'pause|pausieren|kurze pause|mach pause|anhalten|warte|halt',
    stopp:'stopp|stop|aufhoeren|beenden|stoppen|unterricht beenden',
    weiter:'weiter|mach weiter|weitermachen|fortsetzen|los|start|starten',
    wiederholen:'nochmal|noch mal|noch einmal|wiederholen|noch mal von vorn|noch mal von vorne|nochmal von vorne|von vorne|von vorn|von anfang an|wiederhole den abschnitt|abschnitt wiederholen',
    langsamer:'langsamer|etwas langsamer|langsamer spielen|spiel es langsamer|spiel langsamer|mach langsamer|tempo runter|zu schnell',
    schneller:'schneller|etwas schneller|schneller spielen|spiel es schneller|spiel schneller|mach schneller|tempo hoch|zu langsam',
    naechster:'naechster abschnitt|naechster teil|naechstes kapitel|naechster schritt|vor|naechster',
    zurueck:'zurueck|vorheriger abschnitt|vorheriger teil|vorheriges kapitel|vorheriger schritt',
    spielen:'vorspielen|spiel vor|spiel es vor|spiel mir das vor|mitspielen|mach es vor|vormachen|abspielen|spielen|spiel',
    tipp:'tipp|ein tipp|hilf mir|spieltipp|gib mir einen tipp|erklaerung|erklaere es|erklaer mir das',
    schliessen:'schliessen|schliesse das fenster|zurueck zum kurs'
  }))for(const t of texte.split('|'))kurz.set(t,k);
  function wunsch(s){
    const spielen=/^(?:spiele?|hoer) | (?:vorspielen|anhoeren|abspielen|spielen)$/.test(s);
    const lernen=/^(?:lern(?:e)?|ueb(?:e)?|starte?|bring(?:e)?|lehr(?:e)?) | (?:lernen|ueben|beibringen|bei|starten)$/.test(s);
    const ziel=s.replace(/^(?:ich (?:will|moechte|wuerde gerne) |lass uns |wir wollen )/,'')
      .replace(/^(?:oeffne|oeffnen|starte|lern(?:e)?|zeige?|spiele?|uebe?|bringe?|lehre?|weiter zu|wechsle zu|wechsel zu|geh zu|geh auf|gehe zu|mach) /,'')
      .replace(/^(?:mir |mich |mit mir |mit dir |uns )/,'')
      .replace(/ (?:lernen|ueben|spielen|abspielen|vorspielen|anhoeren|zeigen|beibringen|bei|oeffnen|starten)$/,'')
      .replace(/ (?:vor|auf)$/,wort=>/^(?:spiel|mach)/.test(s)?'':wort)
      .replace(/ (?:mit dir|mit mir|mit daniel|zusammen|ganz|komplett|von anfang an)$/,'')
      .replace(/^(?:die|den|das|ein|eine|einen|meine|meinen|zum|zur) /,'');
    return {ziel,spielen,lernen};
  }
  function lektion(ziel,aktuell){
    let kurs='';
    for(const [name,key] of bereiche){
      if(ziel===name)return {kurs:key,i:null};
      if(ziel.startsWith(name+' ')){kurs=key;ziel=ziel.slice(name.length+1);break}
    }
    const katalog=kurse();
    const name=ziel.replace(/^(?:lektion|aufgabe|uebung|nummer|kapitel) /,'').replace(/^nummer /,'');
    if(kurs||name!==ziel){
      const n=zahl(name);
      if(n>=0)return {kurs:kurs||aktuell,i:n-1};
      if(/^[a-z]$/.test(name)&&(!kurs||kurs==='perc'))return {kurs:'perc',i:name.charCodeAt(0)-97};
    }
    // Bei gleichnamigen Lektionen bleibt der Schüler möglichst im laufenden Kurs.
    for(const key of kurs?[kurs]:new Set([aktuell,...Object.keys(katalog)])){
      const i=katalog[key]?.findIndex(row=>{
        const t=normal(row.title);
        return t===name||t.replace(/^(?:der|die|das|ein|eine) /,'')===name;
      });
      if(i>=0)return {kurs:key,i};
    }
    return null;
  }
  function stueck(ziel){
    const name=ziel.replace(/^(?:(?:ganze|ganzes|komplette|komplettes) )?(?:lied|stueck|song) /,'');
    return window.STUECKE?.find(s=>normal(s.titel)===name||
      s.id==='getit'&&name==='do you get it'||s.id==='stomp'&&name==='stomp');
  }
  function griff(ziel){
    const name=ziel.replace(/^(?:griffwechsel|akkordwechsel|wechsel|akkord|griff|griffe) /,'')
      .replace(/^von /,'').replace(/ (?:wechsel|wechseln)$/,'');
    if(griffe.has(name))return [griffe.get(name)];
    const [a,b,...rest]=name.split(/ (?:zu|auf|nach|und|bis|dann) /);
    if(!rest.length&&a!==b&&griffe.has(a)&&griffe.has(b)&&griffe.get(a)!==griffe.get(b))
      return [griffe.get(a),griffe.get(a)+'-'+griffe.get(b)];
    if(['griffe','akkorde','akkordtrainer'].includes(name))return [];
    if(['griffwechsel','akkordwechsel'].includes(name))return ['Em','Em-Am'];
    if(['wechselbass','wechselbass uebung'].includes(name))return ['C','C-G-Am-E'];
    if(['zupfuebung','zupfen lernen','arpeggio'].includes(name))return ['Em','Em-Am-D-G'];
  }
  function tempo(s){
    const m=s.match(/^(?:(?:stell(?:e)? (?:das )?)?tempo (?:auf )?|auf |mit |mach )?([a-z]+|\d+)(?: bpm| schlaege pro minute)?(?: einstellen)?$/);
    return m&&s!==m[1]&&zahl(m[1])>=0?zahl(m[1]):null;
  }
  function takt(ziel){
    const m=ziel.match(/^(?:ab |nur )?takte? (\w+)(?: bis (?:takt )?(\w+))?$/);
    if(m&&zahl(m[1])>=0&&(!m[2]||zahl(m[2])>=0))return {von:zahl(m[1]),bis:m[2]?zahl(m[2]):null};
    const i=['ersten takt','zweiten takt','dritten takt','vierten takt'].indexOf(ziel);
    if(i>=0)return {von:i+1,bis:null};
  }
  function klicken(el){
    if(typeof el==='string')el=$(el);
    if(!el||el.disabled||el.hidden){info('Diese Funktion ist gerade nicht verfügbar.');return}
    el.click();
  }
  // Dialoge geben die gemeinsam genutzte Kamera und den Ton erst bei «close» frei.
  // Neue Befehle während dieses Wechsels ersetzen den alten Auftrag.
  const dialoge=['pop','stuecke','griffStudio','library','downloads','lernprofil'];
  let wartend=null,offen=0;
  function navigation(behalten,aktion){
    wartend=aktion;
    for(const id of dialoge){
      const d=$(id);
      if(!d?.open||id===behalten)continue;
      offen++;
      d.addEventListener('close',()=>{
        if(!--offen){const tun=wartend;wartend=null;tun?.()}
      },{once:true});
      d.close();
    }
    if(!offen){wartend=null;aktion()}
    return true;
  }
  function kursAktion(aktion){return navigation(null,aktion)}
  function lied(aktion,wert){
    return navigation('stuecke',()=>{
      if(!window.Stuecke?.steuern(aktion,wert))info('Diese Auswahl ist hier nicht verfügbar.');
    });
  }
  function einzeln(id){
    const button=document.querySelector('[data-einz="'+id+'"]');
    if(!button||button.hidden||$('privat').hidden)return false;
    button.click();return true;
  }
  function hand(aktion,bpm){
    const aktiv=$('gSpielen').textContent.includes('Stopp'),folge=!$('gAblauf').hidden;
    if(['stopp','pause'].includes(aktion)){
      if(aktiv)klicken('gSpielen');
      if($('griffTipp').getAttribute('aria-pressed')==='true')klicken('griffTipp');
      window.Sound?.stop();return true;
    }
    if(aktion==='schliessen')return kursAktion(()=>{});
    if(aktion==='tipp'){klicken('griffTipp');return true}
    if(aktion==='naechster'||aktion==='zurueck'){
      if(folge)klicken(aktion==='naechster'?'gNach':'gVor');
      else{
        const buttons=[...$('gAkkorde').children],i=buttons.findIndex(b=>b.getAttribute('aria-pressed')==='true');
        klicken(buttons[(i+buttons.length+(aktion==='naechster'?1:-1))%buttons.length]);
      }
      return true;
    }
    if(['wiederholen','spielen','weiter'].includes(aktion)){
      if(aktiv&&aktion!=='weiter')klicken('gSpielen');
      if(!aktiv||aktion!=='weiter')klicken(folge?'gSpielen':'griffKlang');
      return true;
    }
    if(bpm!==null||aktion==='langsamer'||aktion==='schneller'){
      if(!folge){info('Wähle unter „Wechsel“ zwei Griffe für das Tempotraining.');return true}
      const tempo=$('gTempo'),liste=[...tempo.options].map(o=>+o.value);
      const n=bpm??liste[Math.max(0,Math.min(liste.length-1,tempo.selectedIndex+(aktion==='langsamer'?-1:1)))];
      if(!liste.includes(n)){info('Verfügbare Tempi in BPM sind '+liste.join(', ')+'.');return true}
      if(aktiv)klicken('gSpielen');
      tempo.value=String(n);tempo.dispatchEvent(new Event('change'));
      if(aktiv)klicken('gSpielen');
      info(n+' BPM');return true;
    }
    return false;
  }
  function kursSpielen(modus='demo'){
    klicken(document.querySelector('[data-mode="'+modus+'"]'));
    window.Studio.starten();
  }
  function startLektion(kurs,i,start,spielen){
    const liste=kurse()[kurs];
    if(i!==null&&!liste?.[i]){info('Wähle eine Lektion von 1 bis '+liste.length+'.');return true}
    return kursAktion(()=>{
      const studio=window.Studio;
      if(!studio.waehlen(kurs,i))return;
      const neu=studio.stand();
      if(neu.slug==='drumming'&&(spielen||start))studio.drumming('drum');
      else if(spielen)kursSpielen();
      else if(start)klicken('einzel');
      else info(neu.titel);
    });
  }
  // Nur die sichtbaren Übungsfunktionen des Musikraums bedienen. Dateiauswahl,
  // Links, Mikrofon und Bildschirmfreigaben sind keine Sprachziele.
  function sichtbar(el){
    return !!el&&!el.closest('[hidden],[inert]')&&el.checkVisibility?.({visibilityProperty:true})!==false;
  }
  function musikTaste(el,meldung){
    if(sichtbar(el)&&!el.disabled&&el.getAttribute('aria-disabled')!=='true')el.click();
    else info(meldung||'Diese Auswahl ist für den aktuellen Ausschnitt nicht verfügbar.');
    return true;
  }
  function wechseltraining(id,ziel,aktion){
    const box=$(id);
    if(!sichtbar(box))return false;
    const b=key=>box.querySelector('[data-we="'+key+'"]');
    const offen=sichtbar(b('zu'));
    if(/^(?:wechsel|griffwechsel|wechseltraining|schweren wechsel|schwierigsten wechsel)$/.test(ziel)){
      if(!offen)musikTaste(b('start'));
      return true;
    }
    if(!offen)return false;
    if(aktion==='stopp'||ziel==='wechsel beenden')return musikTaste(b('zu'));
    if(aktion==='naechster'||ziel==='naechster wechsel')return musikTaste(b('nach'),'Das war der letzte Wechsel.');
    if(aktion==='zurueck'||ziel==='voriger wechsel')return musikTaste(b('vor'),'Das ist der erste Wechsel.');
    if(ziel==='kontakt'||ziel==='anschlag zeigen')return musikTaste(b('kontakt'));
    if(ziel==='ansatz'||ziel==='vor dem anschlag')return musikTaste(b('bereit'));
    if(ziel==='ausklang'||ziel==='nach dem anschlag')return musikTaste(b('danach'));
    if(aktion==='tipp'||ziel==='wechsel erklaeren')return musikTaste(b('tipp'));
    const laeuft=b('los').textContent==='Stopp';
    if(aktion==='pause'||aktion==='weiter'||aktion==='wiederholen'){
      if(laeuft&&aktion!=='weiter')musikTaste(b('los'));
      if(aktion==='wiederholen'||!laeuft&&aktion==='weiter')musikTaste(b('los'));
      return true;
    }
    return false;
  }
  function vergleich(ziel,aktion,spielen,lernen){
    if(sichtbar($('slVergleich'))){
      if(wechseltraining('vbTraining',ziel,aktion))return true;
      if(sichtbar($('vbMitVideo'))&&/^(?:original mit daniel|zum video|original langsam|video langsam)$/.test(ziel)){
        $('vbRate').value=ziel.endsWith('langsam')?'0.5':'1';
        $('vbRate').dispatchEvent(new Event('change'));
        if(!gedrueckt($('vbMitVideo')))musikTaste($('vbMitVideo'));
        return true;
      }
      if(aktion==='stopp'||aktion==='pause'){
        $('slVergleich').dispatchEvent(new Event('vorbild:stopp'));return true;
      }
      if(kamera.has(ziel)&&sichtbar($('vbKamera')))
        return musikTaste($('vbKamera').querySelector('[data-blick="'+kamera.get(ziel)+'"]'));
      if(sichtbar($('vbFolge'))){
        if(aktion==='langsamer'||ziel==='halbes tempo')return musikTaste($('vbHalb'));
        if(ziel==='folge'||ziel==='tonfolge'||ziel==='griffwechsel'||aktion==='schneller')return musikTaste($('vbNach'));
      }
      if(aktion==='tipp'||/^(?:welche saite|welcher griff|welcher bund|wo muss ich greifen)$/.test(ziel)){
        if(sichtbar($('vbErgebnis')))$('slVergleich').dispatchEvent(new Event('vorbild:erklaeren'));
        else info('Vergleiche einen Griff oder starte die Tonerkennung.');
        return true;
      }
    }
    if(aktion==='wiederholen'||/^(?:ausschnitt|stelle|abschnitt) wiederholen$/.test(ziel))
      return musikTaste($('slTeil'));
    if(ziel==='original'||ziel==='player'){
      const bild=$('slBild');
      if(sichtbar(bild))bild.scrollIntoView({block:'center'});
      return true;
    }
    if(ziel==='griff'&&lernen)return musikTaste($('vbUeben'));
    if(aktion==='spielen'||ziel==='griff'&&spielen)return musikTaste($('vbSpielen'));
    return false;
  }
  const tonquellen=['mrOriginal','mrGitarre','mrEcho'];
  const gedrueckt=el=>el?.getAttribute('aria-pressed')==='true';
  let unterbrochen=null;
  function aufnahme(ziel,aktion){
    if(wechseltraining('mrTraining',ziel,aktion))return true;
    if(sichtbar($('mrZeigDaniel'))&&kamera.has(ziel)&&ziel!=='von vorn'){
      if(!gedrueckt($('mrZeigDaniel')))musikTaste($('mrZeigDaniel'));
      return musikTaste($('mrKamera').querySelector('[data-blick="'+kamera.get(ziel)+'"]'));
    }
    if(ziel==='auto'&&sichtbar($('mrAuto')))return musikTaste($('mrAuto'));
    const aktiv=tonquellen.find(id=>gedrueckt($(id)));
    // Nur im selben Abschnitt und Stück die letzte Tonquelle fortsetzen.
    const abschnitt=$('mrTabs').firstElementChild;
    const zuletzt=abschnitt&&unterbrochen?.abschnitt===abschnitt?unterbrochen.id:null;
    if(aktion==='pause'||aktion==='stopp'){
      const id=aktiv||zuletzt;
      unterbrochen=aktion==='pause'&&id?{id,abschnitt}:null;
      if(unterbrochen&&id==='mrOriginal'&&(sichtbar($('mrVorbild'))||sichtbar($('mrKamera')))){
        // Dieselbe Pause wie beim Antippen. Auch zwischen zwei
        // Animationsbildern exakt bis zur Position im Player nachziehen.
        if(aktiv)musikTaste($(aktiv));
        info('Pausiert. Mit „Weiter“ spielst du an dieser Stelle weiter.');
        return true;
      }
      window.Musikraum.stopp();
      if(unterbrochen)info('Pausiert. Mit „Weiter“ beginnt dieser Abschnitt von vorn.');
      return true;
    }
    let quelle;
    if(/^(?:original|originalton|aufnahme)$/.test(ziel))quelle='mrOriginal';
    else if(/^(?:gitarre|gitarrenvorschlag|gitarren vorschlag|vorschlag)$/.test(ziel)||aktion==='spielen')quelle='mrGitarre';
    else if(/^(?:du dran|ich bin dran|nachspielen|vor und nach|echo)$/.test(ziel))quelle='mrEcho';
    else if(aktion==='weiter'||aktion==='wiederholen')quelle=aktiv||zuletzt||'mrOriginal';
    if(quelle){
      if(aktion==='wiederholen'&&(aktiv||zuletzt))window.Musikraum.stopp();
      if(!gedrueckt($(quelle)))musikTaste($(quelle));
      return true;
    }
    if(aktion==='naechster'||aktion==='zurueck')return musikTaste($(aktion==='naechster'?'mrWeiter':'mrZurueck'));
    if(aktion==='langsamer'||aktion==='schneller'||/^(?:halbes|halbes spiel|normales|volles) tempo$/.test(ziel)){
      const tempo=$('mrTempo');
      const i=aktion?tempo.selectedIndex+(aktion==='langsamer'?-1:1):ziel.startsWith('halbes')?0:tempo.options.length-1;
      if(tempo.options[i]&&tempo.selectedIndex!==i){
        tempo.selectedIndex=i;
        tempo.dispatchEvent(new Event('change'));
      }
      info('Wiedergabe mit '+tempo.selectedOptions[0].textContent+'.');
      return true;
    }
    const modus=new Map([['akkorde','griff'],['melodie','melodie'],['bass','bass']]).get(ziel);
    const sicht=/^(?:3d|3 d|drei d) hand$/.test(ziel)?'hand':
      ziel==='griffbrett'?'hals':ziel==='tabs'||ziel==='tabulatur'?'tab':null;
    if(modus||sicht){
      const b=$('mrSpiel').querySelector(modus?'[data-mr="'+modus+'"]':'[data-sicht="'+sicht+'"]');
      if(!gedrueckt(b))musikTaste(b,sicht==='hand'?'Die 3D-Hand braucht eine Melodie mit passenden Griffpositionen.':null);
      return true;
    }
    return false;
  }
  function ausfuehren(text){
    const studio=window.Studio;
    if(!studio?.stand||typeof text!=='string'||text.length>180)return false;
    const s=normal(text).replace(/^(?:(?:hey |hallo )?daniel |bitte |kannst du |koenntest du |wuerdest du )+/,'')
      .replace(/^(?:mir )?bitte /,'').replace(/ bitte$/,'');
    if(!s)return false;
    if(/^(?:stimme aus|leise|ton aus|sei still|ruhe|sei leise|nicht mehr reden|hoer auf zu reden)$/.test(s)){
      coach()?.stimme(false);return true;
    }
    if(/^(?:stimme an|ton an|sprich wieder|rede wieder|mehr reden|sprich mit mir)$/.test(s)){
      coach()?.stimme(true);return true;
    }
    if(/^(?:mikro(?:fon)? aus|sprachsteuerung aus|hoer auf zuzuhoeren|nicht mehr zuhoeren)$/.test(s)){
      coach()?.mikroAus();studio.mikroAus();return true;
    }
    const {ziel,spielen,lernen}=wunsch(s);
    const stand=studio.stand(),drum=stand.slug==='drumming'&&!document.body.classList.contains('drFree');
    const song=window.Stuecke?.stand?.();
    const trainer=$('griffStudio')?.open;
    const aktion=kurz.get(s)||kurz.get(ziel);
    const bpm=tempo(s),bereich=takt(ziel);
    if(!song&&!trainer&&!dialoge.some(auf=>$(auf)?.open)&&studio.wechsel?.(ziel,aktion))return true;
    if(aktion==='schliessen')return kursAktion(()=>{});
    if(aktion==='stopp'||aktion==='pause'){wartend=null;coach()?.ruhe()}
    if($('stuecke')?.open&&!$('musikraum').hidden){
      if(sichtbar($('mrSpiel'))&&aufnahme(ziel,aktion))return true;
      if(sichtbar($('slTitel'))&&vergleich(ziel,aktion,spielen,lernen))return true;
    }
    // Explizit genannte Ziele haben vor den lokalen Tasten Vorrang.
    if(/^(?:stuecke|lieder|songs|alle stuecke|alle lieder|stueckauswahl|musikbibliothek|ganze stuecke)$/.test(ziel))
      return navigation('stuecke',()=>window.Stuecke.oeffnen('alle'));
    if(/^(?:eigener song|eigenen song|mein lied|meinen song|musikdatei|eigenes stueck)$/.test(ziel))
      return navigation('stuecke',()=>window.Stuecke.oeffnen('eigen'));
    const titel=stueck(ziel);
    if(titel)return lied(spielen&&!lernen?'ganz':'lernen',titel.id);
    if(/^(?:(?:ganze[sr]?|komplette[sr]?) )?(?:lied|stueck|song)$/.test(ziel))
      return lied(lernen||!spielen&&!song?'lernen':'ganz');
    if(/^(?:alle griffe|grundgriffe)$/.test(ziel))return kursAktion(()=>window.GriffTrainer.anzeigen());
    const zielKurs=lektion(ziel,stand.kurs);
    const gr=zielKurs?null:griff(ziel);
    if(gr)return kursAktion(()=>{
      window.GriffTrainer.anzeigen(...gr);
      if(spielen&&$('griffStudio').open)hand('spielen',null);
    });
    if(kamera.has(ziel)&&s!=='von vorn'){
      const blick=kamera.get(ziel);
      if(song)return lied('kamera',blick);
      if(trainer&&blick!=='lehrer'){
        if(blick==='rechts'&&$('gRechte').hidden){
          if($('gAblauf').hidden)klicken('gFolge');
          if($('gArt').value!=='zupfen'){
            if($('gArt').disabled)klicken('gSpielen');
            $('gArt').value='zupfen';$('gArt').dispatchEvent(new Event('change'));
          }
        }
        klicken(({ich:'gIch',links:'gFront',rechts:'gRechte'})[blick]);return true;
      }
      return kursAktion(()=>klicken(document.querySelector('[data-cam="'+blick+'"]')));
    }
    if(/^(?:drumming|drums|schlagzeug|trommeln|kick kick kick snare|drei kicks eine snare|3 kicks eine snare|dreimal kick einmal snare|ganzer beat|ganzen beat|kick|snare)$/.test(ziel)){
      const id=ziel==='kick'||ziel==='snare'?ziel:/kick|beat/.test(ziel)?'full':'drum';
      return kursAktion(()=>studio.drumming(id));
    }
    if(/^(?:noten|noten lesen|noten lernen|notenlesen|stimmgeraet|ton ?check|kurs|kursuebersicht|alle uebungen)$/.test(ziel))
      return kursAktion(()=>klicken(ziel.startsWith('noten')?'notes':/ton|stimm/.test(ziel)?'tune':'lessons'));
    if(/^(?:naechste|vorherige|vorige|letzte|andere) (?:lektion|uebung|aufgabe)$/.test(ziel)){
      const i=stand.nr+(/^(?:naechste|andere)/.test(ziel)?1:-1);
      return startLektion(stand.kurs,i,lernen||stand.action==='teach',spielen);
    }
    if(zielKurs)return startLektion(zielKurs.kurs,zielKurs.i,lernen,spielen);
    if(/^(?:einzelstunde|privatstunde|training|mit mir|uebung|heutige uebung|unterricht mit mir)$/.test(ziel)||s==='uebe mit mir'){
      if(song&&/mit mir|uebung/.test(ziel))return lied('lernen');
      return kursAktion(()=>{if(drum)studio.drumming('drum');else{studio.stop();klicken('einzel')}});
    }
    // Kurze Wörter wie „weiter“ beziehen sich auf den sichtbaren Spieler.
    if(song){
      const danach=/^(?:was kommt (?:danach|als naechstes|jetzt)|was ist der naechste ton|welche saite (?:kommt )?danach|naechster ton)$/.test(s);
      const hier=/^(?:einsatz erklaeren|welche(?:r|n)? (?:saite|finger|bund|ton|griff)(?: ist das| jetzt| brauche ich| soll ich (?:nehmen|spielen|greifen))?|wo (?:muss|soll) ich (?:jetzt )?(?:greifen|tippen|spielen)|wie (?:greife|spiele) ich (?:das|den ton)|was spiele ich (?:hier|jetzt))$/.test(s);
      if(aktion==='tipp'||hier||danach){
        // Erst ablesen, dann anhalten. Pause setzt die Anzeige auf den Taktanfang.
        const tipp=hier||danach?window.Stuecke.einsatz(danach):$('stFinger').textContent||$('stueckHinweis').textContent;
        if(!tipp){info('Im Timing-Test bleibt der Einsatz verdeckt. Wechsle zu „Mitspielen“.');return true}
        if(song.spielt)window.Stuecke.steuern('pause');
        coach()?.sage(tipp);return true;
      }
      if(/^(?:wo bin ich|welcher takt|wie schnell|welches tempo)$/.test(s)){
        const ort=song.titel+' · Takt '+song.takt+' von '+song.takte+' · '+song.bpm+' BPM';
        if(song.spielt)info(ort);else coach()?.sage(ort);
        return true;
      }
      const ton=ziel.match(/^(klick|metronom|begleitung) (an|aus)$/);
      if(ton)return lied(ton[1]==='begleitung'?'begleitung':'klick',ton[2]==='an');
      if(ziel==='mitspielen')return lied('mit');
      if(['nachspielen','vor und nach'].includes(ziel))return lied('vor');
      if(['timing','timing test','takt test'].includes(ziel))return lied('timing');
      if(aktion)return lied(aktion);
      if(bpm!==null)return lied('tempo',bpm);
      if(bereich){
        const {von,bis}=bereich;
        if(von<1||von>song.takte||bis!==null&&(bis<von||bis>song.takte)){
          info('Dieses Stück hat '+song.takte+' Takte.');return true;
        }
        if(bis!==null||lernen||spielen)return lied('bereich',{von,bis:bis??von});
        return lied('takt',von);
      }
      if(/^(?:unterricht|mit daniel|weiterlernen|lernen)$/.test(ziel))return lied('lernen');
      if(ziel==='frei spielen')return lied('frei');
      return false;
    }
    if(trainer)return hand(aktion,bpm);
    if($('stuecke')?.open){
      if(aktion==='stopp'||aktion==='pause'){window.Musikraum?.stopp();return true}
      if(!$('musikraum').hidden)return false;
      if(aktion==='weiter'||aktion==='spielen')return lied(aktion==='weiter'?'lernen':'ganz');
      return false;
    }
    if($('pop')?.open||$('library')?.open||$('lernprofil')?.open||$('downloads')?.open){
      if(aktion==='stopp'||aktion==='pause')return kursAktion(()=>{});
      return false;
    }
    if(drum){
      if(bpm!==null){
        if(!studio.drumming(bpm))info('Beim Drumming sind 36 bis 100 BPM möglich.');
        else info(bpm+' BPM');
        return true;
      }
      const befehl={weiter:'resume',naechster:'forward',zurueck:'back',langsamer:'slower',schneller:'faster',
        stopp:'stop',pause:'pause',wiederholen:'repeat',spielen:'drum'}[aktion];
      if(befehl)return studio.drumming(befehl);
      if(ziel==='unterricht')return studio.drumming('lesson');
    }
    const klick=ziel.match(/^(?:klick|metronom) (an|aus)$/);
    if(klick){
      if(($('click').getAttribute('aria-pressed')==='true')!==(klick[1]==='an'))klicken('click');
      return true;
    }
    if(aktion==='stopp'){studio.stop();return true}
    if(aktion==='pause'){
      if(stand.action==='teach')window.Unterricht.pause(true);
      else studio.stop();
      return true;
    }
    const privat={weiter:'weiter',wiederholen:'nochmal',langsamer:'langsam',schneller:'leicht'}[aktion];
    if(privat&&einzeln(privat))return true;
    if(ziel==='stelle ueben'&&einzeln('fokus'))return true;
    if(stand.action==='teach'){
      if(aktion==='weiter'){
        if(window.Sound.paused())window.Unterricht.pause(false);
        else klicken('nextPart');
        return true;
      }
      const teil={wiederholen:'againPart',naechster:'nextPart',zurueck:'prevPart'}[aktion];
      if(teil){klicken(teil);return true}
    }
    if(bpm!==null){
      if(bpm<30||bpm>stand.maxBpm)info('Wähle ein Tempo zwischen 30 und '+stand.maxBpm+' BPM.');
      else{studio.tempo(bpm);info(bpm+' BPM')}
      return true;
    }
    if(aktion==='langsamer'||aktion==='schneller'){
      klicken(aktion==='langsamer'?'minus':'plus');
      if(stand.action==='teach')klicken('teach');
      return true;
    }
    if(aktion==='naechster'||aktion==='zurueck')return startLektion(stand.kurs,stand.nr+(aktion==='naechster'?1:-1),false,false);
    if(aktion==='weiter'||aktion==='wiederholen'){studio.starten();return true}
    if(aktion==='spielen'){kursSpielen();return true}
    if(aktion==='tipp'){klicken(/tipp/.test(s)?'tipListen':'voice');return true}
    if(ziel==='unterricht'||ziel==='vorfuehrung'){studio.stop();klicken('teach');return true}
    if(ziel==='nachspielen'||ziel==='takt test'){kursSpielen(ziel==='nachspielen'?'echo':'test');return true}
    if(bereich||ziel==='beide takte'){
      if(bereich&&(bereich.von<1||bereich.von>2||bereich.bis!==null&&bereich.bis!==2)){
        info('Diese Übung hat zwei Takte.');return true;
      }
      const bar=!bereich||bereich.bis?'ab':bereich.von===1?'a':'b';
      klicken(document.querySelector('[data-bar="'+bar+'"]'));kursSpielen();return true;
    }
    if(ziel==='vollbild'){if(!$('photo').classList.contains('grossBild'))klicken('grossStart');return true}
    if(ziel==='zeitlupe'){klicken('magnify');return true}
    return false;
  }
  return Object.freeze({ausfuehren});
})();
