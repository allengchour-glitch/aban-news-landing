#!/usr/bin/env node
// groq_schluessel_status.mjs — wie viele Groq-KONTEN stecken hinter den Schlüsseln? (06.12.2026, Betreiber «habe doch mehrere groq api»)
//
// Befund: Ein Limit gilt je ORGANISATION (= Groq-Konto) und Modell, nicht je Schlüssel. GEMESSEN 06.12.: fünf Schlüssel = zwei Konten (1, 2, 4, 5 teilen einen Zähler, 3 ist das zweite) —
// mehr Kontingent bringen nur Schlüssel aus ANDEREN Konten. ⚠️ ABER: Groqs Acceptable Use Policy (console.groq.com/docs/legal/ai-policy, 15.10.2025) verbietet, Limits «by registering multiple
// accounts or orchestrating usage between multiple organizations» zu umgehen; das Services Agreement §7 erlaubt die Sperre OHNE Vorwarnung. Der saubere Weg zu mehr Kontingent ist der Tarif
// «Developer» (keine Grundgebühr, Abrechnung nach Verbrauch, gpt-oss-120b 0.33/0.71 USD je Mio. Tokens — 3–6× billiger als Kimi k2.6). Dieses Werkzeug stellt die Konten fest, OHNE Kontingent zu verbrauchen:
//   Eine zu grosse Anfrage an ein Modell ausserhalb der Kette (Vorgabe openai/gpt-oss-safeguard-20b) wird mit HTTP 413 abgelehnt — «Request too large … in organization `org_…`».
//   Gemessen: die Antwort nennt die Organisation, der Anfragezähler (x-ratelimit-remaining-requests) bleibt bei zwei Proben gleich, das Modell kommt in der Kette nicht vor.
// Die Organisationen landen in der Konten-Karte (lib/groq_org_karte.mjs; nur Kennungen, nie Schlüssel), die groq_text.mjs beim Start liest — jeder Runner kennt die Konten sofort, und eine
// widerlegte Gruppen-Vorgabe (z. B. nach einem Schlüsseltausch: Schlüssel 2 liegt nicht mehr im Konto von 1) fällt beim Start auf statt nie.
// GÜLTIGKEIT (Gegenlesung SEC-1/K3, 06.12.2026): die Konto-Probe fragt nur Schlüssel OHNE bekanntes Konto — ein später widerrufener oder gesperrter Schlüssel blieb dadurch in der Ampel grün. Darum prüft dieses Werkzeug
// ALLE Schlüssel mindestens täglich per GET /openai/v1/models (kostet kein Kontingent): 401 = ungültig, 400 «organization_restricted» = gesperrt, ein Schlüssel, den fetch schon lokal ablehnt (Zeilenumbruch, Steuerzeichen,
// Nicht-Latin1), ebenso; als ungültig Markierte werden stündlich neu geprüft (ein Fehlalarm heilt sich) und die Kette (groq_text.mjs) meldet 401 je Schlüssel selbst in die Karte.
//
//   node automation/groq_schluessel_status.mjs --zeile [--probe-fehlende]   eine Zeile für den Aufseher («GROQ-SCHLÜSSEL: …»); ohne Netz, ausser --probe-fehlende fragt neue Schlüssel und prüft fällige Gültigkeiten
//   node automation/groq_schluessel_status.mjs --probe [--alle]             Schlüssel ohne bekanntes Konto (--alle: jeden) abfragen, fällige Gültigkeiten prüfen und die Karte füllen
//   node automation/groq_schluessel_status.mjs --tarif-messen               Sofortmessung des Tarifs je Konto (eine Anfrage mit max_tokens 1 je Konto, liest nur x-ratelimit-limit-requests, speichert in die Tarif-Datei) — der Nachprüfweg für die Betreiber-Karte «groq_developer»
//   node automation/groq_schluessel_status.mjs --selbsttest                 Gegenprobe (Exit 0 = alles grün)
//   node automation/groq_schluessel_status.mjs --mutationen                 jede Schutzbedingung einzeln ausgebaut (Kopie in /tmp): der Selbsttest MUSS jedes Mal rot werden
import { pathToFileURL, fileURLToPath } from 'node:url';
import { realpathSync, readFileSync, writeFileSync, renameSync } from 'node:fs';
import { karteLesen, karteMischen, orgAusText } from './lib/groq_org_karte.mjs';

export const PROBE_MODELL = (process.env.GROQ_PROBE_MODELL || 'openai/gpt-oss-safeguard-20b').trim();
const PROBE_PAUSE_SEK = 3600;      // ein Schlüssel ohne Ergebnis wird höchstens stündlich neu gefragt (--probe-fehlende)
export const PROBE_ZEIT_MS = 25000;   // EINE Zeitgrenze für beide Phasen (der Aufseher ruft mit `timeout 40` auf): danach keine neue Anfrage, der Rest bleibt für den nächsten Lauf
export const FEHLER_AB = 3;           // ab so vielen Fehlversuchen der Konto-Probe in Folge meldet die Zeile «Konto-Probe ohne Ergebnis» (Gegenlesung W5)
// TARIF (Routine-Runde 06.12.2026): die Betreiber-Karte «groq_developer» verspricht «die Zeile zeigt nach dem Upgrade den bezahlten Tarif» — die Konto-Probe fragt ein bekanntes Konto aber nie wieder, die Zeile blieb nach dem
// Upgrade unverändert (ein Haken ohne Nachprüfweg). Quelle ohne Netz und ohne Kosten: die Beobachtungsdatei von groq_text.mjs (Kopfzeile x-ratelimit-limit-requests = Anfragen je TAG, je Modell und Organisation; jeder echte Aufruf
// über groq_text.mjs schreibt sie — nur Aufrufe über die Kette, das Zweitkonto wird dadurch kaum aufgefrischt). GEMESSEN 06.12.: Gratis = 1'000 Anfragen/Tag (ab 14.12.2026 laut Groq-Mail 100); «Developer» = 500'000 steht NUR in der Groq-Doku —
// ein Developer-Konto wurde hier nie beobachtet, die Schwelle 100'000 trennt beide mit grossem Abstand. Gegenlesung F1/T4: Konten OHNE frischen Eintrag (unter 24 h) misst der Aufseher selbst (eine Anfrage mit max_tokens 1) und legt das Ergebnis
// in eine eigene kleine Tarif-Datei (nur Organisation, Limit, Zeit — nie ein Schlüssel); je Konto höchstens einmal je 24 h, ein Fehlversuch frühestens nach einer Stunde wieder.
export const TARIF_BEZAHLT_AB = 100000;
export const TARIF_ALTER_H = 48;      // eine ältere Beobachtung sagt nichts über den heutigen Tarif (groq_text.mjs verwirft selbst alles über 48 h)
export const TARIF_FRISCH_H = 24;     // ein Konto mit einem Eintrag unter 24 h (Beobachtung oder Messung) wird nicht gemessen
export const TARIF_PAUSE_SEK = 3600;  // ein fehlgeschlagener Messversuch wird frühestens nach einer Stunde wiederholt
// Tarif-Datei (Messungen des Aufsehers): Organisation → { lim, t[, versucht] }; GROQ_TMP_DIR lenkt sie mit den anderen Dateien um (Selbsttest und Mutationsprobe schreiben nie in die echte /tmp-Datei)
export const TARIF_DATEI = process.env.GROQ_TARIF_DATEI || (process.env.GROQ_TMP_DIR || '/tmp') + '/groq_tarif.json';
// Gegenlesung SYMLINK: Node löst import.meta.url auf den echten Pfad auf, process.argv[1] nicht — auf dem Hetzner-Server ist das Repo ein Symlink, und der Aufseher ruft mit dem Symlink-Pfad auf: das Werkzeug tat NICHTS (Exit 0, keine Zeile).
const hauptDatei = () => { try { return pathToFileURL(realpathSync(process.argv[1])).href; } catch { return ''; } };
const zeitFuer = (ende) => Math.min(20000, Math.max(3000, ende - Date.now() + 5000));   // Zeitgrenze je Anfrage: nie länger als 5 s über die Gesamtgrenze hinaus, nie weniger als 3 s
const ZU_GROSS = 'wort '.repeat(14000);   // ≈ 20'000 Token — über dem Minutenlimit jedes Modells der Gratis-Stufe, aber unter dem Dateigrössen-Limit der Schnittstelle

// ── reine Funktionen (ohne Umgebung und Netz; der Selbsttest läuft nur auf diesen) ─────────────────────────────────────────────────────────────────────────────────────────────
// plaetze: [{ platz, key }] · karte: karteLesen() · kennungVon(key) · gruppeVon(key) → Vorgabe-Gruppe oder null · gibt den Plan der Konten zurück
export function planBauen(plaetze, karte, kennungVon, gruppeVon = () => null, jetzt = Date.now()) {
  const eintraege = plaetze.map(({ platz, key }) => {
    const kennung = kennungVon(key);
    // «nichtAnwendbar»: die Probe wurde angenommen statt abgelehnt (Limit höher als die Probe — typisch ein bezahlter Tarif); geprueft liegt dann bewusst ~24 h in der Zukunft (keine stündliche Probe auf Kosten)
    return { platz, kennung, org: karte.orgs[kennung] || null, ungueltig: kennung in karte.ungueltig, gruppe: gruppeVon(key), nichtAnwendbar: (karte.geprueft[kennung] || 0) > jetzt, fehler: karte.fehler?.[kennung] || null };
  });
  const konten = new Map();      // Organisation → Plätze
  for (const e of eintraege) if (e.org && !e.ungueltig) konten.set(e.org, [...(konten.get(e.org) || []), e.platz]);
  const bekannt = eintraege.filter(e => e.org && !e.ungueltig);
  // Widerlegte Vorgabe: zwei Schlüssel mit bekannter Organisation, deren Gruppen-Zugehörigkeit nicht zur Organisation passt (gleiche Gruppe ⇔ gleiche Organisation)
  let widerlegt = false;
  for (let i = 0; i < bekannt.length && !widerlegt; i++) for (let j = i + 1; j < bekannt.length; j++) {
    const a = bekannt[i], b = bekannt[j];
    if (a.gruppe && b.gruppe && (a.gruppe === b.gruppe) !== (a.org === b.org)) { widerlegt = true; break; }
  }
  return { eintraege, konten: [...konten.values()], kontoOrgs: [...konten.keys()], ungeprueft: eintraege.filter(e => !e.org && !e.ungueltig && !e.nichtAnwendbar).map(e => e.platz), ungueltig: eintraege.filter(e => e.ungueltig).map(e => e.platz),
    nichtAnwendbar: eintraege.filter(e => !e.org && !e.ungueltig && e.nichtAnwendbar).map(e => e.platz), widerlegt,
    // Konto-Probe ohne Aussage, mehrfach in Folge (Probe-Modell weg, 5xx, Netz): sonst bliebe die Zeile still «noch ungeprüft», während die Probe stündlich ins Leere läuft (Gegenlesung W5)
    ohneErgebnis: eintraege.filter(e => !e.org && !e.ungueltig && !e.nichtAnwendbar && e.fehler && e.fehler.n >= FEHLER_AB).map(e => ({ platz: e.platz, n: e.fehler.n, grund: e.fehler.grund })) };
}

// ── Tarif je Konto aus den Kopfzeilen der Beobachtungsdatei (Konstanten oben) ───────────────────────────────────────────────────────────────────────────────────────────────
// Nur Einträge mit ECHTER Organisations-ID (`modell|org:org_…`; die Vorgabe-Namen g0/g1 stammen aus der Zeit vor der Konten-Karte), nicht älter als TARIF_ALTER_H, nicht aus der Zukunft. Je Konto gilt der JÜNGSTE Eintrag
// (nicht der höchste): ein Wechsel in beide Richtungen — Upgrade wie Rückstufung — zeigt sich sofort.
export function tarifeAus(beob, jetzt = Date.now(), messungen = {}) {
  const aus = new Map();
  const nehmen = (org, v) => {
    const lim = Number(v?.lim), t = Number(v?.t);
    if (!(lim > 0) || !Number.isFinite(t) || t > jetzt + 60e3 || jetzt - t > TARIF_ALTER_H * 3600e3) return;
    const alt = aus.get(org);
    if (!alt || t > alt.t) aus.set(org, { lim, t, bezahlt: lim >= TARIF_BEZAHLT_AB });
  };
  for (const [k, v] of Object.entries(beob || {})) { const m = /\|org:(org_[A-Za-z0-9]+)$/.exec(k); if (m) nehmen(m[1], v); }
  // zweite Quelle (Gegenlesung F1): Messungen des Aufsehers, Schlüssel = Organisation; der jüngste Eintrag beider Quellen gilt
  for (const [org, v] of Object.entries(messungen || {})) if (/^org_[A-Za-z0-9]+$/.test(org)) nehmen(org, v);
  return aus;
}
export function kontingentLesen(datei) { try { return JSON.parse(readFileSync(datei, 'utf8')) || {}; } catch { return {}; } }
// Messergebnisse (Gegenlesung F1) in die Tarif-Datei: je Konto { lim, t } bei Erfolg, bei Fehlversuch bleibt der frühere Erfolg stehen und «versucht» kommt dazu; atomar (tmp + rename), mit den bisherigen Einträgen gemischt. true = geschrieben.
export function tarifSpeichern(datei, berichte, jetzt = Date.now()) {
  try {
    const alt = kontingentLesen(datei), neu = { ...alt };
    for (const b of berichte) {
      if (!b.org) continue;
      if (b.lim > 0) neu[b.org] = { lim: b.lim, t: jetzt };
      else neu[b.org] = { ...(alt[b.org] || {}), versucht: jetzt };
    }
    const tmp = datei + '.tmp' + process.pid;
    writeFileSync(tmp, JSON.stringify(neu)); renameSync(tmp, datei);
    return true;
  } catch { return false; }
}
// Konten, für die weder Beobachtung noch Messung unter TARIF_FRISCH_H vorliegt und deren letzter Messversuch länger als TARIF_PAUSE_SEK her ist (Reihenfolge wie plan.kontoOrgs)
export function tarifFaellig(plan, tarife, messungen = {}, jetzt = Date.now()) {
  return plan.kontoOrgs.filter(o => {
    const e = tarife.get(o);
    if (e && jetzt - e.t < TARIF_FRISCH_H * 3600e3) return false;
    const v = Number(messungen?.[o]?.versucht);
    return !(Number.isFinite(v) && jetzt - v < TARIF_PAUSE_SEK * 1000);
  });
}
const mitHochkomma = (n) => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, "'");
// «Plätze 1,2,4,5 Developer ✓ (500'000/Tag)» · «Platz 3 Gratis (1'000/Tag)» · ohne Wert: «Platz 3 <unbekannt>»
const kontoTarifText = (plaetze, o, unbekannt) => `${plaetze.length > 1 ? 'Plätze' : 'Platz'} ${plaetze.join(',')} ` + (o ? `${o.bezahlt ? 'Developer ✓' : 'Gratis'} (${mitHochkomma(o.lim)}/Tag)` : unbekannt);
export const tarifTeil = (plan, tarife) => 'Tarif: ' + plan.konten.map((plaetze, i) => kontoTarifText(plaetze, tarife.get(plan.kontoOrgs[i]), `Tarif unbekannt (keine Beobachtung < ${TARIF_ALTER_H} h)`)).join(' | ');

export function zeileAus(p, { reserveLeer = false, reserveNr = '', probeInKette = false, tarife = null } = {}) {
  if (!p.eintraege.length) return 'GROQ-SCHLÜSSEL: keiner gesetzt — die Textkette beginnt bei Gemini gratis/DeepSeek/Kimi';
  const n = p.eintraege.length, k = p.konten.length;
  let t = `${n} Schlüssel = ${k} ${k === 1 ? 'Konto' : 'Konten'}`;
  if (k) t += ` (Plätze ${p.konten.map(pl => pl.join(',')).join(' | ')})`;
  if (p.ungeprueft.length) t += ` + Platz ${p.ungeprueft.join(',')} noch ungeprüft`;
  if (p.nichtAnwendbar.length) t += ` + Platz ${p.nichtAnwendbar.join(',')} Konto nicht lesbar (hohes Limit = bezahlter Tarif?)`;
  const teile = [t];
  if (tarife && k) teile.push(tarifTeil(p, tarife));
  if (p.ungueltig.length) teile.unshift(`Platz ${p.ungueltig.join(',')} ungültig oder gesperrt — Schlüssel prüfen/ersetzen`);
  if (p.widerlegt) teile.push('Gruppen-Vorgabe widerlegt (die Karte gilt, der Code läuft ohne Vorgabe)');
  else if (k > 1) {
    // Sind ALLE Konten im bezahlten Tarif, gibt es nach unserer Annahme kein Gratis-Limit mehr zu umgehen (die AUP nennt «Limits» allgemein — das ist eine Annahme, kein Beleg): dann entfällt der Hinweis; ist nur ein Teil bezahlt, bleibt der Rest eine Entscheidung des Betreibers
    const bezahlt = p.kontoOrgs.filter(o => tarife?.get(o)?.bezahlt).length;
    if (bezahlt === 0) teile.push('mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»');
    else if (bezahlt < k) teile.push('mehrere Konten gegen Limits verbietet die Groq-AUP — Konten ohne bezahlten Tarif: Betreiber-Entscheid');
  }
  // Gegenlesung K5: ein ausdrücklich gesetzter Reserve-Platz ohne Schlüssel — die Vorrang-Reserve (qwen für die Bild-Jury) entfällt dann still
  if (reserveLeer) teile.push(`Reserve-Platz${reserveNr ? ' ' + reserveNr : ''} ohne Schlüssel — qwen läuft auf allen Schlüsseln, auch dem der Social-Jury (GROQ_RESERVE_SCHLUESSEL prüfen)`);
  // Gegenlesung W5/T3: eine tote Konto-Probe und ein Probe-Modell INNERHALB der Kette (dann kostet die «kostenlose» Probe Kontingent) sind Warnungen, kein Beiwerk
  if (p.ohneErgebnis?.length) teile.push(`Konto-Probe ohne Ergebnis auf Platz ${p.ohneErgebnis.map(x => x.platz).join(',')} (${p.ohneErgebnis[0].grund}, ${p.ohneErgebnis[0].n}× in Folge) — GROQ_PROBE_MODELL prüfen`);
  if (probeInKette) teile.push(`Probe-Modell ${PROBE_MODELL} liegt in der Kette — Konto-Probe aus (GROQ_PROBE_MODELL ändern)`);
  const warnen = p.ungueltig.length || reserveLeer || p.ohneErgebnis?.length || probeInKette;
  return (warnen ? '⚠️ ' : '') + 'GROQ-SCHLÜSSEL: ' + teile.join(' · ');
}

// Auswertung EINER Probe-Antwort: { status, text } → { org, ungueltig, fehler }. 413/429 mit Organisation im Text = gültiger Schlüssel; 401 = ungültig; alles andere (auch 403: das kommt von vorgeschalteten Schutzdiensten, Task #47) = keine Aussage.
const GESPERRT_RE = /organization_restricted|organization (has been|is) restricted|account (has been|is) (suspended|disabled|deactivated)/i;
export function probeAuswerten(status, text) {
  const org = orgAusText(text);
  if ((status === 413 || status === 429) && org) return { org, ungueltig: false, fehler: null };
  if (status === 401) return { org: null, ungueltig: true, fehler: null };
  if (status === 403) return { org: null, ungueltig: false, fehler: 'HTTP 403 (Schutzdienst oder Modellsperre?) ohne Organisation' };      // Gegenlesung W2: ein Schutzdienst-403 darf nicht alle noch kontolosen Schlüssel auf einmal als ungültig markieren
  if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { org: null, ungueltig: true, gesperrt: true, fehler: null };      // Gegenlesung SEC-1: eine gesperrte Organisation ist kein «ohne Organisation»
  if (status === 200) return { org: null, ungueltig: false, angenommen: true, fehler: 'Probe-Modell nahm die grosse Anfrage an (zählt Kontingent) — kein Ergebnis' };
  if (status === 404) return { org: null, ungueltig: false, fehler: `Probe-Modell ${PROBE_MODELL} nicht verfügbar` };
  return { org: null, ungueltig: false, fehler: `HTTP ${status} ohne Organisation` };
}

// Eine Probe gegen die Schnittstelle (fetchFn austauschbar). Wirft nie: Netzfehler werden zur «fehler»-Aussage.
// Schlüsselform VOR dem Senden (Gegenlesung W1): druckbares ASCII ohne Leerzeichen. Alles andere (Zeilenumbruch, typografische Anführungszeichen ’ “, Emoji — typische Einfügefehler aus Rich-Text) lehnt fetch schon LOKAL ab,
// je nach Node-Version mit anderem Text («invalid header value», «Cannot convert argument to a ByteString»): lieber prüfen als Fehlertexte raten.
export const schluesselFormatOk = (key) => /^[\x21-\x7e]+$/.test(String(key ?? ''));
export async function probe(key, fetchFn = globalThis.fetch, modell = PROBE_MODELL, timeoutMs = 20000) {
  if (!schluesselFormatOk(key)) return { org: null, ungueltig: true, lokal: true, fehler: null };
  try {
    const r = await fetchFn('https://api.groq.com/openai/v1/chat/completions', { method: 'POST', signal: AbortSignal.timeout(timeoutMs),
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
      body: JSON.stringify({ model: modell, messages: [{ role: 'user', content: ZU_GROSS }], max_tokens: 1, temperature: 0 }) });
    let text = ''; try { text = await r.text(); } catch { /* ohne Text keine Organisation */ }
    return probeAuswerten(r.status, text);
  } catch (e) { return headerFehler(e) ? { org: null, ungueltig: true, lokal: true, fehler: null } : { org: null, ungueltig: false, fehler: 'Netz: ' + String(e?.name || e).slice(0, 40) }; }
}
// Ein Schlüssel, den fetch schon LOKAL ablehnt (Zeilenumbruch, Steuerzeichen, Nicht-Latin1 — ein Einfüge-Fehler): TypeError «… is an invalid header value» (Node 22 setzt den ganzen Kopf in die Meldung, darum wird sie
// nur ausgewertet, nie ausgegeben). Ein Netzfehler («fetch failed») ist etwas anderes.
export function headerFehler(e) { return e instanceof TypeError && /\b(invalid|illegal)\b[^]{0,40}\bheader\b|\bheader\b[^]{0,40}\b(invalid|illegal)\b|Headers\.(append|set)|ByteString/i.test(String(e?.message || '')); }

// ── Gültigkeit (Gegenlesung SEC-1/K3): GET /models kostet kein Kontingent. 200 = gültig · 401 = ungültig · 400 «organization_restricted» = gesperrt · alles andere = keine Aussage (403 kommt auch von Schutzdiensten) ──────────────
export const GUELTIG_URL = 'https://api.groq.com/openai/v1/models';
const GUELTIG_TAG_SEK = 86400, GUELTIG_UNGUELTIG_SEK = 3600;
export function gueltigAuswerten(status, text = '') {
  if (status === 200) return { gueltig: true };
  if (status === 401) return { ungueltig: true };
  if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { ungueltig: true, gesperrt: true };
  return { fehler: `HTTP ${status}` };
}
export async function gueltigkeit(key, fetchFn = globalThis.fetch, timeoutMs = 20000) {
  if (!schluesselFormatOk(key)) return { ungueltig: true, lokal: true };
  try {
    const r = await fetchFn(GUELTIG_URL, { method: 'GET', signal: AbortSignal.timeout(timeoutMs), headers: { Authorization: `Bearer ${key}` } });
    let text = ''; try { text = await r.text(); } catch { /* ohne Text keine Sperr-Erkennung */ }
    return gueltigAuswerten(r.status, text);
  } catch (e) { return headerFehler(e) ? { ungueltig: true, lokal: true } : { fehler: 'Netz: ' + String(e?.name || e).slice(0, 40) }; }
}
// Welche Plätze sind mit der Gültigkeitsprüfung dran? Täglich jeder; als ungültig Markierte stündlich (ein Fehlalarm — etwa ein Zwischenfall des Netzes — heilt sich so, ein echter bleibt ⚠️).
export function gueltigFaellig(plan, karte, { alle = false, jetzt = Date.now() } = {}) {
  return plan.eintraege.filter(e => {
    if (alle) return true;
    const alter = (jetzt - (karte.gecheckt?.[e.kennung] || 0)) / 1000;
    return alter >= (e.kennung in karte.ungueltig ? GUELTIG_UNGUELTIG_SEK : GUELTIG_TAG_SEK);
  }).map(e => e.platz);
}
// Jedes Ergebnis wird SOFORT in die Karte geschrieben (der Aufseher ruft das mit `timeout 40` auf: würde erst am Ende gespeichert, ginge bei langsamer Schnittstelle jede Prüfung mit verloren und käme nie fertig),
// und eine Zeitgrenze (maxMs, Vorgabe 25 s) lässt die übrigen Schlüssel für den nächsten Lauf stehen — mindestens ein Schlüssel je Lauf wird geprüft.
export async function gueltigkeitPruefen({ plaetze, kennungVon, kartenDatei }, welche, fetchFn = globalThis.fetch, jetzt = Date.now(), maxMs = PROBE_ZEIT_MS, ende = Date.now() + maxMs) {
  const berichte = [];
  for (const { platz, key } of plaetze) {
    if (!welche.includes(platz)) continue;
    if (berichte.length && Date.now() > ende) break;
    const k = kennungVon(key), r = await gueltigkeit(key, fetchFn, zeitFuer(ende));
    const aenderung = { ungueltig: {}, gueltig: [], gecheckt: {} };
    // keine Aussage (Netz, 5xx, 403): bald wieder fragen (in ~1 h), nicht erst morgen
    aenderung.gecheckt[k] = (r.gueltig || r.ungueltig) ? jetzt : jetzt - (GUELTIG_TAG_SEK - GUELTIG_UNGUELTIG_SEK) * 1000;
    if (r.gueltig) aenderung.gueltig.push(k); else if (r.ungueltig) aenderung.ungueltig[k] = jetzt;
    karteMischen(kartenDatei, aenderung);
    berichte.push({ platz, gueltig: !!r.gueltig, ungueltig: !!r.ungueltig, gesperrt: !!r.gesperrt, lokal: !!r.lokal, fehler: r.fehler || null });
  }
  return berichte;
}

// Welche Plätze müssen gefragt werden? alle = jeden; sonst die ohne bekannte Organisation, deren letzte Probe länger als PROBE_PAUSE_SEK her ist (oder die nie geprüft wurden)
export function zuFragen(plan, karte, { alle = false, jetzt = Date.now() } = {}) {
  return plan.eintraege.filter(e => alle || (!e.org && !((jetzt - (karte.geprueft[e.kennung] || 0)) < PROBE_PAUSE_SEK * 1000))).map(e => e.platz);
}

// ── Sofortmessung des Tarifs (--tarif-messen): je KONTO ein Schlüssel, EINE Anfrage mit max_tokens 1 an das erste Kettenmodell; gelesen wird nur die Kopfzeile x-ratelimit-limit-requests (die Anfrage zählt 1 vom Tageslimit,
// im bezahlten Tarif Bruchteile eines Rappens). Schreibt nichts in die Karte oder die Beobachtungsdatei; das Ergebnis speichert der Aufrufer in die Tarif-Datei (tarifSpeichern), die die Zeile als zweite Quelle liest.
export async function tarifMessen({ plaetze, plan, modell, nur = null }, fetchFn = globalThis.fetch, timeoutMs = 20000) {
  const berichte = [];
  for (let i = 0; i < plan.konten.length; i++) {
    if (nur && !nur.includes(plan.kontoOrgs[i])) continue;      // nur die fälligen Konten (Aufseher); ohne Angabe alle (--tarif-messen)
    const pl = plan.konten[i], eintrag = plaetze.find(x => pl.includes(x.platz) && schluesselFormatOk(x.key));
    const b = { plaetze: pl, org: plan.kontoOrgs[i], lim: null, bezahlt: false, fehler: null };
    berichte.push(b);
    if (!eintrag) { b.fehler = 'kein brauchbarer Schlüssel'; continue; }
    try {
      const r = await fetchFn('https://api.groq.com/openai/v1/chat/completions', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${eintrag.key}` },
        body: JSON.stringify({ model: modell, messages: [{ role: 'user', content: 'ok' }], max_tokens: 1, temperature: 0 }), signal: AbortSignal.timeout(timeoutMs) });
      const lim = Number(r.headers?.get?.('x-ratelimit-limit-requests'));
      if (lim > 0) { b.lim = lim; b.bezahlt = lim >= TARIF_BEZAHLT_AB; } else b.fehler = `HTTP ${r.status} ohne Kopfzeile`;
    } catch (e) { b.fehler = headerFehler(e) ? 'Schlüssel lokal abgelehnt' : 'Netz: ' + String(e?.name || e).slice(0, 40); }
  }
  return berichte;
}
export const tarifMessZeile = (berichte) => 'GROQ-TARIF (gemessen): ' + (berichte.length ? berichte.map(b => kontoTarifText(b.plaetze, b.lim ? b : null, `keine Messung (${b.fehler})`)).join(' | ') : 'kein Konto bekannt (erst --probe)');

// ── Lauf (Umgebung: Schlüssel aus groq_text.mjs, Karte aus der Standarddatei) ─────────────────────────────────────────────────────────────────────────────────────────────
async function umgebung() {
  const m = await import('./groq_text.mjs');
  // Gegenlesung T3: liegt das Probe-Modell IN der Kette (oder ist es das Bildmodell), kostet die «kostenlose» Probe echtes Kontingent bzw. Geld → keine Konto-Probe, Warnung in der Zeile
  const probeInKette = [...m.GROQ_MODELLE.map(x => x.model), m.RESERVE_MODELL].includes(PROBE_MODELL);
  return { plaetze: m.schluesselPlaetze(), kennungVon: m.schluesselKennung, gruppeVon: m.vorgabeGruppe, kartenDatei: m.ORG_KARTE_DATEI, reserveLeer: m.RESERVE_LEER, probeInKette,
    kontingentDatei: m.KONTINGENT_DATEI, tarifDatei: TARIF_DATEI, tarifModell: (process.env.GROQ_TARIF_MODELL || m.GROQ_MODELLE[0].model).trim() };
}

// Jede Probe wird SOFORT in die Karte geschrieben (Gegenlesung W3/ENDSCHREIBEN): früher lag alles im Speicher und wurde nach der Schleife gespeichert — ein Abbruch durch `timeout 40` des Aufsehers oder eine nicht beschreibbare
// Karte liess NICHTS stehen, und jeder Lauf wiederholte dieselben Proben (bei bezahltem Tarif je ~28'000 Token) — die Zusage «höchstens ~1× am Tag» galt nicht mehr. Dazu die gemeinsame Zeitgrenze und: lässt sich die Karte nicht
// schreiben, folgt KEINE weitere Probe.
export async function fragenUndMerken({ plaetze, kennungVon, kartenDatei }, welche, fetchFn = globalThis.fetch, ende = Date.now() + PROBE_ZEIT_MS) {
  const berichte = [];
  for (const { platz, key } of plaetze) {
    if (!welche.includes(platz)) continue;
    if (berichte.length > 0 && Date.now() > ende) break;      // Zeitgrenze: der Rest bleibt für den nächsten Lauf, mindestens eine Probe je Lauf
    const k = kennungVon(key), r = await probe(key, fetchFn, PROBE_MODELL, zeitFuer(ende));
    const jetzt = Date.now(), aenderung = { orgs: {}, ungueltig: {}, gueltig: [], geprueft: {}, fehler: {}, fehlerWeg: [] };
    aenderung.geprueft[k] = r.angenommen ? jetzt + 23 * 3600e3 : jetzt;   // angenommene Probe (zählt Kontingent/kostet): frühestens in ~24 h wieder
    if (r.org) { aenderung.orgs[k] = r.org; aenderung.gueltig.push(k); aenderung.fehlerWeg.push(k); }
    else if (r.ungueltig) { aenderung.ungueltig[k] = jetzt; aenderung.fehlerWeg.push(k); }
    else if (r.fehler && !r.angenommen) aenderung.fehler[k] = { n: (karteLesen(kartenDatei).fehler?.[k]?.n || 0) + 1, t: jetzt, grund: String(r.fehler).slice(0, 60) };
    karteMischen(kartenDatei, aenderung);
    const bericht = { platz, org: r.org ? r.org.slice(0, 8) + '…' + r.org.slice(-4) : null, ungueltig: r.ungueltig, fehler: r.fehler };
    berichte.push(bericht);
    if (karteLesen(kartenDatei).geprueft[k] !== aenderung.geprueft[k]) { bericht.kartenFehler = true; break; }
  }
  return berichte;
}

async function main(argv) {
  if (argv.includes('--ping')) { console.log('GROQ-STATUS-PING'); return; }      // nur für den Selbsttest: beweist, dass der Aufruf über einen Symlink-Pfad (Hetzner: repo → /opt/luxe-waechter/repo) wirklich läuft
  const env = await umgebung();
  if (argv.includes('--tarif-messen')) {      // Sofortmessung: ein Schlüssel je bekanntem Konto, nur die Kopfzeile wird gelesen (kein Schreiben); ohne bekannte Konten vorher --probe
    const karteT = karteLesen(env.kartenDatei);
    const berichte = await tarifMessen({ plaetze: env.plaetze, plan: planBauen(env.plaetze, karteT, env.kennungVon, env.gruppeVon), modell: env.tarifModell });
    console.log(tarifMessZeile(berichte));
    const gespeichert = tarifSpeichern(env.tarifDatei, berichte);
    if (!gespeichert) console.error('Hinweis: Messung nicht gespeichert (Tarif-Datei nicht beschreibbar) — die Zeile des Aufsehers zeigt sie nicht');
    return;
  }
  const wollProbe = argv.includes('--probe') || argv.includes('--probe-fehlende');
  const ende = Date.now() + PROBE_ZEIT_MS;      // EINE Zeitgrenze für beide Phasen (Gegenlesung W3)
  if (wollProbe) {
    const karte0 = karteLesen(env.kartenDatei);
    const plan0 = planBauen(env.plaetze, karte0, env.kennungVon, env.gruppeVon);
    const welche = env.probeInKette ? [] : zuFragen(plan0, karte0, { alle: argv.includes('--alle') });
    if (welche.length) {
      const b = await fragenUndMerken(env, welche, globalThis.fetch, ende);
      if (argv.includes('--probe')) for (const x of b) console.log(`Platz ${x.platz}: ${x.org ? 'Konto ' + x.org : x.ungueltig ? 'UNGÜLTIG' : 'unklar — ' + x.fehler}${x.kartenFehler ? ' (Karte nicht beschreibbar — Rest übersprungen)' : ''}`);
    } else if (argv.includes('--probe')) console.log(env.probeInKette ? `Probe-Modell ${PROBE_MODELL} liegt in der Kette — keine Konto-Probe (GROQ_PROBE_MODELL ändern)` : 'nichts zu prüfen (alle Konten bekannt; --alle fragt jeden Schlüssel noch einmal)');
    // Gültigkeit aller Schlüssel (täglich; als ungültig Markierte stündlich) — auf der Karte NACH der Konto-Probe
    const karte1 = karteLesen(env.kartenDatei);
    const faellig = gueltigFaellig(planBauen(env.plaetze, karte1, env.kennungVon, env.gruppeVon), karte1, { alle: argv.includes('--alle') });
    if (faellig.length) {
      const g = await gueltigkeitPruefen(env, faellig, globalThis.fetch, Date.now(), PROBE_ZEIT_MS, ende);
      if (argv.includes('--probe')) for (const x of g) console.log(`Platz ${x.platz}: ${x.gueltig ? 'gültig' : x.ungueltig ? (x.gesperrt ? 'GESPERRT' : x.lokal ? 'UNGÜLTIG (Format: fetch lehnt den Schlüssel schon lokal ab)' : 'UNGÜLTIG') : 'keine Aussage — ' + x.fehler}`);
    }
    // Tarif (Gegenlesung F1/T4): Konten ohne frischen Eintrag (das Zweitkonto wird von den Importern kaum benutzt) misst der Aufseher selbst — höchstens einmal je 24 h, nur innerhalb der Zeitgrenze
    const karteT = karteLesen(env.kartenDatei), planT = planBauen(env.plaetze, karteT, env.kennungVon, env.gruppeVon), messungen = kontingentLesen(env.tarifDatei);
    const tarifDran = tarifFaellig(planT, tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), messungen), messungen);
    if (tarifDran.length && Date.now() < ende) {
      const bt = await tarifMessen({ plaetze: env.plaetze, plan: planT, modell: env.tarifModell, nur: tarifDran }, globalThis.fetch, zeitFuer(ende));
      tarifSpeichern(env.tarifDatei, bt);
      if (argv.includes('--probe')) console.log(tarifMessZeile(bt));
    }
  }
  if (argv.includes('--zeile') || !wollProbe) {
    const karte = karteLesen(env.kartenDatei);
    console.log(zeileAus(planBauen(env.plaetze, karte, env.kennungVon, env.gruppeVon), { reserveLeer: !!env.reserveLeer, reserveNr: String(process.env.GROQ_RESERVE_SCHLUESSEL || '').trim().replace(/[^0-9]/g, '').slice(0, 3), probeInKette: !!env.probeInKette,
      tarife: tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), kontingentLesen(env.tarifDatei)) }));
  }
}

// ── Selbsttest (reine Funktionen + Probe mit Attrappen-fetch + Karte im Wegwerf-Ordner) ───────────────────────────────────────────────────────────────────────────────────────
async function selbsttest() {
  const fs = await import('node:fs'), os = await import('node:os'), path = await import('node:path');
  let n = 0, fehler = 0;
  const lies = (f) => { try { return fs.readFileSync(f, 'utf8'); } catch { return ''; } };      // eine fehlende Datei ist ein Prüfungsfehler, kein Absturz
  const pruefe = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); } };
  const kv = (k) => 'id' + k;
  const G = { k1: 'g0', k2: 'g0', k3: 'g1', k4: 'g0', k5: 'g0' };
  const P5 = [1, 2, 3, 4, 5].map(i => ({ platz: i, key: 'k' + i }));
  const leer = { orgs: {}, ungueltig: {}, geprueft: {}, stand: 0 };
  const karte = (orgs, mehr = {}) => ({ ...leer, orgs, ...mehr });
  const A = 'org_01jx9f4k2m7q8r3t5v6w0y1z2a', B = 'org_01k3a7b9c2d4e6f8g0h1j2k3m4', C = 'org_01m5c9d1e3f5g7h9j1k3m5n7p9';
  const p = (orgs, plaetze = P5, mehr = {}) => planBauen(plaetze, karte(orgs, mehr), kv, (k) => G[k] || null);

  // Plan und Zeile
  pruefe('Zeile: fünf Schlüssel, zwei Konten', zeileAus(p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A })), 'GROQ-SCHLÜSSEL: 5 Schlüssel = 2 Konten (Plätze 1,2,4,5 | 3) · mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»');
  pruefe('Zeile: drei Konten durch Zusatzschlüssel 6', zeileAus(p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A, idk6: C }, [...P5, { platz: 6, key: 'k6' }])), 'GROQ-SCHLÜSSEL: 6 Schlüssel = 3 Konten (Plätze 1,2,4,5 | 3 | 6) · mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»');
  pruefe('Zeile: Karte leer → alles ungeprüft', zeileAus(p({})), 'GROQ-SCHLÜSSEL: 5 Schlüssel = 0 Konten + Platz 1,2,3,4,5 noch ungeprüft');
  pruefe('Zeile: ein Platz ungeprüft', zeileAus(p({ idk1: A, idk2: A, idk3: B, idk4: A }, P5)), 'GROQ-SCHLÜSSEL: 5 Schlüssel = 2 Konten (Plätze 1,2,4 | 3) + Platz 5 noch ungeprüft · mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»');
  const pu = p({ idk1: A, idk2: A, idk3: B, idk5: A }, P5, { ungueltig: { idk4: 1 } });
  pruefe('Zeile: ungültiger Schlüssel → ⚠️ und Ersatzhinweis, zählt nicht als Konto-Platz', zeileAus(pu).startsWith('⚠️ GROQ-SCHLÜSSEL: Platz 4 ungültig oder gesperrt — Schlüssel prüfen/ersetzen · 5 Schlüssel = 2 Konten (Plätze 1,2,5 | 3)'), true);
  // Schlüssel, dessen Konto früher bekannt war und der inzwischen widerrufen ist (Konto noch in der Karte, aber «ungültig»): zählt nicht mehr zum Konto
  const pw = p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A }, P5, { ungueltig: { idk4: 1 } });
  pruefe('Widerrufener Schlüssel mit bekanntem Konto zählt nicht zu dessen Plätzen', [pw.konten, pw.ungueltig], [[[1, 2, 5], [3]], [4]]);
  // Probe angenommen statt abgelehnt (bezahlter Tarif: das Limit liegt über der Probe): «geprueft» steht bewusst in der Zukunft → nicht «ungeprüft», nicht stündlich neu fragen
  const fern = Date.now() + 20 * 3600e3;
  const pa = p({ idk3: B }, P5, { geprueft: { idk1: fern, idk2: fern, idk4: fern, idk5: fern } });
  pruefe('Angenommene Probe: Plätze 1,2,4,5 «Konto nicht lesbar», nicht «ungeprüft»', [pa.nichtAnwendbar, pa.ungeprueft], [[1, 2, 4, 5], []]);
  pruefe('Zeile: nicht lesbare Konten genannt', zeileAus(pa).startsWith('GROQ-SCHLÜSSEL: 5 Schlüssel = 1 Konto (Plätze 3) + Platz 1,2,4,5 Konto nicht lesbar (hohes Limit = bezahlter Tarif?)'), true);
  pruefe('zuFragen: angenommene Probe wird nicht stündlich wiederholt', zuFragen(pa, karte({ idk3: B }, { geprueft: { idk1: fern, idk2: fern, idk4: fern, idk5: fern } })), []);
  pruefe('Zeile: Reserve-Platz ohne Schlüssel → ⚠️ mit Hinweis (K5)', zeileAus(p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A }), { reserveLeer: true, reserveNr: '7' }).startsWith('⚠️ GROQ-SCHLÜSSEL: 5 Schlüssel = 2 Konten') && zeileAus(p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A }), { reserveLeer: true, reserveNr: '7' }).includes('Reserve-Platz 7 ohne Schlüssel'), true);
  pruefe('Zeile: Reserve in Ordnung → keine Reserve-Aussage, kein ⚠️', [zeileAus(p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A })).includes('Reserve'), zeileAus(p({ idk1: A })).startsWith('⚠️')], [false, false]);
  pruefe('Zeile: kein Schlüssel', zeileAus(planBauen([], leer, kv)).startsWith('GROQ-SCHLÜSSEL: keiner gesetzt'), true);
  pruefe('Zeile: ein einziger Schlüssel = 1 Konto (Einzahl)', zeileAus(planBauen([{ platz: 1, key: 'k1' }], karte({ idk1: A }), kv)), 'GROQ-SCHLÜSSEL: 1 Schlüssel = 1 Konto (Plätze 1)');
  // Widerlegte Vorgabe: Schlüssel 2 liegt in einem anderen Konto als 1 (Vorgabe sagt: gleiche Gruppe)
  const w = p({ idk1: A, idk2: C, idk3: B, idk4: A, idk5: A });
  pruefe('Vorgabe widerlegt: k2 hat ein eigenes Konto', [w.widerlegt, zeileAus(w).includes('Gruppen-Vorgabe widerlegt'), w.konten], [true, true, [[1, 4, 5], [2], [3]]]);
  pruefe('Vorgabe bestätigt: keine Warnung', p({ idk1: A, idk2: A, idk3: B }).widerlegt, false);
  pruefe('Vorgabe umgekehrt widerlegt: k3 (andere Gruppe) liegt im selben Konto wie k1', p({ idk1: A, idk3: A }).widerlegt, true);
  pruefe('Ohne Vorgabe (keine Gruppen) nie «widerlegt»', planBauen(P5, karte({ idk1: A, idk2: B }), kv).widerlegt, false);

  // ── Tarif aus den Kopfzeilen (Routine-Runde 06.12.2026): Beobachtungsdatei → Tarif je Konto → Zeile; Sofortmessung ───────────────────────────────────────────────────────────────
  const TJ = 1_800_000_000_000, ob = (lim, alterMin = 5) => ({ rest: lim - 5, lim, t: TJ - alterMin * 60e3 });
  const tfr = (beob) => [...tarifeAus(beob, TJ)].map(([o, v]) => [o, v.lim, v.bezahlt]);
  pruefe('tarifeAus: Gratis (1000) je Konto aus dem jüngsten Eintrag', tfr({ 'openai/gpt-oss-20b|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(1000, 5), 'openai/gpt-oss-120b|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(1000, 30), 'openai/gpt-oss-20b|org:org_01k3a7b9c2d4e6f8g0h1j2k3m4': ob(1000, 7) }), [['org_01jx9f4k2m7q8r3t5v6w0y1z2a', 1000, false], ['org_01k3a7b9c2d4e6f8g0h1j2k3m4', 1000, false]]);
  pruefe('tarifeAus: Developer (500000) erkannt', tfr({ 'm|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000) }), [['org_01jx9f4k2m7q8r3t5v6w0y1z2a', 500000, true]]);
  pruefe('tarifeAus: Grenze — 100000 ist bezahlt, 99999 nicht', tfr({ 'm|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(100000), 'm|org:org_01k3a7b9c2d4e6f8g0h1j2k3m4': ob(99999) }), [['org_01jx9f4k2m7q8r3t5v6w0y1z2a', 100000, true], ['org_01k3a7b9c2d4e6f8g0h1j2k3m4', 99999, false]]);
  pruefe('tarifeAus: der JÜNGSTE Eintrag gilt — nicht der höchste, nicht der erste, nicht der älteste (Rückstufung zeigt sich sofort)', tfr({ 'a|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000, 180), 'b|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(1000, 1), 'c|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000, 90) }), [['org_01jx9f4k2m7q8r3t5v6w0y1z2a', 1000, false]]);
  pruefe('tarifeAus: der JÜNGSTE Eintrag gilt auch beim Upgrade, die Reihenfolge in der Datei ist egal', [tfr({ 'b|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000, 1), 'a|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(1000, 180) }), tfr({ 'a|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(1000, 180), 'b|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000, 1) })], [[['org_01jx9f4k2m7q8r3t5v6w0y1z2a', 500000, true]], [['org_01jx9f4k2m7q8r3t5v6w0y1z2a', 500000, true]]]);
  pruefe('tarifeAus: Eintrag älter als 48 h zählt nicht, 47 h schon', tfr({ 'm|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000, 48 * 60 + 1), 'm|org:org_01k3a7b9c2d4e6f8g0h1j2k3m4': ob(500000, 47 * 60) }), [['org_01k3a7b9c2d4e6f8g0h1j2k3m4', 500000, true]]);
  pruefe('tarifeAus: Eintrag aus der Zukunft (mehr als 1 min voraus) zählt nicht, 30 s voraus schon', tfr({ 'm|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000, -2), 'm|org:org_01k3a7b9c2d4e6f8g0h1j2k3m4': ob(500000, -0.5) }), [['org_01k3a7b9c2d4e6f8g0h1j2k3m4', 500000, true]]);
  pruefe('tarifeAus: Vorgabe-Namen (g0), fremde Schlüsselformen (Suffix, ohne «|», anderes Präfix), lim 0/negativ/Text und kaputte Einträge zählen nicht', tfr({ 'm|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a|x': ob(500000), 'm-org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000), 'm|org:g0': ob(500000), 'm|grp:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(500000), org_01jx9f4k2m7q8r3t5v6w0y1z2a: ob(500000), 'm|org:org_A': ob(0), 'm|org:org_B': ob(-5), 'm|org:org_C': { lim: 'x', t: TJ }, 'm|org:org_D': null, 'm|org:org_E': { lim: 1000 } }), []);
  pruefe('tarifeAus: nichts/Unsinn → leere Tabelle, kein Absturz', [tarifeAus(null).size, tarifeAus(undefined).size, tarifeAus('x').size, tarifeAus([]).size], [0, 0, 0, 0]);
  const p5 = p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A }), tf = (a, b) => tarifeAus({ ...(a ? { 'm|org:org_01jx9f4k2m7q8r3t5v6w0y1z2a': ob(a) } : {}), ...(b ? { 'm|org:org_01k3a7b9c2d4e6f8g0h1j2k3m4': ob(b) } : {}) }, TJ);
  pruefe('Plan: kontoOrgs läuft im Gleichschritt mit konten (auch bei drei Konten)', [p5.kontoOrgs, p5.konten, w.kontoOrgs, w.konten], [[A, B], [[1, 2, 4, 5], [3]], [A, C, B], [[1, 4, 5], [2], [3]]]);
  const kopf = 'GROQ-SCHLÜSSEL: 5 Schlüssel = 2 Konten (Plätze 1,2,4,5 | 3)';
  pruefe('Zeile mit Tarif: beide Gratis → Tarif je Konto, AUP-Hinweis mit Empfehlung «Developer»', zeileAus(p5, { tarife: tf(1000, 1000) }), `${kopf} · Tarif: Plätze 1,2,4,5 Gratis (1'000/Tag) | Platz 3 Gratis (1'000/Tag) · mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»`);
  pruefe('Zeile mit Tarif: Hauptkonto Developer, zweites Gratis → Hinweis wechselt auf «Konten ohne bezahlten Tarif: Betreiber-Entscheid»', zeileAus(p5, { tarife: tf(500000, 1000) }), `${kopf} · Tarif: Plätze 1,2,4,5 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag) · mehrere Konten gegen Limits verbietet die Groq-AUP — Konten ohne bezahlten Tarif: Betreiber-Entscheid`);
  pruefe('Zeile mit Tarif: BEIDE Developer → kein AUP-Hinweis mehr (kein Gratis-Limit zu umgehen)', zeileAus(p5, { tarife: tf(500000, 500000) }), `${kopf} · Tarif: Plätze 1,2,4,5 Developer ✓ (500'000/Tag) | Platz 3 Developer ✓ (500'000/Tag)`);
  pruefe('Zeile mit Tarif: kein frischer Eintrag für Konto 2 → «Tarif unbekannt (keine Beobachtung < 48 h)», nicht «Gratis»', zeileAus(p5, { tarife: tf(1000, 0) }), `${kopf} · Tarif: Plätze 1,2,4,5 Gratis (1'000/Tag) | Platz 3 Tarif unbekannt (keine Beobachtung < 48 h) · mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»`);
  pruefe('Zeile mit Tarif: Hauptkonto Developer, zweites unbekannt → der Hinweis bleibt (das zweite ist nicht als bezahlt belegt)', zeileAus(p5, { tarife: tf(500000, 0) }).endsWith('Konten ohne bezahlten Tarif: Betreiber-Entscheid'), true);
  const p1 = planBauen([{ platz: 1, key: 'k1' }], karte({ idk1: A }), kv);
  pruefe('Zeile mit Tarif: ein Konto, Developer → Tarif, kein AUP-Hinweis', zeileAus(p1, { tarife: tf(500000, 0) }), "GROQ-SCHLÜSSEL: 1 Schlüssel = 1 Konto (Plätze 1) · Tarif: Platz 1 Developer ✓ (500'000/Tag)");
  pruefe('Zeile mit Tarif: Zahlenform — Tausendertrennung mit Hochkomma, kleine Zahlen ohne', ['100', '999', '1000', '14400', '1234567'].map(z => tarifTeil(p1, tf(Number(z), 0))), ["Tarif: Platz 1 Gratis (100/Tag)", "Tarif: Platz 1 Gratis (999/Tag)", "Tarif: Platz 1 Gratis (1'000/Tag)", "Tarif: Platz 1 Gratis (14'400/Tag)", "Tarif: Platz 1 Developer ✓ (1'234'567/Tag)"]);
  pruefe('Zeile mit Tarif: ohne bekanntes Konto kein Tarif-Teil; ohne Tarif-Angabe bleibt die alte Zeile unverändert', [zeileAus(p({}), { tarife: new Map() }), zeileAus(p5)], ['GROQ-SCHLÜSSEL: 5 Schlüssel = 0 Konten + Platz 1,2,3,4,5 noch ungeprüft', `${kopf} · mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»`]);
  // Messdatei (Gegenlesung F1/T4): zweite Quelle neben der Beobachtungsdatei; der jüngste Eintrag beider Quellen gilt; Fälligkeit je Konto; Speichern
  const ms = (o, lim, alterMin = 5, mehr = {}) => ({ [o]: { lim, t: TJ - alterMin * 60e3, ...mehr } });
  const tfm = (beob, mess) => [...tarifeAus(beob, TJ, mess)].map(([o, v]) => [o, v.lim, v.bezahlt]);
  pruefe('Messdatei: ein Konto, das die Beobachtung nicht kennt, bekommt seinen Tarif aus der Messung', tfm({ ['m|org:' + A]: ob(1000) }, ms(B, 500000)), [[A, 1000, false], [B, 500000, true]]);
  pruefe('Messdatei: der JÜNGSTE Eintrag beider Quellen gilt — Messung neuer (Upgrade) wie Beobachtung neuer (Rückstufung)', [tfm({ ['m|org:' + A]: ob(1000, 600) }, ms(A, 500000, 5)), tfm({ ['m|org:' + A]: ob(1000, 5) }, ms(A, 500000, 600))], [[[A, 500000, true]], [[A, 1000, false]]]);
  pruefe('Messdatei: älter als 48 h, Vorgabe-Name, nur «versucht» (kein lim), Unsinn zählen nicht', tfm({}, { ...ms(A, 500000, 48 * 60 + 1), ...ms('g0', 500000), [B]: { versucht: TJ }, x: 5, [C]: null }), []);
  pruefe('Messdatei: nichts/Unsinn → kein Absturz, nur die Beobachtung zählt', [tarifeAus({ ['m|org:' + A]: ob(1000) }, TJ, null).size, tarifeAus({}, TJ, 'x').size, tarifeAus({}, TJ, []).size], [1, 0, 0]);
  const planF = p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A });
  const fr = (beob, mess) => tarifFaellig(planF, tarifeAus(beob, TJ, mess), mess, TJ);
  pruefe('tarifFaellig: beide Konten frisch (unter 24 h) → nichts fällig', fr({ ['m|org:' + A]: ob(1000, 60), ['m|org:' + B]: ob(1000, 23 * 60) }, {}), []);
  pruefe('tarifFaellig: Konto ohne Eintrag fällig; Eintrag 25 h alt (noch gültig, aber nicht frisch) ebenfalls', [fr({ ['m|org:' + A]: ob(1000, 60) }, {}), fr({ ['m|org:' + A]: ob(1000, 60), ['m|org:' + B]: ob(1000, 25 * 60) }, {})], [[B], [B]]);
  pruefe('tarifFaellig: eine frische MESSUNG zählt wie eine Beobachtung', fr({ ['m|org:' + A]: ob(1000, 60) }, ms(B, 1000, 60)), []);
  pruefe('tarifFaellig: Fehlversuch vor 10 min → Pause (nicht fällig), vor 2 h → wieder fällig', [fr({ ['m|org:' + A]: ob(1000, 60) }, { [B]: { versucht: TJ - 10 * 60e3 } }), fr({ ['m|org:' + A]: ob(1000, 60) }, { [B]: { versucht: TJ - 2 * 3600e3 } })], [[], [B]]);
  pruefe('tarifFaellig: Fehlversuch mit älterem Erfolg (über 24 h) = Pause, nicht frisch; Konto ohne Versuch bleibt fällig', fr({}, { [A]: { lim: 1000, t: TJ - 30 * 3600e3, versucht: TJ - 60e3 }, [B]: { lim: 1000, t: TJ - 30 * 3600e3 } }), [B]);
  const dirTf = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_tarif_test_')), tfDatei = path.join(dirTf, 'tarif.json');
  const bT = [{ plaetze: [1, 2, 4, 5], org: A, lim: 500000, bezahlt: true, fehler: null }, { plaetze: [3], org: B, lim: null, bezahlt: false, fehler: 'HTTP 401 ohne Kopfzeile' }];
  const okT = tarifSpeichern(tfDatei, bT, TJ), dT = JSON.parse(lies(tfDatei) || '{}');
  pruefe('tarifSpeichern: Erfolg → { lim, t }, Fehlversuch → { versucht }, nur Organisation/Limit/Zeit (nie Plätze, Fehlertext oder Schlüssel), keine tmp-Reste', [okT, dT[A], dT[B], fs.readdirSync(dirTf), /Platz|gsk_|HTTP|fehler/.test(lies(tfDatei))], [true, { lim: 500000, t: TJ }, { versucht: TJ }, ['tarif.json'], false]);
  tarifSpeichern(tfDatei, [{ plaetze: [3], org: B, lim: 1000, bezahlt: false, fehler: null }], TJ + 1000);
  tarifSpeichern(tfDatei, [{ plaetze: [1], org: A, lim: null, bezahlt: false, fehler: 'Netz: TypeError' }], TJ + 2000);
  const dT2 = JSON.parse(lies(tfDatei));
  pruefe('tarifSpeichern: mischt mit dem Bestand (A bleibt beim Speichern von B), ein Fehlversuch löscht den früheren Erfolg nicht (nur «versucht»)', [dT2[B], dT2[A]], [{ lim: 1000, t: TJ + 1000 }, { lim: 500000, t: TJ, versucht: TJ + 2000 }]);
  pruefe('tarifSpeichern: nicht beschreibbarer Ort → false, kein Absturz; Bericht ohne Organisation wird übersprungen', [tarifSpeichern('/nicht_vorhanden/xyz/tarif.json', bT, TJ), tarifSpeichern(tfDatei, [{ plaetze: [9], org: null, lim: 5, bezahlt: false, fehler: null }], TJ + 3000), Object.keys(JSON.parse(lies(tfDatei))).sort()], [false, true, [A, B].sort()]);
  pruefe('Tarif-Datei → Zeile: was tarifSpeichern schreibt, liest tarifeAus als Tarif (A: der frühere Erfolg zählt trotz Fehlversuch)', [...tarifeAus({}, TJ + 2500, kontingentLesen(tfDatei))].map(([o, v]) => [o, v.lim, v.bezahlt]), [[A, 500000, true], [B, 1000, false]]);
  fs.rmSync(dirTf, { recursive: true, force: true });
  // Sofortmessung (--tarif-messen): je Konto EIN Schlüssel (der erste brauchbare), eine kleine Anfrage, nur die Kopfzeile zählt
  const gemessen = [];
  const hdrFetch = (tabelle) => async (url, opt) => {
    const key = String(opt.headers.Authorization).replace('Bearer ', ''), b = JSON.parse(opt.body);
    gemessen.push({ url, key, modell: b.model, max: b.max_tokens, klein: b.messages[0].content.length < 20, signal: !!opt.signal, imBody: opt.body.includes(key) });
    const e = tabelle[key];
    if (e instanceof Error) throw e;
    return { status: e?.status ?? 200, headers: new Headers(e?.h || {}), text: async () => '{}' };
  };
  const lim = (n) => ({ 'x-ratelimit-limit-requests': String(n) });
  const plM = [1, 2, 3, 4, 5].map(i => ({ platz: i, key: 'kM' + i }));
  const bm = await tarifMessen({ plaetze: plM, plan: p5, modell: 'openai/gpt-oss-20b' }, hdrFetch({ kM1: { h: lim(500000) }, kM3: { h: lim(1000) } }));
  pruefe('tarifMessen: ein Schlüssel je Konto (Plätze 1 und 3), Kettenmodell, max_tokens 1, kleine Anfrage, Schlüssel nur im Kopf, mit Zeitgrenze', [gemessen.map(g => g.key), gemessen.every(g => g.url === 'https://api.groq.com/openai/v1/chat/completions' && g.modell === 'openai/gpt-oss-20b' && g.max === 1 && g.klein && g.signal && !g.imBody)], [['kM1', 'kM3'], true]);
  pruefe('tarifMessen: Bericht je Konto mit Plätzen, Organisation, Limit, bezahlt', bm.map(b => [b.plaetze, b.org, b.lim, b.bezahlt, b.fehler]), [[[1, 2, 4, 5], A, 500000, true, null], [[3], B, 1000, false, null]]);
  pruefe('tarifMessZeile: beide Konten nebeneinander', tarifMessZeile(bm), "GROQ-TARIF (gemessen): Plätze 1,2,4,5 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag)");
  gemessen.length = 0;
  const bnur = await tarifMessen({ plaetze: plM, plan: p5, modell: 'm', nur: [B] }, hdrFetch({ kM3: { h: lim(1000) } }));
  pruefe('tarifMessen mit «nur»: nur das genannte Konto (Platz 3) wird gefragt, der Bericht enthält nur dieses', [gemessen.map(g => g.key), bnur.map(b => b.org)], [['kM3'], [B]]);
  pruefe('tarifMessen mit leerem «nur» → keine Anfrage, leerer Bericht', [(await tarifMessen({ plaetze: plM, plan: p5, modell: 'm', nur: [] }, hdrFetch({}))).length, gemessen.length], [0, 1]);
  gemessen.length = 0;
  const bf = await tarifMessen({ plaetze: plM, plan: p5, modell: 'm' }, hdrFetch({ kM1: { status: 401 }, kM3: Object.assign(new TypeError('fetch failed'), {}) }));
  pruefe('tarifMessen: 401 ohne Kopfzeile und Netzfehler → «keine Messung» mit Grund, kein Absturz, kein Wert', [bf.map(b => [b.lim, b.bezahlt, b.fehler]), tarifMessZeile(bf)], [[[null, false, 'HTTP 401 ohne Kopfzeile'], [null, false, 'Netz: TypeError']], 'GROQ-TARIF (gemessen): Plätze 1,2,4,5 keine Messung (HTTP 401 ohne Kopfzeile) | Platz 3 keine Messung (Netz: TypeError)']);
  const bg = await tarifMessen({ plaetze: plM, plan: p1, modell: 'm' }, hdrFetch({ kM1: { status: 429, h: lim(1000) } }));
  pruefe('tarifMessen: die Kopfzeile zählt auch bei 429 (Tageslimit leer) — das Limit steht trotzdem darin', [bg[0].lim, bg[0].fehler], [1000, null]);
  const bj = await tarifMessen({ plaetze: plM, plan: p1, modell: 'm' }, hdrFetch({ kM1: { h: { 'x-ratelimit-limit-requests': 'abc' } } }));
  const bNull = await tarifMessen({ plaetze: plM, plan: p1, modell: 'm' }, hdrFetch({ kM1: { h: { 'x-ratelimit-limit-requests': '0' } } }));
  pruefe('tarifMessen: Kopfzeile Text oder 0 → keine Messung (nie «Gratis (0/Tag)»)', [bj[0].fehler, bNull[0].fehler, tarifMessZeile(bNull).includes('Gratis')], ['HTTP 200 ohne Kopfzeile', 'HTTP 200 ohne Kopfzeile', false]);
  const tmG1 = await tarifMessen({ plaetze: plM, plan: p5, modell: 'm' }, hdrFetch({ kM1: { h: lim(100000) }, kM3: { h: lim(99999) } }));
  pruefe('tarifMessen: Grenze — 100000 ist bezahlt, 99999 nicht (wie in der Beobachtung)', tmG1.map(b => [b.lim, b.bezahlt]), [[100000, true], [99999, false]]);
  gemessen.length = 0;
  const plMx = plM.map(x => x.platz === 1 ? { platz: 1, key: 'k\nM1' } : x);
  const bx = await tarifMessen({ plaetze: plMx, plan: p5, modell: 'm' }, hdrFetch({ kM2: { h: lim(500000) }, kM3: { h: lim(1000) } }));
  pruefe('tarifMessen: der erste Schlüssel des Kontos ist unbrauchbar (Zeilenumbruch) → der nächste brauchbare (Platz 2) wird genommen, der kaputte nie gesendet', [gemessen.map(g => g.key), bx[0].lim], [['kM2', 'kM3'], 500000]);
  const vorByx = gemessen.length;
  const byx = await tarifMessen({ plaetze: [{ platz: 1, key: 'k\nM1' }, { platz: 2, key: 'kä' }], plan: planBauen([{ platz: 1, key: 'a' }, { platz: 2, key: 'b' }], karte({ ida: A, idb: A }), (k) => 'id' + k), modell: 'm' }, hdrFetch({}));
  pruefe('tarifMessen: gar kein brauchbarer Schlüssel im Konto → «keine Messung (kein brauchbarer Schlüssel)», kein Netzaufruf', [byx[0].fehler, gemessen.length - vorByx], ['kein brauchbarer Schlüssel', 0]);
  pruefe('tarifMessen: kein bekanntes Konto → leerer Bericht und Hinweis «erst --probe»', [(await tarifMessen({ plaetze: plM, plan: planBauen(plM, karte({}), kv), modell: 'm' }, hdrFetch({}))).length, tarifMessZeile([])], [0, 'GROQ-TARIF (gemessen): kein Konto bekannt (erst --probe)']);
  const bh = await tarifMessen({ plaetze: plM, plan: p1, modell: 'm' }, hdrFetch({ kM1: Object.assign(new TypeError('Headers.append: "Bearer x" is an invalid header value'), {}) }));
  pruefe('tarifMessen: lokal abgelehnter Schlüssel (Header-Fehler) → «Schlüssel lokal abgelehnt», Meldungstext nirgends im Ergebnis', [bh[0].fehler, JSON.stringify(bh).includes('Bearer')], ['Schlüssel lokal abgelehnt', false]);

  // Probe auswerten
  const org = 'Request too large for model `x` in organization `org_01abcXYZ` service tier `on_demand` on tokens per minute';
  pruefe('413 mit Organisation = gültig + Konto', probeAuswerten(413, org), { org: 'org_01abcXYZ', ungueltig: false, fehler: null });
  pruefe('429 (Tageslimit leer) mit Organisation = gültig + Konto', probeAuswerten(429, org).org, 'org_01abcXYZ');
  pruefe('401 = ungültig', probeAuswerten(401, '{"error":{"message":"Invalid API Key"}}'), { org: null, ungueltig: true, fehler: null });
  pruefe('200 = Probe unbrauchbar (zählt Kontingent), kein Konto — auch wenn der Text eine Organisation nennt', [probeAuswerten(200, '').org, probeAuswerten(200, org).org, /zählt Kontingent/.test(probeAuswerten(200, '').fehler), probeAuswerten(200, '').angenommen], [null, null, true, true]);
  pruefe('404 = Probe-Modell weg, Schlüssel nicht als ungültig gewertet', [probeAuswerten(404, '').ungueltig, /nicht verfügbar/.test(probeAuswerten(404, '').fehler)], [false, true]);
  pruefe('413 OHNE Organisation = keine Aussage', [probeAuswerten(413, 'Request too large').org, probeAuswerten(413, 'Request too large').fehler], [null, 'HTTP 413 ohne Organisation']);
  pruefe('500 = keine Aussage, nicht ungültig', probeAuswerten(500, 'boom').ungueltig, false);
  // Gegenlesung SEC-1: gesperrte Organisation (400) ist ungültig/gesperrt, ein anderes 400 bleibt «keine Aussage»
  pruefe('400 «organization_restricted» = ungültig + gesperrt', probeAuswerten(400, '{"error":{"code":"organization_restricted","message":"Your organization has been restricted"}}'), { org: null, ungueltig: true, gesperrt: true, fehler: null });
  pruefe('400 sonst = keine Aussage (HTTP 400 ohne Organisation)', [probeAuswerten(400, '{"error":{"code":"invalid_request_error"}}').ungueltig, probeAuswerten(400, 'x').fehler], [false, 'HTTP 400 ohne Organisation']);
  // lokale Header-Fehler (Einfüge-Fehler im Schlüssel) sind KEIN Netzfehler
  const hErr = Object.assign(new TypeError('Headers.append: "Bearer gsk_x\nzwei" is an invalid header value'), {});
  pruefe('headerFehler: TypeError «invalid header value» = ja; «fetch failed» = nein; fremde Fehler = nein', [headerFehler(hErr), headerFehler(new TypeError('fetch failed')), headerFehler(new Error('invalid header'))], [true, false, false]);
  const rl = await probe('kHDR', async () => { throw hErr; });
  pruefe('Probe mit lokal abgelehntem Schlüssel: ungültig (Format), nie «Netz», Meldungstext nirgends im Ergebnis', [rl.ungueltig, rl.lokal, rl.fehler, JSON.stringify(rl).includes('gsk_x')], [true, true, null, false]);
  const rn = await probe('kNET', async () => { throw new TypeError('fetch failed'); });
  pruefe('Probe bei Netzfehler: keine Aussage («Netz: TypeError»), nicht ungültig', [rn.ungueltig, rn.fehler], [false, 'Netz: TypeError']);

  // Probe gegen Attrappen-fetch: richtet sich nach dem Schlüssel, sendet die zu grosse Anfrage an das Probe-Modell, max_tokens 1, schickt den Schlüssel nur im Kopf
  const gesehen = [];
  const attrappe = async (url, opt) => {
    const b = JSON.parse(opt.body), key = String(opt.headers.Authorization).replace('Bearer ', '');
    gesehen.push({ url, modell: b.model, max: b.max_tokens, gross: b.messages[0].content.length > 50000, key, imBody: opt.body.includes(key) });
    if (key === 'kBAD') return { status: 401, text: async () => '{"error":{"message":"Invalid API Key"}}' };
    if (key === 'kNETZ') throw Object.assign(new Error('boom'), { name: 'TypeError' });
    return { status: 413, text: async () => org.replace('org_01abcXYZ', key === 'kEIN' ? 'org_EINS111' : 'org_ZWEI222') };
  };
  const r1 = await probe('kEIN', attrappe), r2 = await probe('kBAD', attrappe), r3 = await probe('kNETZ', attrappe);
  pruefe('Probe: Konto gelesen / ungültig erkannt / Netzfehler wirft nicht', [r1.org, r2.ungueltig, r3.fehler], ['org_EINS111', true, 'Netz: TypeError']);
  pruefe('Probe: Probe-Modell, max_tokens 1, grosse Anfrage, Schlüssel nie im Body', [gesehen[0].modell === PROBE_MODELL, gesehen[0].max, gesehen[0].gross, gesehen.some(g => g.imBody)], [true, 1, true, false]);

  // zuFragen: unbekannte und seit mehr als einer Stunde nicht geprüfte; --alle alle
  const jetzt = 10_000_000_000;
  const pz = p({ idk1: A, idk2: A }, P5);
  pruefe('zuFragen: nur Plätze ohne Konto (3, 4, 5)', zuFragen(pz, karte({ idk1: A, idk2: A }), { jetzt }), [3, 4, 5]);
  pruefe('zuFragen: vor kurzem geprüfte (Platz 4, vor 10 min) ausgelassen', zuFragen(pz, karte({ idk1: A, idk2: A }, { geprueft: { idk4: jetzt - 600e3 } }), { jetzt }), [3, 5]);
  pruefe('zuFragen: nach einer Stunde wieder dran', zuFragen(pz, karte({ idk1: A, idk2: A }, { geprueft: { idk4: jetzt - 3700e3 } }), { jetzt }), [3, 4, 5]);
  pruefe('zuFragen --alle: jeder Platz', zuFragen(pz, karte({ idk1: A, idk2: A }), { alle: true, jetzt }), [1, 2, 3, 4, 5]);

  // Gültigkeit (GET /models): Auswertung und Fälligkeit
  pruefe('gueltigAuswerten: 200 gültig · 401 ungültig · 400 gesperrt · 403/500 keine Aussage', [gueltigAuswerten(200).gueltig, gueltigAuswerten(401).ungueltig, gueltigAuswerten(400, 'organization_restricted').gesperrt, gueltigAuswerten(403).ungueltig ?? false, gueltigAuswerten(500).fehler], [true, true, true, false, 'HTTP 500']);
  const pg = p({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A }, P5, { ungueltig: { idk4: 1 } });
  const kg = (gecheckt) => karte({ idk1: A, idk2: A, idk3: B, idk4: A, idk5: A }, { ungueltig: { idk4: 1 }, gecheckt });
  const j0 = 50_000_000_000;
  pruefe('gueltigFaellig: nie geprüft → alle fünf dran', gueltigFaellig(pg, kg({}), { jetzt: j0 }), [1, 2, 3, 4, 5]);
  pruefe('gueltigFaellig: vor 2 h geprüft → nur der als ungültig Markierte (Platz 4, stündlich)', gueltigFaellig(pg, kg({ idk1: j0 - 7200e3, idk2: j0 - 7200e3, idk3: j0 - 7200e3, idk4: j0 - 7200e3, idk5: j0 - 7200e3 }), { jetzt: j0 }), [4]);
  pruefe('gueltigFaellig: vor 25 h geprüft → wieder alle; vor 30 min auch der Markierte noch nicht', [gueltigFaellig(pg, kg({ idk1: j0 - 25 * 3600e3, idk2: j0 - 25 * 3600e3, idk3: j0 - 25 * 3600e3, idk4: j0 - 1800e3, idk5: j0 - 25 * 3600e3 }), { jetzt: j0 })], [[1, 2, 3, 5]]);
  pruefe('gueltigFaellig --alle: jeder Platz', gueltigFaellig(pg, kg({ idk1: j0, idk2: j0, idk3: j0, idk4: j0, idk5: j0 }), { alle: true, jetzt: j0 }), [1, 2, 3, 4, 5]);

  // Ende-zu-Ende: fragenUndMerken schreibt die Karte (Wegwerf-Ordner), ein ungültiger Schlüssel wird markiert und bei späterer Gültigkeit wieder gestrichen, nie ein Schlüssel in der Datei
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_status_test_')), datei = path.join(dir, 'karte.json');
  const crypto = await import('node:crypto');
  const sidEcht = (k) => crypto.createHash('sha1').update(String(k)).digest('hex').slice(0, 6);
  const plaetzeE = [{ platz: 1, key: 'kEIN' }, { platz: 2, key: 'kBAD' }, { platz: 3, key: 'kZWEI-GEHEIM' }];
  const b1 = await fragenUndMerken({ plaetze: plaetzeE, kennungVon: sidEcht, kartenDatei: datei }, [1, 2, 3], attrappe);
  const kk = karteLesen(datei), roh = lies(datei);
  pruefe('Lauf: Konten 1 und 3 gelernt, 2 ungültig', [kk.orgs[sidEcht('kEIN')], kk.orgs[sidEcht('kZWEI-GEHEIM')], sidEcht('kBAD') in kk.ungueltig, b1.map(x => x.platz)], ['org_EINS111', 'org_ZWEI222', true, [1, 2, 3]]);
  pruefe('Lauf: Datei und Bericht enthalten keinen Schlüsseltext', [/kEIN|kBAD|GEHEIM/.test(roh), /kEIN|kBAD|GEHEIM/.test(JSON.stringify(b1))], [false, false]);
  const gueltigAb = async () => ({ status: 413, text: async () => org });
  await fragenUndMerken({ plaetze: [{ platz: 2, key: 'kBAD' }], kennungVon: sidEcht, kartenDatei: datei }, [2], gueltigAb);
  const k2 = karteLesen(datei);
  pruefe('Lauf: Schlüssel wieder gültig → «ungültig» gestrichen, Konto eingetragen', [sidEcht('kBAD') in k2.ungueltig, k2.orgs[sidEcht('kBAD')]], [false, 'org_01abcXYZ']);
  const angenommen = async () => ({ status: 200, text: async () => '{"choices":[]}' });
  await fragenUndMerken({ plaetze: [{ platz: 4, key: 'kBEZAHLT' }], kennungVon: sidEcht, kartenDatei: datei }, [4], angenommen);
  const k3 = karteLesen(datei);
  pruefe('Lauf: angenommene Probe → geprüft ≈ 23 h in der Zukunft, kein Konto, nicht ungültig', [k3.geprueft[sidEcht('kBEZAHLT')] > Date.now() + 22 * 3600e3, sidEcht('kBEZAHLT') in k3.orgs, sidEcht('kBEZAHLT') in k3.ungueltig], [true, false, false]);
  // Gültigkeit Ende-zu-Ende: ein widerrufener Schlüssel MIT bekanntem Konto wird gemeldet (vorher blieb die Zeile grün), ein wieder gültiger Schlüssel geheilt, ein Format-Fehler erkannt, Netzfehler fragen bald erneut
  const dir2 = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_gueltig_test_')), datei2 = path.join(dir2, 'karte.json');
  const sidG = (k) => crypto.createHash('sha1').update(String(k)).digest('hex').slice(0, 6);
  karteMischen(datei2, { orgs: { [sidG('kA-GEHEIM')]: 'org_01jx9f4k2m7q8r3t5v6w0y1z2a', [sidG('kB-GEHEIM')]: 'org_01jx9f4k2m7q8r3t5v6w0y1z2a', [sidG('kC-GEHEIM')]: 'org_01k3a7b9c2d4e6f8g0h1j2k3m4', [sidG('kD-GEHEIM')]: 'org_01k3a7b9c2d4e6f8g0h1j2k3m4' }, ungueltig: { [sidG('kB-GEHEIM')]: 1 } });
  const plG = [{ platz: 1, key: 'kA-GEHEIM' }, { platz: 2, key: 'kB-GEHEIM' }, { platz: 3, key: 'kC-GEHEIM' }, { platz: 4, key: 'kD-GEHEIM' }, { platz: 5, key: 'kE-GEHEIM' }];
  const attrG = async (url, opt) => {
    const key = String(opt.headers.Authorization).replace('Bearer ', '');
    if (key === 'kA-GEHEIM') return { status: 401, text: async () => '{"error":{"code":"invalid_api_key"}}' };
    if (key === 'kB-GEHEIM') return { status: 200, text: async () => '{"data":[]}' };
    if (key === 'kC-GEHEIM') return { status: 400, text: async () => '{"error":{"code":"organization_restricted"}}' };
    if (key === 'kD-GEHEIM') return { status: 503, text: async () => '' };
    throw hErr;      // kE: lokal abgelehnt
  };
  const T0 = 90_000_000_000;
  const gb = await gueltigkeitPruefen({ plaetze: plG, kennungVon: sidG, kartenDatei: datei2 }, [1, 2, 3, 4, 5], attrG, T0);
  const kG = karteLesen(datei2), rohG = lies(datei2);
  pruefe('Gültigkeit: kA (Konto bekannt) widerrufen → ungültig; kB war markiert, ist wieder gültig → geheilt; kC gesperrt → ungültig; kE lokal abgelehnt → ungültig', [sidG('kA-GEHEIM') in kG.ungueltig, sidG('kB-GEHEIM') in kG.ungueltig, sidG('kC-GEHEIM') in kG.ungueltig, sidG('kD-GEHEIM') in kG.ungueltig, sidG('kE-GEHEIM') in kG.ungueltig], [true, false, true, false, true]);
  pruefe('Gültigkeit: Berichte nennen gesperrt/lokal; 503 = keine Aussage', [gb[2].gesperrt, gb[4].lokal, gb[3].fehler, gb[3].ungueltig], [true, true, 'HTTP 503', false]);
  pruefe('Gültigkeit: gecheckt gesetzt — mit Aussage «jetzt», ohne Aussage (503) in ~1 h wieder fällig', [kG.gecheckt[sidG('kA-GEHEIM')], kG.gecheckt[sidG('kD-GEHEIM')] === T0 - 23 * 3600e3], [T0, true]);
  pruefe('Gültigkeit: die Ampelzeile zeigt ⚠️ für die ungültigen Plätze 1, 3, 5 (Konto bleibt gezählt, wo bekannt)', zeileAus(planBauen(plG, kG, sidG)).startsWith('⚠️ GROQ-SCHLÜSSEL: Platz 1,3,5 ungültig oder gesperrt'), true);
  pruefe('Gültigkeit: kein Schlüsseltext in Datei oder Bericht', [/GEHEIM/.test(rohG), /GEHEIM|gsk_x/.test(JSON.stringify(gb))], [false, false]);
  // Zeitgrenze: eine langsame Schnittstelle (40 ms je Schlüssel, Grenze 50 ms) prüft nicht alle fünf; was geprüft wurde, steht in der Karte, der Rest bleibt fällig; mindestens EIN Schlüssel je Lauf
  const datei3 = path.join(dir2, 'karte3.json'), langsam = async () => { await new Promise(r => setTimeout(r, 40)); return { status: 200, text: async () => '{}' }; };
  const gz = await gueltigkeitPruefen({ plaetze: plG, kennungVon: sidG, kartenDatei: datei3 }, [1, 2, 3, 4, 5], langsam, T0, 50);
  const kz = karteLesen(datei3), geprueft = Object.keys(kz.gecheckt).length;
  pruefe('Gültigkeit mit Zeitgrenze: weniger als alle fünf, mindestens einer, jeder Bericht steht in der Karte', [gz.length < 5, gz.length >= 1, geprueft === gz.length], [true, true, true]);
  const g0 = await gueltigkeitPruefen({ plaetze: plG, kennungVon: sidG, kartenDatei: path.join(dir2, 'karte4.json') }, [1, 2], langsam, T0, -1000);
  pruefe('Gültigkeit: Zeitgrenze schon überschritten → trotzdem EIN Schlüssel', g0.length, 1);
  fs.rmSync(dir2, { recursive: true, force: true });
  fs.rmSync(dir, { recursive: true, force: true });

  // ── Gegenlesung 06.12.2026 (Werkzeug und Tests, Verbraucher): Schlüsselform, Zeitgrenzen, Sofort-Schreiben, Fehlergedächtnis, Probe-Modell, Befehlszeile ───────────────────────────────────────
  const { spawnSync } = await import('node:child_process');
  const zaehler = () => { const c = { n: 0 }; return [c, async () => { c.n++; return { status: 200, text: async () => '{}' }; }]; };
  // W1: Schlüsselform VOR dem Senden — nie ein Netzaufruf mit einem Schlüssel, den fetch lokal ablehnt (typografische Anführungszeichen, Zeilenumbruch, Emoji, Leerzeichen)
  pruefe('schluesselFormatOk: gsk_… ja; Zeilenumbruch, ’, Emoji, Umlaut (Latin-1), Leerzeichen, leer, null nein', ['gsk_Abc123', 'kEIN', 'k\nx', 'k’x', 'k“x”', 'k😀', 'kä', 'a b', '', null].map(schluesselFormatOk), [true, true, false, false, false, false, false, false, false, false]);
  const [cF, fetchF] = zaehler();
  const fe1 = await probe('gsk_x’y', fetchF), fe2 = await gueltigkeit('gsk_x\nz', fetchF), fe3 = await probe('gsk_😀', fetchF);
  pruefe('Format-Fehler: Probe und Gültigkeit = ungültig (lokal), KEIN Netzaufruf, kein Schlüsseltext im Ergebnis', [fe1.ungueltig, fe1.lokal, fe2.ungueltig, fe2.lokal, fe3.ungueltig, cF.n, JSON.stringify([fe1, fe2, fe3]).includes('gsk_')], [true, true, true, true, true, 0, false]);
  pruefe('headerFehler: auch «Cannot convert argument to a ByteString …» (Node 22, Nicht-Latin1 im Schlüssel) wird erkannt', [headerFehler(new TypeError('Cannot convert argument to a ByteString because the character at index 7 has a value of 8217 which is greater than 255.')), headerFehler(new Error('ByteString'))], [true, false]);
  // W2: 403 = keine Aussage
  const p403 = probeAuswerten(403, 'request blocked: no rule allows host api.groq.com');
  pruefe('403 in der Konto-Probe = keine Aussage (Schutzdienst), NICHT ungültig', [p403.ungueltig, p403.org, /403/.test(p403.fehler)], [false, null, true]);
  // W3/ENDSCHREIBEN: jede Probe wird sofort geschrieben; Zeitgrenze; nicht beschreibbare Karte stoppt die (bei bezahltem Tarif kostenpflichtigen) Proben
  const dirP = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_status_probe_')), dateiP = path.join(dirP, 'karte.json');
  const sidP = (k) => crypto.createHash('sha1').update(String(k)).digest('hex').slice(0, 6);
  const plP = [{ platz: 1, key: 'kP1' }, { platz: 2, key: 'kP2' }, { platz: 3, key: 'kP3' }];
  let schonDa = null;
  const spy = async (url, opt) => {
    const key = String(opt.headers.Authorization).replace('Bearer ', '');
    if (key === 'kP2') schonDa = sidP('kP1') in karteLesen(dateiP).geprueft;      // beim Start der ZWEITEN Probe muss die erste schon in der Datei stehen
    return { status: 413, text: async () => org.replace('org_01abcXYZ', 'org_' + key.toUpperCase()) };
  };
  await fragenUndMerken({ plaetze: plP, kennungVon: sidP, kartenDatei: dateiP }, [1, 2, 3], spy);
  pruefe('Konto-Probe schreibt SOFORT je Probe (die Karte kennt Probe 1, wenn Probe 2 beginnt)', schonDa, true);
  const dateiL = path.join(dirP, 'langsam.json'), langsamP = async () => { await new Promise(r => setTimeout(r, 40)); return { status: 413, text: async () => org }; };
  const bl = await fragenUndMerken({ plaetze: plP, kennungVon: sidP, kartenDatei: dateiL }, [1, 2, 3], langsamP, Date.now() + 50);
  pruefe('Konto-Probe mit Zeitgrenze: weniger als alle drei, mindestens eine, jeder Bericht steht in der Karte', [bl.length < 3, bl.length >= 1, Object.keys(karteLesen(dateiL).geprueft).length === bl.length], [true, true, true]);
  const b0 = await fragenUndMerken({ plaetze: plP, kennungVon: sidP, kartenDatei: path.join(dirP, 'zu.json') }, [1, 2, 3], langsamP, Date.now() - 1000);
  pruefe('Konto-Probe: Zeitgrenze schon überschritten → trotzdem EINE Probe', b0.length, 1);
  const [cU, fetchU] = zaehler();
  const bu = await fragenUndMerken({ plaetze: plP, kennungVon: sidP, kartenDatei: '/nicht_vorhanden/xyz/karte.json' }, [1, 2, 3], async (u, o) => { cU.n++; return { status: 200, text: async () => '{}' }; });
  pruefe('Karte nicht beschreibbar: nach der ersten Probe KEINE weitere (bezahlter Tarif = Geld), Bericht trägt kartenFehler', [cU.n, bu.length, bu[0].kartenFehler === true], [1, 1, true]);
  // W5/T4: Fehlergedächtnis — Fehlversuche zählen, ab FEHLER_AB meldet die Zeile; Erfolg streicht; angenommene Probe zählt nicht; eine Probe ohne Aussage setzt «geprueft» auf JETZT (nicht +23 h)
  const dateiF = path.join(dirP, 'fehler.json'), plF = [{ platz: 1, key: 'kF1' }];
  const modell404 = async () => ({ status: 404, text: async () => '{"error":{"code":"model_not_found"}}' });
  for (let i = 1; i <= 3; i++) await fragenUndMerken({ plaetze: plF, kennungVon: sidP, kartenDatei: dateiF }, [1], modell404);
  const kF = karteLesen(dateiF), pF = planBauen(plF, kF, sidP);
  pruefe('Fehlergedächtnis: n zählt 1, 2, 3 hoch, Grund gemerkt, «geprueft» ≈ jetzt (nicht +23 h)', [kF.fehler[sidP('kF1')]?.n, /nicht verfügbar/.test(kF.fehler[sidP('kF1')]?.grund ?? ''), (kF.geprueft[sidP('kF1')] ?? Infinity) < Date.now() + 5000], [3, true, true]);
  pruefe('Plan: ab 3 Fehlversuchen «ohneErgebnis» mit Platz, Zahl und Grund', pF.ohneErgebnis.map(x => [x.platz, x.n]), [[1, 3]]);
  const zF = zeileAus(pF);
  pruefe('Zeile: ⚠️ + «Konto-Probe ohne Ergebnis auf Platz 1 (… 3× in Folge) — GROQ_PROBE_MODELL prüfen»', [zF.startsWith('⚠️ GROQ-SCHLÜSSEL:'), zF.includes('Konto-Probe ohne Ergebnis auf Platz 1'), zF.includes('3× in Folge'), zF.includes('GROQ_PROBE_MODELL prüfen')], [true, true, true, true]);
  const kF2 = { ...kF, fehler: { [sidP('kF1')]: { n: 2, t: Date.now(), grund: 'HTTP 503' } } };
  pruefe('Plan: bei 2 Fehlversuchen noch keine Meldung (Schwelle FEHLER_AB = 3)', [planBauen(plF, kF2, sidP).ohneErgebnis, zeileAus(planBauen(plF, kF2, sidP)).startsWith('⚠️')], [[], false]);
  await fragenUndMerken({ plaetze: plF, kennungVon: sidP, kartenDatei: dateiF }, [1], async () => ({ status: 413, text: async () => org }));
  pruefe('Erfolg (Konto gelesen) streicht das Fehlergedächtnis', [sidP('kF1') in karteLesen(dateiF).fehler, karteLesen(dateiF).orgs[sidP('kF1')]], [false, 'org_01abcXYZ']);
  const dateiA = path.join(dirP, 'angenommen.json');
  await fragenUndMerken({ plaetze: plF, kennungVon: sidP, kartenDatei: dateiA }, [1], async () => ({ status: 200, text: async () => '{}' }));
  pruefe('Angenommene Probe (bezahlter Tarif) zählt NICHT als Fehlversuch, «geprueft» bleibt ~23 h in der Zukunft', [sidP('kF1') in karteLesen(dateiA).fehler, (karteLesen(dateiA).geprueft[sidP('kF1')] ?? 0) > Date.now() + 22 * 3600e3], [false, true]);
  const dateiN = path.join(dirP, 'netz.json');
  await fragenUndMerken({ plaetze: plF, kennungVon: sidP, kartenDatei: dateiN }, [1], async () => { throw Object.assign(new Error('x'), { name: 'TypeError' }); });
  const kN = karteLesen(dateiN);
  pruefe('Netzfehler zählt als Fehlversuch (n = 1) und setzt «geprueft» auf JETZT — nicht «Konto nicht lesbar»', [kN.fehler[sidP('kF1')]?.n, (kN.geprueft[sidP('kF1')] ?? Infinity) < Date.now() + 5000, planBauen(plF, kN, sidP).nichtAnwendbar], [1, true, []]);
  // T3: Probe-Modell ausserhalb der Kette; Zeitgrenzen je Anfrage greifen wirklich
  const mT = await import('./groq_text.mjs');
  pruefe('Probe-Modell liegt NICHT in der Kette und ist nicht das Bildmodell (sonst kostet die «kostenlose» Probe Kontingent)', [mT.GROQ_MODELLE.every(x => x.model !== PROBE_MODELL), PROBE_MODELL !== mT.RESERVE_MODELL], [true, true]);
  const zIn = zeileAus(p({ idk1: A }, P5.slice(0, 1)), { probeInKette: true });
  pruefe('Zeile: Probe-Modell in der Kette → ⚠️ und Hinweis', [zIn.startsWith('⚠️ GROQ-SCHLÜSSEL:'), zIn.includes('liegt in der Kette'), zIn.includes(PROBE_MODELL)], [true, true, true]);
  const haengt = (url, opt) => new Promise((_, rej) => opt.signal.addEventListener('abort', () => rej(opt.signal.reason)));
  const wache = (pr) => Promise.race([pr, new Promise(r => setTimeout(() => r('HÄNGT'), 3000))]);
  const t0h = Date.now(), hp = await wache(probe('kHANG', haengt, PROBE_MODELL, 60)), hg = await wache(gueltigkeit('kHANG', haengt, 60));
  pruefe('Zeitgrenze je Anfrage: eine hängende Schnittstelle bricht nach der Grenze ab (Probe und GET), «Netz: TimeoutError»', [hp.fehler, hg.fehler, Date.now() - t0h < 2500], ['Netz: TimeoutError', 'Netz: TimeoutError', true]);
  fs.rmSync(dirP, { recursive: true, force: true });

  // ── Befehlszeile Ende-zu-Ende (Gegenlesung T2): der EINZIGE Code, den der Aufseher ausführt (`--zeile --probe-fehlende`) — Kindprozess mit Attrappen-fetch (--import), ERFUNDENEN Schlüsseln und Wegwerf-Dateien ───────
  const cliDir = fs.mkdtempSync(path.join(os.tmpdir(), 'groq_status_cli_')), fake = path.join(cliDir, 'fake_fetch.mjs'), flog = path.join(cliDir, 'fetch.log');
  fs.writeFileSync(fake, [
    "import fs from 'node:fs';",
    "globalThis.fetch = async (url, opt = {}) => {",
    "  const h = opt.headers || {}, body = opt.body ? JSON.parse(opt.body) : null, auth = String(h.Authorization || '');",
    "  fs.appendFileSync(process.env.FAKE_LOG, JSON.stringify({ url: String(url), method: opt.method || 'GET', auth: /^Bearer gsk_[a-z0-9]+$/.test(auth), mitSignal: !!opt.signal, modell: body ? body.model : null, max: body ? body.max_tokens : null, gross: !!body && body.messages[0].content.length > 50000 }) + '\\n');",
    "  if (String(url).endsWith('/chat/completions') && body && body.messages[0].content.length < 50) return { status: 200, headers: new Headers({ 'x-ratelimit-limit-requests': auth.includes('aaaa') ? '500000' : '1000' }), text: async () => '{}' };",
    "  if (String(url).endsWith('/chat/completions')) return { status: 413, text: async () => 'Request too large for model `x` in organization `' + (auth.includes('aaaa') ? 'org_01q7r9s1t3u5v7w9x1y3z5a7b9' : 'org_01r8s0t2u4v6w8x0y2z4a6b8c0') + '` service tier `on_demand` on tokens per minute' };",
    "  return { status: 200, text: async () => '{\"data\":[]}' };",
    "};",
  ].join('\n'));
  const cliEnv = { PATH: process.env.PATH, HOME: cliDir, GROQ_API_KEY: 'gsk_aaaa111111', GROQ_API_KEY3: 'gsk_bbbb222222', GROQ_ORG_DATEI: path.join(cliDir, 'karte.json'), GROQ_TMP_DIR: cliDir, FAKE_LOG: flog,
    GROQ_TPD_DATEI: path.join(cliDir, 'tpd.json'), GROQ_KONTINGENT_DATEI: path.join(cliDir, 'kont.json'), GROQ_TARIF_DATEI: path.join(cliDir, 'tarif.json'), GEMINI_FREI_DATEI: path.join(cliDir, 'frei.json'), KIMI_TMP_DIR: cliDir };
  const selbst = fileURLToPath(import.meta.url);
  const cli = (extraEnv, ...args) => spawnSync(process.execPath, ['--import', pathToFileURL(fake).href, selbst, ...args], { env: { ...cliEnv, ...extraEnv }, encoding: 'utf8', timeout: 30000 });
  const lesen = () => lies(flog).trim().split('\n').filter(Boolean).map(l => JSON.parse(l));
  const c1 = cli({}, '--zeile', '--probe-fehlende'), log1 = lesen(), posts = log1.filter(x => x.method === 'POST'), gets = log1.filter(x => x.method === 'GET');
  pruefe('CLI: Exit 0, genau eine Zeile, zwei Konten (Plätze 1 | 3)', [c1.status, c1.stdout.trim().split('\n').length, c1.stdout.includes('2 Schlüssel = 2 Konten (Plätze 1 | 3)')], [0, 1, true]);
  const grosse = posts.filter(x => x.gross), kleine = posts.filter(x => !x.gross);
  pruefe('CLI: zwei Konto-Proben (POST auf chat/completions, Probe-Modell, max_tokens 1, grosse Anfrage, Schlüssel nur im Kopf, mit Zeitgrenze)', [grosse.length, grosse.every(x => x.url === 'https://api.groq.com/openai/v1/chat/completions' && x.modell === PROBE_MODELL && x.max === 1 && x.gross && x.auth && x.mitSignal)], [2, true]);
  pruefe('CLI Aufseher misst im selben Lauf den Tarif beider Konten (F1): zwei KLEINE Anfragen (Kettenmodell, max_tokens 1, Schlüssel nur im Kopf, mit Zeitgrenze) — insgesamt 4 POST, nicht mehr', [kleine.length, kleine.every(x => x.url === 'https://api.groq.com/openai/v1/chat/completions' && x.modell === mT.GROQ_MODELLE[0].model && x.max === 1 && x.auth && x.mitSignal), posts.length], [2, true, 4]);
  pruefe('CLI: zwei Gültigkeitsprüfungen (GET genau auf GUELTIG_URL, ohne Body, mit Zeitgrenze)', [gets.length, gets.every(x => x.url === 'https://api.groq.com/openai/v1/models' && x.auth && x.mitSignal && x.modell === null)], [2, true]);
  const kC = karteLesen(cliEnv.GROQ_ORG_DATEI);
  pruefe('CLI: Karte gefüllt (beide Konten, beide Gültigkeitsprüfungen), kein Schlüssel in Datei und Ausgabe', [Object.values(kC.orgs).sort(), Object.keys(kC.gecheckt).length, /gsk_/.test(lies(cliEnv.GROQ_ORG_DATEI) + c1.stdout + c1.stderr)], [['org_01q7r9s1t3u5v7w9x1y3z5a7b9', 'org_01r8s0t2u4v6w8x0y2z4a6b8c0'], 2, false]);
  const c2 = cli({}, '--zeile', '--probe-fehlende');
  pruefe('CLI: zweiter Lauf danach fragt nichts mehr (Konten bekannt, Gültigkeit heute geprüft) und zeigt dieselbe Zeile', [c2.status, lesen().length, c2.stdout.trim() === c1.stdout.trim()], [0, 6, true]);
  // Tarif Ende-zu-Ende (Routine-Runde 06.12.2026): Beobachtungsdatei (GROQ_KONTINGENT_DATEI) → Zeile; Sofortmessung --tarif-messen mit Attrappen-Kopfzeilen (Konto 1: 500000, Konto 3: 1000)
  const kontD = cliEnv.GROQ_KONTINGENT_DATEI, jetztC = Date.now();
  const tarifVorAufseher = cli({}, '--zeile');    // die Messdatei aus dem Aufseher-Lauf (c1) trägt den Tarif schon: --zeile allein liest sie, ohne Netz
  pruefe('CLI Tarif: die Tarif-Messdatei des Aufseher-Laufs (c1) zeigt den Tarif auch bei einem späteren --zeile ohne Beobachtungsdatei — ohne Netz', [tarifVorAufseher.status, tarifVorAufseher.stdout.includes("Tarif: Platz 1 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag)"), lesen().length], [0, true, 6]);
  fs.rmSync(cliEnv.GROQ_TARIF_DATEI, { force: true });
  const cT0 = cli({}, '--zeile');
  pruefe('CLI Tarif: ohne Beobachtungs- und ohne Messdatei «Tarif unbekannt» je Konto, Exit 0, eine Zeile, ohne Netz', [cT0.status, cT0.stdout.trim().split('\n').length, cT0.stdout.includes('Tarif: Platz 1 Tarif unbekannt (keine Beobachtung < 48 h) | Platz 3 Tarif unbekannt (keine Beobachtung < 48 h)'), lesen().length], [0, 1, true, 6]);
  fs.writeFileSync(kontD, JSON.stringify({ 'm|org:org_01q7r9s1t3u5v7w9x1y3z5a7b9': { rest: 499000, lim: 500000, t: jetztC - 60e3 }, 'm|org:org_01r8s0t2u4v6w8x0y2z4a6b8c0': { rest: 990, lim: 1000, t: jetztC - 60e3 } }));
  const cT1 = cli({}, '--zeile');
  pruefe('CLI Tarif: die Datei aus GROQ_KONTINGENT_DATEI wird gelesen — Konto 1 Developer, Konto 3 Gratis, der Hinweis wechselt auf «Konten ohne bezahlten Tarif»', [cT1.status, cT1.stdout.includes("Tarif: Platz 1 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag)"), cT1.stdout.includes('Konten ohne bezahlten Tarif: Betreiber-Entscheid')], [0, true, true]);
  const karteVor = lies(cliEnv.GROQ_ORG_DATEI), nVor = lesen().length, cT2 = cli({}, '--tarif-messen'), logT = lesen().slice(nVor);
  pruefe('CLI --tarif-messen: Zeile mit beiden Konten, genau zwei Anfragen (POST, max_tokens 1, Kettenmodell, klein, mit Zeitgrenze, Schlüssel nur im Kopf), Exit 0', [cT2.status, cT2.stdout.trim(), logT.length, logT.every(x => x.method === 'POST' && x.max === 1 && !x.gross && x.auth && x.mitSignal && x.modell === mT.GROQ_MODELLE[0].model)], [0, "GROQ-TARIF (gemessen): Platz 1 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag)", 2, true]);
  const nVor2 = lesen().length; cli({ GROQ_TARIF_MODELL: 'x/tarif-modell' }, '--tarif-messen');
  pruefe('CLI --tarif-messen: GROQ_TARIF_MODELL überschreibt das Kettenmodell', lesen().slice(nVor2).map(x => x.modell), ['x/tarif-modell', 'x/tarif-modell']);
  const tdat = () => JSON.parse(lies(cliEnv.GROQ_TARIF_DATEI) || '{}');
  pruefe('CLI --tarif-messen: schreibt weder Karte noch Beobachtungsdatei (nur Lesen der Kopfzeile); die Messung landet in der Tarif-Datei (beide Konten, nur Organisation/Limit/Zeit)', [lies(kontD).includes('x/tarif-modell'), Object.keys(JSON.parse(lies(kontD))).length, karteVor.length > 0 && lies(cliEnv.GROQ_ORG_DATEI) === karteVor, Object.keys(tdat()).sort(), Object.values(tdat()).map(v => v.lim), /gsk_|Platz/.test(lies(cliEnv.GROQ_TARIF_DATEI))], [false, 2, true, ['org_01q7r9s1t3u5v7w9x1y3z5a7b9', 'org_01r8s0t2u4v6w8x0y2z4a6b8c0'], [500000, 1000], false]);
  // Gegenlesung F1/T4 + G2: der Aufseher-Aufruf misst Konten ohne frischen Tarif selbst — höchstens einmal je 24 h — und zeigt den Tarif mit; auch ohne Flags und hinter anderen Flags
  fs.rmSync(cliEnv.GROQ_TARIF_DATEI, { force: true });
  fs.writeFileSync(kontD, JSON.stringify({ ['m|org:org_01q7r9s1t3u5v7w9x1y3z5a7b9']: { rest: 499000, lim: 500000, t: jetztC - 60e3 } }));      // nur Konto 1 frisch beobachtet, Konto 3 nie
  const nVor3 = lesen().length, cF1 = cli({}, '--zeile', '--probe-fehlende'), logF1 = lesen().slice(nVor3);
  pruefe('CLI Aufseher (--zeile --probe-fehlende, Beobachtungsdatei vorhanden): Konto 3 ohne frischen Tarif wird gemessen — genau EINE kleine Anfrage, die Zeile zeigt «Platz 3 Gratis», die Tarif-Datei kennt nur Konto 3', [cF1.status, logF1.length, logF1.every(x => x.method === 'POST' && x.max === 1 && !x.gross && x.auth && x.mitSignal), cF1.stdout.includes("Tarif: Platz 1 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag)"), Object.keys(tdat())], [0, 1, true, true, ['org_01r8s0t2u4v6w8x0y2z4a6b8c0']]);
  const nVor4 = lesen().length, cF2 = cli({}, '--zeile', '--probe-fehlende');
  pruefe('CLI Aufseher: der zweite Lauf misst nichts mehr (Messung frisch) und zeigt denselben Tarif', [cF2.status, lesen().length - nVor4, cF2.stdout.trim() === cF1.stdout.trim()], [0, 0, true]);
  const cF3 = cli({}), cF4 = cli({}, '--alle', '--tarif-messen');
  pruefe('CLI: ohne Flags dieselbe Zeile mit Tarif; --tarif-messen wirkt auch hinter anderen Flags', [cF3.stdout.includes("Tarif: Platz 1 Developer ✓ (500'000/Tag) | Platz 3 Gratis (1'000/Tag)"), cF4.stdout.startsWith('GROQ-TARIF (gemessen):')], [true, true]);
  // Pfad der Tarif-Datei: GROQ_TARIF_DATEI gewinnt, sonst GROQ_TMP_DIR (so schreiben Selbsttest und Mutationsprobe nie in die echte /tmp-Datei), sonst /tmp — Kindprozess, es wird nur der Pfad gedruckt
  const tdBlick = (e) => spawnSync(process.execPath, ['--input-type=module', '-e', `import { TARIF_DATEI } from ${JSON.stringify(pathToFileURL(selbst).href)}; console.log(TARIF_DATEI);`], { env: { PATH: process.env.PATH, ...e }, encoding: 'utf8', timeout: 20000 }).stdout.trim();
  pruefe('Tarif-Datei: GROQ_TARIF_DATEI gewinnt, sonst GROQ_TMP_DIR + /groq_tarif.json, sonst /tmp/groq_tarif.json (es wird nichts geschrieben)', [tdBlick({ GROQ_TARIF_DATEI: '/wegwerf/a/b.json', GROQ_TMP_DIR: '/wegwerf/c' }), tdBlick({ GROQ_TMP_DIR: '/wegwerf/c' }), tdBlick({})], ['/wegwerf/a/b.json', '/wegwerf/c/groq_tarif.json', '/tmp/groq_tarif.json']);
  fs.rmSync(flog, { force: true }); fs.rmSync(cliEnv.GROQ_ORG_DATEI, { force: true });
  const c3 = cli({ GROQ_PROBE_MODELL: 'openai/gpt-oss-20b' }, '--zeile', '--probe-fehlende');
  pruefe('CLI: Probe-Modell in der Kette → keine Konto-Probe (kein POST), Zeile warnt, Exit 0', [c3.status, lesen().filter(x => x.method === 'POST').length, c3.stdout.startsWith('⚠️ GROQ-SCHLÜSSEL:'), c3.stdout.includes('liegt in der Kette')], [0, 0, true, true]);
  const link = path.join(cliDir, 'repo_link'); fs.symlinkSync(path.dirname(selbst), link);
  const cp = spawnSync(process.execPath, [path.join(link, path.basename(selbst)), '--ping'], { encoding: 'utf8', timeout: 20000 });
  pruefe('CLI über Symlink-Pfad (Hetzner: Repo = Symlink): läuft wirklich — Exit 0 UND Ausgabe «GROQ-STATUS-PING»', [cp.status, cp.stdout.trim()], [0, 'GROQ-STATUS-PING']);
  fs.rmSync(cliDir, { recursive: true, force: true });

  console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `SELBSTTEST OK (groq_schluessel_status, ${n} Prüfungen)`);
  return fehler ? 1 : 0;
}

// ── Mutationsprobe (Skill messgeraet-zuerst): jede Schutzbedingung einzeln ausbauen, der Selbsttest der Kopie muss rot werden ────────────────────────────────────────────────────────────────────
const MUTATIONEN = [
  ['401 gilt in der Gültigkeitsprüfung nicht als ungültig', 'if (status === 401) return { ungueltig: true };', ''],
  ['gesperrte Organisation (400) in der Konto-Probe nicht erkannt', "if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { org: null, ungueltig: true, gesperrt: true, fehler: null };", ''],
  ['gesperrte Organisation (400) in der Gültigkeitsprüfung nicht erkannt', "if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { ungueltig: true, gesperrt: true };", ''],
  ['lokaler Header-Fehler nicht erkannt', 'export function headerFehler(e) { return e instanceof TypeError &&', 'export function headerFehler(e) { return false &&'],
  ['ByteString-Fehler (Node 22, Nicht-Latin1) nicht erkannt', '|Headers\\.(append|set)|ByteString/i', '|Headers\\.(append|set)/i'],
  ['Als ungültig Markierte werden nicht stündlich neu geprüft', 'return alter >= (e.kennung in karte.ungueltig ? GUELTIG_UNGUELTIG_SEK : GUELTIG_TAG_SEK);', 'return alter >= GUELTIG_TAG_SEK;'],
  ['tägliche Prüfung wird nie fällig', 'const GUELTIG_TAG_SEK = 86400, GUELTIG_UNGUELTIG_SEK = 3600;', 'const GUELTIG_TAG_SEK = 86400 * 3650, GUELTIG_UNGUELTIG_SEK = 3600;'],
  ['wieder gültiger Schlüssel wird nicht geheilt', 'if (r.gueltig) aenderung.gueltig.push(k); else if (r.ungueltig) aenderung.ungueltig[k] = jetzt;', 'if (r.ungueltig) aenderung.ungueltig[k] = jetzt;'],
  ['Zeitgrenze der Gültigkeitsprüfung fehlt', 'if (berichte.length && Date.now() > ende) break;', ''],
  ['Zeitgrenze der Gültigkeitsprüfung lässt keinen Schlüssel zu', 'if (berichte.length && Date.now() > ende) break;', 'if (Date.now() > ende) break;'],
  ['«keine Aussage» wird einen Tag lang nicht erneut gefragt', 'aenderung.gecheckt[k] = (r.gueltig || r.ungueltig) ? jetzt : jetzt - (GUELTIG_TAG_SEK - GUELTIG_UNGUELTIG_SEK) * 1000;', 'aenderung.gecheckt[k] = jetzt;'],
  ['Reserve-Hinweis fehlt in der Zeile', 'if (reserveLeer) teile.push(', 'if (false) teile.push('],
  ['ungültiger Schlüssel bekommt kein ⚠️', 'const warnen = p.ungueltig.length || reserveLeer || p.ohneErgebnis?.length || probeInKette;', 'const warnen = reserveLeer || p.ohneErgebnis?.length || probeInKette;'],
  ['Reserve-Platz ohne Schlüssel ohne ⚠️', 'const warnen = p.ungueltig.length || reserveLeer || p.ohneErgebnis?.length || probeInKette;', 'const warnen = p.ungueltig.length || p.ohneErgebnis?.length || probeInKette;'],
  // ── Gegenlesung 06.12.2026 (Werkzeug und Tests, Verbraucher) ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
  ['tote Konto-Probe bekommt kein ⚠️', 'const warnen = p.ungueltig.length || reserveLeer || p.ohneErgebnis?.length || probeInKette;', 'const warnen = p.ungueltig.length || reserveLeer || probeInKette;'],
  ['Probe-Modell in der Kette bekommt kein ⚠️', 'const warnen = p.ungueltig.length || reserveLeer || p.ohneErgebnis?.length || probeInKette;', 'const warnen = p.ungueltig.length || reserveLeer || p.ohneErgebnis?.length;'],
  ['tote Konto-Probe fehlt in der Zeile', 'if (p.ohneErgebnis?.length) teile.push(', 'if (false) teile.push('],
  ['Probe-Modell in der Kette fehlt in der Zeile', 'if (probeInKette) teile.push(', 'if (false) teile.push('],
  ['Fehlerschwelle 1 statt 3', 'export const FEHLER_AB = 3;', 'export const FEHLER_AB = 1;'],
  ['Plan kennt das Fehlergedächtnis nicht', 'fehler: karte.fehler?.[kennung] || null };', 'fehler: null };'],
  ['403 in der Konto-Probe gilt als ungültig', "if (status === 401) return { org: null, ungueltig: true, fehler: null };", "if (status === 401 || status === 403) return { org: null, ungueltig: true, fehler: null };"],
  ['Schlüsselform wird in der Konto-Probe nicht geprüft', 'if (!schluesselFormatOk(key)) return { org: null, ungueltig: true, lokal: true, fehler: null };', ''],
  ['Schlüsselform wird in der Gültigkeitsprüfung nicht geprüft', 'if (!schluesselFormatOk(key)) return { ungueltig: true, lokal: true };', ''],
  ['Schlüsselform lässt Nicht-ASCII zu', "export const schluesselFormatOk = (key) => /^[\\x21-\\x7e]+$/.test(String(key ?? ''));", "export const schluesselFormatOk = (key) => /^[\\x21-\\xff]+$/.test(String(key ?? ''));"],
  ['Zeitgrenze je Anfrage fehlt (Konto-Probe)', "method: 'POST', signal: AbortSignal.timeout(timeoutMs),", "method: 'POST',"],
  ['Zeitgrenze je Anfrage fehlt (Gültigkeit)', "method: 'GET', signal: AbortSignal.timeout(timeoutMs),", "method: 'GET',"],
  ['Zeitgrenze der Konto-Probe fehlt', 'if (berichte.length > 0 && Date.now() > ende) break;', ''],
  ['Zeitgrenze der Konto-Probe lässt keine Probe zu', 'if (berichte.length > 0 && Date.now() > ende) break;', 'if (Date.now() > ende) break;'],
  ['Karte wird nach jeder Probe NICHT geschrieben', 'karteMischen(kartenDatei, aenderung);\n    const bericht', 'const bericht'],
  ['nicht beschreibbare Karte stoppt die Proben nicht', 'if (karteLesen(kartenDatei).geprueft[k] !== aenderung.geprueft[k]) { bericht.kartenFehler = true; break; }', ''],
  ['angenommene Probe zählt als Fehlversuch', 'else if (r.fehler && !r.angenommen) aenderung.fehler[k]', 'else if (r.fehler) aenderung.fehler[k]'],
  ['Fehlerzähler zählt nicht hoch', "n: (karteLesen(kartenDatei).fehler?.[k]?.n || 0) + 1,", "n: 1,"],
  ['Erfolg streicht das Fehlergedächtnis nicht', 'aenderung.gueltig.push(k); aenderung.fehlerWeg.push(k); }', 'aenderung.gueltig.push(k); }'],
  ['jede Probe setzt «geprueft» 23 h voraus', 'aenderung.geprueft[k] = r.angenommen ? jetzt + 23 * 3600e3 : jetzt;', 'aenderung.geprueft[k] = jetzt + 23 * 3600e3;'],
  ['Probe-Modell liegt in der Kette', "export const PROBE_MODELL = (process.env.GROQ_PROBE_MODELL || 'openai/gpt-oss-safeguard-20b').trim();", "export const PROBE_MODELL = (process.env.GROQ_PROBE_MODELL || 'openai/gpt-oss-20b').trim();"],
  ['Probe-Modell in der Kette wird nicht erkannt', "[...m.GROQ_MODELLE.map(x => x.model), m.RESERVE_MODELL].includes(PROBE_MODELL);", "[...m.GROQ_MODELLE.map(x => x.model), m.RESERVE_MODELL].includes('nie-' + PROBE_MODELL);"],
  ['Befehlszeile: --probe-fehlende wird ignoriert', "const wollProbe = argv.includes('--probe') || argv.includes('--probe-fehlende');", "const wollProbe = argv.includes('--probe');"],
  ['Befehlszeile: Gültigkeitsprüfung wird nicht ausgeführt', 'const g = await gueltigkeitPruefen(env, faellig, globalThis.fetch, Date.now(), PROBE_ZEIT_MS, ende);', 'const g = [];'],
  ['Befehlszeile: Konto-Probe bei Probe-Modell in der Kette läuft trotzdem', 'const welche = env.probeInKette ? [] : zuFragen(', 'const welche = zuFragen('],
  ['Gültigkeits-Adresse zeigt auf die Chat-Schnittstelle', "export const GUELTIG_URL = 'https://api.groq.com/openai/v1/models';", "export const GUELTIG_URL = 'https://api.groq.com/openai/v1/chat/completions';"],
  ['Hauptprüfung ohne realpath (Symlink-Aufruf läuft nicht)', 'pathToFileURL(realpathSync(process.argv[1])).href', 'pathToFileURL(process.argv[1]).href'],
  // ── Tarif aus den Kopfzeilen (Routine-Runde 06.12.2026) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
  ['Tarif: Schwelle «bezahlt» zu niedrig (Gratis gälte als Developer)', 'export const TARIF_BEZAHLT_AB = 100000;', 'export const TARIF_BEZAHLT_AB = 1;'],
  ['Tarif: Schwelle «bezahlt» unerreichbar (Developer nie erkannt)', 'export const TARIF_BEZAHLT_AB = 100000;', 'export const TARIF_BEZAHLT_AB = 1e12;'],
  ['Tarif: Grenzwert selbst gilt nicht als bezahlt (Beobachtung)', 'aus.set(org, { lim, t, bezahlt: lim >= TARIF_BEZAHLT_AB });', 'aus.set(org, { lim, t, bezahlt: lim > TARIF_BEZAHLT_AB });'],
  ['Tarif: Grenzwert selbst gilt nicht als bezahlt (Sofortmessung)', 'b.bezahlt = lim >= TARIF_BEZAHLT_AB;', 'b.bezahlt = lim > TARIF_BEZAHLT_AB;'],
  ['Tarif: Beobachtung älter als 48 h zählt', '|| jetzt - t > TARIF_ALTER_H * 3600e3) return;', ') return;'],
  ['Tarif: Beobachtung aus der Zukunft zählt', '|| t > jetzt + 60e3 ', ''],
  ['Tarif: Vorgabe-Namen (g0) zählen als Konto', '/\\|org:(org_[A-Za-z0-9]+)$/.exec(k)', '/\\|org:([A-Za-z0-9_]+)$/.exec(k)'],
  ['Tarif: der ERSTE statt der jüngste Eintrag gilt', 'if (!alt || t > alt.t) aus.set(', 'if (!alt) aus.set('],
  ['Tarif: der HÖCHSTE statt der jüngste Eintrag gilt', 'if (!alt || t > alt.t) aus.set(', 'if (!alt || lim > alt.lim) aus.set('],
  ['Tarif: der ÄLTESTE statt der jüngste Eintrag gilt', 'if (!alt || t > alt.t) aus.set(', 'if (!alt || t < alt.t) aus.set('],
  ['Tarif: fehlt in der Zeile', 'if (tarife && k) teile.push(tarifTeil(p, tarife));', ''],
  ['Tarif: erscheint auch ohne bekanntes Konto', 'if (tarife && k) teile.push(', 'if (tarife) teile.push('],
  ['Tarif: AUP-Hinweis bleibt, wenn alle Konten bezahlt sind', 'else if (bezahlt < k) teile.push(', 'else teile.push('],
  ['Tarif: AUP-Hinweis fehlt bei gemischtem Tarif', 'else if (bezahlt < k) teile.push(', 'else if (false) teile.push('],
  ['Tarif: Empfehlung «Developer» fehlt, wenn kein Konto bezahlt ist', "if (bezahlt === 0) teile.push('mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»');", 'if (bezahlt === 0) { }'],
  ['Tarif: Konto-Zuordnung (kontoOrgs) vertauscht', 'kontoOrgs: [...konten.keys()],', 'kontoOrgs: [...konten.keys()].reverse(),'],
  ['Tarif: Zahlen ohne Tausendertrennung', '.replace(/\\B(?=(\\d{3})+(?!\\d))/g, "\'")', ''],
  ['Tarif: Befehlszeile liest die Beobachtungsdatei nicht', 'tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), kontingentLesen(env.tarifDatei))', 'tarifeAus({}, Date.now(), kontingentLesen(env.tarifDatei))'],
  ['Tarif: Befehlszeile ignoriert GROQ_KONTINGENT_DATEI', 'kontingentDatei: m.KONTINGENT_DATEI,', "kontingentDatei: '/tmp/groq_kontingent_nie_vorhanden.json',"],
  ['Sofortmessung: GROQ_TARIF_MODELL wird ignoriert', "tarifModell: (process.env.GROQ_TARIF_MODELL || m.GROQ_MODELLE[0].model).trim()", 'tarifModell: m.GROQ_MODELLE[0].model'],
  ['Sofortmessung: Anfrage ohne max_tokens 1', "content: 'ok' }], max_tokens: 1, temperature: 0 })", "content: 'ok' }], max_tokens: 100, temperature: 0 })"],
  ['Sofortmessung: Zeitgrenze fehlt', "temperature: 0 }), signal: AbortSignal.timeout(timeoutMs) });\n      const lim", 'temperature: 0 }) });\n      const lim'],
  ['Sofortmessung: liest die falsche Kopfzeile', "Number(r.headers?.get?.('x-ratelimit-limit-requests'))", "Number(r.headers?.get?.('x-ratelimit-remaining-requests'))"],
  ['Sofortmessung: unbrauchbarer Schlüssel wird nicht übersprungen', 'pl.includes(x.platz) && schluesselFormatOk(x.key))', 'pl.includes(x.platz))'],
  ['Sofortmessung: Messung ohne Wert wird als Gratis ausgegeben', 'kontoTarifText(b.plaetze, b.lim ? b : null,', 'kontoTarifText(b.plaetze, b,'],
  ['Sofortmessung: Fehlergrund fehlt in der Zeile', '`keine Messung (${b.fehler})`', "'keine Messung'"],
  ['Sofortmessung: Befehl --tarif-messen fehlt', "if (argv.includes('--tarif-messen')) {", "if (false) {"],
  // ── Gegenlesung F1/G1/G2/G7 (Tarif-Messdatei, Fälligkeit, Aufseher-Messung) ─────────────────────────────────────────────────────────────────────────────────────────────────
  ["Tarif: Befehlszeile liest die Messdatei nicht", "tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), kontingentLesen(env.tarifDatei))", "tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), {})"],
  ["Tarif: Befehlszeile zeigt mit --probe-fehlende keinen Tarif (R01)", "tarife: tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), kontingentLesen(env.tarifDatei))", "tarife: wollProbe ? null : tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), kontingentLesen(env.tarifDatei))"],
  ["Befehlszeile: ohne Flags keine Zeile (G04)", "if (argv.includes('--zeile') || !wollProbe) {", "if (argv.includes('--zeile')) {"],
  ["Tarif: Messdatei wird nicht gelesen", "Object.entries(messungen || {})", "Object.entries({})"],
  ["Tarif: Messdatei akzeptiert Vorgabe-Namen als Konto", "if (/^org_[A-Za-z0-9]+$/.test(org)) nehmen(org, v);", "nehmen(org, v);"],
  ["Tarif: Messdatei-Kennung nur Grossbuchstaben (echte IDs sind klein geschrieben)", "/^org_[A-Za-z0-9]+$/.test(org)", "/^org_[A-Z0-9]+$/.test(org)"],
  ["Tarif: Eintrag ohne Limit (0/Text) zählt", "if (!(lim > 0) || !Number.isFinite(t)", "if (!Number.isFinite(t)"],
  ["Tarif: Beobachtungs-Kennung nur Grossbuchstaben/Ziffern (G1)", "/\\|org:(org_[A-Za-z0-9]+)$/.exec(k)", "/\\|org:(org_[A-Z0-9]+)$/.exec(k)"],
  ["Tarif: Beobachtungs-Kennung höchstens 12 Zeichen (G1: echte IDs haben 26)", "/\\|org:(org_[A-Za-z0-9]+)$/.exec(k)", "/\\|org:(org_[A-Za-z0-9]{1,12})$/.exec(k)"],
  ["Tarif: Beobachtungs-Schlüssel nicht am Ende verankert (G1)", "/\\|org:(org_[A-Za-z0-9]+)$/.exec(k)", "/\\|org:(org_[A-Za-z0-9]+)/.exec(k)"],
  ["Tarif: Beobachtungs-Schlüssel ohne «|» wird akzeptiert (G1)", "/\\|org:(org_[A-Za-z0-9]+)$/.exec(k)", "/org:(org_[A-Za-z0-9]+)$/.exec(k)"],
  ["Tarif fällig: nie (der Aufseher misst nie)", "return plan.kontoOrgs.filter(o => {", "return [].filter(o => {"],
  ["Tarif fällig: die Pause nach einem Fehlversuch wird ignoriert", "return !(Number.isFinite(v) && jetzt - v < TARIF_PAUSE_SEK * 1000);", "return true;"],
  ["Tarif fällig: Pause nur 1 s statt 1 h", "export const TARIF_PAUSE_SEK = 3600;", "export const TARIF_PAUSE_SEK = 1;"],
  ["Tarif fällig: «frisch» gilt 10× länger (240 h)", "if (e && jetzt - e.t < TARIF_FRISCH_H * 3600e3) return false;", "if (e && jetzt - e.t < TARIF_FRISCH_H * 10 * 3600e3) return false;"],
  ["Tarif fällig: nie «frisch» (misst bei jedem Lauf)", "if (e && jetzt - e.t < TARIF_FRISCH_H * 3600e3) return false;", "if (false) return false;"],
  ["Tarif speichern: schreibt nichts", "writeFileSync(tmp, JSON.stringify(neu)); renameSync(tmp, datei);", "/* nichts */"],
  ["Tarif speichern: mischt nicht mit dem Bestand", "const alt = kontingentLesen(datei), neu = { ...alt };", "const alt = kontingentLesen(datei), neu = {};"],
  ["Tarif speichern: ein Fehlversuch löscht den früheren Erfolg", "else neu[b.org] = { ...(alt[b.org] || {}), versucht: jetzt };", "else neu[b.org] = { versucht: jetzt };"],
  ["Tarif speichern: ein Fehlversuch merkt sich nicht «versucht»", "else neu[b.org] = { ...(alt[b.org] || {}), versucht: jetzt };", "else neu[b.org] = { ...(alt[b.org] || {}) };"],
  ["Tarif speichern: Erfolg ohne Zeitstempel", "if (b.lim > 0) neu[b.org] = { lim: b.lim, t: jetzt };", "if (b.lim > 0) neu[b.org] = { lim: b.lim };"],
  ["Tarif speichern: Erfolg legt Plätze und Fehlertext mit ab", "if (b.lim > 0) neu[b.org] = { lim: b.lim, t: jetzt };", "if (b.lim > 0) neu[b.org] = { lim: b.lim, t: jetzt, plaetze: b.plaetze, fehler: b.fehler };"],
  ["Tarif speichern: Bericht ohne Organisation wird als Eintrag geschrieben", "if (!b.org) continue;", ""],
  ["Tarif speichern: Schreibfehler gilt als Erfolg", "} catch { return false; }", "} catch { return true; }"],
  ["Sofortmessung: Konten-Filter «nur» wird ignoriert", "if (nur && !nur.includes(plan.kontoOrgs[i])) continue;", ""],
  ["Sofortmessung: --tarif-messen speichert nicht in die Tarif-Datei", "const gespeichert = tarifSpeichern(env.tarifDatei, berichte);", "const gespeichert = true;"],
  ["Sofortmessung: --tarif-messen schreibt die Karte (G7)", "const karteT = karteLesen(env.kartenDatei);", "const karteT = karteLesen(env.kartenDatei); karteMischen(env.kartenDatei, { orgs: {}, ungueltig: {}, gueltig: [], geprueft: { abcdef: 1 }, fehler: {}, fehlerWeg: [] });"],
  ["Sofortmessung: --tarif-messen nur als erstes Argument (R04)", "if (argv.includes('--tarif-messen')) {", "if (argv[0] === '--tarif-messen') {"],
  ["Aufseher: misst den Tarif nie", "if (tarifDran.length && Date.now() < ende) {", "if (false) {"],
  ["Aufseher: Messung wird nicht gespeichert", "tarifSpeichern(env.tarifDatei, bt);", ""],
  ["Aufseher: Fälligkeit wird ignoriert (misst jeden Lauf alle Konten)", "const tarifDran = tarifFaellig(planT, tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), messungen), messungen);", "const tarifDran = planT.kontoOrgs;"],
  ["Aufseher: misst alle Konten statt nur der fälligen", "modell: env.tarifModell, nur: tarifDran }", "modell: env.tarifModell }"],
  ["Aufseher: Beobachtungsdatei zählt bei der Fälligkeit nicht", "const tarifDran = tarifFaellig(planT, tarifeAus(kontingentLesen(env.kontingentDatei), Date.now(), messungen), messungen);", "const tarifDran = tarifFaellig(planT, tarifeAus({}, Date.now(), messungen), messungen);"],
  ["Tarif-Datei: GROQ_TARIF_DATEI wird ignoriert", "process.env.GROQ_TARIF_DATEI || (process.env.GROQ_TMP_DIR || '/tmp') + '/groq_tarif.json'", "(process.env.GROQ_TMP_DIR || '/tmp') + '/groq_tarif.json'"],
  ["Tarif-Datei: GROQ_TMP_DIR wird ignoriert", "(process.env.GROQ_TMP_DIR || '/tmp') + '/groq_tarif.json'", "'/tmp/groq_tarif.json'"],
];
async function mutationen() {
  const fs = await import('node:fs'), os = await import('node:os'), path = await import('node:path'), { spawnSync } = await import('node:child_process'), { fileURLToPath } = await import('node:url');
  const hier = path.dirname(fileURLToPath(import.meta.url)), gesamt = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8');
  const nur = (process.argv.find(a => a.startsWith('--nur=')) || '').slice(6);
  // Nur der Code VOR dieser Probe wird verändert — die Ersetzungsstellen stehen sonst ein zweites Mal in der Liste oben, und ein Treffer dort täuschte «genau einmal» vor.
  const ende = gesamt.indexOf('// ── Mutationsprobe'), quelle = gesamt.slice(0, ende), rest = gesamt.slice(ende);
  let erkannt = 0, ungueltig = 0, soll = 0;
  for (const [name, von, nach] of MUTATIONEN) {
    if (nur && !name.includes(nur)) continue;
    soll++;
    const treffer = quelle.split(von).length - 1;
    if (treffer !== 1) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'status_mut_'));
    // Die Kopie braucht ihre Nachbarn (groq_text.mjs, lib/, …) — die Befehlszeilen-Prüfungen des Selbsttests starten Kindprozesse aus dem Ordner der Kopie.
    for (const f of fs.readdirSync(hier)) if (f !== 'groq_schluessel_status.mjs') { try { fs.symlinkSync(path.join(hier, f), path.join(dir, f)); } catch { /* Doppelgänger ignorieren */ } }
    const kopie = path.join(dir, 'groq_schluessel_status.mjs');
    fs.writeFileSync(kopie, quelle.replace(von, nach) + rest);
    // Eine Mutante, die nicht einmal kompiliert, wäre «rot» ohne etwas bewiesen zu haben: gilt als kaputte Probe, nicht als erkannt.
    if (spawnSync(process.execPath, ['--check', kopie], { encoding: 'utf8' }).status !== 0) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: kompiliert nicht`); fs.rmSync(dir, { recursive: true, force: true }); continue; }
    const r = spawnSync(process.execPath, [kopie, '--selbsttest'], { encoding: 'utf8', timeout: 120000 });
    // rot (Exit 1 mit Prüfungs-Meldung) ODER hängt (Zeitüberschreitung) = die Probe hat die Mutante bemerkt
    if (r.status !== 0) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);      // rot, Absturz oder Zeitüberschreitung = bemerkt (kaputte Mutanten sind oben per --check ausgeschlossen)
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${soll} erkannt` + (ungueltig ? `, ${ungueltig} ungültig` : ''));
  return erkannt === soll && !ungueltig ? 0 : 1;
}

if (process.argv[1] && import.meta.url === hauptDatei()) {
  const argv = process.argv.slice(2);
  if (argv.includes('--mutationen')) mutationen().then(c => process.exit(c));
  else if (argv.includes('--selbsttest')) selbsttest().then(c => process.exit(c));
  else main(argv).then(() => process.exit(0), (e) => { console.log('GROQ-SCHLÜSSEL: unklar (' + String(e?.message || e).slice(0, 80) + ')'); process.exit(0); });
}
