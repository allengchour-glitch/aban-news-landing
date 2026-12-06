// groq_org_karte.mjs — «Konten-Karte»: welcher Groq-Schlüssel gehört zu welcher Organisation (= Groq-Konto). 06.12.2026, Betreiber «habe doch mehrere groq api».
//
// Warum: Ein Limit gilt je ORGANISATION und Modell, nicht je Schlüssel (GEMESSEN 06.12.: fünf Schlüssel = zwei Organisationen). Ein Schlüssel gehört für immer zu seiner Organisation,
// aber jeder Runner (eigener Prozess) lernte sie bisher einzeln aus dem ersten 429-Text — bei vielen Zusatzschlüsseln ein verlorener Versuch je Schlüssel, Prozess und Modell — und eine
// FALSCHE Vorgabe («Schlüssel 2 teilt das Konto mit 1») blieb unentdeckt, weil der zweite Schlüssel nie gefragt wurde. Die Karte hält das Gelernte über Prozesse hinweg fest und lässt es
// von groq_schluessel_status.mjs OHNE Kontingent füllen (zu grosse Anfrage an ein Modell ausserhalb der Kette → 413 mit «in organization `org_…`», kein Anfrage-Zähler, GEMESSEN 06.12.).
//
// Inhalt: NUR Kennungen (sha1-Kürzel des Schlüssels, 6 Hex-Zeichen) und Organisations-IDs — nie ein Schlüssel. Format:
//   { "orgs": { "<kennung>": "org_…" }, "ungueltig": { "<kennung>": <ms> }, "geprueft": { "<kennung>": <ms> }, "gecheckt": { "<kennung>": <ms> }, "fehler": { "<kennung>": { "n": <Anzahl>, "t": <ms>, "grund": "<kurzer Text>" } }, "stand": <ms> }
//   (geprueft = letzte Konto-Probe [413], gecheckt = letzte GÜLTIGKEITS-Prüfung per GET /models — beides kostet kein Kontingent; fehler = Fehlversuche der Konto-Probe in Folge samt letztem Grund, damit eine
//   still tote Probe [Probe-Modell weg, 5xx] in der Ampelzeile auftaucht statt stündlich ins Leere zu laufen — Gegenlesung W5)
// Zeitstempel müssen plausibel sein (Gegenlesung W4): ein in die Zukunft datiertes «gecheckt» (Uhrsprung, Schreiber mit vorgestellter Uhr) machte die Gültigkeitsprüfung «nie fällig», ein künftiges «geprueft» sperrte die
// Konto-Probe — «gecheckt» und «fehler» dürfen höchstens 1 Minute vorgehen, «geprueft» höchstens 24 h (die angenommene Probe setzt es bewusst ~23 h voraus).
// Lesen ist fehlertolerant (kaputte Datei = leere Karte, unplausible Einträge fallen weg); Schreiben ist atomar (Temp-Datei + rename) und nur bei Änderung.
// 06.12.2026 (Gegenlesung SEC-4/K6): Lesen-Ändern-Schreiben läuft unter einer Sperrdatei («<datei>.lock», exklusiv angelegt, nach 2 s als verwaist entfernt, höchstens 3 s Wartezeit — danach ohne Sperre weiter, die Karte ist
// Beiwerk). Vorher überschrieben sich gleichzeitige Schreiber (24 Prozesse: 14 von 24 Einträgen blieben; 8 Prozesse über 20 Runden: 103 von 160 gingen verloren), jeder hielt seinen Eintrag danach für geschrieben und schrieb ihn nie
// neu. Die Temp-Datei trägt einen Zufallsnamen und wird exklusiv angelegt (ein untergeschobener Symlink mit dem vorhersehbaren Namen «<datei>.<pid>» wurde sonst verfolgt).
import fs from 'node:fs';

export const ORG_RE = /^org_[A-Za-z0-9]{3,80}$/;
const KENNUNG_RE = /^[0-9a-f]{6}$/;
const leer = () => ({ orgs: {}, ungueltig: {}, geprueft: {}, gecheckt: {}, fehler: {}, stand: 0 });
const grundSauber = (g) => String(g ?? '').replace(/[\u0000-\u001f\u007f-\u009f]/g, ' ').slice(0, 60);   // Steuerzeichen/Zeilenumbrüche raus (Umlaute bleiben: «nicht verfügbar»)
const fehlerOk = (e, jetzt) => !!e && typeof e === 'object' && Number.isInteger(e.n) && e.n >= 1 && e.n <= 9999 && Number.isFinite(e.t) && e.t > 0 && e.t <= jetzt + 60e3 && typeof e.grund === 'string';

export function karteLesen(datei, jetzt = Date.now()) {
  const a = leer();
  try {
    const k = JSON.parse(fs.readFileSync(datei, 'utf8'));
    if (!k || typeof k !== 'object') return a;
    const grenze = { ungueltig: Infinity, geprueft: jetzt + 24 * 3600e3, gecheckt: jetzt + 60e3 };
    for (const [s, o] of Object.entries(k.orgs || {})) if (KENNUNG_RE.test(s) && ORG_RE.test(o)) a.orgs[s] = o;
    for (const f of ['ungueltig', 'geprueft', 'gecheckt']) for (const [s, t] of Object.entries(k[f] || {})) if (KENNUNG_RE.test(s) && Number.isFinite(t) && t > 0 && t <= grenze[f]) a[f][s] = t;
    for (const [s, e] of Object.entries(k.fehler || {})) if (KENNUNG_RE.test(s) && fehlerOk(e, jetzt)) a.fehler[s] = { n: e.n, t: e.t, grund: grundSauber(e.grund) };
    a.stand = Number.isFinite(k.stand) ? k.stand : 0;
  } catch { /* fehlt oder kaputt: leere Karte */ }
  return a;
}

const SPERRE_MAX_MS = 3000, SPERRE_ALT_MS = 2000;
const kurzWarten = (ms) => { try { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms); } catch { /* ohne SharedArrayBuffer: kein Warten */ } };
// → Freigabe-Funktion. Scheitert die Sperre (Ordner nicht beschreibbar, Wartezeit um), läuft der Aufrufer ohne weiter.
function sperreNehmen(datei) {
  const lock = datei + '.lock', ende = Date.now() + SPERRE_MAX_MS;
  for (;;) {
    if (Date.now() > ende) return () => {};      // die Frist gilt vor jedem Versuch — auch wenn sich eine verwaiste Sperre nicht entfernen lässt (kein Dauerlauf, GEFUNDEN vom Test mit abgestelltem unlinkSync)
    try { fs.closeSync(fs.openSync(lock, 'wx', 0o600)); return () => { try { fs.unlinkSync(lock); } catch { /* schon weg */ } }; }
    catch (e) {
      if (e.code !== 'EEXIST') return () => {};
      try { if (Date.now() - fs.statSync(lock).mtimeMs > SPERRE_ALT_MS) { fs.unlinkSync(lock); kurzWarten(1); continue; } } catch { /* inzwischen freigegeben: nächster Versuch */ }
      kurzWarten(5 + Math.floor(Math.random() * 15));
    }
  }
}

// aenderung: { orgs: {kennung: org}, ungueltig: {kennung: ms}, gueltig: [kennung…] (streicht «ungueltig»), geprueft: {kennung: ms}, gecheckt: {kennung: ms}, fehler: {kennung: {n, t, grund}}, fehlerWeg: [kennung…] (streicht «fehler») } — gibt die gemischte Karte zurück.
export function karteMischen(datei, aenderung = {}, jetzt = Date.now()) {
  const frei = sperreNehmen(datei);
  try { return karteMischenOhneSperre(datei, aenderung, jetzt); } finally { frei(); }
}
function karteMischenOhneSperre(datei, aenderung, jetzt) {
  const { orgs = {}, ungueltig = {}, gueltig = [], geprueft = {}, gecheckt = {}, fehler = {}, fehlerWeg = [] } = aenderung;
  const a = karteLesen(datei);
  let neu = false;
  for (const [s, o] of Object.entries(orgs)) if (KENNUNG_RE.test(s) && ORG_RE.test(o) && a.orgs[s] !== o) { a.orgs[s] = o; neu = true; }
  for (const [s, t] of Object.entries(ungueltig)) if (KENNUNG_RE.test(s) && Number.isFinite(t) && a.ungueltig[s] !== t) { a.ungueltig[s] = t; neu = true; }
  for (const s of gueltig) if (s in a.ungueltig) { delete a.ungueltig[s]; neu = true; }
  for (const [s, t] of Object.entries(geprueft)) if (KENNUNG_RE.test(s) && Number.isFinite(t) && a.geprueft[s] !== t) { a.geprueft[s] = t; neu = true; }
  for (const [s, t] of Object.entries(gecheckt)) if (KENNUNG_RE.test(s) && Number.isFinite(t) && a.gecheckt[s] !== t) { a.gecheckt[s] = t; neu = true; }
  for (const [s, e] of Object.entries(fehler)) if (KENNUNG_RE.test(s) && fehlerOk(e, Date.now())) { const alt = a.fehler[s], neuer = { n: e.n, t: e.t, grund: grundSauber(e.grund) }; if (!alt || alt.n !== neuer.n || alt.t !== neuer.t || alt.grund !== neuer.grund) { a.fehler[s] = neuer; neu = true; } }
  for (const s of fehlerWeg) if (s in a.fehler) { delete a.fehler[s]; neu = true; }
  if (!neu) return a;
  a.stand = jetzt;
  const tmp = datei + '.' + process.pid + '.' + Math.random().toString(36).slice(2, 10);
  try { fs.writeFileSync(tmp, JSON.stringify(a), { mode: 0o600, flag: 'wx' }); fs.renameSync(tmp, datei); }
  catch { try { fs.unlinkSync(tmp); } catch { /* nichts zu räumen */ } }
  return a;
}

// Organisation aus einem Groq-Fehlertext («… in organization `org_01abc…` service tier …») — gleiche Lesart wie groq_text.orgAusText, hier für die Probe
export function orgAusText(text) { const m = /organization\s+[`'"]?(org_[A-Za-z0-9]+)/i.exec(String(text || '')); return m ? m[1] : null; }
