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
//   node automation/groq_schluessel_status.mjs --selbsttest                 Gegenprobe (Exit 0 = alles grün)
//   node automation/groq_schluessel_status.mjs --mutationen                 jede Schutzbedingung einzeln ausgebaut (Kopie in /tmp): der Selbsttest MUSS jedes Mal rot werden
import { pathToFileURL } from 'node:url';
import { karteLesen, karteMischen, orgAusText } from './lib/groq_org_karte.mjs';

export const PROBE_MODELL = (process.env.GROQ_PROBE_MODELL || 'openai/gpt-oss-safeguard-20b').trim();
const PROBE_PAUSE_SEK = 3600;      // ein Schlüssel ohne Ergebnis wird höchstens stündlich neu gefragt (--probe-fehlende)
const ZU_GROSS = 'wort '.repeat(14000);   // ≈ 20'000 Token — über dem Minutenlimit jedes Modells der Gratis-Stufe, aber unter dem Dateigrössen-Limit der Schnittstelle

// ── reine Funktionen (ohne Umgebung und Netz; der Selbsttest läuft nur auf diesen) ─────────────────────────────────────────────────────────────────────────────────────────────
// plaetze: [{ platz, key }] · karte: karteLesen() · kennungVon(key) · gruppeVon(key) → Vorgabe-Gruppe oder null · gibt den Plan der Konten zurück
export function planBauen(plaetze, karte, kennungVon, gruppeVon = () => null, jetzt = Date.now()) {
  const eintraege = plaetze.map(({ platz, key }) => {
    const kennung = kennungVon(key);
    // «nichtAnwendbar»: die Probe wurde angenommen statt abgelehnt (Limit höher als die Probe — typisch ein bezahlter Tarif); geprueft liegt dann bewusst ~24 h in der Zukunft (keine stündliche Probe auf Kosten)
    return { platz, kennung, org: karte.orgs[kennung] || null, ungueltig: kennung in karte.ungueltig, gruppe: gruppeVon(key), nichtAnwendbar: (karte.geprueft[kennung] || 0) > jetzt };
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
  return { eintraege, konten: [...konten.values()], ungeprueft: eintraege.filter(e => !e.org && !e.ungueltig && !e.nichtAnwendbar).map(e => e.platz), ungueltig: eintraege.filter(e => e.ungueltig).map(e => e.platz),
    nichtAnwendbar: eintraege.filter(e => !e.org && !e.ungueltig && e.nichtAnwendbar).map(e => e.platz), widerlegt };
}

export function zeileAus(p, { reserveLeer = false, reserveNr = '' } = {}) {
  if (!p.eintraege.length) return 'GROQ-SCHLÜSSEL: keiner gesetzt — die Textkette beginnt bei Gemini gratis/DeepSeek/Kimi';
  const n = p.eintraege.length, k = p.konten.length;
  let t = `${n} Schlüssel = ${k} ${k === 1 ? 'Konto' : 'Konten'}`;
  if (k) t += ` (Plätze ${p.konten.map(pl => pl.join(',')).join(' | ')})`;
  if (p.ungeprueft.length) t += ` + Platz ${p.ungeprueft.join(',')} noch ungeprüft`;
  if (p.nichtAnwendbar.length) t += ` + Platz ${p.nichtAnwendbar.join(',')} Konto nicht lesbar (hohes Limit = bezahlter Tarif?)`;
  const teile = [t];
  if (p.ungueltig.length) teile.unshift(`Platz ${p.ungueltig.join(',')} ungültig oder gesperrt — Schlüssel prüfen/ersetzen`);
  if (p.widerlegt) teile.push('Gruppen-Vorgabe widerlegt (die Karte gilt, der Code läuft ohne Vorgabe)');
  else if (k > 1) teile.push('mehrere Konten gegen Limits verbietet die Groq-AUP — sauber: Tarif «Developer»');
  // Gegenlesung K5: ein ausdrücklich gesetzter Reserve-Platz ohne Schlüssel — die Vorrang-Reserve (qwen für die Bild-Jury) entfällt dann still
  if (reserveLeer) teile.push(`Reserve-Platz${reserveNr ? ' ' + reserveNr : ''} ohne Schlüssel — qwen läuft auf allen Schlüsseln, auch dem der Social-Jury (GROQ_RESERVE_SCHLUESSEL prüfen)`);
  return (p.ungueltig.length || reserveLeer ? '⚠️ ' : '') + 'GROQ-SCHLÜSSEL: ' + teile.join(' · ');
}

// Auswertung EINER Probe-Antwort: { status, text } → { org, ungueltig, fehler }. 413/429 mit Organisation im Text = gültiger Schlüssel; 401/403 = ungültig; alles andere = keine Aussage.
const GESPERRT_RE = /organization_restricted|organization (has been|is) restricted|account (has been|is) (suspended|disabled|deactivated)/i;
export function probeAuswerten(status, text) {
  const org = orgAusText(text);
  if ((status === 413 || status === 429) && org) return { org, ungueltig: false, fehler: null };
  if (status === 401 || status === 403) return { org: null, ungueltig: true, fehler: null };
  if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { org: null, ungueltig: true, gesperrt: true, fehler: null };      // Gegenlesung SEC-1: eine gesperrte Organisation ist kein «ohne Organisation»
  if (status === 200) return { org: null, ungueltig: false, angenommen: true, fehler: 'Probe-Modell nahm die grosse Anfrage an (zählt Kontingent) — kein Ergebnis' };
  if (status === 404) return { org: null, ungueltig: false, fehler: `Probe-Modell ${PROBE_MODELL} nicht verfügbar` };
  return { org: null, ungueltig: false, fehler: `HTTP ${status} ohne Organisation` };
}

// Eine Probe gegen die Schnittstelle (fetchFn austauschbar). Wirft nie: Netzfehler werden zur «fehler»-Aussage.
export async function probe(key, fetchFn = globalThis.fetch, modell = PROBE_MODELL) {
  try {
    const r = await fetchFn('https://api.groq.com/openai/v1/chat/completions', { method: 'POST', signal: AbortSignal.timeout(20000),
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
      body: JSON.stringify({ model: modell, messages: [{ role: 'user', content: ZU_GROSS }], max_tokens: 1, temperature: 0 }) });
    let text = ''; try { text = await r.text(); } catch { /* ohne Text keine Organisation */ }
    return probeAuswerten(r.status, text);
  } catch (e) { return headerFehler(e) ? { org: null, ungueltig: true, lokal: true, fehler: null } : { org: null, ungueltig: false, fehler: 'Netz: ' + String(e?.name || e).slice(0, 40) }; }
}
// Ein Schlüssel, den fetch schon LOKAL ablehnt (Zeilenumbruch, Steuerzeichen, Nicht-Latin1 — ein Einfüge-Fehler): TypeError «… is an invalid header value» (Node 22 setzt den ganzen Kopf in die Meldung, darum wird sie
// nur ausgewertet, nie ausgegeben). Ein Netzfehler («fetch failed») ist etwas anderes.
export function headerFehler(e) { return e instanceof TypeError && /\b(invalid|illegal)\b[^]{0,40}\bheader\b|\bheader\b[^]{0,40}\b(invalid|illegal)\b|Headers\.(append|set)/i.test(String(e?.message || '')); }

// ── Gültigkeit (Gegenlesung SEC-1/K3): GET /models kostet kein Kontingent. 200 = gültig · 401 = ungültig · 400 «organization_restricted» = gesperrt · alles andere = keine Aussage (403 kommt auch von Schutzdiensten) ──────────────
export const GUELTIG_URL = 'https://api.groq.com/openai/v1/models';
const GUELTIG_TAG_SEK = 86400, GUELTIG_UNGUELTIG_SEK = 3600;
export function gueltigAuswerten(status, text = '') {
  if (status === 200) return { gueltig: true };
  if (status === 401) return { ungueltig: true };
  if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { ungueltig: true, gesperrt: true };
  return { fehler: `HTTP ${status}` };
}
export async function gueltigkeit(key, fetchFn = globalThis.fetch) {
  try {
    const r = await fetchFn(GUELTIG_URL, { method: 'GET', signal: AbortSignal.timeout(20000), headers: { Authorization: `Bearer ${key}` } });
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
export async function gueltigkeitPruefen({ plaetze, kennungVon, kartenDatei }, welche, fetchFn = globalThis.fetch, jetzt = Date.now(), maxMs = 25000) {
  const berichte = [], ende = Date.now() + maxMs;
  for (const { platz, key } of plaetze) {
    if (!welche.includes(platz)) continue;
    if (berichte.length && Date.now() > ende) break;
    const k = kennungVon(key), r = await gueltigkeit(key, fetchFn);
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

// ── Lauf (Umgebung: Schlüssel aus groq_text.mjs, Karte aus der Standarddatei) ─────────────────────────────────────────────────────────────────────────────────────────────
async function umgebung() {
  const m = await import('./groq_text.mjs');
  return { plaetze: m.schluesselPlaetze(), kennungVon: m.schluesselKennung, gruppeVon: m.vorgabeGruppe, kartenDatei: m.ORG_KARTE_DATEI, reserveLeer: m.RESERVE_LEER };
}

export async function fragenUndMerken({ plaetze, kennungVon, kartenDatei }, welche, fetchFn = globalThis.fetch) {
  const aenderung = { orgs: {}, ungueltig: {}, gueltig: [], geprueft: {} };
  const berichte = [];
  for (const { platz, key } of plaetze) {
    if (!welche.includes(platz)) continue;
    const k = kennungVon(key), r = await probe(key, fetchFn);
    aenderung.geprueft[k] = r.angenommen ? Date.now() + 23 * 3600e3 : Date.now();   // angenommene Probe (zählt Kontingent/kostet): frühestens in ~24 h wieder
    if (r.org) { aenderung.orgs[k] = r.org; aenderung.gueltig.push(k); }
    else if (r.ungueltig) aenderung.ungueltig[k] = Date.now();
    berichte.push({ platz, org: r.org ? r.org.slice(0, 8) + '…' + r.org.slice(-4) : null, ungueltig: r.ungueltig, fehler: r.fehler });
  }
  karteMischen(kartenDatei, aenderung);
  return berichte;
}

async function main(argv) {
  const env = await umgebung();
  const wollProbe = argv.includes('--probe') || argv.includes('--probe-fehlende');
  if (wollProbe) {
    const karte0 = karteLesen(env.kartenDatei);
    const plan0 = planBauen(env.plaetze, karte0, env.kennungVon, env.gruppeVon);
    const welche = zuFragen(plan0, karte0, { alle: argv.includes('--alle') });
    if (welche.length) {
      const b = await fragenUndMerken(env, welche);
      if (argv.includes('--probe')) for (const x of b) console.log(`Platz ${x.platz}: ${x.org ? 'Konto ' + x.org : x.ungueltig ? 'UNGÜLTIG' : 'unklar — ' + x.fehler}`);
    } else if (argv.includes('--probe')) console.log('nichts zu prüfen (alle Konten bekannt; --alle fragt jeden Schlüssel noch einmal)');
    // Gültigkeit aller Schlüssel (täglich; als ungültig Markierte stündlich) — auf der Karte NACH der Konto-Probe
    const karte1 = karteLesen(env.kartenDatei);
    const faellig = gueltigFaellig(planBauen(env.plaetze, karte1, env.kennungVon, env.gruppeVon), karte1, { alle: argv.includes('--alle') });
    if (faellig.length) {
      const g = await gueltigkeitPruefen(env, faellig);
      if (argv.includes('--probe')) for (const x of g) console.log(`Platz ${x.platz}: ${x.gueltig ? 'gültig' : x.ungueltig ? (x.gesperrt ? 'GESPERRT' : x.lokal ? 'UNGÜLTIG (Format: fetch lehnt den Schlüssel schon lokal ab)' : 'UNGÜLTIG') : 'keine Aussage — ' + x.fehler}`);
    }
  }
  if (argv.includes('--zeile') || !wollProbe) {
    const karte = karteLesen(env.kartenDatei);
    console.log(zeileAus(planBauen(env.plaetze, karte, env.kennungVon, env.gruppeVon), { reserveLeer: !!env.reserveLeer, reserveNr: String(process.env.GROQ_RESERVE_SCHLUESSEL || '').trim().replace(/[^0-9]/g, '').slice(0, 3) }));
  }
}

// ── Selbsttest (reine Funktionen + Probe mit Attrappen-fetch + Karte im Wegwerf-Ordner) ───────────────────────────────────────────────────────────────────────────────────────
async function selbsttest() {
  const fs = await import('node:fs'), os = await import('node:os'), path = await import('node:path');
  let n = 0, fehler = 0;
  const pruefe = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) { fehler++; console.log(`FEHLER ${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); } };
  const kv = (k) => 'id' + k;
  const G = { k1: 'g0', k2: 'g0', k3: 'g1', k4: 'g0', k5: 'g0' };
  const P5 = [1, 2, 3, 4, 5].map(i => ({ platz: i, key: 'k' + i }));
  const leer = { orgs: {}, ungueltig: {}, geprueft: {}, stand: 0 };
  const karte = (orgs, mehr = {}) => ({ ...leer, orgs, ...mehr });
  const A = 'org_AAAAAA', B = 'org_BBBBBB', C = 'org_CCCCCC';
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

  // Probe auswerten
  const org = 'Request too large for model `x` in organization `org_01abcXYZ` service tier `on_demand` on tokens per minute';
  pruefe('413 mit Organisation = gültig + Konto', probeAuswerten(413, org), { org: 'org_01abcXYZ', ungueltig: false, fehler: null });
  pruefe('429 (Tageslimit leer) mit Organisation = gültig + Konto', probeAuswerten(429, org).org, 'org_01abcXYZ');
  pruefe('401 = ungültig', probeAuswerten(401, '{"error":{"message":"Invalid API Key"}}'), { org: null, ungueltig: true, fehler: null });
  pruefe('403 = ungültig', probeAuswerten(403, '').ungueltig, true);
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
  const kk = karteLesen(datei), roh = fs.readFileSync(datei, 'utf8');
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
  karteMischen(datei2, { orgs: { [sidG('kA-GEHEIM')]: 'org_AAAAAA', [sidG('kB-GEHEIM')]: 'org_AAAAAA', [sidG('kC-GEHEIM')]: 'org_BBBBBB', [sidG('kD-GEHEIM')]: 'org_BBBBBB' }, ungueltig: { [sidG('kB-GEHEIM')]: 1 } });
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
  const kG = karteLesen(datei2), rohG = fs.readFileSync(datei2, 'utf8');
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

  console.log(fehler ? `❌ ${fehler} von ${n} Prüfungen fehlgeschlagen` : `SELBSTTEST OK (groq_schluessel_status, ${n} Prüfungen)`);
  return fehler ? 1 : 0;
}

// ── Mutationsprobe (Skill messgeraet-zuerst): jede Schutzbedingung einzeln ausbauen, der Selbsttest der Kopie muss rot werden ────────────────────────────────────────────────────────────────────
const MUTATIONEN = [
  ['401 gilt in der Gültigkeitsprüfung nicht als ungültig', 'if (status === 401) return { ungueltig: true };', ''],
  ['gesperrte Organisation (400) in der Konto-Probe nicht erkannt', "if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { org: null, ungueltig: true, gesperrt: true, fehler: null };", ''],
  ['gesperrte Organisation (400) in der Gültigkeitsprüfung nicht erkannt', "if (status === 400 && GESPERRT_RE.test(String(text || ''))) return { ungueltig: true, gesperrt: true };", ''],
  ['lokaler Header-Fehler nicht erkannt', 'export function headerFehler(e) { return e instanceof TypeError &&', 'export function headerFehler(e) { return false &&'],
  ['Als ungültig Markierte werden nicht stündlich neu geprüft', 'return alter >= (e.kennung in karte.ungueltig ? GUELTIG_UNGUELTIG_SEK : GUELTIG_TAG_SEK);', 'return alter >= GUELTIG_TAG_SEK;'],
  ['tägliche Prüfung wird nie fällig', 'const GUELTIG_TAG_SEK = 86400, GUELTIG_UNGUELTIG_SEK = 3600;', 'const GUELTIG_TAG_SEK = 86400 * 3650, GUELTIG_UNGUELTIG_SEK = 3600;'],
  ['wieder gültiger Schlüssel wird nicht geheilt', 'if (r.gueltig) aenderung.gueltig.push(k); else if (r.ungueltig) aenderung.ungueltig[k] = jetzt;', 'if (r.ungueltig) aenderung.ungueltig[k] = jetzt;'],
  ['Zeitgrenze der Gültigkeitsprüfung fehlt', 'if (berichte.length && Date.now() > ende) break;', ''],
  ['Zeitgrenze lässt keinen Schlüssel zu', 'if (berichte.length && Date.now() > ende) break;', 'if (Date.now() > ende) break;'],
  ['«keine Aussage» wird einen Tag lang nicht erneut gefragt', 'aenderung.gecheckt[k] = (r.gueltig || r.ungueltig) ? jetzt : jetzt - (GUELTIG_TAG_SEK - GUELTIG_UNGUELTIG_SEK) * 1000;', 'aenderung.gecheckt[k] = jetzt;'],
  ['Reserve-Platz ohne Schlüssel ohne ⚠️', "return (p.ungueltig.length || reserveLeer ? '⚠️ ' : '')", "return (p.ungueltig.length ? '⚠️ ' : '')"],
  ['Reserve-Hinweis fehlt in der Zeile', 'if (reserveLeer) teile.push(', 'if (false) teile.push('],
  ['ungültiger Schlüssel bekommt kein ⚠️', "return (p.ungueltig.length || reserveLeer ? '⚠️ ' : '')", "return (reserveLeer ? '⚠️ ' : '')"],
];
async function mutationen() {
  const fs = await import('node:fs'), os = await import('node:os'), path = await import('node:path'), { spawnSync } = await import('node:child_process'), { fileURLToPath } = await import('node:url');
  const hier = path.dirname(fileURLToPath(import.meta.url)), gesamt = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8');
  // Nur der Code VOR dieser Probe wird verändert — die Ersetzungsstellen stehen sonst ein zweites Mal in der Liste oben, und ein Treffer dort täuschte «genau einmal» vor.
  const ende = gesamt.indexOf('// ── Mutationsprobe'), quelle = gesamt.slice(0, ende), rest = gesamt.slice(ende);
  let erkannt = 0, ungueltig = 0;
  for (const [name, von, nach] of MUTATIONEN) {
    const treffer = quelle.split(von).length - 1;
    if (treffer !== 1) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: Anker kommt ${treffer}× vor`); continue; }
    const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'status_mut_'));
    fs.symlinkSync(path.join(hier, 'lib'), path.join(dir, 'lib'));
    const kopie = path.join(dir, 'groq_schluessel_status.mjs');
    fs.writeFileSync(kopie, quelle.replace(von, nach) + rest);
    // Eine Mutante, die nicht einmal kompiliert, wäre «rot» ohne etwas bewiesen zu haben: gilt als kaputte Probe, nicht als erkannt.
    if (spawnSync(process.execPath, ['--check', kopie], { encoding: 'utf8' }).status !== 0) { ungueltig++; console.log(`MUTATION UNGÜLTIG «${name}»: kompiliert nicht`); fs.rmSync(dir, { recursive: true, force: true }); continue; }
    const r = spawnSync(process.execPath, [kopie, '--selbsttest'], { encoding: 'utf8', timeout: 60000 });
    if (r.status === 1 && /Prüfungen fehlgeschlagen/.test(r.stdout || '')) erkannt++; else console.log(`MUTATION NICHT ERKANNT: ${name}`);
    fs.rmSync(dir, { recursive: true, force: true });
  }
  console.log(`Mutationsprobe: ${erkannt}/${MUTATIONEN.length} erkannt` + (ungueltig ? `, ${ungueltig} ungültig` : ''));
  return erkannt === MUTATIONEN.length ? 0 : 1;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const argv = process.argv.slice(2);
  if (argv.includes('--mutationen')) mutationen().then(c => process.exit(c));
  else if (argv.includes('--selbsttest')) selbsttest().then(c => process.exit(c));
  else main(argv).then(() => process.exit(0), (e) => { console.log('GROQ-SCHLÜSSEL: unklar (' + String(e?.message || e).slice(0, 80) + ')'); process.exit(0); });
}
