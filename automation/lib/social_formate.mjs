// social_formate.mjs — welche Social-Formate sind AUS? (Betreiber 01.12.2026)
//
// «keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos … auch gute Karussells sind in Ordnung, oder Karussell mit verschiedenen
// Produkten» → dropship/_social_formate_aus.txt (eine Zeile je Format: «bild», «story_bild»; «#» = Kommentar). Datei fehlt = alles an.
//
// WARUM IM POSTER SELBST: Der Autopilot, der Vorlauf-Planer, Routinen, Workflows und Einzelaufrufe starten dieselben Poster. Wer nur den
// Autopiloten stoppt, bekommt «morgen wieder Bild-Beiträge» (Betreiber). Darum prüft JEDER Poster als erste Anweisung selbst.
//
// Nutzung (erste Zeilen eines Posters, vor Token, Queue, Lock und Netz):
//   import { formatAusOderEnde } from './lib/social_formate.mjs';
//   formatAusOderEnde('bild');                      // Exit 0 mit Meldung, wenn das Format aus ist
//   import { formatAus } from './lib/social_formate.mjs';
//   if (formatAus('story_bild')) rows = rows.filter(r => r.type !== 'image');   // nur Teile eines Posters betroffen
//
// Test-Umleitung: SOCIAL_FORMATE_DATEI=/pfad/zur/datei (nicht vorhandene Datei = alle Formate an).
import fs from 'fs';

const STANDARD = new URL('../../dropship/_social_formate_aus.txt', import.meta.url).pathname;

export function formateAus(datei = process.env.SOCIAL_FORMATE_DATEI || STANDARD) {
  let roh = '';
  try { roh = fs.readFileSync(datei, 'utf8'); } catch { return new Set(); }
  return new Set(roh.split('\n').map(z => z.trim()).filter(z => z && !z.startsWith('#')).map(z => z.toLowerCase()));
}

export function formatAus(name, datei) {
  return formateAus(datei).has(String(name).trim().toLowerCase());
}

export function formatAusOderEnde(name, datei) {
  if (!formatAus(name, datei)) return;
  console.log(`⛔ Format «${name}» ist AUS (Betreiber 01.12.2026: keine Bild-Beiträge und keine Bild-Storys, nur Videos und Karussells) → es wird nichts gepostet. Schalter: dropship/_social_formate_aus.txt`);
  process.exit(0);
}

// Selbsttest: node automation/lib/social_formate.mjs --selbsttest
export function selbsttest() {
  const fehler = [];
  const ok = (bed, was) => { if (!bed) fehler.push(was); };
  const tmp = `/tmp/_social_formate_test_${process.pid}.txt`;
  fs.writeFileSync(tmp, '# Kommentar mit bild und story_bild\n  Bild \n\nSTORY_BILD\n#story\nreel\n');
  const m = formateAus(tmp);
  ok(m.has('bild') && m.has('story_bild') && m.has('reel'), 'Zeilen mit Leerraum/Grossschreibung werden erkannt');
  ok(!m.has('story') && !m.has('kommentar'), 'Kommentarzeilen zählen nicht');
  ok(m.size === 3, `genau 3 Formate (ist ${m.size})`);
  ok(formatAus('Bild', tmp) === true && formatAus('karussell', tmp) === false, 'formatAus: Name egal gross/klein, Karussell bleibt an');
  fs.unlinkSync(tmp);
  ok(formateAus('/tmp/gibt-es-nicht-' + process.pid).size === 0, 'fehlende Datei = alles an');
  // die echte Datei: bild und story_bild aus, karussell/tiktok/youtube/reel_igfb/pin an
  const echt = formateAus(STANDARD);
  ok(echt.has('bild') && echt.has('story_bild'), 'echte Regeldatei: bild + story_bild AUS');
  for (const an of ['karussell', 'tiktok', 'youtube', 'reel_igfb', 'pin', 'video'])
    ok(!echt.has(an), `echte Regeldatei: ${an} bleibt AN`);
  if (fehler.length) { console.error('SELBSTTEST FEHLER:\n - ' + fehler.join('\n - ')); return 1; }
  console.log('SELBSTTEST OK: social_formate.mjs');
  return 0;
}

if (process.argv[1] && process.argv[1].endsWith('social_formate.mjs') && process.argv.includes('--selbsttest')) process.exit(selbsttest());
