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
const VORRANG_DATEI = '/tmp/cj_vorrang', VORRANG_SKRIPTE = ['cj_kosten_backfill', 'cj_video_backfill', 'auswahl_fehlt_messen', 'auswahl_nachruesten', 'masstabelle_probe', 'variantenbild_galerie'];   // 07.10.: Video-Nachtrag (siehe cj_takt.py)
const IMMER_FREI = ['cj_fulfill', 'cj_order', 'cj_zahlung', 'cj_autozahlung', 'versand_stillstand', 'bestell', 'cj_takt', 'cj_ausgelistet', 'cj_ersatz', 'besuchte_seiten', 'mobilfunk_netz'];  // 10.10.: = cj_takt.py
const VORRANG_MAX_S = parseFloat(process.env.VORRANG_MAX_S || '5400');
const ANTEIL = ['cj_video_reel_engine'];   // 28.09.: fester kleiner Anteil trotz Vorrang (siehe vorrangWarten)
const GRIND = ['cj_category_fill', 'cj_sku_import', 'cj_perpetual'];   // 26.11.: Grind-Anteil trotz Vorrang (siehe vorrangWarten)
async function vorrangWarten() {
  const name = (process.argv[1] || '?').split('/').pop();
  if (VORRANG_SKRIPTE.some(v => name.startsWith(v))) { try { fs.writeFileSync(VORRANG_DATEI, name); } catch {} return; }
  if (IMMER_FREI.some(v => name.startsWith(v))) return;
  if (await reserveVorrangFrei(name)) return;  // MUT vorrang_pflicht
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
// 21.12.2026 CJ-RESERVE (siehe cj_takt.py: Bestellungen immer, Pflicht bis zum Boden 500, Import/Nachträge/Sweeps nur über der Reserve 12'000;
// Regel data/cj_punkte_regel.json, Logik cj_punkte_reserve.mjs; «aktiv»: false = nur zählen). Jeder Fehler dort verhindert NIE einen CJ-Aufruf:
// der Takt läuft wie vor dem 21.12., eine Zeile geht nach /tmp/cj_reserve_fehler.log (höchstens eine je Minute und Prozess).
let reserveLaden = null, reserveFehlerT = 0;   // EIN Ladeversuch je Prozess, auch bei gleichzeitigen takt()-Aufrufen
const NACH_VORRANG_MS = 5000;   // hielt der alte Vorrang (Warteschleife, Anteil-Uhr, Global-Bremse) länger auf, ist der Reserve-Entscheid alt → noch einmal fragen
const RESERVE_NEU_FRAGEN = ['ueber', 'unbekannt-pflicht', 'freigegeben'];   // nur nach einem «frei»: ein Schatten-Aufruf ist schon gezählt
function reserveFehler(e) {
  const t = Date.now();
  if (t - reserveFehlerT < 60000) return;
  reserveFehlerT = t;
  try { fs.appendFileSync('/tmp/cj_reserve_fehler.log', `${Math.floor(t / 1000)}\t${(process.argv[1] || '?').split('/').pop()}\t${process.pid}\t${String((e && e.message) || e).replace(/\s+/g, ' ').slice(0, 160)}\n`); } catch {}
}
// Nachtrag 21.12. abends (Prüfer-Befund): bei SCHARFER Reserve überspringen Bestellung und Pflicht den alten Vorrang samt Global-Bremse (die
// Vorrang-Skripte sind Import-Klasse und hielten die Lagerprüfungen ausserhalb IMMER_FREI bis zu 90 min auf). Schatten, «aus», fehlendes oder
// kaputtes Modul, unlesbare Regel → false: Takt wie vor dem 21.12.
async function reserveVorrangFrei(name) {
  try {
    if (!reserveLaden) reserveLaden = import('./cj_punkte_reserve.mjs').catch(e => { reserveFehler(e); return null; });
    const mod = await reserveLaden;
    return !!(mod && typeof mod.vorrangFrei === 'function' && mod.vorrangFrei(name));
  } catch { return false; }  // MUT vorrang_try
}
async function reserveWarten() {   // → Grund aus cj_punkte_reserve.mjs warten() oder null (Modul fehlt oder wirft)
  try {
    if (!reserveLaden) reserveLaden = import('./cj_punkte_reserve.mjs').catch(e => { reserveFehler(e); return null; });
    const mod = await reserveLaden;
    if (mod) return await mod.warten((process.argv[1] || '?').split('/').pop());
  } catch (e) { reserveFehler(e); }  // MUT haken_try
  return null;
}
export async function takt(abstand = ABSTAND) {
  // 21.12. (Prüfer-Befund): ERST die Reserve, DANN der alte Vorrang samt Global-Bremse und Anteil-Uhren — wer in der Reserve wartet, setzt
  // weder /tmp/cj_vorrang noch eine Grind-/Specs-/Anteil-/Bremsuhr. Hat der alte Vorrang danach länger als NACH_VORRANG_MS aufgehalten, ist der
  // Entscheid alt: die Reserve wird noch einmal gefragt (ohne zweite Vorrang-Runde).
  const grund = await reserveWarten();  // MUT haken_ruf
  const t0 = Date.now();
  await vorrangWarten();
  if (Date.now() - t0 >= NACH_VORRANG_MS && RESERVE_NEU_FRAGEN.includes(grund)) {  // MUT nach_vorrang
    await reserveWarten();
  }
  await stempeln(abstand, (process.argv[1] || '?').split('/').pop());
}
// Gemeinsame Stempeluhr: Platz nehmen, protokollieren, bis dahin warten.
async function stempeln(abstand, name) {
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
    fs.appendFileSync(`/tmp/cj_takt_${d}.log`, `${Math.floor(start)}\t${name}\n`);
  } catch {}
  const warte = start * 1000 - Date.now();
  if (warte > 0) await sleep(warte);
}
// 27.12.2026 GRATIS-FRAGEN (0 CJ-Punkte: `product/queryVideosByProductId`, GEMESSEN 17.12. pointsInfo vor = nach, antwortet auch bei leerem Topf;
// `product/productComments`, Gratis-Sonde der Reserve). Die Punkte-Reserve hielt sie seit dem 22.12. mit an («Rest 473 ≤ 12'000»): der Video-Vorrat
// starb Lauf um Lauf im 15-min-Limit, seit dem 23.12. entstand kein neues Video-Reel. Hier: gemeinsame Stempeluhr ja (CJ-Tempolimit), Reserve und
// alter Vorrang nein, dazu ein eigener Mindestabstand — zwischen zwei Gratis-Fragen bleibt immer ein Platz für Bestellungen und Prüfungen.
// Protokollname «cj_takt_gratis…»: cj_punkte_anteil.py rechnet das Präfix cj_takt mit 0 Punkten. NUR für Endpunkte mit gemessenen 0 Punkten.
const GRATIS_ABSTAND = parseFloat(process.env.CJ_GRATIS_S || '3');
let gratisLetzte = 0;
export async function taktGratis(abstand = ABSTAND) {
  const rest = gratisLetzte + GRATIS_ABSTAND * 1000 - Date.now();
  if (rest > 0) await sleep(rest);
  await stempeln(abstand, 'cj_takt_gratis:' + (process.argv[1] || '?').split('/').pop());
  gratisLetzte = Date.now();
}
export async function frei() { return null; }   // Kompatibilitaet, ohne Wirkung
