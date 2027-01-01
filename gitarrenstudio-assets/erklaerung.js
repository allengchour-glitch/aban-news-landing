/* Erklär-System für Fortgeschrittene (NEU, von Muse, 26.12.2026)
 * Besitzer-Punkt 13:06: «gute erklärung für fortgeschrittene».
 * Problem: Die bisherigen Erklärungen bleiben auf Anfänger-Niveau
 * (welcher Griff, was tun). Ab Stufe Profi braucht es Tiefe.
 *
 * Lösung: 6 Erklär-Schichten pro Übung, aus den ECHTEN Daten abgeleitet
 * (Akkord/Folge, Muster, Tempo, Anschlag, Stufe):
 *   1 Ziel · 2 Warum (Theorie) · 3 Technik im Detail · 4 Musikalität ·
 *   5 Profi-Fehler & Kontrolle · 6 So üben Profis.
 * Inhalte sind Bausteine pro Übungs-TYP (wechsel, einzelsaiten, rhythmus,
 * anschlag, profi-etuede, dynamik), parametrisiert mit den echten Daten.
 * Kein erfundenes Wissen über fremde Stücke; allgemeines, fachlich
 * korrektes Gitarren-Wissen (Standard-Griffe Em/Am aus dem Kurs).
 *
 * Stufen-Logik: Einstieg/Aufbau = nur Schicht 1 (nicht überladen,
 * Regel «nur das Nötigste»). Profi = 1–3 offen, 4–6 aufklappbar.
 * Meisterklasse/Ultra Profi = 1–4 offen, 5–6 aufklappbar, und Daniel
 * begründet auch Korrekturen mit dem Warum (siehe premium.js/live-gespraech.js).
 *
 * Ehrlichkeit in Schicht 5: Es steht getrennt da, was der Schüler selbst
 * prüfen kann und was der Toncheck wirklich misst (Timing, Tonhöhe/
 * Akkordklang, grob Pegel) – und was er NICHT misst (Fingerdruck,
 * Handgelenk-Winkel, Anschlagposition). Dafür gibt es die Selbst-Kontrolle.
 */
'use strict';

const ERK_SCHICHTEN = [
  { nr: 1, key: 'ziel', name: 'Ziel' },
  { nr: 2, key: 'warum', name: 'Warum – die Theorie dahinter' },
  { nr: 3, key: 'technik', name: 'Technik im Detail' },
  { nr: 4, key: 'musikalitaet', name: 'Musikalität' },
  { nr: 5, key: 'fehler', name: 'Profi-Fehler & Kontrolle' },
  { nr: 6, key: 'ueben', name: 'So üben Profis' },
  { nr: 7, key: 'feinschliff', name: 'Feinschliff (nur Ultra Profi)' },
];
const ERK_TYPEN = ['wechsel', 'einzelsaiten', 'rhythmus', 'anschlag', 'profi-etuede', 'dynamik'];

/* ---------- Kontext-Helfer ---------- */
function _akk(ctx) { return Array.isArray(ctx.akkorde) && ctx.akkorde.length ? ctx.akkorde : ['Em', 'Am']; }
function _folge(ctx) {
  if (Array.isArray(ctx.folge) && ctx.folge.length) return ctx.folge;
  return _akk(ctx);
}
function _folgeText(ctx) { return _folge(ctx).join(' → '); }
function _bpm(ctx) { return Number.isFinite(ctx.bpm) ? ctx.bpm : 68; }

/** Kontext aus einer Meisterklasse-Etappe (MK_ETAPPEN_STAND aus meisterklasse.js). */
function kontextAusEtappe(e) {
  const basis = { titel: e.titel, bpm: e.bpm, stufe: 'meisterklasse' };
  switch (e.id) {
    case 'pro-05': return { ...basis, typ: 'anschlag', akkorde: ['Em'], folge: ['Em'], muster: 'Daumen-Anschlag' };
    case 'pro-06': return { ...basis, typ: 'wechsel', akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], muster: 'Schlag', wechsel: 'je Takt' };
    case 'pro-07': return { ...basis, typ: 'rhythmus', akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], muster: 'Achtel mit versetzten Akzenten' };
    case 'pro-08': return { ...basis, typ: 'rhythmus', akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], muster: 'Achtel mit Auftakt' };
    default: return { ...basis, typ: 'profi-etuede', akkorde: ['Em', 'Am'], folge: ['Em', 'Am'], muster: 'Schlag', abschnitte: ['A', 'B'] };
  }
}

/** Kontext aus einer Etüde der Premium-Bibliothek (premium.js: etuedenBibliothek). */
function kontextAusEtuede(e) {
  let typ = { zupfen: 'einzelsaiten', achtel: 'rhythmus', viertel: 'rhythmus', schlag: 'anschlag', pop: 'anschlag' }[e.muster] || 'anschlag';
  if (Array.isArray(e.folge) && e.folge.length > 1 && (e.muster === 'schlag' || e.muster === 'viertel')) typ = 'wechsel';
  if ((e.stufe === 'profi' || e.stufe === 'meisterklasse' || e.stufe === 'ultra-profi') && Array.isArray(e.abschnitte) && e.abschnitte.length > 1) typ = 'profi-etuede';
  if (e.dynamik && e.stufe === 'ultra-profi') typ = 'dynamik';
  return { typ, titel: e.titel, akkorde: e.akkorde, folge: e.folge, bpm: e.bpm, muster: e.muster,
    wechsel: e.wechsel, dynamik: e.dynamik, abschnitte: e.abschnitte, stufe: e.stufe };
}

/* ---------- Schicht 1: Ziel (für alle Stufen) ---------- */
function _ziel(ctx) {
  const teile = [];
  if (ctx.titel) teile.push('«' + ctx.titel + '»');
  teile.push(_folgeText(ctx) + (ctx.muster ? ' im Muster ' + ctx.muster : '') + ' bei ' + _bpm(ctx) + ' BPM');
  teile.push('ohne Stopp, im Takt und mit sauberem Klang spielen – das ist das Ziel dieser Übung.');
  return 'Ziel: ' + teile.join(' – ').replace(' – ohne', ' ohne').replace(' BPM ohne', ' BPM ohne');
}

/* ---------- Schichten 2–6 je Typ (Bausteine, parametrisiert) ---------- */
const ERK_TEXTE = {
  wechsel: {
    warum: c => 'Beide Akkorde sind Moll-Akkorde: ' + _akk(c)[0] + ' besteht aus Grundton, kleiner Terz und Quinte, und genau die kleine Terz macht den dunklen, ernsten Klang. Der Wechsel ' + _folgeText(c) + ' ist eine Bewegung weg von der Ruhe und wieder zurück – dein Ohr erwartet nach dem Weggehen die Rückkehr, und diese Erwartung ist die Spannung, die Musik trägt. Rhythmisch zählt dabei nur eines: Der neue Akkord muss exakt auf der Eins des neuen Takts stehen, sonst zerfällt die Form, egal wie sauber die Griffe sind.',
    technik: c => 'Der Trick beim Wechsel ' + _folgeText(c) + ' ist Bewegungs-Ökonomie: Die Finger auf Bund 2 wandern als Block gemeinsam eine Saitengruppe weiter, statt dass jeder Finger einzeln neu sucht. Greife immer knapp hinter dem Bundstäbchen und nur mit so viel Druck, dass die Saite gerade sauber klingt – mehr Druck macht dich langsamer und verstimmt den Ton nach oben. Löse den alten Griff erst im letzten Moment: Während die Schlaghand den letzten Schlag des Takts spielt, sind die Finger schon unterwegs, und auf der Eins stehen sie.',
    musikalitaet: c => 'Ein Wechsel ist kein Loch im Stück, sondern eine Phrase: Lass den letzten Ton des alten Akkords in den neuen hinüberklingen, statt alles abzuwürgen. Spiele die Eins nach dem Wechsel minimal betonter – so hört man die neue «Stufe» der Musik. Und entscheide bewusst, ob du exakt auf dem Beat wechselst oder den neuen Akkord einen Hauch vorher «anatmest»; auf dem Beat ist die Regel, alles andere ist Ausdruck, wenn es Absicht ist.',
    fehler: c => 'Typische Profi-Fehler hier: Alle Finger heben gleichzeitig ab (langer Weg, spätes Ankommen), der Wechsel kommt aus Angst zu früh und klaut dem alten Akkord seinen letzten Schlag, oder die Bass-Saite des neuen Akkords fehlt, weil der Block nicht vollständig ankommt. Selbst prüfen kannst du das mit dem Metronom: Spiele nur den Wechsel auf den Zählzeiten 4 und 1 im Kreis und nimm dich auf – Pausen hörst du in der Aufnahme gnadenlos. Der Toncheck misst ehrlich dein Timing in Millisekunden und ob der Zielakkord als Klang ankommt; Fingerdruck und Fingerwege sieht er nicht – dafür ist die Aufnahme und dein Blick auf die Griffhand da.',
    ueben: c => 'Übe nur den Wechsel, nicht das ganze Stück: zwei Takte ' + _akk(c)[0] + ', zwei Takte ' + (_akk(c)[1] || _akk(c)[0]) + ', dann je ein Takt, dann der Wechsel auf jede Eins. Arbeite mit der Tempo-Leiter: Starte 10 BPM unter deinem sicheren Tempo und steigere erst, wenn der Wechsel dreimal in Folge ohne Loch gelingt, bis ' + _bpm(c) + ' BPM. Als Profi-Variante stellst du das Metronom nur auf die Zählzeiten 2 und 4 – die Eins musst du selbst tragen. Zum Schluss den Wechsel in ein Stück einbauen und einmal ganz durchspielen, ohne anzuhalten.',
  },
  einzelsaiten: {
    warum: c => 'Wenn jede Saite einzeln klingt, liegt der Akkord offen vor dir: Grundton, Terz und Quinte nacheinander statt als Block. Dein Ohr lernt so den Aufbau von ' + _akk(c).join(' und ') + ' von innen – und genau dieses Hören brauchst du später, um Melodien auf Akkorden zu finden. Rhythmisch ist die Einzelsaite unbarmherzig: Jeder Ton hat seinen festen Platz in der Unterteilung, ein verrutschter Finger ist sofort ein falscher Melodieton.',
    technik: c => 'Arbeite mit vorbereiteten Fingern: Der nächste Finger liegt schon über seiner Saite, bevor der vorige Ton verklungen ist («planting»). Der Daumen führt die tiefen Saiten, Zeige- und Mittelfinger wechseln sich auf den hohen Saiten ab, statt dass ein Finger alles hüpft. Achte auf den Anschlagwinkel: eher durch die Saite hindurch als von ihr weg, und dämpfe mit dem Handballen nur die Saiten, die wirklich stören – pauschales Dämpfen macht den Klang klein.',
    musikalitaet: c => 'Bei Einzelsaiten bist du Melodie und Begleitung zugleich: Der tiefste Ton auf der Eins ist dein Bass und darf tragen, die oberste Note ist deine Melodie und bekommt minimal mehr Gewicht. Lass die Töne ineinander klingen, wo sie zum selben Akkord gehören – das ergibt den vollen, harfenartigen Klang. Eine bewusste Verzögerung um einen Hauch auf dem Melodieton kann singen; unabsichtliches Schwanken wirkt dagegen wie Unsicherheit.',
    fehler: c => 'Typisch: Eine Nachbarsaite klingt ungewollt mit, der Ringfinger dämpft aus Versehen die Melodiesaite, oder das Tempo bricht an der immer gleichen Saiten-Kombination ein. Selbst prüfen: Spiele die Folge einmal nur mit Blick auf die Griffhand in Zeitlupe und einmal mit geschlossenen Augen – was du nicht blind triffst, sitzt noch nicht. Der Toncheck kann die Tonhöhe jeder Einzelsaite prüfen und dein Timing messen; Anschlagwinkel und ungewolltes Dämpfen hört er nur begrenzt – die Aufnahme mit dem Handy entlarvt beides zuverlässig.',
    ueben: c => 'Übe die Saitefolge als Schleife von zwei Takten, erst halb so schnell wie ' + _bpm(c) + ' BPM, und steigere in 4er-Schritten auf der Tempo-Leiter. Baue Metronom-Lücken ein: vier Takte mit Klick, vier Takte ohne – bleibst du synchron, sitzt das innere Tempo. Dann die Folge rückwärts spielen und in ein Stück einbauen, damit aus der Übung Musik wird. Zehn konzentrierte Minuten mit Schleife schlagen eine halbe Stunde Durchspielen mit Fehlern.',
  },
  rhythmus: {
    warum: c => 'Rhythmus ist Unterteilung: Bei ' + _bpm(c) + ' BPM dauert ein Viertel ' + Math.round(60000 / _bpm(c)) + ' Millisekunden, und dein Muster (' + (c.muster || 'Schlagmuster') + ') teilt diesen Puls in gleichmässige Teile. Akzente verschieben den gefühlten Schwerpunkt – versetzte Akzente spielen mit der Erwartung des Ohrs, und ein Auftakt ist nichts anderes als ein Zielschuss auf die nächste Eins. Wer die Unterteilung innerlich hört, bleibt auch ohne Metronom im Takt.',
    technik: c => 'Die Schlaghand bleibt in ständiger, gleichmässiger Bewegung – auch in den Pausen, als Geisterschlag ohne Saitenkontakt. So kommt jeder Anschlag aus derselben Bewegung und nie aus dem Stand. Akzente entstehen aus etwas mehr Unterarm-Drehung, nicht aus Verkrampfen; gedämpfte Schläge entstehen durch leichtes Auflegen der Finger oder des Handballens direkt nach dem Anschlag. Das Handgelenk bleibt locker: Sobald es fest wird, wird das Timing hart und ungenau.',
    musikalitaet: c => 'Groove ist kontrollierte Ungenauigkeit: Profis legen Melodie-Anschläge bewusst einen Hauch hinter den Beat (entspannt, «laid back») oder treiben vor dem Refrain minimal an. Entscheide dich pro Stück für eine Haltung, statt zufällig zu schwanken. Lass zwischen den Akzenten Luft – die Pausen sind Teil des Musters, und ein sauber gedämpfter Schlag ist ein Klang, kein Fehler.',
    fehler: c => 'Die Klassiker: Bei Akzenten schneller werden (der Körper verwechselt laut mit schnell), Pausen unbewusst ausfüllen und vor der Eins «anstossen». Selbst prüfen: Tippe mit dem Fuss ehrlich Viertel mit und nimm dich auf; in der Aufnahme hörst du sofort, ob die Akzente sitzen oder hetzen. Der Toncheck misst deine Abweichung in Millisekunden pro Schlag und zeigt dir so die Wahrheit über dein Timing; ob es groovt, misst kein Gerät – das entscheidet die Aufnahme und dein Fuss.',
    ueben: c => 'Stelle das Metronom nur auf 2 und 4 ein – so trägst du die Eins selbst, wie in einer Band mit Schlagzeug. Übe das Muster als Schleife, zuerst auf gedämpften Saiten (nur Rhythmus, kein Griff), dann mit ' + _folgeText(c) + '. Auf der Tempo-Leiter gilt: Erst wenn das Muster bei ' + _bpm(c) + ' BPM dreimal gleich klingt, ist es deins. Zum Schluss aufnehmen und mit dem Metronom vergleichen – der Unterschied zwischen Gefühl und Messung ist deine ehrlichste Lehrerin.',
  },
  anschlag: {
    warum: c => 'Der Anschlag entscheidet über die Klangfarbe stärker als der Griff: Dieselbe Saite klingt am Steg hell und hart, über dem Schallloch warm und rund – du spielst also mit der Position deiner Hand ein Klangregister. Beim Daumen-Anschlag (' + (c.muster || 'Anschlag') + ') trägt der Bass das Fundament: Wechselnde Basstöne auf 1 und 3 geben dem Stück seinen Puls, lange bevor eine Melodie dazukommt.',
    technik: c => 'Der Daumen federt aus dem Grundgelenk, nicht aus dem ganzen Arm: anschlagen, sofort entspannen, die Saite frei schwingen lassen. Halte das Handgelenk ruhig und leicht erhöht, damit der Daumen Platz hat und die Finger nicht an den Saiten kleben. Druck und Kraft kommen aus der Geschwindigkeit des Anschlags, nicht aus Muskelspannung – wer drückt, wird langsam und der Ton wird dünn. Bei Tempo gilt: kleiner Weg, frühe Entspannung, Atmung auf der Eins aus.',
    musikalitaet: c => 'Gestalte den Bass wie eine eigene Stimme: Die Eins darf stehen, die Drei darf federn. Spiele dieselbe Stelle einmal nahe am Steg und einmal über dem Schallloch und höre, wie sich die «Szene» verändert – diese Wahl ist Interpretation. Dynamik baust du in Stufen: nicht jeder laute Schlag ist ein Akzent, aber jeder Akzent braucht leisere Schläge um sich herum, um zu wirken.',
    fehler: c => 'Typisch: Der Daumen bleibt nach dem Anschlag auf der nächsten Saite liegen und dämpft sie, das Handgelenk verkrampft bei Tempo, oder der Bass wird lauter, sobald es schwierig wird. Selbst prüfen: Spiele das Muster nur auf leeren bzw. gedämpften Saiten und schau dem Daumen zu – Federn statt Hacken muss man sehen können. Der Toncheck misst Timing und grob den Pegelverlauf; Anschlagwinkel und Klangfarbe misst er nicht – dafür ist die Handy-Aufnahme da, am besten zweimal: nah am Steg und über dem Schallloch.',
    ueben: c => 'Isoliere den Anschlag: fünf Minuten nur das Muster ohne Akkordwechsel, in Zeitlupe und mit Blick auf die Hand. Dann auf der Tempo-Leiter in 4er-Schritten Richtung ' + _bpm(c) + ' BPM, aber jede Stufe erst verlassen, wenn der Klang gleichmässig bleibt – nicht nur das Tempo. Baue Lücken ins Metronom ein (zwei Takte Klick, zwei Takte Stille) und prüfe per Aufnahme, ob dein Bass in der Stille weiterfedert oder einfällt.',
  },
  'profi-etuede': {
    warum: c => 'Ein mehrteiliges Stück (' + (Array.isArray(c.abschnitte) ? c.abschnitte.join('–') : 'A–B') + ') lebt von der Form: Teil A stellt eine Idee vor, Teil B antwortet oder widerspricht, und die Rückkehr von A wirkt wie ein Nachhausekommen. Harmonisch trägt dich die Folge ' + _folgeText(c) + ' durch diese Form – jeder Abschnitt hat dieselben Akkorde, aber eine andere Aufgabe. Wer die Form versteht, spielt nicht Takt für Takt, sondern in Bögen.',
    technik: c => 'Die eigentliche Arbeit sind die Übergänge: Im letzten Takt eines Abschnitts bereitest du Griff und Anschlag des nächsten schon vor, statt an der Nahtstelle neu zu starten. Halte die Wege kurz – gemeinsamer Ankerfinger, wo die Griffe einen Ton teilen, und Handgelenk ruhig, damit die Dynamik-Unterschiede der Abschnitte aus dem Anschlag kommen, nicht aus Zufall. Bei ' + _bpm(c) + ' BPM entscheidet Entspannung zwischen den Schlägen über Ausdauer: Wer dauerhaft drückt, bricht im letzten Abschnitt ein.',
    musikalitaet: c => 'Verpulvere den Höhepunkt nicht im ersten Abschnitt: Baue die Dynamik über die Form – A trägt, B darf heller oder dichter werden, die Rückkehr von A bekommt die Reife des Weges. Phrasiere in Sätzen von vier Takten und «atme» an den Phrasenenden minimal, statt mechanisch durchzurattern. Dein Timing darf an Phrasenenden einen Hauch Raum bekommen; innerhalb der Phrase bleibt es kompromisslos.',
    fehler: c => 'Der häufigste Profi-Fehler: Jeder Abschnitt sitzt einzeln, aber die Nahtstellen holpern – und im Durchlauf ohne Stopp bricht genau dort das Tempo ein. Zweiter Klassiker: Abschnitt B wird unbewusst schneller, weil er sich leichter anfühlt. Selbst prüfen: Nimm einen kompletten Durchlauf auf und höre nur die Übergänge an. Der Toncheck misst Timing und Akkordklang pro Takt und zeigt dir so die schwache Naht in Zahlen; Formgefühl und Ausdruck misst er nicht – das bleibt Aufnahme und ehrliches Ohr.',
    ueben: c => 'Übe in drei Schleifen-Arten: erst jeden Abschnitt einzeln, dann nur die Übergangs-Schleife (letzter Takt von A plus erster Takt von B im Kreis), dann den ganzen Durchlauf ohne Anhalten – Fehler werden notiert, nicht sofort gestoppt. Arbeite die Tempo-Leiter abschnittsweise bis ' + _bpm(c) + ' BPM und nimm jeden dritten Durchlauf auf, um Fortschritt zu hören statt zu hoffen. Genau so wird die Etüde zum Prüfungsstück: ein Durchlauf, eine Messung, eine ehrliche Bewertung.',
  },
  dynamik: {
    warum: c => 'Dynamik ist Bedeutung: Leise erzeugt Nähe, laut setzt den Höhepunkt – ohne leise Stellen wirkt laut nur wie Lärm. Deine Aufgabe hier (' + (c.dynamik || 'Dynamikwechsel') + ') nutzt genau das: Akzente auf 2 und 4 lehnen sich an den Rückschlag eines Schlagzeugs an, und der Wechsel der Anschlagstärke erzählt, welcher Takt «spricht» und welcher «antwortet». Das Ohr folgt Lautstärke-Bögen mehr als einzelnen Tönen.',
    technik: c => 'Lautstärke regelst du über die Anschlagstärke der Schlaghand, nicht über den Griffdruck der Griffhand – die bleibt konstant locker. Übe drei klar getrennte Stufen (leise, mittel, laut) mit demselben Griff ' + _folgeText(c) + ', bis du sie auf Zuruf wechseln kannst. Akzente kommen aus einer kurzen Unterarm-Rotation; wer dafür den ganzen Arm hebt, verliert das Timing. Halte das Handgelenk bei leisen Stellen genauso ruhig – leise heisst kontrolliert, nicht zaghaft.',
    musikalitaet: c => 'Denke in Bögen statt in Schaltern: Ein Crescendo über vier Takte wirkt, ein plötzliches Laut ohne Vorbereitung wirkt wie ein Fehler. Lege fest, wo der Höhepunkt der Etüde ist, und spare dir Kraft bis dorthin. Auch das gehört zur Musikalität: Nach dem lautesten Takt bewusst zurücknehmen – der Kontrast ist die eigentliche Aussage.',
    fehler: c => 'Typisch: Leise Stellen werden unsauber, weil mit der Lautstärke auch die Kontrolle sinkt, und laute Stellen hetzen, weil der Körper laut mit schnell verwechselt. Selbst prüfen: Nimm dieselbe Stelle in drei Stufen auf und vergleiche die Wellenform bzw. den Pegel – Stufen müssen sichtbar und hörbar getrennt sein, das Timing identisch. Der Toncheck kann Pegel grob vergleichen und dein Timing messen; ob die Dynamik musikalisch erzählt, misst er nicht – das entscheidet die Aufnahme.',
    ueben: c => 'Übe die Etüde zuerst komplett in einer Stufe (nur leise), dann nur die Wechsel als Schleife: ein Takt leise, ein Takt laut, bei konstantem Tempo Richtung ' + _bpm(c) + ' BPM. Metronom-Variante für Profis: Klick nur auf 2 und 4, damit Akzente und Rückschlag zusammenfallen müssen. Zum Schluss ein Durchlauf als «Konzert»: keine Stopps, Aufnahme läuft – danach bewertest du dich selbst, bevor Daniel es tut.',
  },
};

/* Schicht 7 «Feinschliff» – nur Ultra Profi: Mikro-Timing, Klang-Details,
 * Ökonomie. Daniel setzt hier das Basiswissen voraus (keine Grundlagen). */
const ERK_FEINSCHLIFF = {
  wechsel: c => 'Feinschliff: Miss deine Wechsel-Lücke in Millisekunden statt nach Gefühl – unter 30 ms Lücke hört kein Publikum mehr einen Wechsel, nur noch Fluss. Arbeite an der Gleichzeitigkeit: Der Block landet als EIN Ereignis, nicht als zwei Finger nacheinander; das prüfst du in der Aufnahme bei halber Geschwindigkeit. Klang-Detail: Die Bass-Saite des Zielakkords darf einen Hauch vor den übrigen Saiten kommen (angedeutetes Arpeggio), das gibt dem Wechsel Richtung, ohne das Timing zu brechen.',
  einzelsaiten: c => 'Feinschliff: Dein Mikro-Timing pro Saite entscheidet, ob es wie eine Linie oder wie Perlen auf einer Schnur klingt – Ziele auf ±20 ms um die Unterteilung. Klang-Detail: Fingerkuppe erzeugt den warmen Ton, Nagelkante den hellen; mische bewusst pro Phrase statt zufällig. Ökonomie: Der ruhende Finger auf der Saite ist dein Anker – jede überflüssige Abhebe-Bewegung kostet dich bei Tempo Genauigkeit.',
  rhythmus: c => 'Feinschliff: Lege dein inneres Raster offen: Spiele das Muster gegen ein Metronom, das nur alle 4 Takte einmal klickt – deine Drift in Millisekunden pro Takt ist deine ehrlichste Zahl. Klang-Detail: Gedämpfte Schläge haben eine eigene Tonhöhe aus dem Dämpf-Zeitpunkt; konstanter Dämpf-Druck macht sie zum Instrument statt zum Geräusch. Ökonomie: Die Geisterschläge werden mit steigendem Tempo kleiner, nie grösser.',
  anschlag: c => 'Feinschliff: Dein Daumen hat zwei Klang-Register – Fleisch (rund) und Nagelansatz (definiert); der Wechsel dazwischen ist eine bewusste Farb-Entscheidung pro Abschnitt. Mikro-Timing: Der Bass darf im Verse minimal hinter dem Beat liegen und im Refrain exakt darauf – dieser Kontrast ist Profi-Handschrift. Ökonomie: Miss deine Anschlag-Amplitude in Zeitlupe; alles über ca. 2 cm Weg pro Schlag ist bei ' + _bpm(c) + ' BPM verschenkte Zeit.',
  'profi-etuede': c => 'Feinschliff: Baue eine Tempo-Kurve in die Form: Abschnitte dürfen ±2 BPM atmen, solange die Nähte exakt sitzen – Starrheit ist nicht dasselbe wie Präzision. Klang-Detail: Wiederhole Teil A beim zweiten Mal mit einer einzigen bewussten Änderung (Anschlagposition oder Dynamik-Stufe), so wird Form zur Interpretation. Ökonomie: Dein Übungs-Verhältnis sollte jetzt 1:3 sein – ein Teil Schleifen-Arbeit, drei Teile Durchläufe unter Konzert-Bedingungen.',
  dynamik: c => 'Feinschliff: Ein Profi-Crescendo ist linear im GEFÜHL, nicht im Pegel – die ersten Takte brauchen mehr Zurückhaltung, als du denkst, damit der letzte noch Steigerung hat. Mikro-Dynamik: Akzente sitzen nicht nur lauter, sondern 5–10 ms PRÄZISER als unbetonte Schläge; Ungenauigkeit frisst Ausdruck. Klang-Detail: Leise Stellen über dem Schallloch, laute Richtung Steg – so verstärkt die Klangfarbe deine Dynamik, statt dagegen zu arbeiten.',
};

/** Alle Schichten zu einem Kontext bauen. Unbekannter Typ → Wechsel/Anschlag-Fallback. */
function erklaerungFuer(ctx) {
  const c = ctx || {};
  let typ = ERK_TYPEN.includes(c.typ) ? c.typ : (Array.isArray(c.folge) && c.folge.length > 1 ? 'wechsel' : 'anschlag');
  const t = ERK_TEXTE[typ];
  let musikalitaet = t.musikalitaet(c);
  if (c.dynamik && typ !== 'dynamik') musikalitaet += ' Deine Dynamik-Aufgabe dabei: ' + c.dynamik + ' – regle die Lautstärke über die Schlaghand, nicht über den Griffdruck.';
  return { typ, ziel: _ziel(c), warum: t.warum(c), technik: t.technik(c), musikalitaet, fehler: t.fehler(c), ueben: t.ueben(c), feinschliff: ERK_FEINSCHLIFF[typ](c) };
}

/* ---------- Stufen-Logik: welche Schichten wie gezeigt werden ---------- */
function schichtenPlan(stufeId) {
  switch (stufeId) {
    case 'ultra-profi':
      return { offen: [1, 2, 3, 4], aufklappbar: [5, 6, 7], tief: true, hinweis: 'Ultra Profi: Daniel setzt das Basiswissen voraus und geht direkt in die Tiefe – inklusive Feinschliff (Mikro-Timing, Klang-Details, Ökonomie) als Schicht 7.' };
    case 'meisterklasse':
      return { offen: [1, 2, 3, 4], aufklappbar: [5, 6], tief: true, hinweis: 'Daniel erklärt auf deiner Stufe tief – inklusive Musikalität. Fehler-Kontrolle und Profi-Übungsstrategie klappst du bei Bedarf auf.' };
    case 'profi':
      return { offen: [1, 2, 3], aufklappbar: [4, 5, 6], tief: true, hinweis: 'Ab Profi erklärt Daniel mit Theorie und Technik im Detail. Musikalität, Fehler-Kontrolle und Übungsstrategie sind aufklappbar.' };
    case 'aufbau':
      return { offen: [1], aufklappbar: [], tief: false, hinweis: 'Auf deiner Stufe bleibt die Erklärung kurz. Die tiefen Schichten (Theorie, Technik im Detail, Musikalität) schaltet Daniel ab Stufe Profi frei.' };
    default:
      return { offen: [1], aufklappbar: [], tief: false, hinweis: 'Auf deiner Stufe bleibt die Erklärung kurz: nur das Ziel. Die tiefen Schichten schaltet Daniel ab Stufe Profi frei.' };
  }
}

/* ---------- Dialog-Intents für Meisterklasse & Live-Gespräch ---------- */
const ERK_INTENTS = [
  { id: 'warum', schicht: 'warum', muster: /warum|wieso|weshalb|wozu|grund dafür|theorie/ },
  { id: 'genau', schicht: 'technik', muster: /erklär.*genau|genau.*erklär|im detail|technik|wie genau|erklär mir das/ },
  { id: 'falsch', schicht: 'fehler', muster: /was mache ich falsch|was ist falsch|meine? fehler|was läuft falsch|fehler.*mach/ },
];
function erklaerIntent(text) {
  const t = String(text || '').toLowerCase();
  for (const i of ERK_INTENTS) if (i.muster.test(t)) return i.id;
  return null;
}

/* Rotierende Einstiege – nie zweimal derselbe (Satz-Varianten-Regel). */
const ERK_EINSTIEGE = {
  warum: ['Gute Frage – dahinter steckt System:', 'Das hat einen musikalischen Grund:', 'Schauen wir hinter den Griff:', 'Erkläre ich dir mit dem Warum:', 'Dahinter steckt mehr als ein Griff:', 'Das Warum dazu ist schnell erklärt:'],
  genau: ['Dann gehen wir ins Detail:', 'Genau hingeschaut ist es so:', 'Hier ist die Technik dahinter:', 'Ins Detail, Schritt für Schritt:', 'Schauen wir uns die Bewegung genau an:', 'Detail-Modus, gern:'],
  falsch: ['Ehrlich geprüft:', 'Schauen wir auf die typischen Fehler:', 'Das sind die Stellen, an denen es hier meist hakt:', 'Kontrolle statt Raten:', 'Hier lohnt der genaue Blick:', 'Prüfen wir es wie im Studio:'],
  falschOhneMessung: ['Dazu brauche ich zuerst deine Töne – ohne Messung rate ich nicht.', 'Bevor ich Fehler behaupte, muss ich dich hören.', 'Erst spielen, dann urteilen – so bleibt es ehrlich.', 'Ein Urteil ohne Durchlauf wäre geraten – spiele mir zuerst etwas vor.', 'Lass mich erst zuhören, dann sage ich dir ehrlich, was ich gehört habe.'],
};
const _erkZaehler = {};
function _einstieg(art, varianten, saetze) {
  if (saetze && typeof saetze.waehle === 'function') return saetze.waehle('erk:' + art, varianten);
  const i = (_erkZaehler[art] = ((_erkZaehler[art] || 0) + 1) % varianten.length);
  return varianten[i];
}

/**
 * Daniels Antwort zu einem Erklär-Intent.
 * opts: {saetze (SatzMaschine, optional), gemessen (bool: liegt ein Durchlauf vor),
 *        letzterFehler (Text aus echter Messung, optional)}
 */
function erklaerAntwort(intentId, ctx, opts = {}) {
  const intent = ERK_INTENTS.find(i => i.id === intentId);
  if (!intent) return null;
  const erk = erklaerungFuer(ctx || {});
  const inhalt = erk[intent.schicht];
  if (intentId === 'falsch' && !opts.gemessen) {
    const vor = _einstieg('falschOhneMessung', ERK_EINSTIEGE.falschOhneMessung, opts.saetze);
    const bezug = opts.letzterFehler ? ' Zuletzt gemessen: ' + opts.letzterFehler + '.' : '';
    return vor + bezug + ' Was bei dieser Übung typischerweise schiefgeht: ' + inhalt;
  }
  const bezug = intentId === 'falsch' && opts.letzterFehler ? 'Zuletzt gemessen: ' + opts.letzterFehler + '. Dazu passt: ' : '';
  return _einstieg(intentId, ERK_EINSTIEGE[intentId], opts.saetze) + ' ' + bezug + inhalt;
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { erklaerungFuer, schichtenPlan, erklaerIntent, erklaerAntwort, kontextAusEtappe, kontextAusEtuede, ERK_SCHICHTEN, ERK_TYPEN, ERK_INTENTS };
}

/* ---------- Browser-Klebe-Schicht (nur mit DOM) ---------- */
if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', () => {
    const $ = id => document.getElementById(id);
    const esc = s => String(s ?? '').replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
    try {
      /* Stufe lesen (nur lesen – Schlüssel gehört stufen.js) */
      let stufeId = 'profi';
      try { const s = JSON.parse(localStorage.getItem('beatstudio.stufe.1') || 'null'); if (s && s.aktuell) stufeId = s.aktuell; } catch (_) {}
      const plan = schichtenPlan(stufeId);

      /* Auswahl: Meisterklasse-Etappen + eine Profi-Etüde aus der Bibliothek */
      const optionen = [];
      if (typeof MK_ETAPPEN_STAND !== 'undefined') for (const e of MK_ETAPPEN_STAND) optionen.push({ label: e.titel + ' · ' + e.bpm + ' BPM', ctx: kontextAusEtappe(e) });
      if (typeof etuedenBibliothek === 'function') {
        const profiEt = etuedenBibliothek().find(e => e.stufe === 'profi');
        if (profiEt) optionen.push({ label: 'Übungsstück (Profi): ' + profiEt.titel, ctx: kontextAusEtuede(profiEt) });
      }
      if (!optionen.length) return;

      /* Dialog bauen */
      const d = document.createElement('dialog');
      d.id = 'erkDialog'; d.setAttribute('aria-labelledby', 'erkTitel');
      d.innerHTML = '<div class="row"><h2 id="erkTitel">Erklärung für Fortgeschrittene</h2>' +
        '<button class="dismiss" id="erkZu" aria-label="Erklärung schliessen">×</button></div>' +
        '<p class="erk-hinweis">' + esc(plan.hinweis) + '</p>' +
        '<label>Übung <select id="erkWahl">' + optionen.map((o, i) => '<option value="' + i + '">' + esc(o.label) + '</option>').join('') + '</select></label>' +
        '<div id="erkSchichten"></div>' +
        '<div class="row"><button type="button" id="erkSprechen">Daniel liest die offenen Schichten vor</button></div>';
      document.body.appendChild(d);

      const malen = () => {
        const ctx = optionen[Number($('erkWahl').value) || 0].ctx;
        const erk = erklaerungFuer(ctx);
        const box = $('erkSchichten');
        box.replaceChildren(...ERK_SCHICHTEN.map(s => {
          if (plan.offen.includes(s.nr)) {
            const sec = document.createElement('section'); sec.className = 'erk-schicht';
            sec.innerHTML = '<h3>' + s.nr + ' · ' + esc(s.name) + '</h3><p></p>';
            sec.querySelector('p').textContent = erk[s.key];
            return sec;
          }
          if (plan.aufklappbar.includes(s.nr)) {
            const det = document.createElement('details'); det.className = 'erk-schicht';
            det.innerHTML = '<summary>' + s.nr + ' · ' + esc(s.name) + '</summary><p></p>';
            det.querySelector('p').textContent = erk[s.key];
            return det;
          }
          return document.createDocumentFragment();
        }));
      };
      $('erkWahl').onchange = malen; malen();
      $('erkZu').onclick = () => d.close();
      $('erkSprechen').onclick = () => {
        try {
          if (typeof DanielStimme === 'undefined') return;
          const ctx = optionen[Number($('erkWahl').value) || 0].ctx;
          const erk = erklaerungFuer(ctx);
          const stimme = new DanielStimme({});
          for (const nr of plan.offen) { const s = ERK_SCHICHTEN.find(x => x.nr === nr); if (s) stimme.sprich(erk[s.key]); }
        } catch (_) { /* Vorlesen optional */ }
      };

      /* Vertiefung unter «Mehr», ausserhalb der 3D-Leinwand */
      const voice = $('voice');
      if (voice && voice.parentNode && !$('erkTief')) {
        const b = document.createElement('button');
        b.id = 'erkTief'; b.type = 'button';
        b.innerHTML = '<svg><use href="#speaker"/></svg>Tiefer erklärt';
        b.title = 'Vertiefte Erklärung für Fortgeschrittene (Theorie, Technik, Musikalität)';
        b.onclick = () => { if (typeof d.showModal === 'function') d.showModal(); else d.setAttribute('open', ''); };
        const menue = document.querySelector('#mehr .mehrListe');
        if (menue) menue.prepend(b);
        else voice.parentNode.insertBefore(b, voice.nextSibling);
      }

      /* Etüden-Dialog: «Warum & Technik»-Auszug (Schicht 2+3) je Profi+-Etüde */
      const beobachter = new MutationObserver(() => {
        const liste = $('etuedenListe');
        if (!liste) return;
        for (const el of liste.querySelectorAll('.etuede')) {
          if (el.dataset.erk) continue;
          el.dataset.erk = '1';
          const klein = el.querySelector('small');
          const stark = el.querySelector('strong');
          if (!klein || !stark) continue;
          const stufeText = klein.textContent.trim().split(' ')[0];
          if (!['profi', 'meisterklasse', 'ultra-profi'].includes(stufeText)) continue;
          /* Kontext aus der angezeigten Etüde ableiten (Titel: Folge · Muster · BPM) */
          const teile = stark.textContent.replace(/^Übungsstück:\s*/, '').split('·').map(x => x.trim());
          const folge = (teile[0] || 'Em–Am').split(/[–-]/).map(x => x.trim()).filter(Boolean);
          const bpm = Number((stark.textContent.match(/(\d+)\s*BPM/) || [])[1]) || 84;
          const ctx = { typ: 'profi-etuede', titel: stark.textContent, akkorde: [...new Set(folge)], folge, bpm, muster: teile[1] || 'Schlag', stufe: stufeText };
          const erk = erklaerungFuer(ctx);
          const det = document.createElement('details');
          det.className = 'erk-auszug';
          det.innerHTML = '<summary>Warum &amp; Technik (für Fortgeschrittene)</summary><p></p><p></p>';
          const ps = det.querySelectorAll('p');
          ps[0].textContent = erk.warum; ps[1].textContent = erk.technik;
          el.appendChild(det);
        }
      });
      beobachter.observe(document.body, { childList: true, subtree: true });
    } catch (_) { /* Erklär-System bleibt optional – der Kurs läuft ohne es weiter */ }
  });
}
