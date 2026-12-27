// groq_text.mjs — EINE Groq-Anbindung fuer alle CJ-Importer (02.09.2026).
//
// Befund: Groq hat llama-3.1-8b-instant und llama-4-scout abgeschaltet; openai/gpt-oss-120b
// scheitert mit response_format=json_object an «Failed to validate JSON» und liefert ohne
// response_format leeren content (Reasoning frisst max_tokens). Alle drei Importer trugen die
// alte Modellliste — Ergebnis am 02.09.: 3'940-mal «skip(gemini)» in vier Runner-Logs, nur 550
// angelegte Produkte. Die Textstufe war der Engpass, nicht CJ und nicht Shopify.
//
// Gemessen (je 3 Muster): openai/gpt-oss-20b mit reasoning_effort=low, OHNE response_format,
// max_tokens 1500 → 3/3, ~700 ms, faktentreu. groq/compound-mini mit json_object → 3/3, ~5 s,
// erfindet aber Details («Aktivkohle, Keramik»). Deshalb 20b zuerst, compound-mini nur Auffangnetz.
// Der Parser nimmt das JSON zwischen erster «{» und letzter «}» — Fences oder Vorspann sind egal.

import fs from 'node:fs';
import crypto from 'node:crypto';
import { floskelZaehler, VERBOTEN, beginntMitDies } from './cj_copy_prompt.mjs';
import { erfundeneZahlen, quelleAusPrompt, zahlenHinweis } from './lib/zahlen_wache.mjs';
import { karteLesen, karteMischen } from './lib/groq_org_karte.mjs';
import { groqFuerBilder } from './lib/bild_frage.mjs';
// 26.11.2026: alle fünf Schlüssel (KEY4/KEY5 lagen ungenutzt im Env). Gemessen: je Schlüssel 8'000 Tokens/Minute und
// ~1'000 Anfragen/Tag je Modell — 4 parallele Runner sprengten mit 3 Schlüsseln die Minutengrenze → «skip(gemini)», CJ-Punkte verloren.
// 06.12.2026 MEHR SCHLÜSSEL (Betreiber «habe doch mehrere groq api»): Plätze 1–5 wie bisher (GROQ_API_KEY, …2, …3 [Alias GROQ_API_KEY_3], …4, …5), dazu GROQ_API_KEY6 … GROQ_API_KEY20
// (der Platz ist die Zahl; Alias GROQ_API_KEY_6 …) und die Sammelvariable GROQ_API_KEYS_EXTRA (Schlüssel durch Komma, Semikolon, Leerzeichen oder Zeilenumbruch getrennt; Plätze 21, 22, …).
// ⚠️ Ein Limit gilt je ORGANISATION (= Groq-Konto) und Modell, nicht je Schlüssel (GEMESSEN 06.12.: Schlüssel 1, 2, 4, 5 teilen EINEN Zähler, 3 ist die zweite Organisation) — nur Schlüssel
// aus ANDEREN Groq-Konten bringen mehr Kontingent; weitere Schlüssel desselben Kontos kosten nur Anfragen. ⚠️⚠️ Groqs Acceptable Use Policy (console.groq.com/docs/legal/ai-policy) verbietet,
// Limits «by registering multiple accounts or orchestrating usage between multiple organizations» zu umgehen, und das Services Agreement §7 erlaubt die Sperre ohne Vorwarnung — NICHT dazu
// einladen, weitere Konten anzulegen. Der saubere Weg ist der Tarif «Developer» (nach Verbrauch, keine Grundgebühr, Spend-Limit); die Plätze 6–20/EXTRA sind für Schlüssel innerhalb DERSELBEN
// Organisation oder eines bezahlten Kontos gedacht. Die Organisation eines Zusatzschlüssels lernt der Code aus dem ersten 429-Text
// (orgLernen: höchstens ein verlorener Versuch je Schlüssel, Modell und Prozess); GROQ_ORG_GRUPPEN («1,2,4,5|3|6|7,8», Zahlen = Plätze) sagt Gruppen vorab, auch für Plätze über 5.
const envKey = (n) => (process.env[n] || '').trim();
const PLAETZE = [envKey('GROQ_API_KEY'), envKey('GROQ_API_KEY2'), envKey('GROQ_API_KEY3') || envKey('GROQ_API_KEY_3'), envKey('GROQ_API_KEY4'), envKey('GROQ_API_KEY5')];
for (let n = 6; n <= 20; n++) PLAETZE.push(envKey('GROQ_API_KEY' + n) || envKey('GROQ_API_KEY_' + n));
PLAETZE.push(...String(process.env.GROQ_API_KEYS_EXTRA || '').split(/[\s,;]+/).map(s => s.trim()).filter(Boolean));
// 06.12.2026 (Gegenlesung SEC-7): die Zusatzplätze 6–20 und die EXTRA-Liste nehmen nur echte Groq-Schlüssel (gsk_ + Buchstaben/Ziffern — dieselbe Lesart wie fr_uebersetzen.py). Ein Einfüge-Fehler (Anführungszeichen,
// JSON-Liste, Kommentar, ein FREMDER Schlüssel in derselben Variable) ginge sonst als Bearer an api.groq.com und belegte Plätze, die je Aufruf drei Fehlversuche kosten. Platz 1–5 bleiben wie sie sind.
// Platznummern 6–20 bleiben stehen (leer), die EXTRA-Liste rückt zusammen (Plätze 21 ff. zählen nur gültige Einträge — wie in Python).
const GSK_RE = /^gsk_[A-Za-z0-9]+$/;
{ let verworfen = 0;
  for (let i = 5; i < 20; i++) if (PLAETZE[i] && !GSK_RE.test(PLAETZE[i])) { PLAETZE[i] = ''; verworfen++; }
  for (const k of PLAETZE.splice(20)) { if (GSK_RE.test(k)) PLAETZE.push(k); else verworfen++; }
  if (verworfen) console.warn(`  ⚠️ groq_text: ${verworfen} Zusatz-Token (GROQ_API_KEY6…20 / GROQ_API_KEYS_EXTRA) sind kein Groq-Schlüssel (gsk_…) und werden nicht gesendet`); }
const KEYS = [...new Set(PLAETZE.filter(Boolean))];

// 01.12.2026 VORRANG-RESERVE (Gegenstück zu zweitmodell.reserviert, 05.10.): qwen/qwen3.8-27b ist das BILDMODELL der Social-Jury und des
// Bestell-Bildvergleichs (Python). Sein Tageskontingent (200'000 Tokens je Organisation) auf dem Reserve-Schlüssel (Standard Nr. 3 = eigene
// Organisation) gehört nur diesen Vorrang-Aufrufern. Diese Kette fiel bei leeren gpt-oss-Kontingenten als dritte Stufe auf qwen zurück —
// über ALLE Schlüssel — und leerte es auch dort: Jury «Groq-Tageskontingent leer (Schlüssel [1, 2, 3])», YouTube/IG/TikTok ohne Post
// (GEMESSEN 01.12. 20:20–21:02 UTC; Schlüssel 1+2+4+5 sind eine Organisation, 3 die zweite).
export const RESERVE_MODELL = (process.env.GROQ_MODELL_BILD || 'qwen/qwen3.8-27b').trim();
const RESERVE_NR = Number(process.env.GROQ_RESERVE_SCHLUESSEL || 3);
const RESERVE_KEY = (PLAETZE[RESERVE_NR - 1] || '').trim();
// 06.12.2026 (Gegenlesung K5): ein AUSDRÜCKLICH gesetzter Reserve-Platz ohne Schlüssel (Tippfehler, Platz 7 bei fünf Schlüsseln) liess die Vorrang-Reserve STILL entfallen — qwen lief dann auf allen Schlüsseln, auch auf dem
// der Social-Jury. Jetzt Warnung beim Laden und Flag für die Ampelzeile (groq_schluessel_status.mjs). Ohne die Variable bleibt Platz 3 die Vorgabe (fehlt er, ist das gewollt: ein Konto, keine Reserve).
export const RESERVE_LEER = String(process.env.GROQ_RESERVE_SCHLUESSEL ?? '').trim() !== '' && !RESERVE_KEY;
if (RESERVE_LEER) console.warn(`  ⚠️ groq_text: GROQ_RESERVE_SCHLUESSEL=${/^\d{1,3}$/.test(String(process.env.GROQ_RESERVE_SCHLUESSEL).trim()) ? String(process.env.GROQ_RESERVE_SCHLUESSEL).trim() : '(keine Zahl)'} zeigt auf keinen belegten Platz — die Vorrang-Reserve für das Bildmodell entfällt`);
// true = dieses Modell auf diesem Schlüssel ist für Vorrang-Aufrufer reserviert und hier tabu (GROQ_VORRANG=1 hebt es für Vorrang-Läufe auf).
export function reserviert(model, key) {
  if (model !== RESERVE_MODELL || process.env.GROQ_VORRANG === '1') return false;
  return (!!RESERVE_KEY && key === RESERVE_KEY) || groqFuerBilder();   // 27.12.2026: seit Google 402 meldet, prüft dieses Modell auf Konto 1 die Importbilder (lib/bild_frage.mjs) — ein Text kostet dort so viele Tokens wie eine Bildfrage
}
export function schluesselFuer(model, keys = KEYS) { return keys.filter(k => !reserviert(model, k)); }
// Für groq_schluessel_status.mjs (06.12.2026): Plätze (1-basiert, Reihenfolge wie beim Fragen) und Kennungen. Die Schlüssel verlassen den Prozess nie; ausgegeben wird nur Platz + Kennung.
export function schluesselPlaetze() {
  const gesehen = new Set(), aus = [];
  PLAETZE.forEach((k, i) => { if (k && !gesehen.has(k)) { gesehen.add(k); aus.push({ platz: i + 1, key: k }); } });
  return aus;
}
export const schluesselKennung = (key) => crypto.createHash('sha1').update(String(key)).digest('hex').slice(0, 6);
export const vorgabeGruppe = (key) => ORG_VORGABE.get(key) || null;

export const GROQ_MODELLE = [
  { model: 'openai/gpt-oss-20b', body: { reasoning_effort: 'low', max_tokens: 1500 } },
  // 04.10.2026 22:50: gpt-oss-20b hatte das Tageskontingent (200'000 Tokens JE Modell und Organisation) auf BEIDEN
  // Organisationen verbraucht, DeepSeek und Gemini 402 → die Importer bekamen keine Texte («skip(gemini)» ~ jeder zweite).
  // gpt-oss-120b hat ein eigenes Kontingent; mit reasoning_effort low und 2'500 Tokens kommt JSON (gemessen 1,7 s,
  // «Gepolsterte Kapuzenjacke für Damen» — besser als 20b). Vor compound-mini, das Details erfindet.
  { model: 'openai/gpt-oss-120b', body: { reasoning_effort: 'low', max_tokens: 2500 } },
  // 26.11.2026: groq/compound-mini gibt es nicht mehr (404 model_not_found für alle Schlüssel) — entfernt.
  // 26.11.2026 23:45 (Messung): Das Limit ist 200'000 Tokens/TAG je Modell und ORGANISATION, nicht je Schlüssel —
  // Schlüssel 1, 2, 4, 5 sind dieselbe Organisation (…00m9s9vb), Schlüssel 3 eine zweite. Beide Organisationen hatten
  // gpt-oss-20b UND -120b am Abend bei ~199'800 → 22 von 28 Produkten «skip(gemini)», DeepSeek (Guthaben 0.00) und Gemini
  // (402 prepayment depleted) fangen nichts auf. qwen3.8-27b hat ein eigenes Kontingent; mit reasoning_effort none kommt
  // gültiges JSON in ~0,7 s mit ~150 Ausgabe-Tokens (Probe Herrenhemd: Format, ss, keine erfundenen Angaben) — die
  // Grenze von 1'000 Ausgabe-Tokens/Minute reicht damit für ~6 Texte/Minute je Organisation. Darum als drittes Modell.
  { model: 'qwen/qwen3.8-27b', body: { reasoning_effort: 'none', max_tokens: 1400 } },
];

export function jsonAusText(c) {
  c = String(c || '').replace(/```json|```/g, '').trim();
  const a = c.indexOf('{'), b = c.lastIndexOf('}');
  if (a < 0 || b < 0) return null;
  try { return JSON.parse(c.slice(a, b + 1)); } catch { return null; }
}

// Gibt das geparste JSON-Objekt zurueck (title/html), oder null wenn kein Modell antwortet.
// 27.11.2026 (Workflow automation-und-kunden P4): Tageskontingent leer → Merker, damit der Grind VOR der
// CJ-Detailabfrage (10 Punkte) anhält statt ~280 Produkte/Tag mit «skip(gemini)» zu verwerfen. Datei, weil jede
// Runner-Gruppe ein eigener node-Prozess ist. Gilt nicht mehr, sobald DeepSeek/Gemini seit dem Merker geliefert haben.
//
// 03.12.2026 GROQ-VORSORGE — Groq stellt den Gratis-Tarif ab 14.12.2026 auf 100 Anfragen/Tag und 10/Minute je Modell und
// ORGANISATION um (heute 1'000/Tag, 8'000 Tokens/Minute, 200'000 Tokens/Tag). Lücken, die erst mit dem knappen Kontingent wehtun:
//  (1) Die Erkennung kannte nur «tokens per day». «requests per day (RPD)» galt als Minutengrenze: 20 s warten, zwei Runden wiederholen,
//      KEINE Marke → die Importer gaben weiter CJ-Punkte für Produkte aus, die danach als «keine Texte» verworfen wurden.
//  (2) Limits gelten je Modell und ORGANISATION, nicht je Schlüssel (Schlüssel 1, 2, 4, 5 = eine Organisation, 3 = die zweite): nach dem ersten
//      429 probierte die Kette trotzdem jeden weiteren Schlüssel derselben Organisation. Jetzt: Zuordnung der Schlüssel-Plätze (Vorgabe gemessen,
//      GROQ_ORG_GRUPPEN), gegengeprüft mit den Organisationen aus den 429-Texten; ein Tageslimit sperrt das Paar (Modell, Organisation) 60–600 s,
//      eine Minutengrenze (RPM/TPM) bis retry-after (höchstens 20 s).
//  (3) Niemand sah den Füllstand: Beobachter (Kopfzeilen x-ratelimit-*-requests → /tmp/groq_kontingent.json, je Modell und Organisation, die Ampel
//      liest es), Bulk-Reserve (die Importer lassen 20 % des Tageseimers stehen, GROQ_BULK_RESERVE_PROZENT; GROQ_VORRANG=1 hebt sie auf) und
//      Nachbesserung (2. Anfrage je Produkt) nur bei ≥ 50 % Eimer — FR-Übersetzung und Bestell-Bildvergleich (Python, gleiche Schlüssel) sollen nicht verhungern.
//  (4) kontingentFrei() war rein nachträglich (Merker erst NACH einem gescheiterten Text, also nach den CJ-Punkten): jetzt auch vorausschauend —
//      ist jedes Paar am Tageslimit der Organisation oder an der Reserve, ist es nicht frei.
//  Der Eimer füllt sich stetig (gemessen 03.12.: 6 von 1'000 verbraucht → «reset 8m38.4s» = 86,4 s je Anfrage = 86'400 s für den vollen Eimer); die
//  Schätzung folgt der Kopfzeile x-ratelimit-reset-requests (Zeit bis voll, bei festem Fenster ebenso richtig), ohne sie dem 24-h-Takt.
//  Selbsttest: node automation/groq_text_limit_test.mjs (Dateien per GROQ_TPD_DATEI / GROQ_KONTINGENT_DATEI umlenkbar).
const TPD_DATEI = process.env.GROQ_TPD_DATEI || '/tmp/groq_tpd_leer.json';
export const KONTINGENT_DATEI = process.env.GROQ_KONTINGENT_DATEI || '/tmp/groq_kontingent.json';   // exportiert: groq_schluessel_status.mjs liest daraus den Tarif je Konto (x-ratelimit-limit-requests)
const BULK_RESERVE = (() => { const v = Number(process.env.GROQ_BULK_RESERVE_PROZENT ?? 20); return Number.isFinite(v) ? Math.min(90, Math.max(0, v)) / 100 : 0.2; })();
const NACHBESSERUNG_AB = 0.5;       // zweite Anfrage je Produkt (Floskel-Neufassung) nur, wenn der Eimer noch mindestens halb voll ist
const SPERRE_TAG_SEK = [60, 600];   // Tageslimit: so lange meidet dieser Prozess das Paar (Modell, Organisation): retry-after, mindestens/höchstens
const SPERRE_MINUTE_MAX = 20;       // Minutengrenze (RPM/TPM): retry-after, höchstens so lange, wie die Kette ohnehin schläft
const MERKER_SEK = [1800, 7200];    // Merker «Text-KI leer»: mindestens/höchstens
const klemme = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
let ersatzSeit = 0;
// Attrappen-Schutz (03.12.2026): Prüfläufe mit ERSETZTEM fetch und NICHT umgelenkten Dateien schrieben in die ECHTEN Standarddateien (Merker mit «erstmals» 161 min voraus, Eimer-Einträge «org_AAA» / «lim 100»;
// ein Merker aus einem Prüflauf legt die Importer bis zu 2 h still, ein falscher Eimer sperrt Modelle über die Reserve). Ist fetch nach dem Laden dieses Moduls ersetzt worden, liest und schreibt
// das Modul die Standarddateien nicht (umgelenkte Dateien — GROQ_TPD_DATEI, GROQ_KONTINGENT_DATEI, GEMINI_FREI_DATEI — bleiben erlaubt; so laufen die Selbsttests). Im Betrieb bleibt fetch das eingebaute.
const FETCH_ECHT = globalThis.fetch;
let attrappeGemeldet = false;
export function schreibenErlaubt(umgelenkt) {
  if (umgelenkt || globalThis.fetch === FETCH_ECHT) return true;
  if (!attrappeGemeldet) { attrappeGemeldet = true; console.warn('  ⚠️ groq_text: fetch ist ersetzt (Prüflauf?) und die Merker-/Eimer-Dateien sind nicht umgelenkt — die echten /tmp-Dateien werden weder gelesen noch geschrieben'); }
  return false;
}
// Ein Merker gilt nur, wenn er plausibel ist: nicht aus der Zukunft gesetzt und höchstens MERKER_SEK[1] (+ 2 min Toleranz) voraus. Sonst war es ein Uhrsprung oder ein
// fremder Schreiber (03.12.2026: ein Prüflauf mit vorgestellter Uhr schrieb «erstmals» 161 min in die Zukunft in die ECHTE Datei) — so ein Merker legte die Importer für
// Stunden oder Tage still. Dasselbe gilt für die Datei des Gemini-Gratis-Anbieters.
function merkerAktiv(m, jetzt = Date.now()) {
  if (!m || !Number.isFinite(m.bis) || jetzt >= m.bis) return false;
  return m.bis - jetzt <= (MERKER_SEK[1] + 120) * 1000 && !(Number(m.gesetzt) > jetzt + 120e3);
}
// Eine Eimer-Beobachtung ist brauchbar, wenn die Zahlen stimmen, sie nicht aus der Zukunft stammt (ein Eintrag «leer, in 3 h» würde den Eimer bis dahin sperren) und höchstens 48 h alt ist.
const beobachtungOk = (v, jetzt = Date.now()) => !!v && v.lim > 0 && Number.isFinite(Number(v.rest)) && Number.isFinite(v.t) && v.t <= jetzt + 60e3 && jetzt - v.t < 48 * 3600e3;
// Ausfall (kein Kontingent: Schlüssel widerrufen 401/403, Modell abgeschaltet 404/«model_decommissioned», Dienst gestört 5xx, Netz weg): jedes Produkt scheitert, und die CJ-Abfragen davor
// kosten Punkte (Gegenlesung 03.12.2026: widerrufener Schlüssel 3 → 33'226 von 33'768 Details ohne Text = 332'260 Punkte am Tag). Erste Sperre 10 min, nach jedem Ablauf mit erneutem
// Fehlschlag doppelt so lang, höchstens 2 h; gleichzeitig scheiternde Prozesse steigern die Stufe nicht, solange der Merker läuft.
const AUSFALL_SEK = [600, 7200];
function tpdMerken(sek, ausfall = false) {
  if (!schreibenErlaubt(process.env.GROQ_TPD_DATEI)) return;
  const jetzt = Date.now();
  // «erstmals» = seit wann die Text-KI OHNE längere Lücke (2 h) am Limit ist — die Ampel meldet erst dauerhafte Not, nicht jede Tagespause. Nie aus der Zukunft (Uhrsprung, fremder Schreiber).
  let erstmals = jetzt, stufe = 0;
  try {
    const alt = JSON.parse(fs.readFileSync(TPD_DATEI, 'utf8'));
    if (alt && jetzt - alt.bis < 2 * 3600e3) {
      erstmals = Math.min(jetzt, Number(alt.erstmals || alt.gesetzt) || jetzt);
      if (ausfall && alt.art === 'ausfall') stufe = Math.min(5, (Number(alt.stufe) || 0) + (jetzt >= alt.bis ? 1 : 0));
    }
  } catch {}
  const dauer = ausfall ? Math.min(AUSFALL_SEK[1], AUSFALL_SEK[0] * 2 ** stufe) : klemme(sek || 0, MERKER_SEK[0], MERKER_SEK[1]);
  const tmp = TPD_DATEI + '.' + process.pid;       // atomar: eine zerrissene Lesung gälte als «frei»
  try { fs.writeFileSync(tmp, JSON.stringify({ bis: jetzt + dauer * 1000, gesetzt: jetzt, erstmals, art: ausfall ? 'ausfall' : 'tag', ...(ausfall ? { stufe } : {}) })); fs.renameSync(tmp, TPD_DATEI); }
  catch { try { fs.unlinkSync(tmp); } catch {} }
}
// Tageslimit (Tokens ODER Anfragen je Tag) — Warten hilft nicht. Minutengrenzen («per minute», TPM/RPM) bleiben bewusst ausgenommen.
export function tageslimit(text) { return /(tokens|requests) per day|\b(TPD|RPD)\b/i.test(String(text || '')); }
export function orgAusText(text) { const m = /organization\s+[`'"]?(org_[A-Za-z0-9]+)/i.exec(String(text || '')); return m ? m[1] : null; }
// Groq-Dauer («8m38.4s», «3h47m31.2s», «659ms», «1d2h») → Sekunden; null, wenn nicht lesbar
export function dauerSek(s) {
  s = String(s ?? '').trim();
  if (!/^(\d+(\.\d+)?(ms|d|h|m|s))+$/.test(s)) return null;
  let sum = 0;
  for (const [, v, u] of s.matchAll(/(\d+(?:\.\d+)?)(ms|d|h|m|s)/g)) sum += parseFloat(v) * ({ ms: 0.001, s: 1, m: 60, h: 3600, d: 86400 })[u];
  return sum;
}

// ── Organisationen: ein Limit gilt je Modell und ORGANISATION, nicht je Schlüssel ──────────────────────────────────────────────────────────────────
// Vorgabe = die fünf Schlüssel-Plätze (GROQ_API_KEY, …2, …3, …4, …5), GEMESSEN 26.11./03.12. an den 429-Texten und Kopfzeilen: 1, 2, 4, 5 = eine Organisation,
// 3 = die zweite. Per GROQ_ORG_GRUPPEN überschreibbar («1,2,4,5|3»; leer = keine Vorgabe, dann gilt nur, was aus den 429-Texten gelernt wurde — jede neue
// Prozess-Runde probiert dann einmal jeden Schlüssel). Nach einem Schlüsseltausch die Vorgabe prüfen: widerspricht ein 429-Text ihr (gleiche Gruppe, aber
// verschiedene Organisation — oder umgekehrt), gilt sie für den Rest des Prozesses nicht mehr.
const ORG_VORGABE = new Map();      // Schlüssel → Gruppe («g0», «g1»); Plätze über 5 nur, wenn GROQ_ORG_GRUPPEN sie nennt — sonst lernt der Code ihre Organisation aus dem ersten 429-Text
(process.env.GROQ_ORG_GRUPPEN ?? '1,2,4,5|3').split('|').forEach((g, i) => g.split(',').map(s => Number(s.trim())).forEach(nr => { if (nr >= 1 && PLAETZE[nr - 1]) ORG_VORGABE.set(PLAETZE[nr - 1], 'g' + i); }));
let vorgabeGilt = true;
const sid = schluesselKennung;   // Kennung für Beobachter/Ampel/Konten-Karte — nie der Schlüssel. EINE Formel (Gegenlesung T1): das Statuswerkzeug schreibt mit schluesselKennung, diese Datei liest mit sid — zwei Kopien wären zwei Kennungen
const orgGelernt = new Map();       // Schlüssel → Organisation aus dem 429-Text («in organization `org_…`») oder aus der Konten-Karte
function orgVon(key) {
  const g = vorgabeGilt && ORG_VORGABE.get(key);
  if (g) {
    // Mitglied einer Vorgabe-Gruppe (gleiche Gruppe ⇔ gleiches Konto): kennt IRGENDEIN Mitglied seine echte Organisation, gilt sie für ALLE Mitglieder und für jeden Schlüssel derselben Organisation. Vorher bekam die
    // Gruppe den Namen «g0», ein Zusatzschlüssel im selben Konto aber «org_…» — zwei Sperr- und Eimer-Schlüssel für EIN Limit (Gegenlesung K2, 06.12.2026: 8 statt 5 Anfragen je Tageslimit, Bulk-Reserve umgangen).
    for (const [k2, g2] of ORG_VORGABE) if (g2 === g) { const o = orgGelernt.get(k2); if (o) return o; }
    return g;
  }
  return orgGelernt.get(key) || null;
}
function orgGegenprobe(key) {
  const g = ORG_VORGABE.get(key); if (!vorgabeGilt || !g) return;
  const org = orgGelernt.get(key);
  for (const [k2, o2] of orgGelernt) {      // Gegenprobe: gleiche Gruppe ⇔ gleiche Organisation
    const g2 = ORG_VORGABE.get(k2);
    if (k2 !== key && g2 && (g2 === g) !== (o2 === org)) { vorgabeGilt = false; console.warn('  ⚠️ groq_text: Schlüssel-Gruppen (GROQ_ORG_GRUPPEN) widersprechen den 429-Texten bzw. der Konten-Karte — es gilt nur noch das Gelernte'); return; }
  }
}
// Konten-Karte (06.12.2026, lib/groq_org_karte.mjs): Schlüssel-Kennung → Organisation über Prozesse hinweg. Beim Laden gelesen (jeder Runner kennt die Konten sofort, auch widerlegte Vorgaben —
// z. B. nach einem Schlüsseltausch — fallen so beim Start auf statt nie), beim Lernen ergänzt. Gefüllt auch von groq_schluessel_status.mjs (413-Probe ohne Kontingent). Nur Kennungen, nie Schlüssel.
export const ORG_KARTE_DATEI = process.env.GROQ_ORG_DATEI || (process.env.GROQ_TMP_DIR || '/tmp') + '/groq_org_karte.json';   // GROQ_TMP_DIR: nur für Prüfläufe (eine Mutationsprobe schrieb sonst Attrappen-Einträge in die echte Datei)
const kartenKennungen = new Set();      // schon in der Karte (spart das erneute Lesen je 429)
function orgKarteLaden() {
  if (!schreibenErlaubt(process.env.GROQ_ORG_DATEI)) return;
  const karte = karteLesen(ORG_KARTE_DATEI);
  for (const key of KEYS) { const o = karte.orgs[sid(key)]; if (o) { kartenKennungen.add(sid(key) + o); if (!orgGelernt.has(key)) orgGelernt.set(key, o); } }
  for (const key of KEYS) if (orgGelernt.has(key)) orgGegenprobe(key);
}
function orgLernen(key, org) {
  orgGelernt.set(key, org);
  if (!kartenKennungen.has(sid(key) + org) && schreibenErlaubt(process.env.GROQ_ORG_DATEI)) { karteMischen(ORG_KARTE_DATEI, { orgs: { [sid(key)]: org } }); kartenKennungen.add(sid(key) + org); }
  orgGegenprobe(key);
}
orgKarteLaden();
// Ungültig/gesperrt (Gegenlesung K3/SEC-1, 06.12.2026): ein widerrufener oder gesperrter Schlüssel, dessen Konto schon in der Karte stand, blieb in der Ampel grün (die stündliche Probe fragt nur Schlüssel OHNE Konto). Jetzt
// meldet die Kette 401 und «organization_restricted» je Schlüssel und Prozess einmal in die Karte; groq_schluessel_status.mjs macht daraus «⚠️ Platz n ungültig oder gesperrt» und prüft täglich alle Schlüssel neu.
// Nur 401 — ein 403 kommt auch von vorgeschalteten Schutzdiensten («Verifying your connection», Task #47) und träfe sonst alle Schlüssel auf einmal.
const ungueltigGemeldet = new Set();
function ungueltigMelden(key) {
  if (ungueltigGemeldet.has(key) || !schreibenErlaubt(process.env.GROQ_ORG_DATEI)) return;
  ungueltigGemeldet.add(key);
  try { karteMischen(ORG_KARTE_DATEI, { ungueltig: { [sid(key)]: Date.now() } }); } catch { /* die Karte ist Beiwerk */ }
}
const ausfallGemeldet = new Set();
function ausfallMelden(status, code) {      // einmal je Prozess und Art, nie ein Schlüssel — damit ein dauerhafter Fehler im Importer-Log auffällt, statt still Punkte zu kosten
  const k = status + '|' + code; if (ausfallGemeldet.has(k)) return; ausfallGemeldet.add(k);
  console.warn(`  ⚠️ groq_text: HTTP ${status}${code ? ' ' + code : ''} — dauerhafter Fehler dieses Schlüssels oder Modells, zählt als Ausfall (Merker statt weiterer CJ-Abfragen)`);
}
// «Minutenlimit» heisst: Warten hilft. Ein 429 mit ANDEREM Text («spend limit», «exceeded», …) ist keins — Warten hilft nicht (Gegenlesung K1).
export function minutenGrenze(text) { return /\bper (minute|second)\b|\b(TPM|RPM|TPS|RPS)\b/i.test(String(text || '')); }
const tagBis = new Map(), minBis = new Map();    // `${modell}|${org}` → ms: Tageslimit bzw. Minutengrenze dieser Organisation erreicht
const sperrKey = (model, key) => { const o = orgVon(key); return o ? model + '|' + o : null; };
function tagGesperrt(model, key) { const k = sperrKey(model, key); return !!k && (tagBis.get(k) || 0) > Date.now(); }
function minutenRest(model, key) { const k = sperrKey(model, key); return k ? Math.max(0, ((minBis.get(k) || 0) - Date.now()) / 1000) : 0; }
function sperren(map, model, key, sek) { const k = sperrKey(model, key); if (k) map.set(k, Math.max(map.get(k) || 0, Date.now() + sek * 1000)); }

// ── Füllstand des Tages-Anfrageeimers (Beobachter) ───────────────────────────────────────────────────────────────────────────────────────────────
const beobachtet = new Map();       // `${modell}|org:${org}` (Schlüssel einer Organisation teilen EINEN Eimer) bzw. `${modell}|${sid}` → { rest, lim, t, reset? }
const bKey = (model, key) => { const o = orgVon(key); return model + '|' + (o ? 'org:' + o : sid(key)); };
// Eimerstand jetzt (0..1). Gefüllt wird stetig: bis «reset» (Kopfzeile x-ratelimit-reset-requests = Zeit bis voll) linear, ohne sie lim Anfragen je 86'400 s.
export function anteilJetzt(b, jetzt = Date.now()) {
  if (!b || !(b.lim > 0)) return 1;
  const s = Math.max(0, jetzt - b.t) / 1000, rest = Number(b.rest);
  const zu = b.reset > 0 ? Math.min(1, s / b.reset) * (b.lim - rest) : s * b.lim / 86400;
  return Math.max(0, Math.min(1, (rest + zu) / b.lim));
}
// Stand der anderen Prozesse (die Runner sind kurzlebig: jeder neue Prozess würde sonst blind bis unter die Reserve verbrauchen)
let dateiStand = { t: 0, m: new Map() };
function dateiBeobachtungen() {
  if (Date.now() - dateiStand.t < 20000) return dateiStand.m;
  dateiStand = { t: Date.now(), m: new Map() };
  if (!schreibenErlaubt(process.env.GROQ_KONTINGENT_DATEI)) return dateiStand.m;
  try { for (const [k, v] of Object.entries(JSON.parse(fs.readFileSync(KONTINGENT_DATEI, 'utf8')) || {})) if (beobachtungOk(v)) dateiStand.m.set(k, v); } catch {}
  return dateiStand.m;
}
function stand(model, key) {      // frischeste Beobachtung: dieser Prozess oder Datei, je Organisation oder (älter/unbekannt) je Schlüssel
  let b = null;
  for (const k of [bKey(model, key), model + '|' + sid(key)]) for (const q of [beobachtet.get(k), dateiBeobachtungen().get(k)]) if (q && (!b || q.t > b.t)) b = q;
  return b;
}
function reserveVoll(model, key) {
  if (!BULK_RESERVE || process.env.GROQ_VORRANG === '1') return false;
  const b = stand(model, key);
  return !!b && anteilJetzt(b) < BULK_RESERVE;
}
function nachbesserungOk(model, key) {
  const b = stand(model, key);
  return !b || anteilJetzt(b) >= NACHBESSERUNG_AB;
}
let zuletztGeschrieben = 0;
function kontingentBeobachten(model, key, h) {
  try {
    const r0 = h.get('x-ratelimit-remaining-requests'), l0 = h.get('x-ratelimit-limit-requests');
    const rest = Number(r0), lim = Number(l0);
    if (r0 == null || l0 == null || !Number.isFinite(rest) || !(lim > 0)) return;
    const e = { rest, lim, t: Date.now() }, reset = dauerSek(h.get('x-ratelimit-reset-requests'));
    if (reset != null) e.reset = reset;
    beobachtet.set(bKey(model, key), e);
    if (!schreibenErlaubt(process.env.GROQ_KONTINGENT_DATEI)) return;
    // wird der Eimer knapp (< 50 %), sofort teilen — die anderen Prozesse sollen die Reserve nicht blind unterschreiten; sonst höchstens alle 15 s schreiben
    if (Date.now() - zuletztGeschrieben < 15000 && anteilJetzt(e) >= 0.5) return;
    zuletztGeschrieben = Date.now();
    let alt = {}; try { alt = JSON.parse(fs.readFileSync(KONTINGENT_DATEI, 'utf8')) || {}; } catch {}
    const neu = {};
    for (const [k, v] of Object.entries(alt)) if (beobachtungOk(v)) neu[k] = v;
    for (const [k, v] of beobachtet) if (!neu[k] || neu[k].t <= v.t) neu[k] = v;      // gleiche Millisekunde: der eigene, frischere Stand gewinnt
    const tmp = KONTINGENT_DATEI + '.' + process.pid;
    fs.writeFileSync(tmp, JSON.stringify(neu)); fs.renameSync(tmp, KONTINGENT_DATEI);
  } catch {}
}
// Jedes Paar (Modell, Schlüssel) am Tageslimit seiner Organisation oder an der Reserve → ein Text wäre vorhersehbar unmöglich
function alleGesperrt() {
  let n = 0;
  for (const { model } of GROQ_MODELLE) for (const key of schluesselFuer(model)) { n++; if (!tagGesperrt(model, key) && !reserveVoll(model, key) && !schluesselTot(key)) return false; }
  return n > 0;
}
// frei = ein Text ist zu erwarten. Nicht frei: Merker gesetzt (Tageslimit war leer, seither hat kein Ersatzanbieter geliefert) ODER vorausschauend alle Paare gesperrt
// (die CJ-Abfragen davor kosten Punkte; ohne diese Vorschau zahlte jeder Merker-Ablauf, ~48× am Tag, ein verworfenes Produkt). Hat ein Ersatzanbieter vor Kurzem
// geliefert, ist die Sperre von Groq kein Hindernis.
// 06.12.2026 (Gegenlesung KI-ZAEHLUNGEN-UNEINIG): EINE Antwort auf «gibt es überhaupt eine Text-KI?» — die Kette fragt sich selbst (gültig geformte Groq-Plätze, Kimi, DeepSeek, Gemini bezahlt/gratis/Datei). Vorher zählten Aufseher
// (lib/ki_da.sh), Queue-Runner (cj_queue_runner.sh: zwingend Groq) und Importer (cj_category_fill.mjs: jede Variable mit Präfix GROQ_API_KEY, auch Müll; GEMINI_API_KEY_TEXT unbekannt) je anders — bei reinem Kimi-/DeepSeek-Betrieb starb der Queue-Runner
// sofort und wurde alle 20 min neu gestartet, bei Müll in GROQ_API_KEYS_EXTRA sagten alle «da», während die Kette 0 Schlüssel hatte und die Importer weiter CJ-Abfragen (10 Punkte) für Produkte ohne Text zahlten.
export function textKiDa() {
  let datei = ''; try { datei = fs.readFileSync(process.env.KI_DA_GEMINI_DATEI || '/tmp/gemini_key', 'utf8').trim(); } catch { /* keine Datei */ }
  return schluesselPlaetze().length > 0 || !!(KIMI_KEY || DS_KEY || GEMINI_KEY || GEMINI_FREI_KEY || datei);
}
export function kontingentFrei() {
  if (geminiFreiOffen()) return true;      // ein zweiter Gratis-Anbieter ist eingerichtet und heute nicht erschöpft → Groq allein entscheidet nicht
  if (kimiOffen()) return true;            // 06.12.2026: bezahlte letzte Reserve (Tagesdeckel + Boden) eingerichtet und heute nicht erschöpft → Groq allein entscheidet nicht
  let m = null; try { if (schreibenErlaubt(process.env.GROQ_TPD_DATEI)) m = JSON.parse(fs.readFileSync(TPD_DATEI, 'utf8')); } catch {}
  if (merkerAktiv(m) && !(ersatzSeit > (m.gesetzt || 0))) return false;
  if (alleGesperrt() && !(ersatzSeit && Date.now() - ersatzSeit < 1800e3)) return false;
  return true;
}
// 06.12.2026 (Gegenlesung K1): Fehlerantworten, die weder Erfolg noch erkanntes Limit noch bekannter Konto-Fehler sind (ein unbekannter Code einer gesperrten Organisation, ein künftiges «400 …»), lassen sich nicht an
// ihrem Text als dauerhaft erkennen — aber an der WIEDERHOLUNG: scheitert ein Schlüssel bei DREI Produkten in Folge ausschliesslich so (kein einziger Erfolg dazwischen), gilt er für 10 min als ausgefallen
// (übersprungen, zählt für den Merker) und wird danach wieder gefragt. Ein einzelnes Produkt mit schlechter Anfrage («400 bad prompt», jede Anfrage-Eigenheit) trägt höchstens einen Zähler bei und setzt keinen Merker.
const UNKLAR_BIS_TOT = 3, TOT_SEK = 600;
const folgeFehler = new Map(), totBis = new Map();     // Schlüssel → Anzahl Produkte in Folge mit nur ungeklärten Fehlern / Ende der Ausfall-Sperre (ms)
const schluesselTot = (key) => (totBis.get(key) || 0) > Date.now();
// Konto-Fehler, die nie vom Produkt abhängen: gesperrte Organisation, ungültiger Schlüssel, Modell weg/Nutzungsbedingungen, Guthaben/Spend-Limit
const KONTO_CODE_RE = /organization_restricted|invalid_api_key|insufficient_quota|spend_limit|model_(decommissioned|not_found|terms_required|permission_blocked\w*)/i;
export async function groqText(prompt, { temperature = 0.5, nachbesserung = false, runde = 0 } = {}) {
  let warte = 0;      // 26.11.2026: höchste retry-after-Angabe der MINUTEN-Grenzen dieser Runde (Sekunden); Tageslimits zählen hier nicht (Warten hilft nicht, 03.12.)
  let warteTag = 0;   // höchste retry-after der Tageslimits → Dauer des Merkers
  let versuche = 0, tagesgrenze = 0, uebersprungenTag = 0, uebersprungenMinute = 0, ausfall = 0, uebersprungenTot = 0;
  const je = new Map();      // Schlüssel → { n: Versuche dieser Runde, u: davon ungeklärte Fehler }
  for (const { model, body } of GROQ_MODELLE) for (const key of schluesselFuer(model)) {
    if (schluesselTot(key)) { uebersprungenTot++; continue; }
    // 03.12.2026: Tageslimit der Organisation schon bekannt oder Bulk-Reserve erreicht → gar nicht erst fragen; Minutengrenze der Organisation → bis retry-after meiden
    if (tagGesperrt(model, key) || reserveVoll(model, key)) { uebersprungenTag++; continue; }
    const mr = minutenRest(model, key);
    if (mr > 0) { uebersprungenMinute++; warte = Math.max(warte, Math.ceil(mr)); continue; }
    const e = je.get(key) || { n: 0, u: 0 }; je.set(key, e);
    try {
      versuche++; e.n++;
      const r = await fetch('https://api.groq.com/openai/v1/chat/completions', { method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
        body: JSON.stringify({ model, temperature, messages: [{ role: 'user', content: prompt }], ...body }) });
      kontingentBeobachten(model, key, r.headers);
      if (r.status === 429) {
        const retry = Number(r.headers.get('retry-after')) || 5;
        let text = ''; try { text = await r.text(); } catch {}
        const org = orgAusText(text); if (org) orgLernen(key, org);
        if (tageslimit(text)) { tagesgrenze++; warteTag = Math.max(warteTag, retry); sperren(tagBis, model, key, klemme(retry, SPERRE_TAG_SEK[0], SPERRE_TAG_SEK[1])); }
        // 06.12.2026 (Gegenlesung K1): ein 429 mit Text, der weder Tages- noch Minutengrenze nennt («exceeded its spend limit», …), ist ein dauerhafter Fehler dieses Kontos — Warten hilft nicht, also Ausfall statt Minuten-Wartezeit.
        // Ohne lesbaren Text (leer) bleibt es beim Minutenlimit (retry-after entscheidet).
        else if (text.trim() && !minutenGrenze(text)) { ausfall++; ausfallMelden(429, 'ohne Limit-Text'); }
        else { warte = Math.max(warte, retry); sperren(minBis, model, key, Math.min(retry, SPERRE_MINUTE_MAX)); }
        continue;
      }
      // 03.12.2026 (Gegenlesung): kein Kontingent, sondern Ausfall — Schlüssel widerrufen (401/403), Modell weg (404 / «model_decommissioned»), Dienst gestört (5xx), Netz (Ausnahme)
      if (r.status === 401 || r.status === 403 || r.status === 404 || r.status >= 500) { if (r.status === 401) ungueltigMelden(key); ausfall++; continue; }
      if (r.status === 413) continue;      // Anfrage zu gross für dieses Modell/Tier: gilt je Anfrage, kein Ausfall des Schlüssels
      // 06.12.2026 (Gegenlesung K1/SEC-2): vorher eine WEISSE Liste — jeder andere Fehler (400 «organization_restricted» einer gesperrten Organisation, 402, 422, 498 …) zählte weder als Ausfall noch als Tageslimit, der Merker
      // entstand nie, kontingentFrei() blieb true, und die Importer zahlten weiter CJ-Abfragen (10 Punkte) für Produkte ohne Text (die Klasse vom 03.12.: 332'260 Punkte/Tag). Jetzt: bekannte Konto-Fehler (KONTO_CODE_RE) = Ausfall
      // sofort; jeder andere Fehler zählt je Schlüssel als «ungeklärt» (Folgezähler s. o.) — eine Anfrage-Eigenheit des Produkts («400 bad prompt») bleibt ohne Merker, eine Dauerstörung wird nach drei Produkten erkannt.
      if (r.status < 200 || r.status >= 300) {
        let t2 = ''; try { t2 = await r.text(); } catch {}
        let jd = null; try { jd = t2 ? JSON.parse(t2) : await r.json(); } catch {}
        const code = String(jd?.error?.code || (/"code"\s*:\s*"([a-z_]{3,40})"/i.exec(t2) || [])[1] || '').slice(0, 40);
        if (KONTO_CODE_RE.test(code)) { if (/organization_restricted|invalid_api_key/i.test(code)) ungueltigMelden(key); ausfall++; ausfallMelden(r.status, code); }
        else e.u++;
        continue;
      }
      const j = await r.json(); if (j.error) { if (KONTO_CODE_RE.test(String(j.error.code || ''))) { ausfall++; ausfallMelden(r.status, String(j.error.code).slice(0, 40)); } else e.u++; continue; }
      const o = jsonAusText(j.choices?.[0]?.message?.content);
      if (o && o.title && o.html) {
        // 03.09.: Stichprobe 8 Neuimporte → 2 mit «sorgt für»/«hochwertig». Einmal nachbessern
        // (~700 ms), dann nehmen, was kommt — ein Floskelsatz ist kein Grund, das Produkt zu verwerfen.
        // 14.09.: auch der Einheitsanfang «Dieser/Diese/Dieses …» (99 % der Importe) ist ein
        // Grund fuer EINE Nachbesserung — genommen wird sie nur, wenn sie besser ist.
        // 03.12.: nur bei mindestens halbvollem Tageseimer — mit 100 Anfragen/Tag ist jede zweite Anfrage ein verlorenes Produkt.
        const mangel = (x) => floskelZaehler(x.html) + (beginntMitDies(x.html) ? 1 : 0);
        if (!nachbesserung && mangel(o) >= 1 && nachbesserungOk(model, key)) {
          const o2 = await groqText(prompt + `\n\nACHTUNG: Der vorige Entwurf begann mit «Dieser/Diese/Dieses» oder enthielt verbotene Wendungen. Schreibe den Text neu: Satz 1 beginnt mit Anlass, Nutzen oder Material, OHNE: ${VERBOTEN.join(', ')}. Gleiche Fakten, gleiche Form.`, { temperature, nachbesserung: true });
          if (o2 && mangel(o2) < mangel(o)) { folgeFehler.delete(key); return o2; }
        }
        folgeFehler.delete(key); return o;
      }
    } catch { ausfall++; }
  }
  // 06.12.2026 (Gegenlesung K1): Folgezähler je Schlüssel — NUR Produkte, bei denen ALLE Antworten dieses Schlüssels ungeklärte Fehler waren (Erfolg setzt zurück, Limits/Konto-Fehler/Netz lassen den Zähler stehen).
  for (const [k, e] of je) if (e.n > 0 && e.u === e.n) {
    const f = (folgeFehler.get(k) || 0) + 1; folgeFehler.set(k, f);
    if (f >= UNKLAR_BIS_TOT) { totBis.set(k, Date.now() + TOT_SEK * 1000); ausfallMelden('wiederholt', 'ungeklaert'); }
  }
  // 27.11.: alle Modelle × Schlüssel am Tageslimit — Warten hilft nicht. 03.12.: auch wenn ein Teil gar nicht erst gefragt wurde (Tageslimit der Organisation schon
  // bekannt / Reserve), solange keine Minutensperre im Spiel ist — und auch ohne einen einzigen echten Versuch.
  // 03.12.: ebenso, wenn der Rest AUSFIEL (Schlüssel/Modell/Dienst, s. o.) — dann gilt für reinen Ausfall der kurze Merker mit Verdopplung, bei Tageslimit im Spiel der Tageslimit-Merker.
  if (versuche + uebersprungenTag + uebersprungenTot > 0 && uebersprungenMinute === 0 && tagesgrenze + ausfall === versuche) { tpdMerken(warteTag, tagesgrenze === 0 && uebersprungenTag === 0); return null; }
  // 26.11.2026: Waren ALLE Versuche gedrosselt (Minutengrenze), einmal warten und neu versuchen statt das Produkt zu verwerfen —
  // ein verworfenes Produkt hat seine CJ-Punkte schon gekostet und kommt später erneut (doppelte Punkte).
  if (warte && runde < 2) { await new Promise(res => setTimeout(res, Math.min(20, warte) * 1000)); return groqText(prompt, { temperature, nachbesserung, runde: runde + 1 }); }
  return null;
}

// ── 14.09.2026: EINE Fallback-Kette fuer alle drei Importer ──────────────────────────────
// Befund: Groq → DeepSeek → Gemini stand in cj_category_fill und cj_trending_import je als
// eigene Kopie, cj_sku_import hatte GAR KEIN Fallback (bei totem Groq: «keine Texte», Exit 3).
// Und die Kette war STUMM: neun Tage lang schrieb das bezahlte Gemini jeden Text, weil der
// Groq-Schluessel ungueltig war (55 Zeichen), und im Log stand nur «✅». Ein Fallback, der
// stumm uebernimmt, verwandelt einen Ausfall in eine Rechnung — deshalb traegt jede Antwort
// hier `_modell`, und der Importer druckt es, sobald es nicht «groq» ist.
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const DS_KEY = (process.env.DEEPSEEK_API_KEY || '').trim();
const GEMINI_KEY = (process.env.GEMINI_API_KEY || '').trim();
// 03.12.2026: zweiter GRATIS-Anbieter, vorbereitet und OHNE Schlüssel unwirksam (Groq: ab 14.12. nur 100 Anfragen/Tag und Modell). Google AI Studio hat eine Gratis-Stufe für Projekte OHNE
// Abrechnung (Limits je PROJEKT, nicht je Schlüssel; die Tageskontingente setzen um Mitternacht Pacific zurück). Der bisherige GEMINI_API_KEY gehört zu einem Projekt mit Prepaid-Abrechnung
// (402 «prepayment depleted») und ist für Bilder da → hier ein Schlüssel aus einem NEUEN Projekt ohne Abrechnung als GEMINI_API_KEY_TEXT (der Betreiber legt ihn an).
// Modell per GEMINI_TEXT_MODEL (Vorgabe wie beim bezahlten Weg gemini-2.5-flash; die Gratis-Stufe kann auf Flash-Lite-Modelle beschränkt sein — gültige IDs: GET
// https://generativelanguage.googleapis.com/v1beta/models?key=…). Reihenfolge der Kette: Groq → Gemini gratis → DeepSeek → Gemini bezahlt. Gesperrt wird DATEI-GEMEINSAM
// (GEMINI_FREI_DATEI, jeder Runner ist ein eigener Prozess): Tageslimit der Gratis-Stufe (429, Quota «PerDay») 30 min, falscher Schlüssel/Modell (400/401/403/404) 2 h.
// kontingentFrei() sagt «frei», solange dieser Anbieter eingerichtet und nicht gesperrt ist — sonst legte ein leeres Groq die Importer still, obwohl Texte möglich wären.
// Bewusst OHNE Nachbesserung (zweite Anfrage je Produkt): jede Anfrage der Gratis-Stufe zählt.
const GEMINI_FREI_KEY = (process.env.GEMINI_API_KEY_TEXT || '').trim();
// 17.12.2026 GEMESSEN (16.12. 21:50 UTC, GET /v1beta/models + Probe): der Gratis-Schlüssel bekommt für gemini-2.5-flash und -2.5-flash-lite HTTP 404
// «no longer available to new users» → diese Stufe war seit Einrichtung TOT (Merker /tmp/gemini_frei_leer.json, je 2 h), die Runner standen auf «PAUSE: Text-KI».
// gemini-flash-latest (= gemini-3.8-flash) antwortet mit thinkingBudget 0 (Produkt-JSON in 2,2 s); gemini-flash-lite-latest lehnt thinkingBudget 0 mit 400 ab und
// gehört dem Python-Ausweichweg (text_ki_ausweich.py) — Google zählt das Gratis-Kontingent je Modell, so leeren die Importer es den Wächtern nicht.
const GEMINI_FREI_MODELL = (process.env.GEMINI_TEXT_MODEL || 'gemini-flash-latest').trim();
const GEMINI_FREI_DATEI = process.env.GEMINI_FREI_DATEI || '/tmp/gemini_frei_leer.json';
let geminiFreiBis = 0;
function geminiFreiMerken(sek) {
  const jetzt = Date.now(); geminiFreiBis = jetzt + sek * 1000;
  if (!schreibenErlaubt(process.env.GEMINI_FREI_DATEI)) return;
  const tmp = GEMINI_FREI_DATEI + '.' + process.pid;      // atomar wie der Groq-Merker
  try { fs.writeFileSync(tmp, JSON.stringify({ bis: geminiFreiBis, gesetzt: jetzt })); fs.renameSync(tmp, GEMINI_FREI_DATEI); }
  catch { try { fs.unlinkSync(tmp); } catch {} }
}
function geminiFreiOffen() {
  if (!GEMINI_FREI_KEY) return false;
  const jetzt = Date.now();
  if (jetzt < geminiFreiBis) return false;
  let m = null; try { if (schreibenErlaubt(process.env.GEMINI_FREI_DATEI)) m = JSON.parse(fs.readFileSync(GEMINI_FREI_DATEI, 'utf8')); } catch {}
  return !merkerAktiv(m, jetzt);
}

// ── 06.12.2026 KIMI = bezahlte LETZTE Reserve (Betreiber «cj produkten farmen 2027») ─────────────────────────────────────────────────────────────────────────────
// Anlass: Die Groq-Tageskontingente (200'000 Tokens je Modell und Organisation) waren am 06.12. gegen 13:00 UTC leer, DeepSeek 0.00, Gemini bezahlt «prepayment depleted», kein Gemini-Gratis-Schlüssel →
// alle Runner standen auf «PAUSE: Text-KI-Tageslimit». Kimi k2.6 liefert OHNE Denkmodus (thinking disabled, Temperatur 0.6 — andere Werte lehnt die API ab; mit Denkmodus kommt nach 33–45 s leerer content)
// gültiges JSON in ~6 s: Bake-off 06.12. 10/10 (Format, du-Form, keine Floskeln, kein «Dies…»). Preis (platform.kimi.ai/docs/pricing/chat, 06.12.): Eingabe 0.95 / gecacht 0.16 / Ausgabe 4.00 USD je Mio. Tokens
// → ~USD 0.0015–0.003 je Produkt. Ein bezahlter Ersatz, der stumm übernimmt, verwandelt einen Ausfall in eine Rechnung (14.09., Gemini: neun Tage) — darum:
//  • HARTER Tagesdeckel KIMI_TAG_MAX_USD (Vorgabe 1.00 ≈ 330–700 Produkte), gezählt aus KIMI_LOG_DATEI (eine Zeile je Aufruf, UTC-Tag; atomares Anhängen, 4 Prozesse teilen sie);
//  • Boden KIMI_MIN_GUTHABEN_USD (Vorgabe 8): liegt das Guthaben (API, höchstens alle 10 min gelesen) darunter, schliesst die Stufe 1 h — der Rest gehört anderen Werkzeugen (Caption-Engine);
//  • Schlüssel 401/403 → 2 h zu, Guthaben/Quota leer → 1 h zu, Störung/Netz → 10 min zu (KIMI_SPERRE_DATEI);
//  • jedes Ergebnis trägt _modell='kimi' (der Importer druckt es), die Ampel meldet «KIMI-TEXT: heute $x von $y»;
//  • erfundene Zahlen (CR2032-Fall, lib/zahlen_wache.mjs): EINE zweite Anfrage mit Hinweis, sonst verworfen — Kimi ergänzt gern «übliche» Angaben, die nicht in den Features stehen.
// Ohne KIMI_API_KEY ist die Stufe unwirksam (Zustand wie zuvor). Bewusst OHNE Floskel-Nachbesserung (jede Anfrage kostet) — die Kette bessert danach nicht nach.
const KIMI_KEY = (process.env.KIMI_API_KEY || '').trim();
const KIMI_MODELL = (process.env.KIMI_TEXT_MODELL || 'kimi-k2.6').trim();
const KIMI_PREIS = { ein: 0.95, cache: 0.16, aus: 4.0 };      // USD je Mio. Tokens
const zahlEnv = (name, vorgabe) => { const r = process.env[name]; if (r == null || String(r).trim() === '') return vorgabe; const x = Number(r); return Number.isFinite(x) && x >= 0 ? x : vorgabe; };
const KIMI_TAG_MAX = zahlEnv('KIMI_TAG_MAX_USD', 1.0);
const KIMI_BODEN = zahlEnv('KIMI_MIN_GUTHABEN_USD', 8);
const KIMI_TMP = process.env.KIMI_TMP_DIR || '/tmp';      // nur für den Selbsttest: der Standardpfad zeigt dann in einen Wegwerf-Ordner (die Mutationsprobe «Attrappen-Schutz weg» schrieb sonst in die ECHTEN Dateien, 06.12.)
const KIMI_LOG = process.env.KIMI_LOG_DATEI || KIMI_TMP + '/kimi_text_log.tsv';
const KIMI_SPERRE = process.env.KIMI_SPERRE_DATEI || KIMI_TMP + '/kimi_text_sperre.json';
const KIMI_SPERRE_SEK = { schluessel: 7200, guthaben: 3600, boden: 3600, stoerung: 600 };
const KIMI_SPERRE_MAX = 8 * 3600e3;
// USD je Aufruf aus der Nutzungsangabe (usage.cached_tokens oder prompt_tokens_details.cached_tokens)
export function kimiKosten(u) {
  const ein = Number(u?.prompt_tokens) || 0, aus = Number(u?.completion_tokens) || 0;
  const cache = Math.min(ein, Number(u?.cached_tokens ?? u?.prompt_tokens_details?.cached_tokens) || 0);
  return ((ein - cache) * KIMI_PREIS.ein + cache * KIMI_PREIS.cache + aus * KIMI_PREIS.aus) / 1e6;
}
const kimiDateiOk = () => schreibenErlaubt(process.env.KIMI_LOG_DATEI);
export function kimiHeute(jetzt = Date.now()) {
  const tag = new Date(jetzt).toISOString().slice(0, 10);
  let usd = 0, n = 0;
  try { if (kimiDateiOk()) for (const z of fs.readFileSync(KIMI_LOG, 'utf8').split('\n')) { if (!z.startsWith(tag)) continue; const sp = z.split('\t'), x = Number(sp[1]); if (Number.isFinite(x)) { usd += x; if (sp[6] === 'ok') n++; } } } catch {}
  return { usd, n, max: KIMI_TAG_MAX };
}
function kimiBuchen(jetzt, usd, u, was) {
  if (!kimiDateiOk()) return;
  try { fs.appendFileSync(KIMI_LOG, [new Date(jetzt).toISOString(), usd.toFixed(6), u?.prompt_tokens ?? '', u?.cached_tokens ?? u?.prompt_tokens_details?.cached_tokens ?? '', u?.completion_tokens ?? '', KIMI_MODELL, was].join('\t') + '\n'); } catch {}
}
function kimiDateiLesen() { try { return kimiDateiOk() ? (JSON.parse(fs.readFileSync(KIMI_SPERRE, 'utf8')) || {}) : {}; } catch { return {}; } }      // Sperre UND Guthaben-Zwischenspeicher teilen sich die Datei
function kimiSperreLesen(jetzt = Date.now()) {
  const m = kimiDateiLesen();
  return (Number.isFinite(m.bis) && m.bis - jetzt <= KIMI_SPERRE_MAX && !(Number(m.gesetzt) > jetzt + 120e3)) ? m : null;      // unplausibel (Uhrsprung, fremder Schreiber) = keine Sperre
}
function kimiSperren(grund, sek = KIMI_SPERRE_SEK[grund] || 600, extra = {}) {
  if (!kimiDateiOk()) return;
  const jetzt = Date.now(), tmp = KIMI_SPERRE + '.' + process.pid;
  let alt = {}; try { alt = JSON.parse(fs.readFileSync(KIMI_SPERRE, 'utf8')) || {}; } catch {}
  try { fs.writeFileSync(tmp, JSON.stringify({ ...alt, bis: jetzt + sek * 1000, gesetzt: jetzt, grund, ...extra })); fs.renameSync(tmp, KIMI_SPERRE); }
  catch { try { fs.unlinkSync(tmp); } catch {} }
}
// offen = Schlüssel da, nicht gesperrt, Tagesdeckel nicht erreicht. Synchron (kontingentFrei() ist es auch); der Boden wird vor dem Aufruf geprüft (kimiGuthabenOk).
export function kimiOffen(jetzt = Date.now()) {
  if (!KIMI_KEY || !kimiDateiOk()) return false;
  const s = kimiSperreLesen(jetzt); if (s && s.bis > jetzt) return false;
  return kimiHeute(jetzt).usd < KIMI_TAG_MAX;
}
async function kimiGuthabenOk() {
  const jetzt = Date.now(), s = kimiDateiLesen();
  let g = Number(s.guthaben); const gt = Number(s.guthabenT);
  if (!(Number.isFinite(g) && Number.isFinite(gt) && jetzt - gt < 600e3 && gt <= jetzt + 60e3)) {
    try {
      const r = await fetch('https://api.moonshot.ai/v1/users/me/balance', { headers: { Authorization: `Bearer ${KIMI_KEY}` } });
      const j = await r.json(); g = Number(j?.data?.available_balance);
      if (Number.isFinite(g)) { try { const tmp = KIMI_SPERRE + '.' + process.pid; fs.writeFileSync(tmp, JSON.stringify({ ...(s || {}), guthaben: g, guthabenT: jetzt })); fs.renameSync(tmp, KIMI_SPERRE); } catch {} }
    } catch { return true; }      // Netz-Blip: der Tagesdeckel schützt auch ohne Boden
  }
  if (Number.isFinite(g) && g < KIMI_BODEN) { kimiSperren('boden', undefined, { guthaben: g, guthabenT: jetzt }); return false; }
  return true;
}
// Eine Anfrage → { o, usd } | { fehler }. Fehler sperren die Stufe (Schlüssel/Guthaben/Störung); «format» (kein JSON) nicht.
async function kimiAnfrage(prompt) {
  let r, text = '';
  try {
    r = await fetch('https://api.moonshot.ai/v1/chat/completions', { method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${KIMI_KEY}` },
      body: JSON.stringify({ model: KIMI_MODELL, temperature: 0.6, max_tokens: 1500, thinking: { type: 'disabled' }, response_format: { type: 'json_object' }, messages: [{ role: 'user', content: prompt }] }) });
    text = await r.text();
  } catch { return { fehler: 'stoerung' }; }
  let j = null; try { j = JSON.parse(text); } catch {}
  if (r.status === 401 || r.status === 403) return { fehler: 'schluessel' };
  if (r.status === 402 || (r.status === 429 && /quota|balance|suspend|insufficient|arrear/i.test(text))) return { fehler: 'guthaben' };
  if (r.status === 429 || r.status >= 500 || !j) return { fehler: 'stoerung' };
  const jetzt = Date.now(), usd = j.usage ? kimiKosten(j.usage) : 0;
  if (j.usage) kimiBuchen(jetzt, usd, j.usage, 'ok');
  if (j.error) return { fehler: /quota|balance|insufficient/i.test(JSON.stringify(j.error)) ? 'guthaben' : 'stoerung' };
  const o = jsonAusText(j.choices?.[0]?.message?.content);
  return o && o.title && o.html ? { o, usd } : { fehler: 'format', usd };
}
async function kimiText(prompt) {
  if (!kimiOffen() || !(await kimiGuthabenOk())) return null;
  const quelle = quelleAusPrompt(prompt);
  let p = prompt;
  for (let versuch = 0; versuch < 2; versuch++) {
    if (versuch && !kimiOffen()) return null;
    const a = await kimiAnfrage(p);
    if (a.fehler === 'format') continue;
    if (a.fehler) { kimiSperren(a.fehler); return null; }
    const falsch = erfundeneZahlen(a.o, quelle);
    if (!falsch.length) return a.o;
    // Diagnose: Produktname (50 Zeichen) und die Stelle im Text — sind es Fehlalarme (abgeleitete Zahlen, Grössenreihen) oder echte Erfindungen?
    const kennung = (/Name \(EN\): ([^\n]{0,50})/.exec(quelle) || [])[1] || '';
    const klar = (s) => String(s || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
    const text = klar(a.o.title) + ' ¶ ' + klar(a.o.html), ix = text.indexOf(falsch[0]);
    const kontext = ix >= 0 ? text.slice(Math.max(0, ix - 28), ix + falsch[0].length + 20) : '';
    kimiBuchen(Date.now(), 0, null, (versuch ? 'verworfen-zahlen:' : 'erfundene-zahlen:') + falsch.join(',') + ' | ' + kennung.replace(/\s+/g, ' ') + ' | …' + kontext + '…');
    p = prompt + zahlenHinweis(falsch);
  }
  return null;      // auch die zweite Fassung erfindet Zahlen (oder kein JSON) → das Produkt wird verworfen, nicht mit einer unbelegten Angabe angelegt
}
let groqTotGemeldet = false;

async function deepseekText(prompt) {
  if (!DS_KEY) return null;
  for (let i = 0; i < 2; i++) {
    try {
      const r = await fetch('https://api.deepseek.com/chat/completions', { method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${DS_KEY}` },
        body: JSON.stringify({ model: 'deepseek-chat', temperature: 0.5, max_tokens: 1200,
          response_format: { type: 'json_object' }, messages: [{ role: 'user', content: prompt }] }) });
      if (r.status === 429) { await sleep(10000); continue; }
      const j = await r.json(); if (j.error) return null;
      const o = jsonAusText(j.choices?.[0]?.message?.content); if (o && o.title && o.html) return o;
    } catch {}
  }
  return null;
}

// Gemini nennt die Wartezeit im Fehler («retryDelay»: «23s»); sonst 15 s. Mindestens 5, höchstens 45 s (der Importer hat die CJ-Abfragen schon bezahlt, ein Prozess soll aber nicht minutenlang stehen).
function wartezeitGemini(err) {
  const m = /"retryDelay":\s*"(\d+(?:\.\d+)?)s"/.exec(JSON.stringify(err || {}));
  return m ? Math.round(Math.min(45, Math.max(5, Number(m[1]) + 1)) * 1000) : 15000;
}
async function geminiText(prompt, key = GEMINI_KEY, modell = 'gemini-2.5-flash', frei = false) {
  if (!key) return null;
  const versuche = frei ? 2 : 3;
  for (let i = 0; i < versuche; i++) {
    try {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${modell}:generateContent?key=${key}`, { method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }],
          generationConfig: { temperature: 0.5, maxOutputTokens: 1500, thinkingConfig: { thinkingBudget: 0 }, responseMimeType: 'application/json' } }) });
      const j = await r.json();
      if (j.error) {
        if (frei) {      // Gratis-Stufe: Tageslimit → nicht warten, Datei-Merker; Schlüssel/Modell/Region falsch → Konfiguration, kein Zufall → 2 h
          const c = j.error.code;
          if (c === 429 && /per ?day/i.test(JSON.stringify(j.error))) { geminiFreiMerken(1800); break; }
          if (c === 400 || c === 401 || c === 403 || c === 404) { geminiFreiMerken(7200); break; }
          // Dienst gestört (5xx, «overloaded»): einmal nach 5 s wiederholen, scheitert auch das, 10 min Pause — sonst bezahlt der Importer die CJ-Abfragen für Produkte ohne Text
          if (c >= 500) { if (i < versuche - 1) { await sleep(5000); continue; } geminiFreiMerken(600); break; }
        }
        if (j.error.code === 429) { if (i < versuche - 1) await sleep(wartezeitGemini(j.error)); continue; } break;      // nach dem letzten Versuch nicht mehr warten
      }
      const o = jsonAusText(j.candidates?.[0]?.content?.parts?.[0]?.text); if (o && o.title && o.html) return o;
    } catch {
      // Netz weg oder Antwort kein JSON (Proxy-Fehlerseite): wie ein gestörter Dienst — einmal wiederholen, dann 10 min Pause (nur Gratis-Stufe)
      if (frei) { if (i < versuche - 1) { await sleep(5000); continue; } geminiFreiMerken(600); }
    }
  }
  return null;
}

// Groq (gratis, primaer) → DeepSeek → Gemini (bezahlt). Rueckgabe traegt `_modell`.
// 14.09. (Beleg am Erzeugnis, 08:20 UTC): Die Nachbesserung in groqText() ist tot, solange
// Groq tot ist — die Fallback-Modelle bekamen KEINE zweite Chance, und 23–33 % der neuen
// Texte begannen weiter mit «Dies…». Deshalb bessert die Kette hier EINMAL nach, egal welches
// Modell geantwortet hat; genommen wird die zweite Fassung nur, wenn sie messbar besser ist.
const MANGEL = (x) => floskelZaehler(x.html) + (beginntMitDies(x.html) ? 1 : 0);
const NACHBESSERUNG = `\n\nACHTUNG: Der vorige Entwurf begann mit «Dieser/Diese/Dieses» oder enthielt verbotene Wendungen. Schreibe den Text neu: Satz 1 beginnt mit Anlass, Nutzen oder Material, OHNE: ${VERBOTEN.join(', ')}. Gleiche Fakten, gleiche Form.`;
async function mitNachbesserung(o, prompt, fn) {
  if (!o || MANGEL(o) < 1) return o;
  const o2 = await fn(prompt + NACHBESSERUNG);
  return (o2 && o2.title && o2.html && MANGEL(o2) < MANGEL(o)) ? o2 : o;
}
export async function textErzeugen(prompt) {
  const g = await groqText(prompt); if (g) { g._modell = 'groq'; return g; }   // bessert selbst nach
  if (!groqTotGemeldet) { groqTotGemeldet = true; console.log(`  ⚠️ Groq liefert nichts (Schlüssel/Modell/Tageslimit?) — Texte laufen über das Fallback (${GEMINI_FREI_KEY ? 'Gemini gratis, dann ' : ''}DeepSeek/Gemini bezahlt)`); }
  if (geminiFreiOffen()) {
    const f = await geminiText(prompt, GEMINI_FREI_KEY, GEMINI_FREI_MODELL, true);
    if (f) { f._modell = 'gemini-gratis'; return f; }      // kein ersatzSeit: geminiFreiOffen() entscheidet in kontingentFrei() selbst, solange der Anbieter offen ist
  }
  const d = await mitNachbesserung(await deepseekText(prompt), prompt, deepseekText); if (d) { d._modell = 'deepseek'; ersatzSeit = Date.now(); return d; }
  const k = await kimiText(prompt); if (k) { k._modell = 'kimi'; ersatzSeit = Date.now(); return k; }
  const m = await mitNachbesserung(await geminiText(prompt), prompt, geminiText); if (m) { m._modell = 'gemini'; ersatzSeit = Date.now(); return m; }
  return null;
}
