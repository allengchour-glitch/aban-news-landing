// cj_takt.mjs — dieselbe Stempeluhr wie cj_takt.py: RESERVIERTE Startzeiten, Start-zu-Start ABSTAND,
// mkdir-Sperre und gemeinsame Stempeldatei, damit Python- und Node-Prozesse EINE Uhr teilen.
import fs from 'node:fs';
const LOCKDIR = '/tmp/cj_takt.lockdir', STEMPEL = '/tmp/cj_takt.stempel';
const ABSTAND = parseFloat(process.env.CJ_TAKT_S || '1.8');
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function sperren() {
  for (;;) {
    try { fs.mkdirSync(LOCKDIR); return; } catch {}
    try { if (Date.now() - fs.statSync(LOCKDIR).mtimeMs > 5000) { fs.rmdirSync(LOCKDIR); continue; } } catch {}
    await sleep(20);
  }
}
// 24.09.2026 VORRANG (siehe cj_takt.py): solange cj_kosten_backfill arbeitet (frischt /tmp/cj_vorrang je Aufruf auf),
// warten alle ausser Bestell-/Zahlungs-/Versandwaechtern; Datei > 120 s = Leiche; hoechstens VORRANG_MAX_S warten.
const VORRANG_DATEI = '/tmp/cj_vorrang', VORRANG_SKRIPTE = ['cj_kosten_backfill', 'cj_video_backfill', 'auswahl_fehlt_messen', 'auswahl_nachruesten', 'masstabelle_probe'];   // 07.10.: Video-Nachtrag (siehe cj_takt.py)
const IMMER_FREI = ['cj_fulfill', 'cj_order', 'cj_zahlung', 'versand_stillstand', 'bestell', 'cj_takt', 'cj_ausgelistet', 'cj_ersatz', 'besuchte_seiten', 'mobilfunk_netz'];  // 10.10.: = cj_takt.py
const VORRANG_MAX_S = parseFloat(process.env.VORRANG_MAX_S || '5400');
const ANTEIL = ['cj_video_reel_engine'];   // 28.09.: fester kleiner Anteil trotz Vorrang (siehe vorrangWarten)
const GRIND = ['cj_category_fill', 'cj_sku_import', 'cj_perpetual'];   // 26.11.: Grind-Anteil trotz Vorrang (siehe vorrangWarten)
async function vorrangWarten() {
  const name = (process.argv[1] || '?').split('/').pop();
  if (VORRANG_SKRIPTE.some(v => name.startsWith(v))) { try { fs.writeFileSync(VORRANG_DATEI, name); } catch {} return; }
  if (IMMER_FREI.some(v => name.startsWith(v))) return;
  // Globaler Vorrang (siehe cj_takt.py): Repo-Datei dropship/_cj_vorrang_global mit ISO-Enddatum → gemeinsamer Abstand je
  // Maschine (/tmp/cj_bremse_letzter, GLOBAL_ABSTAND_S = 180 s) für alle nicht dringenden Aufrufe.
  try {
    const gdat = new URL('../dropship/_cj_vorrang_global', import.meta.url);
    const bis = Date.parse(fs.readFileSync(gdat, 'utf8').trim().split(/\s+/)[0]);
    if (bis > Date.now()) {
      const ABSTAND = parseFloat(process.env.GLOBAL_ABSTAND_S || '180') * 1000, UHR = '/tmp/cj_bremse_letzter';
      for (;;) {
        let alter; try { alter = Date.now() - fs.statSync(UHR).mtimeMs; } catch { alter = ABSTAND; }
        if (alter >= ABSTAND) { try { fs.writeFileSync(UHR, name); } catch {} break; }
        await sleep(Math.min(ABSTAND - alter, 30000) + 100);
      }
    }
  } catch {}
  // 28.09.2026 ANTEIL: der Reel-Motor wartete hinter dem Kosten-Nachtrag bis zu 90 min — der Container startet ~stündlich
  // neu, also kam er NIE dran (Takt-Bericht 04:00: Kosten 91 Aufrufe, Reel-Motor 0; Cursor seit 20:00 unverändert, 4 Reels
  // ready). Skripte in ANTEIL laufen trotz Vorrang, aber höchstens 1 Aufruf je ANTEIL_ABSTAND_S (eigene Uhr, alle ANTEIL-Skripte zusammen).
  if (ANTEIL.some(v => name.startsWith(v))) {
    const A = parseFloat(process.env.ANTEIL_ABSTAND_S || '90') * 1000, UHR = '/tmp/cj_anteil_letzter';
    for (;;) {
      let alter; try { alter = Date.now() - fs.statSync(UHR).mtimeMs; } catch { alter = A; }
      if (alter >= A) { try { fs.writeFileSync(UHR, name); } catch {} return; }
      await sleep(Math.min(A - alter, 30000) + 100);
    }
  }
  // 26.11.2026 GRIND-ANTEIL: der Kosten-Nachtrag (kosten_neu_runner, 53'604 Produkte, 6'653 versucht) hielt den Grind
  // nach jedem Neustart bis zu 90 min an (21:44–21:54: Grind 0 Aufrufe, Kosten 93, auswahl_nachruesten 70) — Betreiber
  // «grinde mehr produkten» / «gute cj produkten grinden». Grind-Skripte laufen trotz Vorrang, aber höchstens 1 Aufruf
  // je GRIND_ANTEIL_S (Vorgabe 6 s = ≤ 600/h, alle Grind-Skripte zusammen, eigene Uhr). Ohne Vorrang: kein Deckel.
  if (GRIND.some(v => name.startsWith(v))) {
    let aktiv = false; try { aktiv = Date.now() - fs.statSync(VORRANG_DATEI).mtimeMs <= 120000; } catch {}
    if (aktiv) {
      const A = parseFloat(process.env.GRIND_ANTEIL_S || '6') * 1000, UHR = '/tmp/cj_grind_anteil_letzter';
      for (;;) {
        await sperren();   // prüfen + Uhr stellen unter derselben Sperre wie der Takt (sonst nehmen zwei Runner denselben Platz)
        let alter; try { alter = Date.now() - fs.statSync(UHR).mtimeMs; } catch { alter = A; }
        const frei = alter >= A;
        if (frei) { try { fs.writeFileSync(UHR, name); } catch {} }
        try { fs.rmdirSync(LOCKDIR); } catch {}
        if (frei) return;
        await sleep(Math.min(A - alter, 30000) + 100 + Math.random() * 300);
      }
    }
  }
  // 05.12.2026 SPECS-ANTEIL: der Faktenblock-Nachtrag (cj_specs_backfill: Datenblatt, Gewicht, Material, Packliste aus CJ in die Produktseite, Betreiber 27.09. «push die infos
  // von cj auch in shop», 05.12. «cj details … gleich oder besser») stand hinter dem Kosten-Nachtrag (Vorrang) fest: sein Ledger ist seit dem 30.11. unverändert (6'044 Zeilen),
  // jeder Start wartete bis zu 90 min je Aufruf und starb am stündlichen Container-Neustart. Gemessen: 2'173 von 2'959 aktiven Uhren (73 %) ohne Datenblatt. Er läuft trotz
  // Vorrang, aber höchstens 1 Aufruf je SPECS_ANTEIL_S (Vorgabe 150 s = ≤ 24/h ≈ 12–24 Produkte/h, ≈ 5–10k Punkte/Tag), eigene Uhr.
  if (name.startsWith('cj_specs_backfill')) {
    const A = parseFloat(process.env.SPECS_ANTEIL_S || '150') * 1000, UHR = '/tmp/cj_specs_anteil_letzter';
    for (;;) {
      let alter; try { alter = Date.now() - fs.statSync(UHR).mtimeMs; } catch { alter = A; }
      if (alter >= A) { try { fs.writeFileSync(UHR, name); } catch {} return; }
      await sleep(Math.min(A - alter, 30000) + 100);
    }
  }
  const ende = Date.now() + VORRANG_MAX_S * 1000;
  while (Date.now() < ende) {
    let alter; try { alter = Date.now() - fs.statSync(VORRANG_DATEI).mtimeMs; } catch { return; }
    if (alter > 120000) return;
    await sleep(10000);
  }
}
export async function takt(abstand = ABSTAND) {
  await vorrangWarten();
  await sperren();
  let start;
  try {
    let letzter = 0; try { letzter = parseFloat(fs.readFileSync(STEMPEL, 'utf8').split(/\s+/)[0]) || 0; } catch {}
    start = Math.max(Date.now() / 1000, letzter + abstand);
    fs.writeFileSync(STEMPEL, start.toFixed(3));
  } finally { try { fs.rmdirSync(LOCKDIR); } catch {} }
  // 24.09.2026: Protokoll je Aufruf (Epoche, Skript) — wer verbraucht das CJ-Tagesbudget? Nie den Aufruf stören.
  try {
    const d = new Date(start * 1000).toISOString().slice(0, 10);
    const name = (process.argv[1] || '?').split('/').pop();
    fs.appendFileSync(`/tmp/cj_takt_${d}.log`, `${Math.floor(start)}\t${name}\n`);
  } catch {}
  const warte = start * 1000 - Date.now();
  if (warte > 0) await sleep(warte);
}
export async function frei() { return null; }   // Kompatibilitaet, ohne Wirkung
