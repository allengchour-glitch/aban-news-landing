// Aether Run 3D – Spiel-Steuerung: verbindet Kern, Welt, Eingabe, Ton und
// Profil. Zustände: menue | lauf | pause | ergebnis | hilfe.
// Regeln: Start in 1–2 Klicks, keine Sackgassen, ehrliche Zahlen
// (Geist/Woche sind lokal auf diesem Gerät – und sagen das auch).

import { Lauf, STUFEN, medailleFuer } from './kern.mjs?v=1';
import { Welt, WELTEN } from './welt.mjs?v=1';
import { Eingabe } from './eingabe.mjs?v=1';
import { Ton } from './ton.mjs?v=1';
import { ladeProfil, speichereProfil, vermerkeLauf } from './profil.mjs?v=1';

const $ = id => document.getElementById(id);
const speicher = {
  getItem: k => { try { return window.localStorage.getItem(k); } catch { return null; } },
  setItem: (k, v) => { try { window.localStorage.setItem(k, v); } catch { /* egal */ } },
};

let profil = ladeProfil(speicher);
let welt = null;
let lauf = null;
let zustand = 'menue';
let letzteZeit = 0;
let ergebnisAb = 0;
let bannerBis = 0;
let nahBis = 0;
const ton = new Ton();
ton.an = profil.einstellungen.ton;

try {
  welt = new Welt($('c'), 1);
} catch (e) {
  $('fatal').hidden = false;
  $('menue').hidden = true;
  console.error(e);
}

const eingabe = new Eingabe($('c'), aktion => {
  if (aktion === 'pause') {
    if (zustand === 'lauf') pauseSetzen(true);
    else if (zustand === 'pause') pauseSetzen(false);
    return;
  }
  if (aktion === 'ok' || (aktion === 'sprung' && zustand === 'ergebnis')) {
    if (zustand === 'ergebnis') nochmal();
    else if (zustand === 'menue') startLauf('runner');
    return;
  }
  if (zustand === 'lauf' && lauf) {
    lauf.eingabe(aktion);
    if (aktion === 'dash' && lauf.dashT > 0) ton.ereignis('dash');
  }
}, { tippzonen: profil.einstellungen.tippzonen, neigung: profil.einstellungen.neigung });

function zeigeBanner(text, lang = 1500) {
  const b = $('banner');
  b.textContent = text;
  b.hidden = false;
  bannerBis = performance.now() + lang;
}

function startLauf(stufeKey) {
  if (!welt) return;
  ton.bereit();
  ton.setzeAn(profil.einstellungen.ton);
  const seed = Math.floor(Math.random() * 1e9) + 1;
  lauf = new Lauf({ seed, stufe: stufeKey });
  welt.zuruecksetzen(seed);
  const geist = profil.geister[stufeKey];
  welt.setzeGeist(geist ? geist.proben : null);
  if (geist) zeigeBanner('Geist deiner Bestleistung läuft mit', 1800);
  zustand = 'lauf';
  ergebnisAb = 0;
  $('menue').hidden = true;
  $('hilfe').hidden = true;
  $('ergebnis').hidden = true;
  $('pause').hidden = true;
  $('hud').hidden = false;
  $('hStufe').textContent = STUFEN[stufeKey].name;
  eingabe.tippzonen = profil.einstellungen.tippzonen;
  eingabe.neigungSetzen(profil.einstellungen.neigung);
  eingabe.start();
  ton.ereignis('klick');
}

function pauseSetzen(an) {
  if (an && zustand === 'lauf') {
    zustand = 'pause';
    $('pause').hidden = false;
    $('grafikText').textContent = 'Grafik: ' + welt.grafikInfo();
    ton.wind(0, false);
  } else if (!an && zustand === 'pause') {
    zustand = 'lauf';
    $('pause').hidden = true;
  }
}

function laufEnde() {
  zustand = 'ergebnis';
  // Eingabe bleibt aktiv: Enter/Leertaste startet direkt den nächsten Lauf.
  ton.wind(0, false);
  const erg = lauf.ergebnis();
  const vermerk = vermerkeLauf(profil, {
    stufe: lauf.stufeKey,
    distanz: erg.distanz,
    punkte: erg.punkte,
    proben: lauf.geistProben,
  });
  speichereProfil(profil, speicher);
  $('eDistanz').textContent = erg.distanz.toLocaleString('de-CH') + ' m';
  $('ePunkte').textContent = erg.punkte.toLocaleString('de-CH');
  $('eRinge').textContent = String(erg.ringe);
  $('eNah').textContent = String(erg.nah);
  const grundText = { wand: 'In eine Wand gerannt.', barriere: 'An einer Barriere hängen geblieben.', balken: 'Kopf an den Balken.', stein: 'Schwebestein erwischt.', luecke: 'In den Äther gefallen.', fall: 'In den Äther gefallen.' };
  $('eGrund').textContent = grundText[erg.grund] || 'Lauf beendet.';
  $('eMedaille').textContent = erg.medaille ? 'Medaille: ' + erg.medaille : '';
  $('eRekord').textContent = vermerk.rekordDistanz ? 'Neuer Distanz-Rekord!' : (vermerk.rekordPunkte ? 'Neuer Punkte-Rekord!' : '');
  $('eWoche').textContent = 'Deine Distanz diese Woche: ' + profil.woche.meter.toLocaleString('de-CH') + ' m';
  $('hud').hidden = true;
  $('ergebnis').hidden = false;
  menueTexte();
}

function nochmal() {
  if (lauf) startLauf(lauf.stufeKey);
}

function zumMenue() {
  zustand = 'menue';
  eingabe.stop();
  $('pause').hidden = true;
  $('ergebnis').hidden = true;
  $('hud').hidden = true;
  $('menue').hidden = false;
  menueTexte();
  ton.wind(0, false);
}

function menueTexte() {
  for (const k of Object.keys(STUFEN)) {
    const el = $('best-' + k);
    if (!el) continue;
    const b = profil.beste[k];
    el.textContent = b.distanz > 0
      ? 'Best: ' + b.distanz.toLocaleString('de-CH') + ' m · ' + b.punkte.toLocaleString('de-CH') + ' P.'
      : 'Noch kein Lauf';
  }
  $('wochenText').textContent = profil.woche.meter > 0
    ? 'Deine Distanz diese Woche: ' + profil.woche.meter.toLocaleString('de-CH') + ' m'
    : '';
  const med = medailleFuer(profil.beste.runner.distanz);
  $('medaillenText').textContent = med ? 'Runner-Medaille: ' + med : 'Medaillen (Runner): Bronze 500 m · Silber 1 000 m · Gold 2 000 m';
}

const STUFEN_HINWEIS = {
  2: 'STUFE 2 · Balken & Nebel',
  3: 'STUFE 3 · Schwebesteine & Lücken',
  4: 'STUFE 4 · Rampen-Flüge',
};

function hudAktualisieren() {
  $('hDistanz').textContent = Math.floor(lauf.distanz) + ' m';
  $('hPunkte').textContent = Math.floor(lauf.punkte).toLocaleString('de-CH');
  $('hTempo').textContent = 'TEMPO ' + Math.round(lauf.tempo);
  const anteil = lauf.overdrive ? (lauf.overdriveT / 5) : (lauf.resonanz / 10);
  $('hResonanzFuell').style.width = Math.round(anteil * 100) + '%';
  $('hResonanz').classList.toggle('overdrive', lauf.overdrive);
  $('hLeben').textContent = lauf.stufeKey === 'gleiter' ? '◆'.repeat(lauf.leben) : '';
  const jetzt = performance.now();
  if (bannerBis && jetzt > bannerBis) { $('banner').hidden = true; bannerBis = 0; }
  if (nahBis && jetzt > nahBis) { $('nah').hidden = true; nahBis = 0; }
}

function schleife(zeit) {
  requestAnimationFrame(schleife);
  const dt = Math.min(0.05, letzteZeit ? (zeit - letzteZeit) / 1000 : 0.016);
  letzteZeit = zeit;
  if (!welt || !lauf) return;
  if (zustand === 'lauf') {
    const ereignisse = lauf.schritt(dt);
    for (const e of ereignisse) {
      if (e.art === 'ring' || e.art === 'nah' || e.art === 'dash' || e.art === 'gleitflug-an' ||
          e.art === 'overdrive-an' || e.art === 'schild-verbraucht' || e.art === 'portal' ||
          e.art === 'sturz' || e.art === 'leben-verloren') {
        ton.ereignis(e.art);
      }
      if (e.art === 'stufe' && STUFEN_HINWEIS[e.stufe]) zeigeBanner(STUFEN_HINWEIS[e.stufe]);
      else if (e.art === 'stufe') zeigeBanner('STUFE ' + e.stufe + ' · Dichte steigt');
      if (e.art === 'portal') zeigeBanner('WELT: ' + WELTEN[e.welt].name.toUpperCase(), 1700);
      if (e.art === 'overdrive-an') zeigeBanner('OVERDRIVE!', 1200);
      if (e.art === 'leben-verloren') zeigeBanner('Zweite Chance – weiter geht’s!', 1600);
      if (e.art === 'schild-verbraucht') zeigeBanner('Schild verbraucht!', 1200);
      if (e.art === 'nah') {
        const n = $('nah');
        n.textContent = 'Nah dran! +' + e.punkte;
        n.hidden = false;
        nahBis = performance.now() + 650;
      }
      if (e.art === 'sturz') ergebnisAb = performance.now() + 650;
    }
    welt.zeichne(lauf, dt, ereignisse);
    ton.wind(lauf.tempoEff, true);
    hudAktualisieren();
    if (ergebnisAb && performance.now() >= ergebnisAb && lauf.status === 'sturz') {
      ergebnisAb = 0;
      laufEnde();
    }
  } else if (zustand === 'pause') {
    welt.zeichne(lauf, 0, []);
  }
}

// --- Knöpfe ---------------------------------------------------------------------
$('bLaufen').addEventListener('click', () => startLauf('runner'));
for (const btn of document.querySelectorAll('.stufe-btn')) {
  btn.addEventListener('click', () => startLauf(btn.dataset.stufe));
}
$('bHilfe').addEventListener('click', () => { $('hilfe').hidden = false; ton.ereignis('klick'); });
$('bHilfeZu').addEventListener('click', () => { $('hilfe').hidden = true; });
$('bPause').addEventListener('click', () => { if (zustand === 'lauf') pauseSetzen(true); });
$('bWeiter').addEventListener('click', () => pauseSetzen(false));
$('bNeustart').addEventListener('click', () => { $('pause').hidden = true; nochmal(); });
$('bMenueP').addEventListener('click', zumMenue);
$('bNochmal').addEventListener('click', nochmal);
$('bMenueE').addEventListener('click', zumMenue);

$('chkTon').checked = profil.einstellungen.ton;
$('chkTipp').checked = profil.einstellungen.tippzonen;
$('chkNeigung').checked = profil.einstellungen.neigung;
$('chkTon').addEventListener('change', e => {
  profil.einstellungen.ton = e.target.checked;
  ton.setzeAn(e.target.checked);
  speichereProfil(profil, speicher);
});
$('chkTipp').addEventListener('change', e => {
  profil.einstellungen.tippzonen = e.target.checked;
  eingabe.tippzonen = e.target.checked;
  speichereProfil(profil, speicher);
});
$('chkNeigung').addEventListener('change', async e => {
  profil.einstellungen.neigung = e.target.checked;
  speichereProfil(profil, speicher);
  if (e.target.checked && typeof DeviceOrientationEvent !== 'undefined' &&
      typeof DeviceOrientationEvent.requestPermission === 'function') {
    try { await DeviceOrientationEvent.requestPermission(); } catch { /* ehrlich: bleibt aus */ }
  }
  eingabe.neigungSetzen(e.target.checked);
});

document.addEventListener('gesturestart', e => e.preventDefault());
menueTexte();
requestAnimationFrame(schleife);
