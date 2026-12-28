/* «Frag Daniel»: lokale Übungen oder auf Wunsch eine Online-Antwort.
   Das Fenster bleibt im Kurs neben dem Lehrer offen. Über der Live-Auswertung öffnet es modal.
   Vorlesen mit der Stimme des Browsers; der 3D-Lehrer bewegt dazu die Lippen
   (Lippenkurve aus dem Text geschätzt, nicht aus dem Ton gemessen). */
window.FragDaniel=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const ID=9001, HZ=50, VERLAUF=window.Schueler?.key('aban.fragdaniel.v1')||'aban.fragdaniel.v1';
  const basis=[
    ['Haltung','Wie halte ich die Gitarre richtig?'],
    ['Im Takt bleiben','Was mache ich, wenn ich aus dem Takt komme?'],
    ['Übungsdauer','Wie lange soll ich am Tag üben?'],
    ['Finger tun weh','Mir tun die Finger weh. Was tun?']
  ];
  const zeichen={K:'Kick',N:'Snare',T:'Tap',g:'leiser Tap',X:'Snap',S:'Slap',E:'Em',A:'Am',D:'D-Dur',F:'Schnipsen','.':'Pause'};
  function themen(info){
    const p=info?.pattern||'';
    if(!info?.pro){
      const [griff,ziel]=kursgriff(p);
      if(griff)return [
        [griff+' greifen','Wie greife ich '+griff+'?'],
        ziel?['Griffwechsel','Wie wechsle ich von '+griff+' zu '+ziel+'?']:basis[0],
        ['Es schnarrt','Eine Saite schnarrt.'],basis[1]
      ];
      const schlaege=p.includes('X')&&p.includes('S')?['Snap oder Slap?','Wie unterscheiden sich Snap und Slap?']:
        p.includes('K')&&p.includes('T')?['Kick oder Tap?','Wie unterscheiden sich Kick und Tap?']:basis[2];
      return [['Wie anfangen?','Wie fange ich hier an?'],schlaege,basis[1],basis[3]];
    }
    const solo=/[0-6]/.test(p),auswahl=[];
    const befund=String(info.befund||'').trim();
    if(befund){
      const stelle=[info.fokus,befund].filter(Boolean).join(' · ').slice(0,250).replace(/[. ]+$/,'');
      const ziel=/Timing sitzt|saubere Timing-Runden/.test(befund)?
        'Wie mache ich die Figur anspruchsvoller, ohne schneller zu spielen?':
        'Wie übe ich das gezielt? Woran höre ich den Fortschritt?';
      auswahl.push(['Meine Runde',stelle+'. '+ziel]);
    }
    if(solo){
      if(/[0-2]/.test(p)&&/[3-6]/.test(p))
        auswahl.push(['Saitenwechsel','Wie wechsle ich mit zwei Fingern gleich laut zwischen der H-Saite und der hohen e-Saite?']);
      auswahl.push(['Phrasierung','Welche Töne würdest du betonen? Zeig mir zwei Varianten und beschreibe ihre Wirkung.']);
    }else{
      if(/[EAD]/.test(p))auswahl.push(['Griffwechsel','Wann kann ich den nächsten Griff vorbereiten und welche Finger kann ich liegen lassen?']);
      if(info.steps===12)auswahl.push(['Triolen','Wie halte ich Triolen bei verschobenen Akzenten gleich lang? Zähl mir die Stelle vor.']);
      if(p.includes('X')&&p.includes('S'))auswahl.push(['Snap und Slap','Wie wechsle ich flüssig zwischen Snap und Slap? Wo kann ich die Bewegung verkürzen?']);
      if(p.includes('g'))auswahl.push(['Leise Schläge','Wie hebe ich die Hauptschläge von den leisen Taps ab? Gib mir eine Übung mit drei Lautstärken.']);
      if(info.steps===16)auswahl.push(['Synkopen','Wie versetze ich einen Akzent um ein Sechzehntel, während der Fuss die Viertel hält? Zähl mit.']);
    }
    auswahl.push(['Ohne Klick','Wie prüfe ich meinen inneren Puls, wenn der Klick einen Takt lang aussetzt?'],
      ['Variieren','Wie gestalte ich den letzten Schlag als Überleitung zum nächsten Takt? Nenne zwei Varianten.'],
      ['Akzente','Wie lege ich eine 3-3-2-Betonung über acht gleich lange Achtel? Zeig mir die Akzente.'],
      ['Feinschliff','Welche zwei Stellen sollte ich beim Aufnehmen abhören? Gib mir ein konkretes Klangziel.']);
    return auswahl.slice(0,4);
  }
  function begruessung(i){
    const p=i.pattern||'', [griff,ziel]=kursgriff(p);
    if(i.befund)return 'Deine letzte Runde ergibt „'+i.befund+'“. Mit „Meine Runde“ schauen wir uns die Stelle an.';
    if(i.steps===12)return 'Sprich drei gleich lange Silben pro Schlag. Wird die letzte zu kurz oder gelingt dir der nächste Einsatz?';
    if(/[0-6]/.test(p))return 'Spiel die ersten Töne einzeln. Bleiben sie gleich laut, auch wenn du die Saite wechselst?';
    if(ziel)return 'Wechsle langsam von '+griff+' zu '+ziel+'. Welcher Finger kommt zuletzt an?';
    if(griff)return 'Greife '+griff+' und zupfe jede Saite einzeln. Welche klingt noch nicht klar?';
    if(p.startsWith('K...K...'))return 'Spiel die tiefen Kicks auf eins und drei. Was fällt dir schwerer, der Klang oder das gleichmässige Zählen?';
    if(p.includes('K')&&p.includes('T'))return 'Hör auf den tiefen Kick und den hellen Tap. Kannst du beide Klänge deutlich unterscheiden?';
    return 'Welche Stelle möchtest du üben? Wähle eine Frage aus oder beschreibe, was du hörst.';
  }
  const info=()=>window.Studio?.coachInfo?.()||{};
  const griffe={
    Em:'Mittel- und Ringfinger greifen A- und D-Saite im zweiten Bund. Alle sechs Saiten dürfen klingen.',
    Am:'Zeigefinger auf die H-Saite im ersten Bund, Mittel- und Ringfinger auf D und G im zweiten. Starte auf der A-Saite.',
    D:'Zeigefinger auf G und Mittelfinger aufs hohe e, beide im zweiten Bund. Der Ringfinger kommt auf H im dritten. Spiele ab der D-Saite.',
    C:'Zeigefinger auf H im ersten Bund, Mittelfinger auf D im zweiten und Ringfinger auf A im dritten. Spiele ab der A-Saite.',
    G:'Mittelfinger auf die tiefe E-Saite im dritten Bund, Zeigefinger auf A im zweiten, kleiner Finger aufs hohe e im dritten. Spiele alle sechs.',
    E:'Greife E-Moll und setze den Zeigefinger auf die G-Saite im ersten Bund. Lass alle sechs Saiten klingen.',
    A:'Zeige-, Mittel- und Ringfinger teilen sich den zweiten Bund auf D, G und H. Spiele ab der A-Saite und prüfe das hohe e einzeln.'
  };
  const schlag={
    K:'Tippe mit dem weichen Handballen neben den Steg und löse die Hand sofort. Wandere einen Fingerbreit, bis der Ton tiefer klingt.',
    T:'Zeige- und Mittelfinger landen zusammen auf dem Schlagbrett. Lass die Kuppen gleich zurückfedern. Hörst du einen oder zwei Klicks?',
    N:'Starte mit einem leisen Tap. Gib beiden Fingerkuppen einen kurzen Impuls aus dem lockeren Handgelenk und hebe sie sofort ab.',
    g:'Lass die Kuppen nach dem Tap dicht am Schlagbrett. Tippe zweimal aus wenigen Millimetern Höhe. Hörst du noch den ersten Schlag über den beiden leisen?',
    S:'Lege mehrere Finger der Greifhand locker über die Saiten. Lass die weiche Daumenseite am Schallloch gegen die dickste Saite federn. Klingt noch ein Ton mit?',
    X:'Dämpfe mit der Greifhand. Ziehe die tiefe E-Saite mit der Zeigefingerkuppe wenige Millimeter von der Decke weg und lass sie zurückschnellen.'
  };
  const normal=text=>text.toLowerCase().replaceAll('ß','ss').replaceAll('ü','ue').replaceAll('ä','ae').replaceAll('ö','oe');
  const kursgriff=p=>[...new Set(Array.from(p,k=>({E:'Em',A:'Am',D:'D'})[k]).filter(Boolean))];
  const zaehlen=steps=>steps===12?'eins tri o, zwei tri o':steps===16?'eins e und a, zwei e und a':'eins und, zwei und';
  let zuletzt=null;
  // Antworten folgen einer konkreten Rückfrage. Kein Rückschluss auf den Klang aus dem Chat.
  function rat(text,i){
    const q=normal(text),p=i.pattern||'',vor=zuletzt?.titel===i.titel?zuletzt:null;
    const wahl=[...q.matchAll(/\b([a-g])(?:[ -]?(moll|dur)|([m]))?\b(?![ -]?saite)/g)]
      .filter(m=>m[0]!=='am'||!/^ (anfang|ende|bund|griffbrett|steg|schallloch|besten|tag|hals|handgelenk)\b/.test(q.slice(m.index+2)))
      .map(m=>m[1].toUpperCase()+(m[2]==='moll'||m[3]?'m':''));
    const ziel=wahl[0]||(['griff','wechsel','schnarr'].includes(vor?.thema)?vor.griff:null)||kursgriff(p)[0];
    const trainer=griffe[ziel]?'griff':'tabBtn';
    const spiel=i.bpm>30?'langsam':'spielen';
    function tipp(thema,antwort,aktionen=[],fragen=[],griff=ziel){
      return {titel:i.titel,thema,antwort,aktionen,fragen,griff};
    }
    if(/schmerz|weh|taub|kribbel|brenn|verkrampf|kraempf|krampf|wund|blut|verletz/.test(q))
      return tipp('pause','Leg die Gitarre jetzt ab und lass die Hände locker. Übe erst wieder, wenn du beschwerdefrei bist. Bei starken, anhaltenden oder wiederkehrenden Beschwerden lass die Ursache medizinisch abklären.');
    if(/^(ja|nein|immer noch|nochmal|geht nicht|klappt nicht|und jetzt|weiter|immer gleich|unveraendert|besser|jetzt besser|klappt|geschafft|geht jetzt)\b/.test(q)&&vor){
      if(vor.thema==='pause')return tipp('pause','Bleib für heute bei der Pause. Wenn die Beschwerden bleiben, hol dir fachlichen Rat.');
      if(/besser|geschafft|^klappt(?! nicht)|geht jetzt/.test(q))
        return tipp('weiter','Was hat den Unterschied gemacht? Behalte genau diese Bewegung bei und wiederhole die Stelle zweimal im gleichen Tempo.',[trainer,'spielen'].filter(k=>k!==trainer||griffe[ziel]));
      if(vor.thema==='rhythmus')return tipp('rhythmus','Lass die Gitarre kurz liegen. Gehe mit dem Fuss auf jedem Klick mit und klatsche nur auf zwei und vier. Wo gerätst du aus dem Puls?',['spielen','perLive'],['Zu früh','Zu spät']);
      if(vor.thema==='griff'||vor.thema==='wechsel')return tipp('griff','Löse den Griff ganz. Setze nur den ersten Finger und zupfe seine Saite und die Nachbarsaite. Bei welchem weiteren Finger verstummt ein Ton?',[trainer],['Saite stumm','Es schnarrt']);
    }
    if(/schnarr|schepper|rassel|surr|klirr|brumm|schnurr|buzz/.test(q)||vor?.thema==='schnarr'&&/leer|offen|greif|gegriff|bund|immer noch|beide/.test(q)){
      if(/leer|offen|beide/.test(q)&&!/leer (ist )?(gut|klar|sauber)|nur (beim greifen|gegriffen)/.test(q))
        return tipp('leer','Stimme zuerst die betroffene Saite und zupfe sie ganz sanft leer. Schnarrt sie auch dann, lass Saitenlage und Sattel in einer Gitarrenwerkstatt prüfen.',['tune']);
      if(/gegriff|beim greifen|bund|leer (ist )?(gut|klar|sauber)/.test(q))
        return tipp('griff','Setze die Fingerkuppe im selben Bund direkt hinter das Bundstäbchen Richtung Steg. Zupfe leise und gib nur so viel Druck, bis der Ton klar ist. Klingt die Nachbarsaite noch?',[trainer],['Saite stumm','Jetzt besser']);
      return tipp('schnarr','Zupfe dieselbe Saite erst leer, dann gegriffen, beide Male gleich leise. Wann hörst du das Schnarren?',['tune'],['Auch leer','Nur gegriffen']);
    }
    if(/stumm|dumpf|abgedaempft|verstumm|saite.*(nicht|tot)|kein(en)? ton|klingt nicht|unsauber/.test(q)&&!/kick|tap\b|slap|snare|snap|ghost/.test(q)){
      const saite=q.match(/\b([eadgh])[- ]?saite\b/)?.[1];
      const ton=saite?saite.toUpperCase()+'-Saite':'stumme Saite';
      return tipp('griff','Halte '+(griffe[ziel]?ziel:'den Griff')+' und zupfe nur die '+ton+'. Hebe nacheinander die Finger der Nachbarsaiten an. Wird sie frei? Setze den störenden Finger etwas steiler auf.',[trainer,'tune'],['Immer noch','Jetzt besser']);
    }
    if(/hoerst du|siehst du|wie (klinge|war) ich|wie spiele ich\??$|hoer mir|richtig gespielt|beurteil|zuhoeren|mikrofon (an|starten)|wie war (das|mein)/.test(q))
      return tipp('test','Im Chat höre und sehe ich dich nicht. Für den Zeitpunkt deiner Anschläge gibt es den Timing-Check. Einzelne Töne prüfst du im Toncheck. Das Mikrofon startest du dort selbst.',['perLive','tune','griff']);
    if(/barr[eé]|f[- ]?dur/.test(q))
      return tipp('barre','Probier zuerst das kleine F. Lege den Zeigefinger im ersten Bund über H und hohes e. Greife G im zweiten und D im dritten Bund. Zupfe nur diese vier Saiten einzeln.',['tune'],['Es schnarrt','Saite stumm']);
    if(/wechsel|umgreif|von .* (zu|nach) |liegen lassen|griff.*langsam/.test(q)&&!/saitenwechsel|snap|slap/.test(q)){
      const [von,nach]=[...new Set([...wahl,...kursgriff(p)])];
      const paar=von&&nach?von+' → '+nach:'';
      const kniff=von&&nach&&[von,nach].sort().join()==='Am,Em'?'Verschiebe Mittel- und Ringfinger als Paar um eine Saite. Der Zeigefinger kommt bei Am dazu.':
        von&&nach&&[von,nach].sort().join()==='Am,C'?'Lass Zeige- und Mittelfinger liegen. Nur der Ringfinger wandert.':'Forme den Zielgriff knapp über den Saiten. Halte die Finger dicht am Griffbrett.';
      const ziele=griffe[von]&&griffe[nach]?von+'-'+nach:null;
      const r=tipp('wechsel',(paar?paar+'. ':'')+kniff+' Spiele auf eins, löse auf drei, lande auf der nächsten eins.',[griffe[nach]?'griff':trainer,spiel],['Es schnarrt','Immer noch'],nach||ziel);
      if(ziele)r.wechsel=ziele;
      return r;
    }
    if(/saitenwechsel|zwei fingern|wechselschlag/.test(q))
      return tipp('saite','Spiele zweimal H, zweimal hohes e. Wechsle dabei Zeige- und Mittelfinger ab. Beginne die nächste Runde mit dem anderen Finger. Bleibt der erste Ton auf e gleich laut?',[spiel,'tune']);
    if(/griff|greif|akkord|finger.*(hin|wo|setzen)/.test(q)||wahl.length&&(q.length<14||/spiel|lernen|zeige? mir/.test(q))){
      if(ziel&&!griffe[ziel])return tipp('frage','Für diesen Griff habe ich hier kein passendes Bild. Mit „Online fragen“ kannst du nach einem Fingersatz fragen.');
      return tipp('griff',ziel?ziel+'. '+griffe[ziel]+' Zupfe jede Saite einzeln. Welche bleibt stumm?':'Welchen Griff meinst du? Schreib zum Beispiel „Wie greife ich Am?“ oder wähle einen Akkord im Trainer.',['griff'],ziel?['Es schnarrt','Griffwechsel']:['Em','Am','D']);
    }
    if(/wie lange|uebungsdauer|uebungsplan|pro tag|taeglich/.test(q))
      return tipp('plan','Versuch heute zehn Minuten. Zwei Minuten locker anspielen, fünf Minuten nur die schwierige Stelle und drei Minuten mit Musik. Hör mit einer Runde auf, die sich leicht anfühlt.',[spiel,'stueckOeffnen']);
    if(/haltung|halte ich|ruecken|schulter|sitzen|handgelenk|position/.test(q))
      return tipp('haltung','Setz beide Füsse auf und stütze die Gitarre am Körper. Der Hals zeigt leicht nach oben. Kann die Greifhand kurz loslassen, ohne dass der Hals absinkt?',['gesture','griff']);
    if(/3[- ]3[- ]2/.test(q))return tipp('rhythmus','Zähle acht Achtel gleich lang. Betone die Plätze eins, vier und sieben. Das sind die Eins, das Und nach zwei und die Vier. Klatsche erst nur diese drei Stellen.',[spiel]);
    if(/phrasier|toene.*betonen/.test(q))return tipp('phrase','Versuch zwei Versionen. Betone zuerst den ersten Ton jeder Gruppe. Spiele dann zum letzten Ton hin etwas lauter und lass ihn stehen. Welche Version klingt für dich mehr wie eine Frage?',[spiel,'spielen']);
    if(/ueberleitung|letzten schlag/.test(q))return tipp('rhythmus','Lass beim ersten Versuch den letzten Schlag ganz weg und zähle die Pause mit. Spiele beim zweiten dort einen leisen Tap. Hör auf den Abstand zur nächsten Eins.',[spiel,'tong']);
    if(/beim aufnehmen|abhoeren/.test(q))return tipp('rhythmus','Vergleiche die erste Eins mit der nächsten. Klingt die zweite leiser oder gehetzt? Höre danach nur die Pausen ab. Dort sollte die Hand ruhig bleiben.',[spiel,'perLive']);
    if(/timing sitzt|saubere timing|anspruchsvoll|ohne klick|klick.*aussetzt/.test(q))
      return tipp('rhythmus','Tippe die Viertel mit dem Fuss. Spiel einen Takt mit der Vorlage, dann einen allein. Triffst du die nächste Eins ohne Korrektur?',['echo','perLive']);
    if(/stabil.*ms|latenz|verzoegerung/.test(q))
      return tipp('rhythmus','Ein gleichbleibender Versatz kann vom Gerät kommen. Teste mit Kabelkopfhörern und vier einzelnen Anschlägen auf den Klick, bevor du die Bewegung änderst.',['perLive']);
    if(/rhyth|timing|takt|tempo|bpm|zaehl|puls|klick|metronom|schnell|frueh|spaet|langsam|triol|synkop|akzent|einsatz|anschlag fehlt/.test(q)){
      const teil=/triol/.test(q)?12:i.steps;
      const start=/frueh|schnell(er|e ich)|eile/.test(q)?'Lass die Silbe vor dem Schlag ganz ausklingen.':
        /spaet|hinterher/.test(q)?'Bring die Hand schon auf der Silbe davor in Position.':
        teil===12?'Drei gleich lange Silben passen auf jeden Fussimpuls.':'Dein Fuss hält die Viertel, auch in den Pausen.';
      const muster=teil===12&&p.startsWith('KggT')?'Auf „eins“ kommt der Kick, auf „tri o“ zwei leise Taps. Auf „zwei“ kommt der Tap.':
        teil===12?'Tippe zuerst nur auf die Zahlen, dann ganz leise auf jede Silbe.':'Klatsche erst die Zahlen, dann nimm die Zwischenschläge dazu.';
      return tipp('rhythmus',start+' Sprich „'+zaehlen(teil)+'“. '+muster,[spiel,'perLive'],['Zu früh','Zu spät']);
    }
    if(/snap.*slap|slap.*snap/.test(q))return tipp('schlag','Die Greifhand dämpft durchgehend. Beim Snap zieht die Zeigefingerkuppe die Basssaite kurz an. Beim Slap federt die Daumenseite dagegen. Halte beide dicht an der Saite.',['tonX','tonS','gesture']);
    if(/kick.*tap|tap.*kick/.test(q))return tipp('schlag','Für den tiefen Kick landet der Handballen neben dem Steg. Lass ihn gleich los und tippe mit beiden Fingerkuppen aufs Schlagbrett. Höre den Unterschied erst einzeln.',['tonK','tonT','gesture']);
    const k=[['g',/ghost|leise.*tap|leise.*schlaeg/],['K',/kick|kik\b|handballen/],['N',/snare/],['S',/slap|daumen/],['T',/\btaps?\b|schlagbrett/],['X',/snap/]].find(([,r])=>r.test(q))?.[0];
    if(k)return tipp('schlag',schlag[k],['ton'+k,p.includes(k)?'lupe'+k:'gesture',spiel]);
    if(/stimm|tuner|tuning/.test(q))return tipp('stimmen','Von der dicksten zur dünnsten Saite spielst du E, A, D, G, H, e. Zupfe immer nur eine Saite und dämpfe die anderen. Im Toncheck kannst du den Ton vergleichen.',['tune']);
    if(/tabs?|tabulatur|ziffer|bedeutet.*(x|null|punkt)/.test(q))return tipp('tabs','Die oberste Linie ist die dünne e-Saite. Die Zahl nennt den Bund, null ist eine leere Saite und x lässt du aus. Ein Punkt im Rhythmusraster steht für eine Pause.',['tabBtn','notes']);
    if(/lied|song|stueck|musik|import/.test(q))return tipp('song','Öffne die Stücke und wähle eine Melodie oder deine eigene Datei. Nimm erst nur zwei Takte. Summe sie einmal mit, bevor du spielst.',['stueckOeffnen']);
    if(/frust|schaff|schwer|kann das nicht|anfaeng|anfang|fange ich|hilfe|versteh|vormach|zeig|spiel vor|was.*tun|nicht weiter|klappt nicht/.test(q)){
      const erstes=[...p].find(k=>k!=='.');
      const frage=p.includes('K')&&p.includes('T')?'Kick oder Tap?':'Es schnarrt';
      return tipp('start','Wir nehmen nur den Anfang. '+(zeichen[erstes]?'Hör auf den ersten Klang, '+zeichen[erstes]+'. ':'')+'Höre eine Runde zu und spiele dann nur den ersten Schlag mit. Alles danach darfst du weglassen.',[spiel,'teach'],['Im Takt bleiben',frage]);
    }
    return tipp('frage','Wo hakt es genau? Schreib mir, was du greifst oder an welcher Stelle du den Takt verlierst. Für eine freie KI-Antwort kannst du die Frage auch online stellen.',[],['Es schnarrt','Takt verloren']);
  }
  let verlauf=[], laeuft=false, vorher='', sprechen=true;
  try{const v=JSON.parse(localStorage.getItem(VERLAUF)||'null');if(v&&Array.isArray(v.liste))verlauf=v.liste.slice(-12);if(v&&v.sprechen===false)sprechen=false}catch(_){}
  const speichern=()=>{try{localStorage.setItem(VERLAUF,JSON.stringify({liste:verlauf.slice(-12),sprechen}))}catch(_){}};

  // Lippenkurve aus dem Text: vier Kanäle je 1/50 s (Kiefer, breit, rund, geschlossen), Base64.
  function lippen(text,sekunden){
    const n=Math.max(2,Math.round(sekunden*HZ)), out=new Uint8Array(n*4);
    const t=String(text).toLowerCase();
    for(let i=0;i<n;i++){
      const c=t[Math.min(t.length-1,Math.floor(i/n*t.length))]||' ';
      const j=i*4;
      if(/[aä]/.test(c)){out[j]=230;out[j+1]=90}
      else if(/[eiy]/.test(c)){out[j]=120;out[j+1]=220}
      else if(/[oöuü]/.test(c)){out[j]=140;out[j+2]=220}
      else if(/[bpm]/.test(c)){out[j+3]=255}
      else if(/[a-zß]/.test(c)){out[j]=70;out[j+1]=60}
    }
    let s='';for(let i=0;i<out.length;i++)s+=String.fromCharCode(out[i]);
    return btoa(s);
  }
  const dauer=text=>Math.max(1,String(text).length/14);   // Browserstimme: rund 14 Zeichen je Sekunde (geschätzt)

  function lehrer(zustand){
    if(zustand){vorher=document.body.dataset.lehrer||'';document.body.dataset.lehrer=zustand}
    else if(document.body.dataset.lehrer==='talk')document.body.dataset.lehrer=vorher;
  }
  let stimme=0,clip=null;
  function stumm(){
    stimme++;
    try{speechSynthesis.cancel()}catch(_){}
    if(clip!==null){
      window.Sound?.stop();
      delete window.Stundenstimme[clip];clip=null;
    }
    if(document.body.dataset.lehrer==='talk')window.Handbild?.stop();
    lehrer('');
  }
  // Daniels echte Stimme (ElevenLabs vom Server): über die Tonausgabe des Studios, mit Lippen.
  let nummer=0;
  function echteStimme(ton,text){
    if(!window.Sound?.voice)return false;
    try{
      stumm();
      const token=stimme;
      const id=9100+(nummer++%800),ss=window.Stundenstimme=window.Stundenstimme||{};
      clip=id;
      ss[id]={audio:ton.audio,lip:ton.lip};
      window.Handbild?.prepare?.(true);
      lehrer('talk');
      Sound.voice(id,()=>{if(token===stimme){window.Handbild?.stop();lehrer('');clip=null}delete ss[id]},window.Handbild?.speak)
        .catch(()=>{if(token===stimme)vorlesen(text)});
      return true;
    }catch(_){return false}
  }
  function vorlesen(text,immer){
    stumm();
    const token=stimme;
    lehrer('talk');
    const ende=()=>{if(token===stimme){stimme++;window.Handbild?.stop();lehrer('')}};
    const lippenStart=()=>{
      if(token!==stimme)return;
      try{
        window.Sound?.unlock?.();
        const ss=window.Stundenstimme=window.Stundenstimme||{};
        ss[ID]={lip:lippen(text,dauer(text))};
        window.Handbild?.speak(ID,window.Sound?.audible?window.Sound.audible():0);
      }catch(_){}
    };
    if(!(sprechen||immer)||!('speechSynthesis' in window)||typeof SpeechSynthesisUtterance!=='function'){
      lippenStart();setTimeout(ende,dauer(text)*1000);return;
    }
    try{
      speechSynthesis.cancel();
      const u=new SpeechSynthesisUtterance(text);
      u.lang='de-CH';u.rate=1;
      const stimmen=speechSynthesis.getVoices();
      const v=stimmen.find(x=>/^de-CH/i.test(x.lang))||stimmen.find(x=>/^de/i.test(x.lang));
      if(v){u.voice=v;u.lang=v.lang}
      // Manche Browser sprechen nicht oder melden den Start nie: dann Lippen ohne Ton, Ende nach Schätzung.
      let gestartet=false;
      const los=()=>{if(gestartet)return;gestartet=true;lippenStart();setTimeout(ende,dauer(text)*1000+4000)};
      u.onstart=los;u.onend=ende;u.onerror=()=>{los();ende()};
      speechSynthesis.speak(u);
      setTimeout(()=>{if(!gestartet){los();setTimeout(ende,dauer(text)*1000)}},1200);
    }catch(_){lippenStart();setTimeout(ende,dauer(text)*1000)}
  }

  function kontext(){
    const info=window.Studio?.coachInfo?.();
    const teile=[$('category')?.textContent,info?.titel||$('title')?.textContent].map(s=>String(s||'').trim()).filter(Boolean);
    const bpm=info?.bpm?info.bpm+' BPM':document.querySelector('#bpm,#tempo')?.textContent?.trim();
    if(bpm)teile.push('Tempo '+bpm);
    // Der Befund bleibt lokal, bis er als sichtbarer Fragetext abgeschickt wird.
    if(info?.pro){
      const {pattern:p,steps,bar}=info;
      teile.push('Fortgeschrittenes Spiel');
      if(p&&[8,12,16].includes(steps)){
        const code=k=>{
          const n=window.SAITE?.[k];
          return n?n.name+' (Saite '+n.string+', Bund '+n.fret+')':zeichen[k]||k;
        };
        const regel=[...new Set(p)].map(k=>k+'='+code(k)).join(', ');
        teile.push('4/4 mit '+steps+' Feldern je Takt',regel);
        for(let i=0;i<p.length;i+=steps)teile.push('Takt '+(bar==='b'?2:1+i/steps)+' '+p.slice(i,i+steps));
      }
      const hand=$('hand')?.textContent.trim();
      if(hand)teile.push(hand);
    }
    return teile.length?'Aktuelle Lektion · '+teile.join(' · '):'';
  }

  let fenster=null,muster='',diktat=null;
  const knoepfe={
    spielen:'Vorspielen',langsam:'Langsamer spielen',perLive:'Timing prüfen',tune:'Toncheck',gesture:'Schlagtechnik',echo:'Nachspielen',
    teach:'Vorführung',stueckOeffnen:'Stücke öffnen',tabBtn:'Griffe & Tabs',notes:'Noten lesen'
  };
  function ausfuehren(k){
    const ziel=zuletzt?.griff,wechsel=zuletzt?.wechsel;
    if(k.startsWith('ton')){
      stumm();
      const symbol=k.slice(3);
      window.Sound.pad(symbol,at=>window.Handbild?.einzelanschlag(symbol,at,info().bpm)).catch(()=>{$('fdThema').textContent='Ton nicht verfügbar'});
      return;
    }
    const los=()=>{
      window.Studio?.stop();
      if(k==='griff'){window.GriffTrainer.anzeigen(ziel,wechsel);return}
      if(k.startsWith('lupe')){
        document.querySelector('[data-mode="demo"]').click();
        document.querySelector('#score [data-note="'+k.slice(4)+'"]')?.click();
        return;
      }
      if(['langsam','spielen','echo'].includes(k)){
        document.querySelector(k==='echo'?'[data-mode="echo"]':'[data-mode="demo"]').click();
        if(k==='langsam')for(let n=0;n<2&&info().bpm>30;n++)$('minus').click();
        document.querySelector('.stage')?.scrollIntoView({block:'start'});
        $('listen').click();return;
      }
      $(k)?.click();
    };
    stumm();
    fenster.close();
    // Erst die Auswertung samt Mikrofon schliessen, dann die neue Tonquelle öffnen.
    if($('pop')?.open){$('pop').addEventListener('close',los,{once:true});$('pop').close()}
    else los();
  }
  function aktivieren(){
    const text=$('fdFrage').value.trim();
    $('fdSenden').disabled=laeuft||!text;
    const weiter=!text&&zuletzt?.text&&zuletzt?.lokal&&zuletzt.titel===info().titel;
    $('fdOnline').disabled=laeuft||(weiter?zuletzt.text:text).length<3;
    $('fdOnline').textContent=laeuft?'Daniel denkt …':weiter?'Auch online fragen':'Online fragen';
  }
  function entwurf(text,knopf){
    const feld=$('fdFrage');
    feld.value=text.slice(0,feld.maxLength);
    feld.scrollTop=0;
    muster=knopf?feld.value:'';
    for(const b of $('fdVorschlaege').children)b.setAttribute('aria-pressed',String(knopf===b));
    aktivieren();
  }
  function vorschlaege(){
    const info=window.Studio?.coachInfo?.();
    const felder=$('fdVorschlaege');
    const lektion=$('fdThema');
    lektion.hidden=!info?.titel;
    lektion.textContent=info?.titel?info.titel+' · '+info.bpm+' BPM':'';
    const frage=$('fdFrage').value;
    felder.replaceChildren();
    if(zuletzt&&zuletzt.titel!==info?.titel)zuletzt=null;
    if(zuletzt){
      const knopf=(titel,klick,klasse)=>{
        const b=document.createElement('button');
        b.type='button';b.textContent=titel;b.className=klasse;b.onclick=klick;
        felder.append(b);
      };
      for(const k of new Set(zuletzt.aktionen)){
        if($(k)?.disabled||k==='griff'&&!window.GriffTrainer||k==='echo'&&document.querySelector('[data-mode="echo"]')?.hidden)continue;
        if(k.startsWith('lupe')&&($('magnify')?.disabled||!info.pattern?.includes(k.slice(4))))continue;
        const label=k==='griff'&&zuletzt.wechsel?zuletzt.wechsel.replace('-',' → ')+' üben':k==='griff'?(griffe[zuletzt.griff]?zuletzt.griff+' üben':'Akkordtrainer'):
          k.startsWith('lupe')?'Zeitlupe':k.startsWith('ton')?zeichen[k.slice(3)]+' hören':knoepfe[k];
        knopf(label,()=>ausfuehren(k),'fdAktion');
      }
      for(const s of zuletzt.fragen)knopf(s,()=>fragen(s),'fdAntwort');
      knopf('Andere Frage',()=>{zuletzt=null;vorschlaege();$('fdFrage').focus()},'fdNeu');
      aktivieren();return;
    }
    let aktuell;
    for(const [titel,text] of themen(info)){
      const b=document.createElement('button');
      b.type='button';b.textContent=titel;b.title=text;
      b.addEventListener('click',()=>entwurf(text,b));
      if(muster&&muster===text)aktuell=b;
      felder.append(b);
    }
    entwurf(muster&&!aktuell?'':frage,aktuell);
  }
  function zeichne(){
    const log=$('fdLog');if(!log)return;
    log.replaceChildren(...verlauf.map(v=>{
      const p=document.createElement('p');
      p.className=v.wer==='du'?'fdDu':'fdDaniel';
      if(v.wer==='daniel'){
        const quelle=document.createElement('small');
        quelle.textContent=v.lokal?'Lokaler Übetipp':'Online';
        p.append(quelle);
      }
      p.append(v.text);
      return p;
    }));
    if(!verlauf.length){
      const p=document.createElement('p');p.className='fdDaniel';
      p.textContent=begruessung(info());
      log.append(p);
    }
    log.scrollTop=log.scrollHeight;
  }
  function bauen(){
    if(fenster)return fenster;
    fenster=document.createElement('dialog');
    fenster.id='fragDaniel';fenster.setAttribute('aria-label','Frag Daniel');
    fenster.innerHTML='<div class="fdKopf"><div><strong>Frag Daniel</strong><span id="fdThema" hidden></span></div><button type="button" id="fdTon" aria-pressed="true">Vorlesen an</button><button type="button" id="fdZu" class="dismiss" aria-label="Frag Daniel schliessen">×</button></div>'+
      '<div id="fdLog" role="log" aria-live="polite"></div>'+
      '<div id="fdVorschlaege" role="group" aria-label="Frage vorbereiten"></div>'+
      '<form id="fdForm"><textarea id="fdFrage" rows="1" maxlength="400" autocomplete="off" placeholder="Was fällt dir gerade schwer?" aria-label="Deine Frage an Daniel"></textarea>'+
      '<button type="button" id="fdMic" aria-label="Frage diktieren" hidden><svg aria-hidden="true"><use href="#mic"/></svg></button>'+
      '<button type="submit" id="fdSenden" disabled>Lokal fragen</button><button type="button" id="fdOnline" disabled>Online fragen</button></form>'+
      '<p class="fdHinweis">Lokale Tipps funktionieren offline. Online erhält die KI deine Frage, die Lektion und bis zu vier frühere Online-Beiträge. 30 Fragen pro Tag. Die KI kann sich irren.</p>';
    document.body.append(fenster);
    const feld=$('fdFrage');
    feld.addEventListener('input',()=>{
      muster='';
      for(const b of $('fdVorschlaege').children)b.setAttribute('aria-pressed','false');
      aktivieren();
    });
    const wechsel=new MutationObserver(()=>{
      if(!fenster.open)return;
      vorschlaege();
      if(!verlauf.length)zeichne();
    });
    for(const id of ['title','tempo','score'])if($(id))wechsel.observe($(id),{childList:true});
    $('fdZu').addEventListener('click',()=>fenster.close());
    // Ein nicht modales Dialogfenster schliesst sich bei Escape nicht selbst.
    document.addEventListener('keydown',e=>{
      if(!fenster.open||e.key!=='Escape'||e.defaultPrevented||e.isComposing)return;
      if(!fenster.contains(e.target)&&document.querySelector('dialog:modal'))return;
      e.preventDefault();e.stopPropagation();fenster.close();
    },true);
    fenster.addEventListener('close',()=>{if(!fenster.open){diktat?.abort();stumm()}});
    const ton=$('fdTon');
    const tonZeigen=()=>{ton.textContent=sprechen?'Vorlesen an':'Vorlesen aus';ton.setAttribute('aria-pressed',String(sprechen))};
    ton.addEventListener('click',()=>{sprechen=!sprechen;if(!sprechen)stumm();speichern();tonZeigen()});
    tonZeigen();
    $('fdForm').addEventListener('submit',e=>{e.preventDefault();fragen($('fdFrage').value)});
    $('fdOnline').onclick=()=>fragen(feld.value.trim()||zuletzt?.text,true);
    feld.addEventListener('keydown',e=>{
      if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('fdSenden').click()}
    });
    const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
    if(SR){
      const mic=$('fdMic');mic.hidden=false;
      fenster.querySelector('.fdHinweis').append(' Beim Diktieren kann dein Browser Ton online verarbeiten.');
      mic.addEventListener('click',()=>{
        if(diktat){diktat.abort();return}
        stumm();
        let r;
        const ende=()=>{if(diktat===r){mic.classList.remove('hoert');diktat=null}};
        try{
          r=diktat=new SR();r.lang='de-CH';r.interimResults=false;r.maxAlternatives=1;
          mic.classList.add('hoert');
          r.onresult=e=>{
            const t=e.results[0]?.[0]?.transcript;
            if(fenster.open&&diktat===r&&t)entwurf(t);
          };
          r.onend=ende;r.onerror=ende;
          r.start();
        }catch(_){ende()}
      });
    }
    return fenster;
  }
  async function fragen(text,extern=false){
    text=String(text||'').trim();
    if(laeuft||!fenster?.open||!text||text.length>400)return;
    stumm();diktat?.abort();
    if(!extern&&window.DanielCoach?.ausfuehren(text)){
      entwurf('');
      return;
    }
    laeuft=true;
    entwurf('');
    const lokal=!extern||text.length<3;
    const alt=verlauf.filter(v=>!v.fehler&&!v.lokal).slice(-4);
    const tipp=rat(text,info());
    zuletzt={...tipp,text,lokal};
    verlauf.push({wer:'du',text,lokal});zeichne();
    $('fdVorschlaege').replaceChildren();
    let antwort='',ton=null;
    if(lokal){
      antwort=tipp.antwort;
      verlauf.push({wer:'daniel',text:antwort,lokal:true});speichern();
    }else try{
      const r=await fetch('/api/gitarre-frage',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({frage:text,lektion:kontext(),verlauf:alt,stimme:sprechen})});
      const j=await r.json().catch(()=>({}));
      antwort=j&&j.ok&&j.text?j.text:(j&&j.fehler)||'Daniel ist gerade nicht erreichbar. Bitte gleich nochmals versuchen.';
      if(j&&j.ok){verlauf.push({wer:'daniel',text:antwort});speichern();ton=j.stimme&&j.stimme.audio&&j.stimme.lip?j.stimme:null}
      else verlauf.push({wer:'daniel',text:antwort,fehler:true});
    }catch(_){
      antwort='Keine Verbindung. Bitte prüfe dein Internet und versuch es nochmals.';
      verlauf.push({wer:'daniel',text:antwort,fehler:true});
    }
    verlauf=verlauf.slice(-12);
    vorschlaege();zeichne();
    if(fenster?.open&&sprechen&&!(ton&&echteStimme(ton,antwort)))vorlesen(antwort);
    laeuft=false;aktivieren();
    $('fdLog').scrollTop=$('fdLog').scrollHeight;
  }
  function oeffnen(runde=false){
    if(runde===true)zuletzt=null;
    const f=bauen();vorschlaege();zeichne();
    if(document.getElementById('pop')?.open){
      if(f.open)f.close();
      f.showModal();
    }else if(!f.open)f.show();
    if(runde===true&&(!$('fdFrage').value||muster)){
      const erster=$('fdVorschlaege').firstElementChild;
      if(erster?.textContent==='Meine Runde')erster.click();
    }
    $('fdLog').scrollTop=$('fdLog').scrollHeight;
  }
  function einhaengen(){
    const liste=document.querySelector('#mehr .mehrListe');
    if(!liste||$('fragDanielOeffnen'))return;
    const b=document.createElement('button');
    b.id='fragDanielOeffnen';b.textContent='Frag Daniel';
    b.addEventListener('click',oeffnen);
    liste.prepend(b);
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',einhaengen);else einhaengen();
  function lokal(text){
    const antwort=rat(text,info());
    zuletzt={...antwort,text,lokal:true};
    return antwort.antwort;
  }
  return Object.freeze({oeffnen,fragen,lippen,dauer,vorlesen,lokal,stumm});
})();
