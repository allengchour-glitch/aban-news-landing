// Alle Zeitangaben im Spiel in Sekunden. Spielfeld 1280 × 720, y zeigt nach unten.
const roster = [
  // Held, Aura, Titel, Symbol, Tempo, Kraft, Reichweite, zwei Techniken und Finale
  ['Kuro','#17cfff','Blitz-Assassine','bolt',1.18,.94,0,
    ['blink','Donnerschritt','Versetze dich hinter dein Ziel und schlage blitzschnell zu.'],
    ['beam','Stromlanze','Halte die Taste zum Aufladen des Blitzstrahls.'],
    ['storm','Gewitterfront','Eine Kette aus Blitzeinschlägen verfolgt den nächsten Gegner.']],
  ['Ryujin','#ff4035','Flammen-Samurai','flame',.98,1.03,27,
    ['cross','Glutschnitt','Schneide im Sprint durch alle Ziele in deiner Bahn.'],
    ['wave','Rote Sichel','Schleudere eine hohe, brennende Energiewelle.'],
    ['fury','Zehn Sonnen','Fessel dein Ziel in einer Serie aus zehn Feuerschnitten.']],
  ['Sora','#ffb421','Sonnenfaust','sun',1.05,1.04,0,
    ['rise','Himmelsfaust','Ein Aufwärtshaken, der dich und dein Ziel hochreißt.'],
    ['burst','Sonnenpuls','Entfessle eine Druckwelle in alle Richtungen.'],
    ['meteor','Sternenfall','Schieße nach oben und krache auf dein Ziel herab.']],
  ['Vex','#b56aff','Schattenmagier','orbit',.98,.95,6,
    ['pull','Sog der Leere','Ziehe nahe Gegner zu dir und setze mit einer Kombo nach.'],
    ['orb','Dunkelstern','Wirf einen langsamen, zielsuchenden Schattenkern.'],
    ['void','Singularität','Ziehe alle Gegner ins Zentrum einer gewaltigen Explosion.']],
  ['Ren','#36ef99','Windläufer','wind',1.17,.91,15,
    ['spin','Wirbelklinge','Drehe dich mit beiden Klingen durch deine Gegner.'],
    ['fan','Blättersturm','Schleudere drei Windklingen in einem Fächer.'],
    ['twins','Spiegelwald','Zwei Schattenbilder greifen an deiner Seite an.']],
  ['Yuki','#9ceaff','Frosthexe','ice',.99,.96,8,
    ['frost','Kältesprung','Springe zurück und hinterlasse eine Frostexplosion.'],
    ['ice','Eisnadel','Ein schneller Kristall friert dein Ziel kurz ein.'],
    ['hail','Ewiger Winter','Überziehe die Arena mit einem Hagel aus Eiskristallen.']],
  ['Onyx','#ff7821','Vulkantitan','mountain',.86,1.21,10,
    ['tackle','Felsbrecher','Stürme mit deiner massiven Schulter nach vorn.'],
    ['quake','Beben','Ein Bodenschlag schickt zwei Wellen durch die Arena.'],
    ['volcano','Kernschmelze','Entfessle eine Reihe aufsteigender Feuersäulen.']],
  ['Mika','#ff60ad','Blütentänzerin','flower',1.13,.96,5,
    ['wheel','Blütentritt','Ein steigender Wirbel aus schnellen Tritten.'],
    ['return','Rosenring','Wirf eine Klinge, die zu dir zurückkehrt.'],
    ['dance','Kirschblütenfest','Springe im Zickzack durch alle gegnerischen Reihen.']],
  ['Raiko','#ebfa43','Impulsjäger','bolt',1.07,1,0,
    ['vault','Volt-Sprung','Stoße dich diagonal nach vorn ab und ramme dein Ziel.'],
    ['rapid','Impulsfolge','Feuere eine Salve aus schnellen Plasmastößen.'],
    ['laser','Überladung','Entlade einen riesigen Strahl mit mehreren Treffern.']],
  ['Nami','#448fff','Wellen-Ronin','wave',1,1,12,
    ['tide','Flutwelle','Reite auf einer Woge nach vorn und drücke Gegner weg.'],
    ['geyser','Springflut','Lass nach kurzer Verzögerung unter deinem Ziel Wasser aufsteigen.'],
    ['ocean','Tsunami','Zwei gewaltige Wellen brechen über die ganze Arena herein.']],
  ['Akari','#ff5459','Geisterflamme','flame',1.03,.98,5,
    ['warp','Irrlicht','Teleportiere dich und hinterlasse eine Flammenfalle.'],
    ['fox','Geisterfunken','Entfessle zwei lenkbare Feuergeister.'],
    ['phoenix','Feuerschwingen','Eine Nova stößt alle Gegner zurück und heilt dich.']],
  ['Zero','#00eed5','Cyber-Ninja','blade',1.1,.94,23,
    ['phase','Phasenklinge','Verschwinde kurz und schneide durch dein Ziel.'],
    ['beam','Photonenschub','Halte die Taste, um einen Plasmastrahl aufzuladen.'],
    ['nova','Systembruch','Setze drei pulsierende Energieringe frei.']],
  ['Wukong','#ffb62e','Affenkönig','sun',1.12,.93,33,
    ['rod','Wolkenstab','Der goldene Stab verlängert sich schlagartig nach vorn.'],
    ['fan','Goldsplitter','Feuere drei Splitter deines Stabs in einem Fächer ab.'],
    ['army','Himmlischer Aufruhr','Deine Doppelgänger rammen den Boden und kämpfen mit dir.']],
  ['Anubis','#1fe4ef','Seelenwächter','orbit',.98,1,5,
    ['pull','Totenwaage','Ziehe nahe Gegner in die Reichweite deiner Fäuste.'],
    ['drain','Seelenraub','Ein Fluch verfolgt dein Ziel und heilt dich bei einem Treffer.'],
    ['tomb','Letztes Urteil','Sperre Feinde in eine Pyramide aus Seelenfeuer ein.']],
  ['Thor','#71a6ff','Donnergott','bolt',.93,1.16,8,
    ['rise','Donnerfaust','Ein gewaltiger Sprungschlag reißt dein Ziel mit nach oben.'],
    ['strike','Blitzruf','Rufe einen Blitz an die Position deines Gegners.'],
    ['tempest','Weltensturm','Drei Donnerwellen entladen sich über deinen Gegnern.']],
  ['Medusa','#63ed70','Gorgone','orbit',1.02,.97,9,
    ['coil','Natternbiss','Schnelle Bisse halten dein Ziel kurz fest.'],
    ['poison','Giftsplitter','Drei giftige Splitter verursachen verzögerten Schaden.'],
    ['stone','Steinblick','Versteinere Gegner in Blickrichtung und sprenge ihren Panzer.']],
  ['Hades','#ab75ff','Fürst der Tiefe','flame',1,1,6,
    ['warp','Totentor','Gleite in die Dunkelheit und hinterlasse einen Flammenkreis.'],
    ['rain','Höllenregen','Lass drei brennende Schatten auf dein Ziel fallen.'],
    ['hell','Unterwelt','Höllenfeuer bricht unter deinen Feinden hervor.']],
  ['Athena','#ffdf80','Strategin','blade',1.02,1,20,
    ['shield','Schildsturm','Schütze dich während eines kraftvollen Vorstoßes.'],
    ['return','Sonnenrad','Wirf deinen goldenen Schild und fange ihn wieder auf.'],
    ['aegis','Ägis','Verstoße Gegner, werde kurz unverwundbar und heile dich.']],
  ['Susanoo','#39c1ff','Sturmgott','wind',1.04,.98,24,
    ['spin','Taifun','Wirble mit dem Sturmschwert durch deine Gegner.'],
    ['double','Orkanschnitt','Schicke zwei Windklingen nacheinander los.'],
    ['typhoon','Auge des Sturms','Ein Wirbel zieht Gegner zu dir und schleudert sie hoch.']],
  ['Amaterasu','#ff6050','Sonnengöttin','sun',1,1.07,8,
    ['flare','Morgenrot','Ein blendender Ring aus Licht stößt Gegner zurück.'],
    ['beam','Zenit','Bündele Sonnenlicht in einem aufladbaren Strahl.'],
    ['dawn','Sonnenaufgang','Eine Sonne steigt über dir auf und zieht Feinde nach oben.']],
  ['Merlin','#6275ff','Sternenmagier','orbit',.98,.97,9,
    ['blink','Raumfalte','Falte die Distanz zum Ziel und treffe es von hinten.'],
    ['stars','Sternbilder','Drei magische Sterne verfolgen deinen Gegner.'],
    ['comet','Kometenschauer','Beschwöre eine Kette explodierender Kometen.']],
  ['Arthur','#ffdf41','König der Tafelrunde','blade',.99,1.04,26,
    ['lunge','Königsstoß','Stoße mit der Spitze des Schwerts weit nach vorn.'],
    ['wave','Lichtklinge','Schlage einen großen Lichtbogen quer durch die Arena.'],
    ['crown','Excalibur','Eine riesige Lichtklinge fällt vom Himmel auf dein Ziel.']],
  ['Loki','#21ff96','Listgott','wind',1.14,.92,16,
    ['swap','Rollentausch','Tausche die Position mit deinem Ziel und hinterlasse eine Falle.'],
    ['fox','Rabenpaar','Zwei magische Raben jagen den nächsten Feind.'],
    ['trick','Rabenlist','Täusche dein Ziel mit Spiegelbildern und schlage aus dem Hinterhalt zu.']],
  ['Ra','#ff832d','Sonnenfalke','sun',1.06,1,4,
    ['vault','Falkensturz','Springe diagonal nach vorn durch dein Ziel.'],
    ['sun','Sonnenscheibe','Eine glühende Scheibe fliegt durch alle Gegner.'],
    ['eclipse','Sonnenfinsternis','Zwei horizontale Sonnenstrahlen durchqueren die Arena.']]
].map(([name,color,title,icon,speed,power,reach,...moves],index)=>({
  index,id:name.toLowerCase(),name,color,title,icon,speed,power,reach,
  moves:moves.map(([id,name,info])=>({id,name,info})),flip:index%2
}));
const eyeX=[58,46,55,54,59,50,57,53,55,54,55,61,63,57,61,58,59,64,58,54,55,56,61,57,60,51,62,55,57,64,56,57,54,51,55,53,57];
const stages=['Abendtempel','Neon City','Frostgipfel','Lavakessel','Lichterfest','Bambushain','Blutmond','Himmelspalast'];
const modes=['Duell','Jeder gegen jeden','Jeder gegen jeden','Teamkampf','Bosskampf'];
const sizes=[2,3,4,4,4];
const diffs=['Leicht','Mittel','Schwer','Extrem','Alptraum'];
const slotColors=['#27caff','#ff4944','#6dec98','#ffcb37'];
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const pick=list=>list[Math.floor(Math.random()*list.length)];
// Nur sichtbare Helden und Arenen laden. Der Renderer nutzt dieselben Bilder.
const artCache=new Map();
// Für Rin (Held 36) gibt es noch kein gemaltes Portrait. Bis hero36.webp
// vorliegt, trägt sie ein Emblem in ihrer Farbe, damit keine Anzeige leer bleibt.
const rinEmblem='data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480"><rect width="480" height="480" fill="#101208"/><circle cx="240" cy="240" r="150" fill="none" stroke="#a3e635" stroke-width="26"/><circle cx="240" cy="240" r="104" fill="none" stroke="#a3e635" stroke-width="10" opacity=".55"/><text x="240" y="292" font-family="Arial,sans-serif" font-size="150" font-weight="700" fill="#a3e635" text-anchor="middle">R</text></svg>');
function artImage(key){
  if(!artCache.has(key)){
    const image=new Image();
    image.decoding='async';
    image.src=key==='hero36'?rinEmblem:'/assets/rift-rush/v1/'+key+'.webp';
    artCache.set(key,image);
  }
  return artCache.get(key)
}
const heroImage=i=>artImage('hero'+i);
const stageImage=i=>artImage('stage'+i);
const actions=['left','right','jump','down','dash','light','heavy','skill','range','ult','guard'];
const labels=['Links','Rechts','Springen ×2','Fallen / Durch Plattform','Dash / Abbrechen','Kombo ×3','Schwerer Schlag','Technik 1','Technik 2','Ultimate','Block / Parade'];
const defaults=[
  'KeyA KeyD KeyW KeyS ShiftLeft KeyJ KeyK KeyU KeyI KeyO KeyL',
  'ArrowLeft ArrowRight ArrowUp ArrowDown ShiftRight Numpad1 Numpad2 Numpad4 Numpad5 Numpad6 Numpad3',
  'KeyF KeyH KeyT KeyG KeyY KeyV KeyB KeyR KeyZ KeyN KeyC',
  'Digit7 Digit9 Digit8 Digit0 Minus KeyM Comma KeyP BracketLeft BracketRight Period'
].map(keys=>keys.split(' '));
const padLabels=['←','→','A','↓','RT','X','Y','LB','RB','B','LT'];
const padIndices=[14,15,0,13,7,2,3,4,5,1,6];
function keyLabel(code){
  return ({ArrowUp:'↑',ArrowDown:'↓',ArrowLeft:'←',ArrowRight:'→',ShiftLeft:'L-Shift',ShiftRight:'R-Shift',Period:'.',Comma:',',Minus:'ß',Equal:'´',Backquote:'^',Backslash:'#',IntlBackslash:'<',NumpadAdd:'Num +',NumpadSubtract:'Num –',NumpadMultiply:'Num ×',NumpadDivide:'Num ÷',NumpadDecimal:'Num ,',NumpadEnter:'Num ↵',KeyZ:'Y',KeyY:'Z',BracketLeft:'Ü',BracketRight:'+',Slash:'–',Space:'Leertaste',Semicolon:'Ö',Quote:'Ä',ControlLeft:'L-Strg',ControlRight:'R-Strg'})[code] || code.replace('Key','').replace('Digit','').replace('Numpad','Num ');
}
const loadData=(id,def)=>{try{return JSON.parse(localStorage.getItem('rift.'+id))??def}catch{return def}};
const saveData=(id,val)=>{try{localStorage.setItem('rift.'+id,JSON.stringify(val))}catch{}};
let bindings=loadData('keys',defaults.map(row=>row.slice()));
const prefs={sfx:64,music:0,fps:true,smooth:true,full:false,chaos:true,track:0,mute:false,shake:true,low:false,touch:'auto',simple:true,joystick:true,numbers:true,blood:true,fractures:true,...loadData('prefs',{})};
// Die alte Version speicherte auch ohne Musikauswahl automatisch 68 % auf „Auto“.
if(!prefs.audioVersion){
  if(prefs.track===0&&prefs.music===68)prefs.music=0;
  prefs.audioVersion=1;
}
const stats={played:0,wins:0,kos:0,combo:0,arcade:0,clears:0,ults:0,parries:0,heroes:[],...loadData('stats',{})};
