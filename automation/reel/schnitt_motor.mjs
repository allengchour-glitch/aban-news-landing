/* schnitt_motor.mjs — CJ-Reels über automation/reel/schnitt.py (eingeführt 11.10.2026).
 *
 * WARUM (gemessen 11.10. an Queue-Reels, Kontaktbogen): make_reel.sh spielt EINE Einstellung ohne Schnitt und
 * schneidet Fremdmaterial nicht heraus — im Lidschatten-Reel stand bei 7,0 s die Marke «MISS RÔSE®» im Bild.
 * schnitt.py hat dafür Tore: OCR (eng + chi_sim), Fremdpreis-Regel, Kanten-Heuristik, Schnitt auf den Kick,
 * Kamerafahrt-Regel, Ausgabetor (Format, LUFS, True Peak, Zone). Exit ≠ 0 heisst: NICHT in die Queue.
 *
 * Stimme (A/B): schnitt.py rendert ohne Sprache. Ist die Stimme gewollt (stimme.ja), legt --stimme-legen sie danach
 * über das fertige Reel (Bild unberührt). Scheitert das Mischen, bleibt das Reel OHNE Stimme (st.grund = mix-fehler).
 *
 * Exit-Codes von schnitt.py: 0 ok · 3 Quelle ungeeignet (dauerhaft → Ledger) · 4 Ausgabetor (dauerhaft → Ledger)
 *                            · 1 Fehler (z. B. OCR-Ausfall, Musik) — vorübergehend, NICHT ins Ledger.
 */
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const PY = 'automation/reel/schnitt.py';
const TESSDATA = '/tmp/schnitt_tessdata';
const ARBEIT = '/tmp/reelbuild/schnitt';

function lauf(args, timeout) {
  const env = { ...process.env, SCHNITT_TESSDATA: process.env.SCHNITT_TESSDATA || TESSDATA, OMP_THREAD_LIMIT: '1' };
  const r = spawnSync('python3', [PY, ...args], { encoding: 'utf8', timeout, env, maxBuffer: 32 * 1024 * 1024 });
  const zeilen = `${r.stdout || ''}\n${r.stderr || ''}`.split('\n').map(z => z.trim()).filter(Boolean);
  const treffer = zeilen.filter(z => /^(UNGEEIGNET|PRUEFUNG|FEHLER|Fehler|Error|ValueError|RuntimeError|MusikFehler)/.test(z));
  const grund = (treffer.slice(-2).join(' · ') || zeilen.slice(-1)[0] || (r.error ? String(r.error.message) : `Exit ${r.status}`));
  return { status: r.status ?? 1, grund: grund.slice(0, 240) };
}

/* karteLegen(out, log, {bilder, titel}, preis) — 27.12.2026 (Betreiber: «kannst du auch produktbild ergänzen»):
 * legt am Schluss die Karte mit dem echten Shopbild über das fertige Reel (reel/produktkarte.py: Ton Bit für Bit gleich,
 * gleiche Bildzahl, eigene Prüfung). Gelingt sie nicht (kein Bild ohne Text, zu klein, Fehler), bleibt das Reel wie es ist —
 * die Karte ist eine Zugabe, nie ein Grund, ein Reel zu verlieren. PRODUKTKARTE=0 schaltet sie ab.
 * Rückgabe: {ja:true, bild, beginn, dauer} oder {ja:false, grund}. */
export function karteLegen(out, log, karte, preis) {
  if (process.env.PRODUKTKARTE === '0') return { ja: false, grund: 'aus' };
  const bilder = (karte?.bilder || []).filter(Boolean).slice(0, 6);
  if (!bilder.length || !karte?.titel) return { ja: false, grund: 'kein Shopbild übergeben' };
  const ziel = `${out}.karte.mp4`;
  fs.rmSync(ziel, { force: true });
  const args = ['automation/reel/produktkarte.py', '--reel', out, '--titel', karte.titel, '--preis', preis || '', '--out', ziel];
  if (log && fs.existsSync(log)) args.push('--log', log);
  for (const b of bilder) args.push('--bild', b);
  const r = spawnSync('python3', args, { encoding: 'utf8', timeout: 300000, maxBuffer: 8 * 1024 * 1024,
    env: { ...process.env, SCHNITT_TESSDATA: process.env.SCHNITT_TESSDATA || TESSDATA, OMP_THREAD_LIMIT: '1' } });
  let j = {}; try { j = JSON.parse((r.stdout || '').trim().split('\n').pop() || '{}'); } catch {}
  if (r.status === 0 && j.ok && fs.existsSync(ziel) && fs.statSync(ziel).size > 100000) {
    fs.renameSync(ziel, out);
    return { ja: true, bild: j.bild, beginn: j.beginn_s, dauer: j.dauer_s };
  }
  fs.rmSync(ziel, { force: true });
  return { ja: false, grund: String(j.grund || (j.verstoesse || []).join(' · ') || (r.stderr || '').trim().split('\n').pop() || `Exit ${r.status}`).slice(0, 200) };
}

/* reelBauen({src, out, musik, einstieg, titel, titel2, preis, hook, stimme, karte})
 *   musik    = Dateiname in automation/music (mit CREDITS-Zeile), einstieg = Sekunde der Musik
 *   hook     = höchstens 30 Zeichen (schnitt.py: Bild 0 = LUXESTYLE + Hook ≤ 40)
 *   stimme   = {ja, datei, stimme, text} aus stimmeBauen() oder {ja:false, grund}
 *   karte    = {bilder: [Shopbild-Adressen], titel: voller Produktname} oder nichts (dann ohne Schlusskarte)
 * Rückgabe: {ok:true, st, karte} oder {ok:false, code, grund}. st ist der tatsächliche Stimmen-Zustand (Verlauf). */
export function reelBauen({ src, out, musik, einstieg, titel, titel2, preis, hook, stimme, karte }) {
  fs.mkdirSync(ARBEIT, { recursive: true });
  // /tmp überlebt Container-Neustarts nicht immer: fehlt die chinesische OCR-Datei, holt das Werkzeug sie (einmal je Lauf);
  // ohne sie scheitert jede Quelle mit Exit 1 und die Queue bliebe leer.
  if (!fs.existsSync(`${TESSDATA}/chi_sim.traineddata`)) lauf(['--tessdata-holen', TESSDATA], 300000);
  const roh = `${out}.roh.mp4`, log = `${ARBEIT}/${path.basename(roh)}.schnitt.json`;
  fs.rmSync(roh, { force: true });
  const args = ['--render', src, '--musik', musik, '--einstieg', String(einstieg), '--out', roh,
    '--titel', titel, '--preis', preis, '--hook', hook, '--arbeitsordner', ARBEIT, '--json'];
  if (titel2) args.push('--titel2', titel2);
  const r = lauf(args, 900000);
  if (r.status !== 0 || !fs.existsSync(roh) || fs.statSync(roh).size < 100000) {
    fs.rmSync(roh, { force: true });
    return { ok: false, code: r.status || 1, grund: r.grund || 'kein Ergebnis' };
  }
  let st = stimme && stimme.ja ? stimme : { ja: false, grund: stimme?.grund || 'anteil' };
  if (st.ja && st.datei) {
    const m = lauf(['--stimme-legen', roh, '--stimme', st.datei, '--out', out, '--arbeitsordner', ARBEIT, '--json'], 600000);
    if (m.status === 0 && fs.existsSync(out)) { fs.rmSync(roh, { force: true }); return { ok: true, st, karte: karteLegen(out, log, karte, preis) }; }
    fs.rmSync(out, { force: true });
    console.log(`   Stimme nicht gemischt (${m.grund}) → Reel ohne Stimme`);
    st = { ja: false, grund: 'mix-fehler' };
  }
  fs.renameSync(roh, out);
  return { ok: true, st, karte: karteLegen(out, log, karte, preis) };
}
