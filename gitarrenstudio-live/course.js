// Kurslogik ohne Browserabhängigkeit. Ein Übungstag kann mehrere Versuche enthalten.
(() => {
'use strict';
const names={listen:'Mithören',strings:'Saiten',songs:'Stücke',groove:'Groove',band:'Band',camera:'Kamera'};
const levels=['start','plus','pro'],styles=['akustik','blues','rock','latin'];
const limit=(x,l,h,base)=>Number.isFinite(x)?Math.max(l,Math.min(h,Math.round(x))):base;
const today=(d=new Date())=>[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const validDay=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s+'T00:00Z'))&&new Date(s+'T00:00Z').toISOString().startsWith(s+'T');
const short=(s,n)=>typeof s==='string'?s.slice(0,n):'';
const cleanRow=r=>({day:short(r.day,10),skill:r.skill,label:short(r.label,68),detail:short(r.detail,260),
 score:limit(r.score,0,100,null),bpm:limit(r.bpm,30,240,null)});
function restore(raw){
 const s=raw&&typeof raw==='object'?raw:{};
 return {level:levels.includes(s.level)?s.level:'start',style:styles.includes(s.style)?s.style:'akustik',
 bpm:limit(s.bpm,45,135,72),latency:limit(s.latency,0,500,0),favorite:short(s.favorite,35),
 days:[...new Set((Array.isArray(s.days)?s.days:[]).filter(validDay))].sort().slice(-3650),
 history:(Array.isArray(s.history)?s.history:[]).filter(x=>x&&Object.hasOwn(names,x.skill)&&validDay(x.day)).slice(-130).map(cleanRow),
 extras:s.extras&&typeof s.extras==='object'&&!Array.isArray(s.extras)?s.extras:{},
 badges:[...new Set((Array.isArray(s.badges)?s.badges:[]).filter(x=>Number.isInteger(x)&&x>0&&x<=365))]};
}
function record(s,r,day=today()){
 if(!r||!Object.hasOwn(names,r.skill)||!validDay(day))return;
 if(!s.days.includes(day)){s.days.push(day);s.days.sort();s.days=s.days.slice(-3650)}
 s.history.push(cleanRow({...r,day}));
 s.history=s.history.slice(-130);
}
// 13 Blöcke mit vier musikalischen Schwerpunkten und jeweils sieben Übetagen.
const curriculum=[
 ['Sauber beginnen','Leersaiten','Gleichmäßige Anschläge','Pausen','Saitenwechsel'],
 ['Greifhand','Kurze Wege','Saubere Bundlage','Druck lösen','Lautstärke halten'],
 ['Rhythmus','Drei Kicks, eine Snare','Gegenakzente','Zwischenschläge','Leise Schläge'],
 ['Phrasierung','Tonlängen','Frage und Antwort','Atmen zwischen Phrasen','Echo'],
 ['Mehrstimmigkeit','Bordun','Wechselbass','Oberstimme','Stimmen verbinden'],
 ['Klangfarbe','Steg und Schallloch','Daumen und Finger','Dämpfen','Anschlagwinkel'],
 ['Bindungen','Hammer-on','Pull-off','Slide','Gebundene Figuren'],
 ['Intonation','Unisono','Bending','Vibrato','Rückkehr zum Ausgangston'],
 ['Zusammenspiel','Bass hören','Klick auf zwei und vier','Dynamik mit der Band','Stummer Takt'],
 ['Improvisation','Zwei Töne','Motiv verschieben','Eine Note austauschen','Antwort erfinden'],
 ['Percussion','Snap und Tap','Ghost Notes','Unabhängige Hände','Synkopen'],
 ['Arrangement','Intro','Kontraste','Übergänge','Schluss'],
 ['Bühne','Ohne Blick aufs Griffbrett','Ein Durchlauf','Fehler auffangen','Generalprobe']
];
const weeks=[
 'Klingen E, A und D einzeln aus, ohne dass eine Nachbarsaite mitschwingt?',
 'Wie nah kommen sich vier Anschläge in ihrer Lautstärke?', 'Wo bleibt echte Stille, wenn der Finger das Ende des Tons bestimmt?',
 'Wie klingt der Übergang zwischen zwei benachbarten Saiten mit möglichst kurzem Weg?',
 'Welche Finger können beim Wechsel zwischen C und Am liegen bleiben?', 'Wie wenig Druck reicht direkt hinter dem Bundstäbchen für einen klaren Ton?',
 'Wie leise ist der Moment, in dem die Hand den Griff löst?', 'Bleibt das gegriffene E auf der D-Saite so deutlich wie das offene G?',
 'Die Hand federt nach dem dritten Kick zurück. Wie entspannt kommt die Snare auf vier?', 'Wie verändert sich der Groove mit Gewicht auf der Zwei?',
 'Der Fuß hält die Viertel. Was passiert, wenn die Hand nur auf den „und“ spielt?', 'Wie leise darf die Zwei sein, während der Puls stehen bleibt?',
 'Wie verändert ein früher gedämpfter erster Ton die Wirkung des zweiten?', 'Eine kleine Melodie steigt auf, die Antwort sinkt. Wo endet die Frage?',
 'Wie viel Stille braucht die Melodie vor dem nächsten Einsatz?', 'Wie klingt dieselbe Melodie beim zweiten Mal halb so laut?',
 'Eine leere Basssaite klingt unter zwei hohen Tönen weiter. Welche Farbe gibt sie der Melodie?', 'Im E-Moll-Griff wechseln tiefe E- und D-Saite. Wie gleichmäßig pendelt dein Daumen?',
 'Kann die höchste Note eines Griffs über den leisen Begleitstimmen schweben?', 'Wie klingt der Wechsel von C nach Am mit durchgehendem C auf der H-Saite?',
 'Wie klingt derselbe Ton einmal nahe am Steg und einmal über dem Schallloch?', 'Welchen Unterschied hörst du zwischen Daumen und Zeigefinger auf derselben Saite?',
 'Ein sanfter Handballen am Steg verkürzt den Bass. Bleibt die Melodie offen?', 'Wie wenig Nagel reicht für einen hellen Anfang ohne Kratzen?',
 'Auf der hohen e-Saite klingt erst das offene E, dann das G durch Aufsetzen im dritten Bund. Wie deutlich beginnt das G?',
 'Vom G im dritten Bund geht es durch leichtes Abziehen zum offenen E. Wie gleich laut klingen beide?',
 'Auf der H-Saite verbindet ein Gleiten vom ersten zum dritten Bund C und D. Bleibt der Ton unterwegs hörbar?',
 'Wie rund klingt die Folge null, drei, null auf der dünnen e-Saite mit nur einem Anschlag?',
 'Wie ähnlich klingen die leere H-Saite und das H im vierten Bund der G-Saite nacheinander?',
 'Das G im dritten Bund der hohen e-Saite ist dein Vorbild. Erreicht das Fis im zweiten Bund mit einem sanften Ziehen dieselbe Höhe? Bei Spannung ist eine Pause sinnvoll.',
 'Ein ruhiger Ton kommt vor dem schmalen Vibrato. An welcher Stelle beginnt die Bewegung?',
 'Findet ein leicht gezogener Ton beim Lösen zu seiner Ausgangshöhe zurück?',
 'Was spielt der Bass beim Akkordwechsel? Eine einzige Melodienote pro Takt lässt dafür Platz.',
 'Wie fühlt sich ein Puls an, wenn nur zwei und vier einen Akzent haben?', 'Kannst du die Begleitung noch deutlich hören, während du selbst lauter wirst?',
 'Ein Takt darf innerlich weiterlaufen. Wie genau findest du die nächste Eins?',
 'Welche Frage entsteht aus nur zwei Tönen und einer Pause?', 'Wie klingt dein Motiv eine Achtel später über demselben Puls?',
 'Ein einziger neuer Schlusston verändert oft die ganze Aussage. Welcher klingt für dich offen?', 'Wie kurz darf die Antwort sein, damit sie noch zur Frage passt?',
 'Wie unterscheidet sich ein sanfter Tap auf dem Schlagbrett von einem leichten Schnappen der Saite?',
 'Wie leise kann ein Zwischenschlag sein, ohne den nächsten Hauptschlag zu verschieben?',
 'Eine Hand klopft Viertel auf den Oberschenkel, die andere tippt nur die Zwischenschläge. Wann wird es locker?',
 'Ein Akzent auf dem „und“ nach zwei klingt über die Drei hinweg. Hält dein Fuß den Puls?',
 'Welche ersten zwei Takte verraten schon die Stimmung des Stücks?', 'Wie wirkt derselbe Abschnitt nach einer leisen Wiederholung?',
 'Die letzte Note vor dem Wechsel gehört schon zur nächsten Phrase. Wie verbindet sie die beiden?',
 'Welche Wirkung hat ein gemeinsam gedämpfter Schluss nach vier Schlägen?',
 'Bei einer vertrauten Figur kann der Blick kurz vom Griffbrett wegwandern. Bleibt die Hand locker?',
 'Wie fühlt sich ein Durchgang vom ersten bis zum letzten Ton an?', 'Eine ausgelassene Note darf vorbeiziehen. Wo findest du wieder in den Takt?',
 'Wie gelassen klingt die erste Phrase nach einem innerlich gezählten Takt?'
];
const activities=[
 ['listen','Dein Ausgangspunkt','Eine kurze eigene Phrase reicht als Ausgangspunkt.'],
 ['strings','Klangprobe','Wie klingen die Saiten einzeln vor dem Zusammenspiel?'],
 ['groove','Puls finden','Die gleiche Idee lässt sich auch mit Handballen und Fingern spielen.'],
 ['songs','Auf ein Stück übertragen','Zwei Takte genügen für eine kleine Schleife.'],
 ['camera','Bewegung beobachten','Ein Vergleich in Zeitlupe oder vor dem Spiegel zeigt die Wege deiner Hand.'],
 ['band','Mit der Band','Mit einer Pause zwischen zwei Antworten hörst du den Bass besser.'],
 ['listen','Wochenvergleich','Was klingt nach dieser Woche leichter als beim ersten Versuch?']
];
// Zwei Ergebnisse derselben Aufgabe. Unbewertete Versuche bleiben neutral.
function pair(state,skill,day){
 const rows=state.history.slice(-16).filter(r=>r.day<=day&&r.skill===skill&&r.score!==null).slice(-2);
 return rows.length===2&&rows[0].label===rows[1].label?rows:[];
}
function tempo(state,skill,day=today()){
 const rows=pair(state,skill,day);
 const base=state.bpm;
 const change=!rows.length?0:rows.every(r=>r.score>=90)?5:rows.every(r=>r.score<75)?-10:0;
 return limit(base+change,45,135,72);
}
function plan(state,day=today(),preview){
 const started=state.days.filter(d=>d<day).length;
 const n=limit(preview,1,365,started%365+1);
 const w=Math.floor((n-1)/7),block=curriculum[Math.floor(w/4)],i=(n-1)%7;
 const last=state.history.slice(-16).filter(r=>r.day<=day);
 const weak=Object.keys(names).map(k=>pair(state,k,day))
  .filter(g=>g.length===2&&g.every(r=>r.score<75)).sort((a,b)=>last.indexOf(b[1])-last.indexOf(a[1]))[0]?.[1];
 const final=n===365;
 const [task,action,goal]=final?['band','Dein Konzert','Eine kleine Setliste, ein ruhiger Auftakt und ein klarer Schluss.']:activities[i];
 const category=block?.[0];
 const skill=final?'band':i===0&&category==='Rhythmus'?'groove':i===0&&category==='Percussion'?'groove':task;
 return {n,week:Math.min(52,w+1),category:category||'Finale',topic:final?'Deine Bühne':block[1+w%4],
 action,skill,goal,tip:weeks[w]||'Welche Stelle möchtest du deinem Publikum noch einmal vorspielen?',
 speed:tempo(state,skill,day),weak,done:state.days.includes(day),target:final?'concert':i===5?'echo':''};
}
// Kurze Signaltöne mit bekannten Abständen. Ein isolierter Impuls genügt nie.
function delay(peaks,starts){
 const shifts=[];
 for(const t of starts){
  const picks=peaks.filter(p=>p>=t&&p<t+.49);
  if(picks.length===1)shifts.push(Math.round((picks[0]-t)*1000));
 }
 if(shifts.length<3)return null;
 shifts.sort((a,b)=>a-b);
 const med=shifts[Math.floor(shifts.length/2)];
 return shifts.filter(x=>Math.abs(x-med)<26).length>=3?med:null;
}
globalThis.BeatPath={names,levels,styles,restore,plan,record,today,delay,tempo};
})();
