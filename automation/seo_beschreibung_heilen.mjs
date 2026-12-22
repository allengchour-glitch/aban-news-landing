#!/usr/bin/env node
/* LuxeStyle — seo_beschreibung_heilen.mjs  (21.12.2026, Spur A «Suchbeschreibungen», Bericht dropship/SEO-BESCHREIBUNG-2112.md)
 *
 * ANLASS  Codex R510/R511 und die Messung der Sitzung vom 21.12. (Bulk-Export 16:36 UTC, 67'386 aktive Produkte): 5'655 SEO-Beschreibungen
 *   enden in einer abgebrochenen Rabattzeile der alten Vorlage «<Titel> bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50,
 *   30 Tage Rückgabe. Jetzt –10% mit Code…», 247 in der abgeschnittenen Werbe-Vorlage des Shop-Autopiloten («… – jetzt bei LuxeStyle Schweiz
 *   (…). Gratis-Versand …, sichere Zahlung. Code W…»). GEMESSEN in Merchant 5797470070 (HYPD get_product, 21.12. ~17:35 UTC): Merchant nimmt
 *   die SEO-Beschreibung, wenn eine gesetzt ist (zeichengleich), sonst den ganzen Produkttext; IT-Angebote ohne Übersetzung die deutsche,
 *   FR-Angebote die französische Übersetzung. Die kaputte Zeile steht also in den Google-Gratis-Einträgen/Shopping (DE, IT) UND im Snippet
 *   der Google-Suche.
 *
 * REGEL   Erkannt wird NUR, was in der Tabelle UNTERMUSTER steht (je Zeile ein Kanarienvogel aus dem echten Bestand und ein Gegenfall).
 *   Die Beschreibung wird durch mkSeo(Produkttitel).description aus automation/seo-optimizer.mjs ersetzt (EINE Quelle der Vorlage: ohne
 *   Rabattcode, endet auf «… Lieferung in die ganze Schweiz.», ≤ 155 Zeichen). Der SEO-Titel bleibt BYTEGENAU, wie er live steht
 *   (null bleibt null) — er wird trotzdem mitgesendet, weil SEOInput beide Felder ersetzt (Falle Codex R511: nur description gesendet →
 *   SEO-Titel leer). mkSeo().title wird NIE benutzt (es hängt « | LuxeStyle CH» an, das google_titel_2112 gerade entfernt).
 *
 * AUSNAHMEN  Druck-/Editor-Ware: ein Tag mit printful / prodigi / pod (als Wort) / selbst-gestalten / editor (z. B. printful_personalized_product)
 *   · Sperrliste dropship/_seo_titel_einfrieren.tsv (pid<TAB>bis<TAB>grund, gilt bis
 *   einschliesslich «bis») · nicht ACTIVE · alles ohne sicheres Untermuster (z. B. die 448 selbst gekürzten «… …»-Texte aus cj_snippet,
 *   Klasse F) · Produkttitel leer · neuer Text ungültig · vom Rückweg zurückgenommene Produkte · Produkte, die schon ZWEIMAL geheilt
 *   wurden und wieder kaputt sind («Pingpong», nur melden).
 *   SPERRKLASSEN (google_preis_2112.sperrklasse: Kostüm, heikel, Rauchzubehör, Klinge, google-gesperrt) sind BEWUSST NICHT ausgenommen (Entscheid
 *   21.12. nach Prüfer-Befund): der neue Text nennt nur Titel + Shop + Lieferung (keine neue Aussage, kein Werbetext) und ersetzt eine kaputte Rabattzeile;
 *   Kanal und Sichtbarkeit ändern sich nicht — die Sperrklassen regeln Werbung und Google-Kanal (Schaufenster/google_sperrliste), nicht den Text.
 *   Gemessen 21.12. (Plan 18:20 UTC, Tags/Typ aus /tmp/export.jsonl 16:30): 37 der 5'901 Kandidaten (heikel 32, Kostüm 16, Klinge 3, google-gesperrt 2,
 *   Rauchzubehör 1, überlappend), davon 8 Treffer im Google-Kanal. Ausschliessen hiesse: dort bleibt «… Jetzt –10% mit Code…» stehen.
 *   E «leer» (41) ist erkannt, aber AUS (Schalter leer=ja in frei.txt UND MIT_LEER=1): bei leerer SEO-Beschreibung zeigt Merchant den
 *   ganzen Produkttext — die Vorlage hätte weniger Inhalt. Welle 2 (16'214 VOLLSTÄNDIGE alte Vorlagen mit «Jetzt –10% mit Code WELCOME10.»,
 *   1 vollständige Autopilot-Vorlage) ist erkannt, aber AUS (wellen=1,2 in frei.txt UND WELLE=1,2); dort gilt eine eigene Rückhaltegruppe.
 *   KONTROLLGRUPPE (Empfehlung des Messers 21.12.): Welle 1 repariert die Behandlungs- UND die Kontrollgruppe von google_titel_2112 gleich
 *   (Anteil kaputter Texte gemessen 8,8 % gegen 9,3 %; die Wirkung hebt sich im Gruppenvergleich auf). Der Trockenlauf zählt die Aufteilung.
 *   Welle 2 hält eine EIGENE, unabhängige Gruppe zurück: sha1("<pid>:suchtext")[:8] % 10 == 0 (RUECKHALT=aus schaltet sie ab).
 *
 * SCHUTZ BEIM SCHREIBEN (SCHARF=1)
 *   · Freigabe dropship/seo-beschreibung-2112/frei.txt (bis=JJJJ-MM-TT, deckel=N je UTC-Tag, optional gesamt=N, wellen=1|1,2, leer=ja|nein).
 *     Fehlt/abgelaufen → nichts (Exit 11). Datei löschen = Stopp. DECKEL/WELLE/MIT_LEER aus der Umgebung können nur ENGER machen.
 *   · Schreib-Sperre: dieselbe flock-Datei wie google_titel_2112 (/tmp/lock_google_titel_2112_schreiben.lock) — beide senden seo{title,
 *     description}; liefen sie gleichzeitig, ginge eine Änderung verloren. Belegt → nichts (Exit 12).
 *   · Shop-Autopilot (Actions shop-autopilot.yml auf main): die alte Fassung füllte LEERE SEO-Titel mit «… | LuxeStyle» + Werbetext (daher
 *     die Vorlage B). Produkte MIT SEO-Titel sieht er nie. Produkte mit leerem SEO-Titel nur, wenn kein Lauf gerade läuft UND (main trägt die
 *     Marke LX-SEO-OHNE-MARKE-2112 ohne «Code WELCOME10» ODER heute lief schon einer und es ist vor 22:00 UTC) — sonst «wartet-autopilot».
 *     Die Lage wird VOR JEDEM PAKET neu gelesen (gh api): der Zeitplan 06:45 UTC driftet über den ganzen Tag (gh api gemessen 21.12.: Starts 10.–13.12.
 *     22:13–23:54, 15./16.12. 02:38, 16.–21.12. 12:44–17:33 UTC, Dauer je ~2 min) — es gibt kein sicheres festes Zeitfenster. Ein Lauf, der mitten in
 *     der Welle startet, hält die Produkte mit leerem SEO-Titel ab dem nächsten Paket an; ein Rückfall dazwischen meldet SUCHTEXT-WACHE.
 *   · Export: /tmp/seo_voll_export.jsonl (seo_voll_audit.py, täglich im fixer_keepalive) liefert die Kandidaten; SCHARF verlangt ≤ 30 h und ≥ 40'000 Produkte.
 *   · Pakete à 25: frisch lesen (nodes), live neu einordnen, VOR jedem Schreiben eine Zeile in die Sicherung
 *     dropship/seo-beschreibung-2112/sicherung_<lauf>.jsonl (fsync), productUpdate mit seo{title: live, description: neu}, Rücklesen aus der
 *     Antwort: Titel unverändert UND Beschreibung = neu, sonst Abbruch des ganzen Laufs (Exit 1). Ledger dropship/seo-beschreibung-2112/ledger.tsv.
 *     Am Ende Stichprobe 20 frisch zurückgelesen. Eimer-Etikette (automation/eimer_etikette.mjs) nach jeder Antwort.
 *
 * AUFRUF   node automation/seo_beschreibung_heilen.mjs                   Trockenlauf (Standard, liest nur): Plan → SUCHTEXT_PLAN
 *                                                                        (/tmp/seo_beschreibung_2112_plan.jsonl) + Zusammenfassung daneben
 *          SCHARF=1 PROBE=20 node automation/seo_beschreibung_heilen.mjs  Kanarie: 20 Produkte, je Untermuster verteilt (Freigabe nötig)
 *          SCHARF=1 node automation/seo_beschreibung_heilen.mjs          Welle bis zum Tagesdeckel
 *          node automation/seo_beschreibung_heilen.mjs --zurueck [SCHARF=1] [NUR=pid,pid]   alte Texte zurück, nur wo live noch unser Wert steht;
 *                                                                        SEO-Titel bleibt live, Abweichungen zur Sicherung werden gezählt — TITEL_ZURUECK=1
 *                                                                        stellt den gesicherten SEO-Titel mit zurück (nur gezielt mit NUR=…)
 *          node automation/seo_beschreibung_heilen.mjs --pruefen         Wächter (liest nur): seit 48 h angelegte/geänderte Produkte
 *          node automation/seo_beschreibung_heilen.mjs --selbsttest      Attrappen-Shop, kein Netz, Wegwerf-Ordner + Mutationsprobe (Kopie an anderem Pfad)
 * EXIT     0 fertig/ok · 1 Fehler/Abbruch (--pruefen: Warnung) · 2 Aufruf · 3 unklar (--pruefen) · 10 nichts schreibbar (wartet) ·
 *          11 keine gültige Freigabe · 12 Schreib-Sperre belegt
 * ENV      SUCHTEXT_EXPORT, SUCHTEXT_PLAN, SUCHTEXT_ORDNER, SUCHTEXT_SPERRLISTE, SUCHTEXT_SPERRE (sonst GT_SPERRE) — für Tests und Sonderfälle;
 *          Zugang: SHOPIFY_ADMIN_TOKEN, sonst /tmp/cj_shop_token.txt, sonst SHOPIFY_CLIENT_ID/SECRET (Client-Credentials, SHOPIFY_SHOP = LuxeStyle).
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import readline from 'node:readline';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { mkSeo, einzeilig, IDENTITAET, EXPECTED_SHOP, API } from './seo-optimizer.mjs';
import { nachlauf as eimerNachlauf, bilanz as eimerBilanz } from './eimer_etikette.mjs';

const DIESE_DATEI = fileURLToPath(import.meta.url);
const HIER = path.dirname(DIESE_DATEI);
const REPO = path.dirname(HIER);
export const GOOGLE_PUB = 'gid://shopify/Publication/302872297857';
export const REPO_GH = 'allengchour-glitch/aban-news-landing';
export const MERCHANT_LABEL = 'CHF_99383214465';
const PAKET = 25;
const FENSTER_H = 48;           // Wächter: so weit zurück
const EXPORT_MAX_H = 30;        // SCHARF: Export höchstens so alt
const EXPORT_MIN = 40000;       // unter so vielen Produkten ist der Export unplausibel (gemessen 21.12.: 67'386)
const SCHLUSS_UTC = 22;         // wie google_titel_2112: nach 22:00 UTC kein Schreiben an Produkten mit leerem SEO-Titel (ungepatchter Autopilot)
const PINGPONG = 2;             // so oft geheilt und wieder kaputt → nicht mehr automatisch
const B_CLIP_N = [140, 160];    // Schnittlänge des Autopiloten: heute 158, ältere Fassung 144/145 (gemessen 21.12.: 242 + 5)
// Druck-/Editor-Ware (Hausregel 4 «Editor/POD ist heilig»): Hausregel aus alt_titel_abgleich.py + DRUCK_TAGS aus druck_profil.py (printful_/prodigi_personalized_product,
// selbst-gestalten). Die frühere exakte Liste «pod|printful|selbst-gestalten» traf keinen echten Druck-Tag (Prüfer 21.12.: 12 Printful-Produkte im Plan).
const POD = /printful|prodigi|\bpod\b|selbst-gestalten|editor/i;
/** Kopf der Wächter-Zeile = Name des Eintrags in tools/taegliche_pruefungen.py; bewerte() nimmt «⚠️ NAME:» weg (sonst stünde «SUCHTEXT-WACHE: ⚠️ SUCHTEXT:» doppelt). */
export const WACHE_NAME = 'SUCHTEXT-WACHE';

// ── Vorlagen (Wortlaut aus dem Bestand, Messer 21.12.) ─────────────────────────────────────────────────────────────────────────────
export const KOPF_A = ' bei LuxeStyle – Schweizer Online-Shop';
export const REST_A = '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code WELCOME10.';
export const KOPF_B = ' – jetzt bei LuxeStyle Schweiz';
export const REST_B = '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe, sichere Zahlung. Code WELCOME10 für –10 %.';
/** Schnitt des Shop-Autopiloten (automation/shop_autopilot.mjs vor LX-SEO-OHNE-MARKE-2112): clip(s, n). */
export const clipB = (s, n) => (s.length > n ? s.slice(0, n - 1).replace(/[\s\-–,:]+$/u, '') + '…' : s);

// ── REGELN: die Untermuster (Messer 21.12., Export 16:36 UTC) ─────────────────────────────────────────────────────────────────────
// art «A-ende»: Text = <Titel-Teil> + KOPF_A + ende (Titel-Teil = alles vor dem ERSTEN KOPF_A, nicht leer, ohne Zeilenumbruch; der Rest muss
//   zeichengleich die Endung sein — ein zweites KOPF_A steht dann im Rest und trifft nie).
// art «A-voll»: Text = <Titel-Teil> + KOPF_A + REST_A.
// art «B»: Text = <Titel-Teil> + KOPF_B + [« (Kontext)»] + …; B-clip = clipB(volle Vorlage, n) für ein n in B_CLIP_N, B-voll = volle Vorlage.
// art «leer»: SEO-Beschreibung null oder nur Leerraum.
// standard:false = erkannt, aber nur mit Freigabe+Schalter beschreibbar. kanarie: echter Fall (muss diese Zeile treffen), gegen: muss NICHT treffen.
export const UNTERMUSTER = [
  { id: 'A-code', welle: 1, standard: true, art: 'A-ende', ende: '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code…', messer: 4354,
    kanarie: 'Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code…',
    gegen: 'Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code…!' },
  { id: 'A-mit', welle: 1, standard: true, art: 'A-ende', ende: '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit…', messer: 694,
    kanarie: 'Satin-Seidenkissenbezug für Haar und Haut bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit…',
    gegen: 'Satin-Seidenkissenbezug für Haar und Haut bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit…\n' },
  { id: 'A-10', welle: 1, standard: true, art: 'A-ende', ende: '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10%…', messer: 267,
    kanarie: 'Kabelloser Mini-Ventilator mit Clip bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10%…',
    gegen: 'Kabelloser Mini-Ventilator mit Clip bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –20%…' },
  { id: 'A-jetzt', welle: 1, standard: true, art: 'A-ende', ende: '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt…', messer: 197,
    kanarie: 'Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt…',
    gegen: 'bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt…' },
  { id: 'A-rueckgabe', welle: 1, standard: true, art: 'A-ende', ende: '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe…', messer: 119,
    kanarie: 'Profi Messerschärfer – Präzisions-Schleifer für scharfe Küchenmesser bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe…',
    gegen: 'Profi Messerschärfer bei LuxeStyle – Schweizer Online-Shop bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe…' },
  { id: 'A-30tage', welle: 1, standard: true, art: 'A-ende', ende: '. Gratis-Versand ab CHF 50, 30 Tage…', messer: 24,
    kanarie: 'Vintage Baseball-Cap mit Strass-Schneeflocke – verstellbar, Unisex (6 Farben) bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage…',
    gegen: 'Vintage Baseball-Cap mit Strass-Schneeflocke – verstellbar, Unisex (6 Farben) bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage...' },
  { id: 'B-clip', welle: 1, standard: true, art: 'B', messer: 247,
    kanarie: clipB('Relaxed-Fit Hoodie «Cosy» – mit Fell-Panel & Kordelzug' + KOPF_B + ' (Damenmode)' + REST_B, 158),
    gegen: clipB('Relaxed-Fit Hoodie «Cosy» – mit Fell-Panel & Kordelzug' + KOPF_B + ' (Damenmode)' + REST_B, 158).replace('sichere Zahlung', 'sichere Zahlungen') },
  { id: 'E-leer', welle: 1, standard: false, art: 'leer', messer: 41, kanarie: null, gegen: '–' },
  { id: 'A-voll', welle: 2, standard: false, art: 'A-voll', messer: 16214,
    kanarie: 'Schlüsselanhänger Meerjungfrau – 12 Stück bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, 30 Tage Rückgabe. Jetzt –10% mit Code WELCOME10.',
    gegen: 'Schlüsselanhänger Meerjungfrau – 12 Stück bei LuxeStyle – Schweizer Online-Shop. Gratis-Versand ab CHF 50, Ersatz bei Druckfehlern.' },
  { id: 'B-voll', welle: 2, standard: false, art: 'B', messer: 1,
    kanarie: 'Bierkrug' + KOPF_B + ' (Küche)' + REST_B,
    gegen: 'Bierkrug' + KOPF_B + '. Gratis-Versand ab CHF 50, 30 Tage Rückgabe.' },
];
const ZEILE = Object.fromEntries(UNTERMUSTER.map(u => [u.id, u]));

/** Einordnung EINER SEO-Beschreibung → { id, titelTeil } oder { id: null, klasse: 'F' | 'ok' }. Rein, ohne Netz. */
export function klassifiziere(desc) {
  if (desc === null || desc === undefined || (typeof desc === 'string' && desc.trim() === '')) return { id: 'E-leer', titelTeil: null };
  if (typeof desc !== 'string') return { id: null, klasse: 'ok' };
  const i = desc.indexOf(KOPF_A);
  if (i > 0) {
    const titelTeil = desc.slice(0, i), rest = desc.slice(i + KOPF_A.length);
    if (titelTeil.trim() && !/[\r\n]/.test(titelTeil)) {
      if (rest === REST_A) return { id: 'A-voll', titelTeil };
      for (const u of UNTERMUSTER) if (u.art === 'A-ende' && rest === u.ende) return { id: u.id, titelTeil };
    }
  }
  const j = desc.indexOf(KOPF_B);
  if (j > 0) {
    const titelTeil = desc.slice(0, j), nach = desc.slice(j + KOPF_B.length);
    const m = /^ \(([^()]*)\)/u.exec(nach);
    const voll = titelTeil + KOPF_B + (m ? ` (${m[1]})` : '') + REST_B;
    if (titelTeil.trim() && !/[\r\n]/.test(titelTeil)) {
      if (desc === voll) return { id: 'B-voll', titelTeil };
      if (desc.endsWith('…')) for (let n = B_CLIP_N[0]; n <= B_CLIP_N[1]; n++) if (clipB(voll, n) === desc) return { id: 'B-clip', titelTeil, n };
    }
  }
  if (/(?:…|\.\.\.)\s*$/u.test(desc)) return { id: null, klasse: 'F' };
  return { id: null, klasse: 'ok' };
}

/** Der neue Text (EINE Quelle: mkSeo aus seo-optimizer.mjs). */
export const neuText = titel => mkSeo(titel).description;
/** Neuer Text gültig? Nicht leer, ≤ 155, kein «…»-Ende, kein Rabattcode, trifft selbst kein Untermuster (sonst schriebe der nächste Lauf wieder). */
export function neuGueltig(neu) {
  return typeof neu === 'string' && neu.trim().length >= 20 && neu.length <= 155 && !/(?:…|\.\.\.)\s*$/u.test(neu) && !/WELCOME10/i.test(neu)
    && klassifiziere(neu).id === null && neu === neu.trim();
}
const sha8 = s => parseInt(crypto.createHash('sha1').update(s).digest('hex').slice(0, 8), 16);
/** Kontrollgruppe von google_titel_2112 (sha1(str(pid))[:8] % 10 == 0) — hier nur gezählt, nie ausgenommen. */
export const kontrolleTitel = pid => sha8(String(BigInt(pid))) % 10 === 0;
/** Eigene Rückhaltegruppe NUR für Welle 2. */
export const rueckhalt = pid => sha8(`${BigInt(pid)}:suchtext`) % 10 === 0;
const pidVon = gid => String(gid ?? '').split('/').pop();
const titelGleich = (a, b) => (a ?? '') === (b ?? '');

// ── Dateien ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
export function konfig(env = process.env, repo = REPO) {
  const ordner = env.SUCHTEXT_ORDNER || path.join(repo, 'dropship', 'seo-beschreibung-2112');
  const plan = env.SUCHTEXT_PLAN || '/tmp/seo_beschreibung_2112_plan.jsonl';
  return {
    ordner, ledger: path.join(ordner, 'ledger.tsv'), frei: path.join(ordner, 'frei.txt'), plan,
    zusammenfassung: plan.replace(/\.jsonl$/, '') + '_zusammenfassung.json',
    sperrliste: env.SUCHTEXT_SPERRLISTE || path.join(repo, 'dropship', '_seo_titel_einfrieren.tsv'),
    export: env.SUCHTEXT_EXPORT || '/tmp/seo_voll_export.jsonl',
    sperre: env.SUCHTEXT_SPERRE || env.GT_SPERRE || '/tmp/lock_google_titel_2112_schreiben.lock',
    scharf: env.SCHARF === '1', probe: /^\d+$/.test(env.PROBE || '') ? Number(env.PROBE) : 0,
    deckelEnv: /^\d+$/.test(env.DECKEL || '') ? Number(env.DECKEL) : null,
    welleEnv: String(env.WELLE || '1').split(',').map(s => Number(s.trim())).filter(Boolean),
    leerEnv: env.MIT_LEER === '1', rueckhaltAus: String(env.RUECKHALT || '').toLowerCase() === 'aus',
    nur: env.NUR ? new Set(String(env.NUR).split(',').map(s => s.trim()).filter(Boolean)) : null,
    exportMin: EXPORT_MIN, paket: PAKET,
    titelZurueck: env.TITEL_ZURUECK === '1',   // --zurueck: SEO-Titel aus der Sicherung statt live (nur von Hand, z. B. nach einem verlorenen Titel)
  };
}
/** pid → bis (JJJJ-MM-TT). Format wie google_titel_2112.lies_sperre. */
export function lesSperrliste(datei) {
  const out = new Map();
  let roh = '';
  try { roh = fs.readFileSync(datei, 'utf8'); } catch { return out; }
  for (const z of roh.split('\n')) {
    if (z.startsWith('#') || !z.trim()) continue;
    const t = z.split('\t');
    if (t.length >= 2 && /^\d+$/.test(t[0].trim())) out.set(t[0].trim(), t[1].trim());
  }
  return out;
}
/** frei.txt → { bis, deckel, gesamt, wellen:Set, leer } oder null (fehlt, ohne gültiges bis, abgelaufen). */
export function lesFreigabe(datei, heute) {
  let roh;
  try { roh = fs.readFileSync(datei, 'utf8'); } catch { return null; }
  const f = {};
  for (const z0 of roh.split('\n')) {
    const z = z0.split('#')[0].trim();
    const i = z.indexOf('=');
    if (i > 0) f[z.slice(0, i).trim().toLowerCase()] = z.slice(i + 1).trim();
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(f.bis || '') || f.bis < heute) return null;
  const zahl = (s, std) => (/^\d+$/.test(s || '') ? Number(s) : std);
  const wellen = new Set(String(f.wellen || '1').split(',').map(s => Number(s.trim())).filter(Boolean));
  return { bis: f.bis, deckel: zahl(f.deckel, 0), gesamt: f.gesamt !== undefined ? zahl(f.gesamt, 0) : null, wellen, leer: /^(ja|1)$/i.test(f.leer || '') };
}
/** pid → { letzter, okZahl, neu, zeitOk } — Ledger-Zeilen: zeit lauf pid untermuster status vid alt_ende neu */
export function lesLedger(datei) {
  const out = new Map();
  let roh = '';
  try { roh = fs.readFileSync(datei, 'utf8'); } catch { return out; }
  for (const z of roh.split('\n')) {
    const t = z.split('\t');
    if (t.length < 8 || !/^\d+$/.test(t[2])) continue;
    const e = out.get(t[2]) || { letzter: null, okZahl: 0, neu: null, zeitOk: null };
    e.letzter = t[4];
    if (t[4] === 'ok') { e.okZahl++; e.neu = t[7]; e.zeitOk = t[0]; }
    out.set(t[2], e);
  }
  return out;
}
const heuteOk = (datei, heute) => {
  let n = 0;
  try { for (const z of fs.readFileSync(datei, 'utf8').split('\n')) { const t = z.split('\t'); if (t.length >= 8 && t[0].startsWith(heute) && t[4] === 'ok') n++; } } catch { /* leer */ }
  return n;
};
/** pid → ERSTE Sicherungszeile (= Zustand vor dem ersten Schreiben dieses Werkzeugs). */
export function lesSicherungen(ordner) {
  const out = new Map();
  let namen = [];
  try { namen = fs.readdirSync(ordner).filter(n => /^sicherung_.*\.jsonl$/.test(n)).sort(); } catch { return out; }
  for (const n of namen) for (const z of fs.readFileSync(path.join(ordner, n), 'utf8').split('\n')) {
    if (!z.trim()) continue;
    let d; try { d = JSON.parse(z); } catch { continue; }
    if (d && d.pid && !out.has(String(d.pid))) out.set(String(d.pid), d);
  }
  return out;
}
const tsv = s => einzeilig(s).replace(/\t/g, ' ');
function zeileAnhaengen(datei, zeile, sync = false) {
  fs.mkdirSync(path.dirname(datei), { recursive: true });
  const fd = fs.openSync(datei, 'a');
  try { fs.writeSync(fd, zeile); if (sync) fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
}

// ── Export ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
/** Liest den Bulk-Export zeilenweise. → { gesamt, alter_h, zaehler{id|F|ok: n}, treffer: [{pid,gid,handle,title,seoTitel,desc,um,titelTeil}] } */
export async function ladeExport(datei, jetzt) {
  const st = fs.statSync(datei);
  const z = { gesamt: 0, alter_h: (jetzt - st.mtimeMs) / 3.6e6, zeit: new Date(st.mtimeMs).toISOString().slice(0, 16) + 'Z', zaehler: {}, treffer: [] };
  const rl = readline.createInterface({ input: fs.createReadStream(datei, { encoding: 'utf8' }), crlfDelay: Infinity });
  for await (const zeile of rl) {
    if (!zeile.trim()) continue;
    let p; try { p = JSON.parse(zeile); } catch { continue; }
    if (!p || !p.id || p.__parentId || !('handle' in p)) continue;
    z.gesamt++;
    const desc = p.seo ? p.seo.description : null;
    const k = klassifiziere(desc);
    const schl = k.id || k.klasse;
    z.zaehler[schl] = (z.zaehler[schl] || 0) + 1;
    if (k.id) z.treffer.push({ pid: pidVon(p.id), gid: p.id, handle: p.handle, title: p.title, seoTitel: p.seo ? p.seo.title : null, desc, um: k.id, titelTeil: k.titelTeil });
  }
  return z;
}

// ── Shopify ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
class Unklar extends Error { constructor(m, code) { super(m); this.code = code; } }
const warteStd = ms => new Promise(r => setTimeout(r, ms));
const SHOP_F = 'shop{ name myshopifyDomain currencyCode primaryDomain{ host } }';
const PROD_F = `id handle title status tags createdAt seo{ title description } dt: metafield(namespace:"global", key:"description_tag"){ updatedAt }
  g: publishedOnPublication(publicationId:"${GOOGLE_PUB}") v: variants(first:1){ nodes{ id } }`;
export const Q_LESEN = `query SuchtextLesen($ids:[ID!]!){ ${SHOP_F} nodes(ids:$ids){ ... on Product { ${PROD_F} } } }`;
export const Q_GEAENDERT = `query SuchtextGeaendert($q:String!,$a:String){ ${SHOP_F} products(first:250, after:$a, query:$q, sortKey:UPDATED_AT, reverse:true){
  pageInfo{ hasNextPage endCursor } nodes{ id handle title createdAt seo{ title description } dt: metafield(namespace:"global", key:"description_tag"){ updatedAt } } } }`;
export const M_SCHREIBEN = `mutation SuchtextSchreiben($p:ProductUpdateInput!){ productUpdate(product:$p){ product{ id title seo{ title description } } userErrors{ field message } } }`;
export const identitaetOk = s => !!s && s.name === IDENTITAET.name && s.myshopifyDomain === IDENTITAET.myshopifyDomain && s.primaryDomain?.host === IDENTITAET.host && s.currencyCode === IDENTITAET.currencyCode;

async function holeToken(env, fetchFn, nurCC = false) {
  if (!nurCC && String(env.SHOPIFY_ADMIN_TOKEN || '').trim()) return { token: env.SHOPIFY_ADMIN_TOKEN.trim(), quelle: 'env' };
  if (!nurCC && env.SUCHTEXT_TOKEN_DATEI !== '') { try { const t = fs.readFileSync(env.SUCHTEXT_TOKEN_DATEI || '/tmp/cj_shop_token.txt', 'utf8').trim(); if (t) return { token: t, quelle: 'datei' }; } catch { /* weiter */ } }
  const shop = String(env.SHOPIFY_SHOP || '').trim(), cid = String(env.SHOPIFY_CLIENT_ID || '').trim(), cs = String(env.SHOPIFY_CLIENT_SECRET || '').trim();
  if (!cid || !cs) throw new Unklar('kein Shopify-Zugang (SHOPIFY_ADMIN_TOKEN, /tmp/cj_shop_token.txt oder Client-Credentials)');
  if (shop !== EXPECTED_SHOP) throw new Unklar('SHOPIFY_SHOP ist nicht der LuxeStyle-Host — kein Schlüssel verschickt');
  const r = await fetchFn(`https://${EXPECTED_SHOP}/admin/oauth/access_token`, { method: 'POST', redirect: 'error', signal: AbortSignal.timeout(30000),
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ client_id: cid, client_secret: cs, grant_type: 'client_credentials' }) });
  if (!r.ok) throw new Unklar(`OAuth: HTTP ${r.status}`);
  const j = await r.json().catch(() => null);
  if (!j || typeof j.access_token !== 'string' || !j.access_token) throw new Unklar('OAuth: kein Token in der Antwort');
  return { token: j.access_token, quelle: 'client-credentials' };
}
/** Echte Schnittstelle: lesen(gids), schreiben(gid, seo), geaendertSeit(iso, after), identitaet(). Jede Lese-Antwort prüft die Shop-Identität. */
export function mkApi({ env = process.env, fetchFn = (...a) => globalThis.fetch(...a), warte = warteStd } = {}) {
  let tok = null;
  async function gql(query, variables, { mutation = false } = {}) {
    if (!tok) tok = await holeToken(env, fetchFn);
    for (let v = 0, neuToken = false; ; v++) {
      let r;
      try {
        r = await fetchFn(`https://${EXPECTED_SHOP}/admin/api/${API}/graphql.json`, { method: 'POST', redirect: 'error', signal: AbortSignal.timeout(60000),
          headers: { 'Content-Type': 'application/json', 'X-Shopify-Access-Token': tok.token }, body: JSON.stringify({ query, variables }) });
      } catch (e) {
        if (!mutation && v < 5) { await warte(2000 * 2 ** v); continue; }
        throw new Unklar(`Netzfehler (${e?.name || 'Fehler'})`);
      }
      if (r.status === 401 && !neuToken && tok.quelle === 'datei') { tok = await holeToken(env, fetchFn, true); neuToken = true; continue; }   // Datei-Token abgelaufen → einmal Client-Credentials
      if ((r.status === 429 || r.status >= 500) && !mutation && v < 5) { await warte(2000 * 2 ** v); continue; }
      if (!r.ok) throw new Unklar(`HTTP ${r.status}`, r.status);
      const j = await r.json().catch(() => null);
      if (!j || typeof j !== 'object') throw new Unklar('Antwort ist kein JSON');
      if (Array.isArray(j.errors) && j.errors.some(e => e?.extensions?.code === 'THROTTLED') && v < 40) {   // vor der Ausführung abgelehnt → auch Mutationen dürfen warten
        const t = j.extensions?.cost?.throttleStatus;
        await warte(t && t.restoreRate > 0 ? Math.min(30000, Math.max(1000, (Math.max(600, j.extensions.cost.requestedQueryCost || 0) - t.currentlyAvailable) / t.restoreRate * 1000)) : 12000);
        continue;
      }
      await eimerNachlauf(j);
      if (Array.isArray(j.errors) && j.errors.length) throw new Unklar('GraphQL-Fehler: ' + einzeilig(j.errors.map(e => e?.message).join('; ')).slice(0, 200));
      if (!j.data || typeof j.data !== 'object') throw new Unklar('Antwort ohne data');
      return j.data;
    }
  }
  const pruefeShop = (d, wo) => { if (!identitaetOk(d.shop)) throw new Unklar(`${wo}: Shop-Identität nicht bestätigt`); return d; };
  return {
    async identitaet() { return pruefeShop(await gql(`query{ ${SHOP_F} }`, {}), 'Identität').shop; },
    async lesen(gids) { const d = pruefeShop(await gql(Q_LESEN, { ids: gids }), 'Lesen'); return (d.nodes || []).filter(Boolean); },
    async schreiben(gid, seo) { return (await gql(M_SCHREIBEN, { p: { id: gid, seo } }, { mutation: true })).productUpdate; },
    async geaendertSeit(iso, after) { return pruefeShop(await gql(Q_GEAENDERT, { q: `status:active AND updated_at:>'${iso}'`, a: after || null }), 'Wächter').products; },
  };
}

// ── Shop-Autopilot ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
/** Rein. runs = Läufe von HEUTE (UTC) {status, created_at}; gepatcht = main trägt LX-SEO-OHNE-MARKE-2112 ohne «Code WELCOME10». → { nullErlaubt, text } */
export function autopilotUrteil(runs, jetzt, gepatcht) {
  if (runs === null) return { nullErlaubt: false, text: 'Shop-Autopilot: Lage unklar (gh)' };
  if (runs.some(r => r.status !== 'completed')) return { nullErlaubt: false, text: 'Shop-Autopilot läuft gerade' };
  if (gepatcht) return { nullErlaubt: true, text: 'Shop-Autopilot auf main ohne Werbetext (LX-SEO-OHNE-MARKE-2112)' };
  if (jetzt.getUTCHours() >= SCHLUSS_UTC) return { nullErlaubt: false, text: `nach ${SCHLUSS_UTC}:00 UTC (ungepatchter Autopilot, nächster Lauf zu nah)` };
  if (!runs.length) return { nullErlaubt: false, text: 'ungepatchter Shop-Autopilot heute noch nicht gelaufen' };
  return { nullErlaubt: true, text: 'ungepatchter Shop-Autopilot heute fertig um ' + runs.map(r => (r.created_at || '').slice(11, 16)).sort().pop() + ' UTC' };
}
const ghStandard = args => { try { const p = spawnSync('gh', args, { encoding: 'utf8', timeout: 90000 }); return p.status === 0 ? p.stdout : null; } catch { return null; } };
/** Lage des Shop-Autopiloten über gh api (gh austauschbar für den Selbsttest). Fehlt eine Antwort, gilt NICHT «gepatcht» bzw. «unklar». */
export function autopilotLage(jetzt, gh = ghStandard) {
  const heute = jetzt.toISOString().slice(0, 10);
  const lauf = gh(['api', `repos/${REPO_GH}/actions/workflows/shop-autopilot.yml/runs?created=>=${heute}&per_page=20`, '--jq', '[.workflow_runs[] | {status, created_at}]']);
  let runs = null;
  try { runs = lauf === null ? null : JSON.parse(lauf).filter(r => (r.created_at || '').startsWith(heute)); } catch { runs = null; }
  const inhalt = gh(['api', `repos/${REPO_GH}/contents/automation/shop_autopilot.mjs?ref=main`, '--jq', '.content']);
  let gepatcht = false;
  if (inhalt) { const t = Buffer.from(inhalt.replace(/\s+/g, ''), 'base64').toString('utf8'); gepatcht = t.includes('LX-SEO-OHNE-MARKE-2112') && !t.includes('Code WELCOME10'); }
  return autopilotUrteil(runs, jetzt, gepatcht);
}

// ── Schreib-Sperre (flock, dieselbe Datei wie google_titel_2112) ───────────────────────────────────────────────────────────────────
/** Nimmt die Sperre über einen flock-Kindprozess, der sie hält, bis wir freigeben (oder sterben). → { ok, freigeben() } */
export function sperreNehmen(datei, wartenMs = 10000) {
  return new Promise(resolve => {
    let fertig = false;
    const k = spawn('flock', ['-n', '-E', '75', datei, 'sh', '-c', 'echo GEHALTEN; exec cat'], { stdio: ['pipe', 'pipe', 'ignore'] });
    const ende = (wert) => { if (!fertig) { fertig = true; clearTimeout(uhr); resolve(wert); } };
    const freigeben = () => new Promise(r => { if (k.exitCode !== null) return r(); k.once('exit', () => r()); try { k.stdin.end(); } catch { r(); } });
    const uhr = setTimeout(() => { try { k.kill('SIGKILL'); } catch { /* weg */ } ende({ ok: false, grund: 'flock antwortet nicht' }); }, wartenMs);
    k.stdout.on('data', b => { if (String(b).includes('GEHALTEN')) ende({ ok: true, freigeben }); });
    k.on('exit', code => ende({ ok: false, grund: code === 75 ? 'belegt' : `flock Exit ${code}` }));
    k.on('error', e => ende({ ok: false, grund: `flock fehlt (${e.code || e.message})` }));
  });
}
/** Hält jemand die Sperre? (ein zweiter flock -n scheitert mit 75) */
export const sperreGehalten = datei => spawnSync('flock', ['-n', '-E', '75', datei, 'true']).status === 75;

// ── Einordnen eines live gelesenen Produkts ────────────────────────────────────────────────────────────────────────────────────────
/** → { um, grund|null, neu, titelTeilGleich } ; ctx = { heute, sperrliste:Map, ledger:Map, scope:{wellen:Set, leer}, rueckhaltAus, autopilot } */
export function einordnen(p, ctx) {
  const k = klassifiziere(p.seo ? p.seo.description : null);
  const r = { um: k.id, grund: null, neu: null, titelTeilGleich: k.titelTeil ? k.titelTeil === p.title : null };
  const pid = pidVon(p.id);
  if (!k.id) { r.grund = k.klasse === 'F' ? 'kein-untermuster:F' : 'kein-untermuster'; return r; }
  const z = ZEILE[k.id];
  if (p.status !== 'ACTIVE') { r.grund = 'nicht-aktiv'; return r; }
  if ((p.tags || []).some(t => POD.test(String(t)))) { r.grund = 'pod'; return r; }
  const bis = ctx.sperrliste.get(pid);
  if (bis && bis >= ctx.heute) { r.grund = 'gesperrt'; return r; }
  if (!ctx.scope.wellen.has(z.welle)) { r.grund = 'aus:welle' + z.welle; return r; }
  if (z.id === 'E-leer' && !ctx.scope.leer) { r.grund = 'aus:leer'; return r; }
  if (z.welle === 2 && !ctx.rueckhaltAus && rueckhalt(pid)) { r.grund = 'rueckhalt'; return r; }
  const l = ctx.ledger.get(pid);
  if (l && l.letzter === 'zurueck') { r.grund = 'zurueckgenommen'; return r; }
  if (l && l.okZahl >= PINGPONG) { r.grund = 'pingpong'; return r; }
  if (typeof p.title !== 'string' || !p.title.trim()) { r.grund = 'titel-leer'; return r; }
  r.neu = neuText(p.title);
  if (!neuGueltig(r.neu)) { r.grund = 'neu-ungueltig'; return r; }
  if (r.neu === (p.seo ? p.seo.description : null)) { r.grund = 'schon-gleich'; return r; }
  if ((p.seo ? p.seo.title : null) === null && !ctx.autopilot.nullErlaubt) { r.grund = 'wartet-autopilot'; return r; }
  return r;
}

/** Kanarie: je Untermuster abwechselnd (mit/ohne SEO-Titel), fester Startwert 2112 → reproduzierbar. */
export function kanarieWahl(liste, n) {
  let a = 2112;
  const zufall = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const misch = a => { const b = [...a].sort((x, y) => (x.pid < y.pid ? -1 : 1)); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(zufall() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
  const gruppen = UNTERMUSTER.map(u => {
    const mit = misch(liste.filter(x => x.um === u.id && x.seoTitel !== null)), ohne = misch(liste.filter(x => x.um === u.id && x.seoTitel === null));
    const g = []; for (let i = 0; i < Math.max(mit.length, ohne.length); i++) { if (mit[i]) g.push(mit[i]); if (ohne[i]) g.push(ohne[i]); }
    return g;
  }).filter(g => g.length);
  const out = [];
  for (let runde = 0; out.length < n && gruppen.some(g => g.length > runde); runde++) for (const g of gruppen) if (g[runde] && out.length < n) out.push(g[runde]);
  return out;
}

// ── Läufe ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
const iso = d => d.toISOString().replace(/\.\d{3}Z$/, 'Z');
function scopeVon(cfg, frei) {
  const wellen = new Set(cfg.welleEnv.length ? cfg.welleEnv : [1]);
  if (!cfg.scharf) return { wellen, leer: cfg.leerEnv };
  return { wellen: new Set([...wellen].filter(w => frei && frei.wellen.has(w))), leer: cfg.leerEnv && !!(frei && frei.leer) };   // SCHARF: nur, was BEIDE erlauben
}
const statistik = zahlen => {
  if (!zahlen.length) return {};
  const s = [...zahlen].sort((a, b) => a - b), q = f => s[Math.min(s.length - 1, Math.floor(f * s.length))];
  return { n: s.length, min: s[0], p10: q(0.1), median: q(0.5), p90: q(0.9), max: s[s.length - 1] };
};

/** Gemeinsamer Teil: Export laden, Kandidaten wählen (nur aktivierte Untermuster), live lesen und einordnen. */
async function kandidatenLive(cfg, deps, scope, ctxBasis, log) {
  const ex = await ladeExport(cfg.export, deps.jetzt.getTime());
  const pool = ex.treffer.filter(t => { const z = ZEILE[t.um]; return scope.wellen.has(z.welle) && (t.um !== 'E-leer' || scope.leer); });
  const ergebnis = [];
  for (let i = 0; i < pool.length; i += 100) {
    const teil = pool.slice(i, i + 100);
    const live = new Map((await deps.api.lesen(teil.map(t => t.gid))).map(p => [p.id, p]));
    for (const t of teil) {
      const p = live.get(t.gid);
      if (!p) { ergebnis.push({ ...t, grund: 'weg', live: null }); continue; }
      const e = einordnen(p, ctxBasis);
      ergebnis.push({ ...t, live: p, um: e.um || t.um, grund: e.grund, neu: e.neu, titelTeilGleich: e.titelTeilGleich,
        seoTitel: p.seo ? p.seo.title : null, google: !!p.g, kontrolle: kontrolleTitel(t.pid), vid: p.v?.nodes?.[0]?.id ? pidVon(p.v.nodes[0].id) : null,
        dt: p.dt?.updatedAt || null, aktuellDesc: p.seo ? p.seo.description : null });
    }
    if (log && (i / 100) % 10 === 9) log(`   … ${Math.min(i + 100, pool.length)} von ${pool.length} live gelesen`);
  }
  return { ex, pool, ergebnis };
}

export async function trocken(cfg, deps) {
  const log = deps.log, jetzt = deps.jetzt, heute = iso(jetzt).slice(0, 10);
  if (!identitaetOk(await deps.api.identitaet())) { log('ABBRUCH: Shop-Identität nicht bestätigt — nichts gelesen'); return 1; }
  const frei = lesFreigabe(cfg.frei, heute), scope = scopeVon({ ...cfg, scharf: false }, frei);
  const autopilot = deps.autopilot(jetzt);
  const ctx = { heute, sperrliste: lesSperrliste(cfg.sperrliste), ledger: lesLedger(cfg.ledger), scope, rueckhaltAus: cfg.rueckhaltAus, autopilot };
  let k;
  try { k = await kandidatenLive(cfg, deps, scope, ctx, log); } catch (e) { log(`ABBRUCH: ${einzeilig(e.message).slice(0, 200)}`); return 1; }
  const { ex, ergebnis } = k;
  const zs = { zeit: iso(jetzt), export: { datei: cfg.export, zeit: ex.zeit, alter_h: Math.round(ex.alter_h * 10) / 10, produkte: ex.gesamt, zaehler: ex.zaehler },
    scope: { wellen: [...scope.wellen], leer: scope.leer }, autopilot, je_untermuster: {}, ausnahmen: {}, google: 0, seo_titel_null: 0, kontrolle_titel: { kandidat: 0, alle: 0 },
    titel_teil_aelter: 0, neu_laenge: {}, neu_treffer: { ellipse: 0, code: 0, prozent: 0, welcome10: 0 }, dt_monate: {}, kanarie: [], beispiele: [] };
  fs.mkdirSync(path.dirname(cfg.plan), { recursive: true });
  const plan = fs.openSync(cfg.plan, 'w');
  const kand = [];
  for (const e of ergebnis) {
    const u = zs.je_untermuster[e.um] || (zs.je_untermuster[e.um] = { export: ex.zaehler[e.um] || 0, live_gelesen: 0, kandidat: 0, google: 0, seo_titel_null: 0 });
    u.live_gelesen++;
    if (e.grund) zs.ausnahmen[e.grund] = (zs.ausnahmen[e.grund] || 0) + 1;
    else {
      kand.push(e); u.kandidat++;
      if (e.google) { zs.google++; u.google++; }
      if (e.seoTitel === null) { zs.seo_titel_null++; u.seo_titel_null++; }
      if (e.kontrolle) zs.kontrolle_titel.kandidat++;
      if (e.titelTeilGleich === false) zs.titel_teil_aelter++;
      if (/…\s*$/u.test(e.neu)) zs.neu_treffer.ellipse++;
      if (/\bCode\b/.test(e.neu)) zs.neu_treffer.code++;
      if (/%/.test(e.neu)) zs.neu_treffer.prozent++;
      if (/WELCOME10/i.test(e.neu)) zs.neu_treffer.welcome10++;
      const mon = (e.dt || 'ohne').slice(0, 7); zs.dt_monate[mon] = (zs.dt_monate[mon] || 0) + 1;
    }
    if (e.kontrolle) zs.kontrolle_titel.alle++;
    fs.writeSync(plan, JSON.stringify({ pid: e.pid, handle: e.handle, um: e.um, grund: e.grund, google: e.google, kontrolle_titel: e.kontrolle, seo_titel: e.seoTitel,
      titel_teil_gleich: e.titelTeilGleich, dt: e.dt, vid: e.vid, alt: e.aktuellDesc ?? e.desc, neu: e.neu }) + '\n');
  }
  fs.closeSync(plan);
  zs.neu_laenge = statistik(kand.map(e => e.neu.length));
  zs.kanarie = kanarieWahl(kand.filter(e => e.seoTitel !== null || autopilot.nullErlaubt), cfg.probe || 20).map(e => ({ pid: e.pid, handle: e.handle, um: e.um, seo_titel_null: e.seoTitel === null }));
  // 10 Beispiele: je Untermuster eines, dazu leerer SEO-Titel, älterer Titel-Teil, Google-Kanal
  const bsp = [], gesehen = new Set(), nimm = e => { if (e && !gesehen.has(e.pid) && bsp.length < 10) { gesehen.add(e.pid); bsp.push(e); } };
  for (const u of UNTERMUSTER) nimm(kand.find(e => e.um === u.id));
  nimm(kand.find(e => e.seoTitel === null)); nimm(kand.find(e => e.titelTeilGleich === false)); nimm(kand.find(e => e.google));
  for (const e of kand) nimm(e);
  zs.beispiele = bsp.map(e => ({ pid: e.pid, handle: e.handle, um: e.um, google: e.google, seo_titel: e.seoTitel, alt: e.aktuellDesc, neu: e.neu }));
  fs.writeFileSync(cfg.zusammenfassung, JSON.stringify(zs, null, 1));
  log(`TROCKENLAUF ${zs.zeit} (liest nur) · Export ${ex.zeit} (${zs.export.alter_h} h, ${ex.gesamt} Produkte) · Wellen ${[...scope.wellen].join(',')}${scope.leer ? ' + leer' : ''}`);
  log(`   Bestand laut Export: ` + UNTERMUSTER.map(u => `${u.id} ${ex.zaehler[u.id] || 0}`).join(' · ') + ` · F (nicht anfassen) ${ex.zaehler.F || 0}`);
  for (const id of UNTERMUSTER.map(u => u.id).filter(i => zs.je_untermuster[i])) { const u = zs.je_untermuster[id]; log(`   ${id.padEnd(12)} live ${u.live_gelesen} → Kandidaten ${u.kandidat} (Google ${u.google}, SEO-Titel leer ${u.seo_titel_null})`); }
  log(`   Ausnahmen: ${Object.entries(zs.ausnahmen).sort().map(([g, n]) => `${g} ${n}`).join(' · ') || 'keine'}`);
  log(`   Kandidaten ${kand.length} · Google-Kanal ${zs.google} · SEO-Titel leer ${zs.seo_titel_null} · Titel-Teil älter als der Titel ${zs.titel_teil_aelter} · ` +
      `Kontrollgruppe google_titel ${zs.kontrolle_titel.kandidat} (wird mitrepariert)`);
  log(`   Neuer Text: Länge ${JSON.stringify(zs.neu_laenge)} · endet auf «…» ${zs.neu_treffer.ellipse} · «Code» ${zs.neu_treffer.code} · «%» ${zs.neu_treffer.prozent} · WELCOME10 ${zs.neu_treffer.welcome10}`);
  log(`   Alter der kaputten Texte (description_tag.updatedAt): ${Object.entries(zs.dt_monate).sort().map(([m, n]) => `${m} ${n}`).join(' · ')}`);
  log(`   ${autopilot.text} → Produkte mit leerem SEO-Titel ${autopilot.nullErlaubt ? 'erlaubt' : 'warten'}`);
  log(`   Kanarie-Vorschau (PROBE=${cfg.probe || 20}): ` + zs.kanarie.map(k2 => `${k2.pid}[${k2.um}${k2.seo_titel_null ? ',leer' : ''}]`).join(' '));
  for (const b of zs.beispiele) log(`   ${b.pid} [${b.um}${b.google ? ', Google' : ''}${b.seo_titel === null ? ', SEO-Titel leer' : ''}]\n      alt «${b.alt}»\n      neu «${b.neu}»`);
  log(`FERTIG (trocken): ${kand.length} würden geschrieben · Plan ${cfg.plan} · Zusammenfassung ${cfg.zusammenfassung}` + (frei ? ` · Freigabe bis ${frei.bis}, Deckel ${frei.deckel}` : ' · keine gültige Freigabe'));
  return 0;
}

export async function scharf(cfg, deps) {
  const log = deps.log, jetzt = deps.jetzt, heute = iso(jetzt).slice(0, 10), lauf = iso(jetzt).replace(/[-:]/g, ''), uhr = deps.uhr || (() => new Date());
  const frei = lesFreigabe(cfg.frei, heute);
  if (!frei) { log(`KEINE FREIGABE: ${cfg.frei} fehlt, ohne bis= oder abgelaufen — nichts geschrieben`); return 11; }
  const sp = await deps.sperre.nehmen(cfg.sperre);
  if (!sp.ok) { log(`LÄUFT SCHON / SPERRE: ${sp.grund} (${cfg.sperre}) — nichts geschrieben`); return 12; }
  try {
    if (!deps.sperre.gehalten(cfg.sperre)) { log('ABBRUCH: Schreib-Sperre nicht gehalten — nichts geschrieben'); return 12; }
    if (!identitaetOk(await deps.api.identitaet())) { log('ABBRUCH: Shop-Identität nicht bestätigt — nichts geschrieben'); return 1; }
    const scope = scopeVon(cfg, frei);
    let deckel = frei.deckel;
    if (cfg.deckelEnv !== null) deckel = Math.min(deckel, cfg.deckelEnv);
    const ledger = lesLedger(cfg.ledger);
    let rest = Math.max(0, deckel - heuteOk(cfg.ledger, heute));
    if (frei.gesamt !== null) rest = Math.min(rest, Math.max(0, frei.gesamt - [...ledger.values()].filter(v => v.okZahl > 0).length));
    if (cfg.probe) rest = Math.min(rest, cfg.probe);
    if (rest <= 0) { log(`FERTIG: Deckel erreicht (Freigabe deckel ${frei.deckel}${frei.gesamt !== null ? `, gesamt ${frei.gesamt}` : ''}, heute ${heuteOk(cfg.ledger, heute)})`); return 0; }
    let ex;
    try { ex = await ladeExport(cfg.export, jetzt.getTime()); } catch (e) { log(`ABBRUCH: Export nicht lesbar (${einzeilig(e.message).slice(0, 120)})`); return 1; }
    if (ex.alter_h > EXPORT_MAX_H) { log(`ABBRUCH: Export ${cfg.export} ist ${Math.round(ex.alter_h)} h alt (> ${EXPORT_MAX_H} h) — python3 automation/seo_voll_audit.py`); return 1; }
    if (ex.gesamt < cfg.exportMin) { log(`ABBRUCH: Export unplausibel klein (${ex.gesamt} Produkte, erwartet > ${cfg.exportMin})`); return 1; }
    const autopilot = deps.autopilot(jetzt);
    const ctx = { heute, sperrliste: lesSperrliste(cfg.sperrliste), ledger, scope, rueckhaltAus: cfg.rueckhaltAus, autopilot };
    let reihe = ex.treffer.filter(t => { const z = ZEILE[t.um]; return scope.wellen.has(z.welle) && (t.um !== 'E-leer' || scope.leer); });
    const rueck = new Set(reihe.filter(t => ledger.get(t.pid)?.letzter === 'ok').map(t => t.pid));
    reihe.sort((a, b) => (rueck.has(b.pid) - rueck.has(a.pid)) || (a.pid.length - b.pid.length) || (a.pid < b.pid ? -1 : a.pid > b.pid ? 1 : 0));
    log(`START ${iso(jetzt)} SCHARF (Lauf ${lauf}): ${reihe.length} Treffer im Export ${ex.zeit} · Wellen ${[...scope.wellen].join(',') || '–'}${scope.leer ? ' + leer' : ''} · ` +
        `heute erlaubt ${rest}${cfg.probe ? ` (PROBE ${cfg.probe})` : ''} · aus dem Ledger bekannt ${rueck.size} (zuerst, live neu geprüft) · ${autopilot.text}`);
    if (!reihe.length) { log('FERTIG: nichts zu tun'); return 0; }
    if (cfg.probe) {   // Kanarie: erst alle live einordnen (nur lesen), dann verteilt wählen
      const vor = [];
      for (let i = 0; i < reihe.length && vor.length < 5000; i += 100) {
        const live = new Map((await deps.api.lesen(reihe.slice(i, i + 100).map(t => t.gid))).map(p => [p.id, p]));
        for (const t of reihe.slice(i, i + 100)) { const p = live.get(t.gid); if (p && !einordnen(p, ctx).grund) vor.push({ ...t, um: klassifiziere(p.seo?.description).id, seoTitel: p.seo ? p.seo.title : null }); }
      }
      reihe = kanarieWahl(vor, rest);
      log(`   PROBE: ${reihe.length} gewählt — ` + reihe.map(t => `${t.pid}[${t.um}${t.seoTitel === null ? ',leer' : ''}]`).join(' '));
    }
    const sicherung = path.join(cfg.ordner, `sicherung_${lauf}.jsonl`);
    let ok = 0, fehler = null, rueckfall = 0;
    const weg = {}, geschrieben = [];
    const paketN = cfg.paket || PAKET;
    for (let i = 0; i < reihe.length && ok < rest && !fehler; i += paketN) {
      if (i > 0) {   // je Paket neu: ein Autopilot-Lauf kann mitten in der Welle starten (Zeitplan driftet, gemessen 16.–21.12.: 12:44–17:33 UTC)
        const lage = deps.autopilot(uhr());
        if (lage.nullErlaubt !== ctx.autopilot.nullErlaubt) log(`   Autopilot-Lage geändert: ${lage.text} → leere SEO-Titel ${lage.nullErlaubt ? 'wieder erlaubt' : 'warten'}`);
        ctx.autopilot = lage;
      }
      const paket = reihe.slice(i, i + paketN);
      const live = new Map((await deps.api.lesen(paket.map(t => t.gid))).map(p => [p.id, p]));
      for (const t of paket) {
        if (ok >= rest || fehler) break;
        const p = live.get(t.gid);
        if (!p) { weg.weg = (weg.weg || 0) + 1; continue; }
        const e = einordnen(p, ctx);
        if (e.grund) { weg[e.grund] = (weg[e.grund] || 0) + 1; continue; }
        const seoTitel = p.seo ? p.seo.title : null, alt = p.seo ? p.seo.description : null, vid = p.v?.nodes?.[0]?.id ? pidVon(p.v.nodes[0].id) : '';
        zeileAnhaengen(sicherung, JSON.stringify({ lauf, zeit: iso(uhr()), pid: t.pid, gid: p.id, handle: p.handle, titel: p.title, seo_titel: seoTitel, seo_text: alt, neu: e.neu, um: e.um, vid }) + '\n', true);
        let antwort, grund = null;
        try { antwort = await deps.api.schreiben(p.id, { title: seoTitel, description: e.neu }); } catch (err) { grund = 'Transport: ' + einzeilig(err.message).slice(0, 100); }
        if (!grund && antwort?.userErrors?.length) grund = 'userErrors: ' + einzeilig(JSON.stringify(antwort.userErrors)).slice(0, 120);
        const pr = antwort?.product;
        if (!grund && (!pr || pr.id !== p.id)) grund = 'Antwort ohne Produkt';
        if (!grund && !(titelGleich(pr.seo?.title, seoTitel) || (pr.seo?.title === null && seoTitel === pr.title))) grund = `SEO-Titel nach dem Schreiben ${JSON.stringify(pr.seo?.title)} ≠ vorher ${JSON.stringify(seoTitel)}`;
        if (!grund && pr.seo?.description !== e.neu) grund = 'Beschreibung nach dem Schreiben ≠ neu';
        zeileAnhaengen(cfg.ledger, [iso(uhr()), lauf, t.pid, e.um, grund ? 'FEHLER ' + tsv(grund).slice(0, 160) : 'ok', vid, tsv(alt ?? '').slice(-40), tsv(e.neu)].join('\t') + '\n');
        if (grund) { fehler = { pid: t.pid, grund }; break; }
        ok++; if (rueck.has(t.pid)) rueckfall++;
        geschrieben.push({ pid: t.pid, gid: p.id, vid, neu: e.neu, seoTitel, um: e.um });
      }
      if ((i / paketN) % 8 === 7) log(`   … ${ok} geschrieben, übersprungen ${JSON.stringify(weg)}`);
    }
    // Stichprobe: frisch zurücklesen (nicht die Mutationsantwort)
    const probe = [...geschrieben].sort((a, b) => sha8(a.pid + lauf) - sha8(b.pid + lauf)).slice(0, 20);
    let gut = 0;
    if (probe.length) {
      const live = new Map((await deps.api.lesen(probe.map(g => g.gid))).map(p => [p.id, p]));
      for (const g of probe) { const p = live.get(g.gid); if (p && p.seo?.description === g.neu && (titelGleich(p.seo?.title, g.seoTitel) || (p.seo?.title === null && g.seoTitel === p.title))) gut++; }
    }
    const je = {}; for (const g of geschrieben) je[g.um] = (je[g.um] || 0) + 1;
    log(`${fehler ? 'ABBRUCH' : 'FERTIG'} ${iso(uhr())}: ${ok} geschrieben (Rücklesen gleich) ${JSON.stringify(je)} · davon Rückfall geheilt ${rueckfall} · übersprungen ${JSON.stringify(weg)} · ` +
        `Stichprobe frisch zurückgelesen ${gut}/${probe.length} · ${eimerBilanz.n}x Eimer gewartet` + (fehler ? ` · FEHLER bei ${fehler.pid}: ${fehler.grund}` : ''));
    if (cfg.probe && geschrieben.length) log('   Merchant-Nachweis (nach dem App-Abgleich): ' + geschrieben.map(g => `de~${MERCHANT_LABEL}~shopify_ZZ_${g.pid}_${g.vid}`).join(' '));
    if (fehler || gut < probe.length) return 1;
    if (!ok && Object.keys(weg).length && Object.keys(weg).every(g => g === 'wartet-autopilot')) return 10;
    return 0;
  } finally { await sp.freigeben(); }
}

export async function zurueck(cfg, deps) {
  const log = deps.log, uhr = deps.uhr || (() => new Date());
  let sp = null;
  if (cfg.scharf) {
    sp = await deps.sperre.nehmen(cfg.sperre);
    if (!sp.ok) { log(`LÄUFT SCHON / SPERRE: ${sp.grund} — Rückweg später`); return 12; }
  }
  try {
    if (!identitaetOk(await deps.api.identitaet())) { log('ABBRUCH: Shop-Identität nicht bestätigt'); return 1; }
    const sich = lesSicherungen(cfg.ordner), led = lesLedger(cfg.ledger);
    const ids = [...sich.keys()].filter(p => led.get(p)?.letzter === 'ok' && (!cfg.nur || cfg.nur.has(p)));
    let zur = 0, nicht = 0, titelAnders = 0, fehler = null;
    for (let i = 0; i < ids.length && !fehler; i += PAKET) {
      const teil = ids.slice(i, i + PAKET);
      const live = new Map((await deps.api.lesen(teil.map(p => sich.get(p).gid))).map(p => [p.id, p]));
      for (const pid of teil) {
        const s = sich.get(pid), p = live.get(s.gid), neu = led.get(pid).neu;
        if (!p || (p.seo ? p.seo.description : null) !== neu) { nicht++; continue; }    // live steht nicht mehr unser Wert → nicht anfassen
        zur++;
        // SEO-Titel: Standard = live (google_titel_2112 darf ihn seit der Heilung geändert haben); weicht er von der Sicherung ab, wird gezählt —
        // TITEL_ZURUECK=1 stellt den gesicherten mit zurück (z. B. nach einem verlorenen Titel). Shopify-null bei «Titel = Produkttitel» ist keine Abweichung.
        const seoLive = p.seo ? p.seo.title : null, gesichert = s.seo_titel ?? null;
        if (!(titelGleich(seoLive, gesichert) || (seoLive === null && gesichert === p.title))) titelAnders++;
        if (!cfg.scharf) continue;
        const seoTitel = cfg.titelZurueck ? gesichert : seoLive, alt = s.seo_text ?? null;
        let a, grund = null;
        try { a = await deps.api.schreiben(p.id, { title: seoTitel, description: alt }); } catch (err) { grund = 'Transport: ' + einzeilig(err.message).slice(0, 100); }
        if (!grund && a?.userErrors?.length) grund = 'userErrors';
        if (!grund && !(a?.product && (titelGleich(a.product.seo?.title, seoTitel) || (a.product.seo?.title === null && seoTitel === a.product.title))
          && titelGleich(a.product.seo?.description, alt))) grund = 'Rücklesen ungleich';
        zeileAnhaengen(cfg.ledger, [iso(uhr()), 'zurueck', pid, s.um || '', grund ? 'FEHLER Rückweg ' + tsv(grund) : 'zurueck', s.vid || '', tsv(neu).slice(-40), tsv(alt ?? '')].join('\t') + '\n');
        if (grund) { fehler = { pid, grund }; break; }
      }
    }
    log(`ZURÜCK ${cfg.scharf ? 'SCHARF' : 'TROCKEN'}: ${zur} ${cfg.scharf ? 'zurück' : 'würden zurück'}, ${nicht} nicht (live nicht mehr unser Wert) · SEO-Titel live ≠ Sicherung ${titelAnders}`
      + (titelAnders ? (cfg.titelZurueck ? ' (aus der Sicherung mit zurückgestellt)' : ' (bleibt live; TITEL_ZURUECK=1 stellt den gesicherten mit zurück)') : '')
      + (fehler ? ` · FEHLER bei ${fehler.pid}: ${fehler.grund}` : ''));
    return fehler ? 1 : 0;
  } finally { if (sp) await sp.freigeben(); }
}

/** Wächter: Produkte, die seit 48 h angelegt/geändert wurden. «neu kaputt» = Vorlage UND description_tag in den 48 h geschrieben (gemessen 21.12.:
 *  google_titel_2112 sendet die Beschreibung unverändert mit, description_tag.updatedAt bleibt dabei stehen); Rückfall = Ledger «ok», jetzt wieder kaputt. */
export async function pruefen(cfg, deps) {
  const log = deps.log, jetzt = deps.jetzt, seit = iso(new Date(jetzt.getTime() - FENSTER_H * 3.6e6));
  const led = lesLedger(cfg.ledger);
  const neuKaputt = [], rueckfall = [], info = { F: 0, leer: 0 };
  let gelesen = 0;
  try {
    if (!identitaetOk(await deps.api.identitaet())) throw new Unklar('Shop-Identität nicht bestätigt');
    for (let after = null, seiten = 0; seiten < 400; seiten++) {
      const d = await deps.api.geaendertSeit(seit, after);
      for (const p of d.nodes || []) {
        gelesen++;
        const k = klassifiziere(p.seo ? p.seo.description : null), pid = pidVon(p.id), neu = (p.dt?.updatedAt || '') >= seit;
        if (k.id && k.id !== 'E-leer') {
          if (led.get(pid)?.letzter === 'ok') rueckfall.push({ pid, handle: p.handle, um: k.id });
          else if (neu) neuKaputt.push({ pid, handle: p.handle, um: k.id, ende: (p.seo.description || '').slice(-28) });
        } else if (k.id === 'E-leer') { if ((p.createdAt || '') >= seit) info.leer++; } else if (k.klasse === 'F' && neu) info.F++;
      }
      if (!d.pageInfo?.hasNextPage) break;
      after = d.pageInfo.endCursor;
    }
  } catch (e) { log(`⚠️ ${WACHE_NAME}: unklar (${einzeilig(e.message).slice(0, 140)})`); return 3; }
  let bestand = '';
  try {
    if (fs.existsSync(cfg.export) && (jetzt.getTime() - fs.statSync(cfg.export).mtimeMs) / 3.6e6 <= EXPORT_MAX_H) {
      const ex = await ladeExport(cfg.export, jetzt.getTime()), z = ex.zaehler, a = UNTERMUSTER.filter(u => u.art === 'A-ende').reduce((s, u) => s + (z[u.id] || 0), 0);
      bestand = ` · Bestand (Export ${ex.zeit}): A ${a} · B ${z['B-clip'] || 0} · leer ${z['E-leer'] || 0} · F ${z.F || 0} · Werbetext ${(z['A-voll'] || 0) + (z['B-voll'] || 0)}`;
    }
  } catch { bestand = ''; }
  const je = {}; for (const x of neuKaputt) je[x.um] = (je[x.um] || 0) + 1;
  const geheilt = [...led.values()].filter(v => v.letzter === 'ok').length;
  const text = `${FENSTER_H} h: ${gelesen} Produkte geprüft · neu kaputt ${neuKaputt.length}${neuKaputt.length ? ' ' + JSON.stringify(je) : ''} · Rückfall ${rueckfall.length} · ` +
    `geheilt (Ledger) ${geheilt} · Info: F-Kürzung neu ${info.F}, leer neu ${info.leer}${bestand}`;
  if (neuKaputt.length || rueckfall.length) {
    const bsp = [...rueckfall.map(x => `${x.handle} (Rückfall ${x.um})`), ...neuKaputt.map(x => `${x.handle} «…${x.ende}»`)].slice(0, 3).join(', ');
    log(`⚠️ ${WACHE_NAME}: ${neuKaputt.length + rueckfall.length} neue kaputte Beschreibungen (${bsp}) · ${text} → node automation/seo_beschreibung_heilen.mjs (Trockenlauf), dann SCHARF=1 (Freigabe)`);
    return 1;
  }
  log(`${WACHE_NAME}: ok · ${text}`);
  return 0;
}

// ── Aufruf (steht VOR der Mutationsliste, damit die Mutationsprobe auch main() brechen kann) ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
export async function main(argv = process.argv.slice(2), env = process.env, basis = null) {   // basis = Attrappen-Abhängigkeiten (nur Selbsttest)
  const erlaubt = new Set(['--selbsttest', '--selbsttest-kern', '--pruefen', '--zurueck', '--hilfe', '--help']);
  const fremd = argv.filter(a => !erlaubt.has(a));
  if (fremd.length) { console.error(`Unbekannter Schalter: ${fremd.join(' ')} — erlaubt: ${[...erlaubt].join(', ')}`); return 2; }
  if (argv.includes('--hilfe') || argv.includes('--help')) { console.log('seo_beschreibung_heilen.mjs [--pruefen | --zurueck | --selbsttest]  (SCHARF=1, PROBE=N; Kopf der Datei)'); return 0; }
  if (argv.includes('--selbsttest-kern')) return (await selbsttestKern()) ? 0 : 1;
  if (argv.includes('--selbsttest')) {
    const a = await selbsttestKern();
    if (env.SUCHTEXT_MUTATION_EBENE === '1') return a ? 0 : 1;      // Rekursionssperre
    const b = a && mutationsprobe();
    console.log(a && b ? 'SELBSTTEST OK' : 'SELBSTTEST FEHLER');
    return a && b ? 0 : 1;
  }
  const cfg = konfig(env);
  const deps = basis || { api: mkApi({ env }), jetzt: new Date(), log: s => console.log(s), autopilot: autopilotLage, sperre: { nehmen: sperreNehmen, gehalten: sperreGehalten } };
  try {
    if (argv.includes('--pruefen')) return await pruefen(cfg, deps);
    if (argv.includes('--zurueck')) return await zurueck(cfg, deps);
    return cfg.scharf ? await scharf(cfg, deps) : await trocken(cfg, deps);
  } catch (e) {
    console.log(`${argv.includes('--pruefen') ? `⚠️ ${WACHE_NAME}: unklar` : 'ABBRUCH'} (${einzeilig(e?.message || 'unbekannt').slice(0, 200)})`);
    return argv.includes('--pruefen') ? 3 : 1;
  }
}

// ── Selbsttest (Attrappen-Shop, kein Netz) ─────────────────────────────────────────────────────────────────────────────────────────
const SHOP_ECHT = { name: 'LuxeStyle', myshopifyDomain: 'au3j0y-hq.myshopify.com', currencyCode: 'CHF', primaryDomain: { host: 'luxestyle.ch' } };
/** Attrappe mit der SEOInput-Regel: productUpdate ersetzt BEIDE seo-Felder; fehlendes/leeres Feld → null; SEO-Titel = Produkttitel → null. */
export function attrappe(produkte, opt = {}) {
  const store = new Map(produkte.map(p => [p.id, JSON.parse(JSON.stringify(p))]));
  const log = { mutationen: [], gelesen: 0 };
  const klon = p => JSON.parse(JSON.stringify(p));
  return {
    store, log,
    async identitaet() { return opt.shop || SHOP_ECHT; },
    async lesen(gids) { log.gelesen += gids.length; return gids.map(g => store.get(g)).filter(Boolean).map(klon); },
    async schreiben(gid, seo) {
      log.mutationen.push({ gid, seo: klon(seo) });
      if (opt.vorSchreiben) opt.vorSchreiben(gid, seo);
      if (opt.fehlerBei === gid) throw new Error('Netz weg (Attrappe)');
      if (opt.userErrorBei === gid) return { product: null, userErrors: [{ field: ['seo'], message: 'abgelehnt (Attrappe)' }] };
      const p = store.get(gid);
      if (opt.nichtSpeichern === gid) return { product: { id: gid, title: p.title, seo: { title: seo.title ?? null, description: seo.description ?? null } }, userErrors: [] };
      const leer = v => (v === undefined || v === null || v === '' ? null : v);
      p.seo = { title: leer(seo.title), description: leer(seo.description) };
      if (p.seo.title !== null && p.seo.title === p.title) p.seo.title = null;
      p.dt = { updatedAt: opt.jetztIso || '2026-12-21T19:00:00Z' };
      const a = { product: { id: gid, title: p.title, seo: klon(p.seo) }, userErrors: opt.userErrorMitProdukt === gid ? [{ field: ['seo'], message: 'teilweise (Attrappe)' }] : [] };
      return opt.antwortFaelschen ? opt.antwortFaelschen(a, gid) : a;
    },
    async geaendertSeit(seit, after) {
      if (opt.wachFehler) throw new Error('Netz weg (Attrappe)');
      const alle = [...store.values()].filter(p => p.status === 'ACTIVE' && (p.updatedAt || '') > seit).map(klon);
      const start = after ? Number(after) : 0, n = 2;
      return { nodes: alle.slice(start, start + n), pageInfo: { hasNextPage: start + n < alle.length, endCursor: String(start + n) } };
    },
  };
}
const A_VOLL = t => t + KOPF_A + REST_A;
const A_ENDE = (t, id) => t + KOPF_A + ZEILE[id].ende;
export function fixturen() {
  const P = (n, titel, seoTitel, desc, mehr = {}) => ({ id: `gid://shopify/Product/${n}`, handle: `h${n}`, title: titel, status: 'ACTIVE', tags: [], createdAt: '2026-06-01T00:00:00Z',
    updatedAt: '2026-12-21T10:00:00Z', seo: { title: seoTitel, description: desc }, dt: { updatedAt: '2026-08-01T00:00:00Z' }, g: true, v: { nodes: [{ id: `gid://shopify/ProductVariant/9${n}` }] }, ...mehr });
  const bVoll = (t, ctx) => t + KOPF_B + (ctx ? ` (${ctx})` : '') + REST_B;
  return [
    P(1000000001, 'Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones', 'Handyhalter in Pandaform für den Schreibtisch', A_ENDE('Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones', 'A-code')),
    P(1000000002, 'Satin-Seidenkissenbezug', null, A_ENDE('Satin-Seidenkissenbezug', 'A-mit')),
    P(1000000003, 'Mini-Ventilator mit Clip – leise', 'Mini-Ventilator', A_ENDE('Mini-Ventilator mit Clip', 'A-10')),           // Titel-Teil älter als der Titel
    P(1000000004, 'Thermobecher Edelstahl', 'Thermobecher', A_ENDE('Thermobecher Edelstahl', 'A-jetzt')),
    P(1000000005, 'Messerschärfer Profi', null, A_ENDE('Messerschärfer Profi', 'A-rueckgabe')),
    P(1000000006, 'Baseball-Cap Strass', 'Cap', A_ENDE('Baseball-Cap Strass', 'A-30tage')),
    P(1000000007, 'Relaxed-Fit Hoodie «Cosy» – mit Fell-Panel & Kordelzug', 'Hoodie Cosy', clipB(bVoll('Relaxed-Fit Hoodie «Cosy» – mit Fell-Panel & Kordelzug', 'Damenmode'), 158)),
    P(1000000008, 'Herrenuhr Chronograph Edelstahl mit Lederarmband und Datum', 'Herrenuhr', clipB(bVoll('Herrenuhr Chronograph Edelstahl mit Lederarmband und Datum', 'Uhren'), 145)),
    P(1000000009, 'UV-Schutzmaske', 'UV-Maske', null),                                                                            // E-leer
    P(1000000010, 'Schlüsselanhänger Meerjungfrau', 'Schlüsselanhänger', A_VOLL('Schlüsselanhänger Meerjungfrau')),                      // A-voll (Welle 2)
    P(1000000011, 'Bierkrug', 'Bierkrug Glas', bVoll('Bierkrug', 'Küche')),                                                         // B-voll (Welle 2)
    P(1000000012, 'Sport-Leggings', 'Leggings', 'Die Leggings aus Vier-Wege-Stretch-Gewebe bieten optimalen …'),                     // F: nie anfassen
    P(1000000013, 'Tasse POD', 'Tasse', A_ENDE('Tasse POD', 'A-code'), { tags: ['pod'] }),
    P(1000000014, 'Poster Printful', 'Poster', A_ENDE('Poster Printful', 'A-code'), { tags: ['Printful'] }),
    P(1000000015, 'Shirt gestalten', 'Shirt', A_ENDE('Shirt gestalten', 'A-code'), { tags: ['selbst-gestalten'] }),
    P(1000000016, 'Rizinusöl-Wickel', 'Rizinusöl-Wickel Schweiz', A_ENDE('Rizinusöl-Wickel', 'A-code')),                              // Sperrliste bis 2027-01-18
    P(1000000017, 'Ladestation 3-in-1', 'Ladestation', A_ENDE('Ladestation 3-in-1', 'A-code')),                                        // Sperrliste abgelaufen
    P(1000000018, 'Entwurf-Lampe', 'Lampe', A_ENDE('Entwurf-Lampe', 'A-code'), { status: 'DRAFT' }),
    P(1000000019, '   ', 'Ohne Titel', A_ENDE('Alter Titel', 'A-code')),                                                         // Produkttitel leer
    P(1000000020, 'Kette Gold', 'Kette', 'Kette Gold' + KOPF_A + '. Gratis-Versand ab CHF 50…'),                                     // Schnitt, den die Tabelle nicht kennt
    P(1000000021, 'Armbanduhr Damen', 'Uhr', clipB(bVoll('Armbanduhr Damen', 'Uhren'), 158).replace('Code W', 'Code X')),              // B-ähnlich, aber nicht rekonstruierbar
    P(1000000022, 'Code WELCOME10 Gutschein', 'Gutschein', A_ENDE('Code WELCOME10 Gutschein', 'A-code')),                              // neuer Text ungültig
    P(1000000023, 'Blumenvase Keramik', 'Blumenvase Keramik', A_ENDE('Blumenvase Keramik', 'A-mit')),                                  // SEO-Titel = Produkttitel → Shopify speichert null
    // Druck-Ware des Shops trägt den Tag der Druck-App, nicht «pod» (Prüfer 21.12.: 12 Printful-Produkte standen im Plan; DRUCK_TAGS in automation/druck_profil.py)
    P(1000000024, 'Schweiz-Sticker «Grüezi mitenand» · 1 Stück', 'Schweiz-Sticker Grüezi', A_ENDE('Schweiz-Sticker «Grüezi mitenand» · 1 Stück', 'A-code'),
      { tags: ['aufkleber', 'fertig-sticker', 'printful_personalized_product'] }),
    P(1000000025, 'Fotokissen mit eigenem Bild', null, A_ENDE('Fotokissen mit eigenem Bild', 'A-mit'), { tags: ['prodigi_personalized_product'] }),
  ];
}
const PID = n => `gid://shopify/Product/${n}`;

export async function selbsttestKern({ ausgabe = console.log } = {}) {
  const f = [];
  const ok = (name, b, det) => f.push([name, !!b, det]);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'suchtext-selbsttest-'));
  const echteOrdner = konfig(process.env).ordner, echterLedger = path.join(echteOrdner, 'ledger.tsv');
  const vorEcht = fs.existsSync(echterLedger) ? fs.statSync(echterLedger).size : -1, vorOrdner = fs.existsSync(echteOrdner);
  try {
    // 1) Tabelle: je Zeile Kanarie trifft genau diese Zeile, Gegenfall trifft sie nicht
    for (const u of UNTERMUSTER) {
      if (u.kanarie !== null) ok(`Kanarie ${u.id} trifft ${u.id}`, klassifiziere(u.kanarie).id === u.id, klassifiziere(u.kanarie).id);
      else ok(`Kanarie ${u.id} (null/leer) trifft ${u.id}`, klassifiziere(null).id === u.id && klassifiziere('  ').id === u.id);
      ok(`Gegenfall ${u.id} trifft ${u.id} NICHT`, klassifiziere(u.gegen).id !== u.id, klassifiziere(u.gegen).id);
    }
    ok('F (eigener Satz mit « …») ist kein Untermuster', klassifiziere('Die Leggings aus Vier-Wege-Stretch-Gewebe bieten optimalen …').id === null && klassifiziere('Die Leggings … optimalen …').klasse === 'F');
    ok('Handgeschriebener Text ist ok', klassifiziere('Elegante Herrenuhr mit Lederarmband.').klasse === 'ok');
    ok('B-clip mit n=145 (ältere Fassung) erkannt', klassifiziere(fixturen()[7].seo.description).id === 'B-clip');
    ok('B-clip mit n=120 (ausserhalb) NICHT erkannt', klassifiziere(clipB('Herrenuhr' + KOPF_B + ' (Uhren)' + REST_B, 120)).id === null);
    ok('A-Kopf doppelt → kein Untermuster', klassifiziere('X' + KOPF_A + KOPF_A + ZEILE['A-code'].ende).id === null);
    ok('A mit Zeilenumbruch im Titel-Teil → kein Untermuster', klassifiziere('X\nY' + KOPF_A + ZEILE['A-code'].ende).id === null);
    // 2) neuer Text: Quelle mkSeo, gültig, trifft kein Untermuster (Idempotenz), kein Code
    for (const p of fixturen()) if (p.title.trim()) {
      const n = neuText(p.title);
      if (!/WELCOME10/.test(p.title)) ok(`neuer Text gültig: ${p.title.slice(0, 30)}`, neuGueltig(n), n);
      ok(`neuer Text = mkSeo().description: ${p.title.slice(0, 20)}`, n === mkSeo(p.title).description);
    }
    ok('neuer Text mit WELCOME10 im Titel ungültig', !neuGueltig(neuText('Code WELCOME10 Gutschein')));
    ok('neuGueltig: über 155 Zeichen ungültig, derselbe Satz kürzer gültig', !neuGueltig('Langer Satz ' + 'mit vielen Wörtern '.repeat(8) + 'und Punkt.')
      && neuGueltig('Langer Satz ' + 'mit vielen Wörtern '.repeat(2) + 'und Punkt.'));
    ok('kontrolleTitel wie google_titel_2112 (sha1(str(pid)))', kontrolleTitel('15454384816513') === (parseInt(crypto.createHash('sha1').update('15454384816513').digest('hex').slice(0, 8), 16) % 10 === 0));
    // 3) Abläufe gegen die Attrappe
    const heute = '2026-12-21', jetzt = new Date('2026-12-21T19:00:00Z');
    const neuerOrdner = name => {
      const o = path.join(tmp, name); fs.mkdirSync(o, { recursive: true });
      const ex = path.join(o, 'export.jsonl');
      fs.writeFileSync(ex, fixturen().map(p => JSON.stringify({ id: p.id, handle: p.handle, title: p.title, seo: p.seo })).join('\n') + '\n');
      fs.writeFileSync(path.join(o, 'sperrliste.tsv'), `# pid\tbis\tgrund\n1000000016\t2027-01-18\tT0\n1000000017\t2026-12-01\tabgelaufen\n`);
      const cfg = konfig({ SUCHTEXT_ORDNER: path.join(o, 'ordner'), SUCHTEXT_PLAN: path.join(o, 'plan.jsonl'), SUCHTEXT_SPERRLISTE: path.join(o, 'sperrliste.tsv'),
        SUCHTEXT_EXPORT: ex, SUCHTEXT_SPERRE: path.join(o, 'sperre.lock') }, o);
      cfg.exportMin = 1;                                   // Attrappen-Export hat 23 Produkte
      return { o, cfg };
    };
    const frei = (cfg, text) => { fs.mkdirSync(cfg.ordner, { recursive: true }); fs.writeFileSync(cfg.frei, text); };
    const echteSperre = { nehmen: sperreNehmen, gehalten: sperreGehalten };
    const lauf = async (fn, cfg, api, mehr = {}) => {
      const zeilen = [];
      const rc = await fn({ ...cfg, ...(mehr.cfg || {}) }, { api, jetzt: mehr.jetzt || jetzt, uhr: () => mehr.jetzt || jetzt, log: s => zeilen.push(s), autopilot: mehr.autopilot || (() => ({ nullErlaubt: true, text: 'Attrappe: erlaubt' })),
        sperre: mehr.sperre || echteSperre });
      return { rc, zeilen, text: zeilen.join('\n') };
    };
    const exportAltern = cfg => { const t = (jetzt.getTime() - 3600e3) / 1000; fs.utimesSync(cfg.export, t, t); };
    // 3a) Trockenlauf schreibt nichts, Plan mit Gründen
    {
      const { cfg } = neuerOrdner('trocken'); exportAltern(cfg);
      const api = attrappe(fixturen());
      const r = await lauf(trocken, cfg, api);
      const plan = fs.readFileSync(cfg.plan, 'utf8').trim().split('\n').map(z => JSON.parse(z));
      const g = Object.fromEntries(plan.map(x => [x.pid, x.grund]));
      ok('Trockenlauf: Exit 0, keine Mutation', r.rc === 0 && api.log.mutationen.length === 0, r.text.slice(0, 200));
      ok('Trockenlauf: Kandidat A-code (1)', g['1000000001'] === null);
      ok('Trockenlauf: POD/Printful/selbst-gestalten ausgenommen', g['1000000013'] === 'pod' && g['1000000014'] === 'pod' && g['1000000015'] === 'pod');
      ok('Trockenlauf: Druck-App-Tags printful_personalized_product/prodigi_personalized_product ausgenommen', g['1000000024'] === 'pod' && g['1000000025'] === 'pod',
        `${g['1000000024']} ${g['1000000025']}`);
      ok('Trockenlauf: Sperrliste gilt bis einschliesslich, abgelaufen nicht', g['1000000016'] === 'gesperrt' && g['1000000017'] === null);
      ok('Trockenlauf: DRAFT ausgenommen', g['1000000018'] === 'nicht-aktiv');
      ok('Trockenlauf: Titel leer ausgenommen', g['1000000019'] === 'titel-leer');
      ok('Trockenlauf: neuer Text ungültig ausgenommen', g['1000000022'] === 'neu-ungueltig');
      ok('Trockenlauf: E-leer und Welle 2 stehen nicht im Plan (aus)', !('1000000009' in g) && !('1000000010' in g) && !('1000000011' in g));
      ok('Trockenlauf: F/unbekannter Schnitt/nicht rekonstruierbar nicht im Plan', !('1000000012' in g) && !('1000000020' in g) && !('1000000021' in g));
      ok('Trockenlauf: Zusammenfassung geschrieben', fs.existsSync(cfg.zusammenfassung));
      ok('Trockenlauf: Zusammenfassung zählt Kontrollgruppe und Google', /Kontrollgruppe google_titel/.test(r.text) && /Google-Kanal/.test(r.text));
      ok('Trockenlauf: Ledger/Sicherung nicht angelegt', !fs.existsSync(cfg.ledger) && (!fs.existsSync(cfg.ordner) || !fs.readdirSync(cfg.ordner).some(n => n.startsWith('sicherung_'))));
    }
    // 3b) SCHARF ohne/abgelaufene Freigabe → 11, nichts geschrieben
    {
      const { cfg } = neuerOrdner('ohnefrei'); exportAltern(cfg);
      const api = attrappe(fixturen());
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('SCHARF ohne Freigabe: Exit 11, keine Mutation', r.rc === 11 && api.log.mutationen.length === 0, r.text);
      frei(cfg, 'bis=2026-12-20\ndeckel=100\n');
      const r2 = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('SCHARF mit abgelaufener Freigabe: Exit 11, keine Mutation', r2.rc === 11 && api.log.mutationen.length === 0, r2.text);
    }
    // 3c) SCHARF Hauptweg: Sicherung VOR der Mutation, Titel bleibt, Ledger, Idempotenz, Sperre gehalten
    {
      const { cfg } = neuerOrdner('haupt'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      let sicherungVorher = true, sperreWaehrend = true;
      const api = attrappe(fixturen(), { vorSchreiben: gid => {
        const s = fs.readdirSync(cfg.ordner).filter(n => n.startsWith('sicherung_')).map(n => fs.readFileSync(path.join(cfg.ordner, n), 'utf8')).join('');
        if (!s.includes(`"pid":"${gid.split('/').pop()}"`)) sicherungVorher = false;
        if (!sperreGehalten(cfg.sperre)) sperreWaehrend = false;
      } });
      const vorTitel = Object.fromEntries([...api.store.values()].map(p => [p.id, p.seo.title]));
      const r = await lauf(scharf, { ...cfg, scharf: true, export: cfg.export }, api, { cfg: { } });
      const geschrieben = new Set(api.log.mutationen.map(m => m.gid));
      const soll = ['1000000001', '1000000002', '1000000003', '1000000004', '1000000005', '1000000006', '1000000007', '1000000008', '1000000017', '1000000023'].map(PID);
      ok('SCHARF: Exit 0', r.rc === 0, r.text.slice(-300));
      ok('SCHARF: genau die Kandidaten geschrieben', soll.every(g => geschrieben.has(g)) && geschrieben.size === soll.length, [...geschrieben].join(','));
      ok('SCHARF: Sicherungszeile stand VOR jeder Mutation in der Datei', sicherungVorher);
      ok('SCHARF: Schreib-Sperre während des Schreibens gehalten', sperreWaehrend);
      ok('SCHARF: Sperre danach wieder frei', !sperreGehalten(cfg.sperre));
      ok('SCHARF: jede Mutation sendet title UND description', api.log.mutationen.every(m => Object.hasOwn(m.seo, 'title') && Object.hasOwn(m.seo, 'description')));
      ok('SCHARF: SEO-Titel bleibt (Codex-Falle) — vorhandener Titel', api.store.get(PID(1000000001)).seo.title === vorTitel[PID(1000000001)]);
      ok('SCHARF: SEO-Titel bleibt — null bleibt null', api.store.get(PID(1000000002)).seo.title === null && api.store.get(PID(1000000005)).seo.title === null);
      ok('SCHARF: SEO-Titel = Produkttitel → null ist kein Fehler', api.store.get(PID(1000000023)).seo.title === null && r.rc === 0);
      ok('SCHARF: Beschreibung = mkSeo(Titel)', api.store.get(PID(1000000003)).seo.description === neuText('Mini-Ventilator mit Clip – leise'));
      ok('SCHARF: F/POD/Sperrliste/DRAFT/E/Welle 2 unberührt', ['1000000012', '1000000013', '1000000014', '1000000015', '1000000016', '1000000018', '1000000009', '1000000010', '1000000011', '1000000019', '1000000022', '1000000024', '1000000025'].every(n => !geschrieben.has(PID(n))));
      const led = lesLedger(cfg.ledger);
      ok('SCHARF: Ledger «ok» je geschriebenem Produkt', soll.every(g => led.get(g.split('/').pop())?.letzter === 'ok'));
      ok('SCHARF: Stichprobe frisch zurückgelesen voll', /Stichprobe frisch zurückgelesen (\d+)\/\1/.test(r.text), r.text.slice(-200));
      const n0 = api.log.mutationen.length;
      const r2 = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('SCHARF zweiter Lauf: schreibt nichts doppelt', api.log.mutationen.length === n0 && r2.rc === 0, r2.text.slice(-200));
      // Codex-Falle in der Attrappe selbst nachgewiesen: nur description gesendet → SEO-Titel weg (sonst wäre der Test oben wertlos)
      const a2 = attrappe(fixturen());
      await a2.schreiben(PID(1000000001), { description: 'x' });
      ok('Attrappe bildet die Codex-Falle ab (nur description → SEO-Titel null)', a2.store.get(PID(1000000001)).seo.title === null);
      // Rückweg: trocken zählt, SCHARF stellt nur zurück, wo live noch unser Wert steht; danach «zurueckgenommen»
      api.store.get(PID(1000000004)).seo.description = 'Von Hand geändert nach der Heilung.';
      const z0 = await lauf(zurueck, cfg, api);
      ok('Rückweg trocken: zählt, schreibt nichts', z0.rc === 0 && api.log.mutationen.length === n0 && /9 würden zurück, 1 nicht/.test(z0.text), z0.text);
      const z1 = await lauf(zurueck, { ...cfg, scharf: true, nur: new Set(['1000000001', '1000000004']) }, api);
      ok('Rückweg NUR=…: nur unser Wert zurück, fremde Änderung bleibt', z1.rc === 0 && api.store.get(PID(1000000001)).seo.description === A_ENDE('Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones', 'A-code')
        && api.store.get(PID(1000000004)).seo.description === 'Von Hand geändert nach der Heilung.', z1.text);
      ok('Rückweg: SEO-Titel bleibt', api.store.get(PID(1000000001)).seo.title === vorTitel[PID(1000000001)]);
      const n1 = api.log.mutationen.length;
      const r3 = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('Nach dem Rückweg: «zurueckgenommen» wird nicht wieder geheilt', api.log.mutationen.length === n1 && /zurueckgenommen/.test(r3.text), r3.text.slice(-250));
      // Rückweg und verlorener SEO-Titel (Prüfer 21.12.): Standard = Live-Titel (google_titel_2112 darf ihn geändert haben), der Rückweg ZÄHLT die Abweichung zur Sicherung,
      // TITEL_ZURUECK=1 stellt den gesicherten Titel mit zurück. Shopify-null bei «Titel = Produkttitel» (1000000023) ist keine Abweichung.
      api.store.get(PID(1000000003)).seo.title = null; api.store.get(PID(1000000006)).seo.title = null;
      const zt = await lauf(zurueck, cfg, api);
      ok('Rückweg trocken: zählt SEO-Titel live ≠ Sicherung (2 verlorene, Shopify-null zählt nicht)', /SEO-Titel live ≠ Sicherung 2\b/.test(zt.text), zt.text);
      const zt1 = await lauf(zurueck, { ...cfg, scharf: true, titelZurueck: true, nur: new Set(['1000000003']) }, api);
      ok('Rückweg TITEL_ZURUECK=1: gesicherter SEO-Titel wieder da, Beschreibung alt', zt1.rc === 0 && api.store.get(PID(1000000003)).seo.title === 'Mini-Ventilator'
        && api.store.get(PID(1000000003)).seo.description === A_ENDE('Mini-Ventilator mit Clip', 'A-10'), zt1.text);
      const zt2 = await lauf(zurueck, { ...cfg, scharf: true, nur: new Set(['1000000006']) }, api);
      ok('Rückweg ohne Schalter: SEO-Titel bleibt live (hier null), nur die Beschreibung kommt zurück', zt2.rc === 0 && api.store.get(PID(1000000006)).seo.title === null
        && api.store.get(PID(1000000006)).seo.description === A_ENDE('Baseball-Cap Strass', 'A-30tage'), zt2.text);
    }
    // 3d) Rücklesen schlägt fehl → Abbruch, kein weiterer Schreibvorgang; Titel-Rücklesen; userErrors; Transportfehler
    for (const [name, opt] of [
      ['Beschreibung', { antwortFaelschen: (a, gid) => (gid === PID(1000000002) ? { ...a, product: { ...a.product, seo: { ...a.product.seo, description: 'anders' } } } : a) }], // zgh:seo-teil-absichtlich (Testattrappe)
      ['SEO-Titel', { antwortFaelschen: (a, gid) => (gid === PID(1000000002) ? { ...a, product: { ...a.product, seo: { ...a.product.seo, title: 'Fremd' } } } : a) }], // zgh:seo-teil-absichtlich (Testattrappe)
      ['userErrors', { userErrorBei: PID(1000000002) }],
      ['userErrors trotz Produkt in der Antwort', { userErrorMitProdukt: PID(1000000002) }],
      ['Transport', { fehlerBei: PID(1000000002) }],
    ]) {
      const { cfg } = neuerOrdner('fehler-' + name); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const api = attrappe(fixturen(), opt);
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok(`Abbruch (${name}): Exit 1, nach dem Fehler keine weitere Mutation`, r.rc === 1 && api.log.mutationen.length === 2 && api.log.mutationen[1].gid === PID(1000000002), `${r.rc} ${api.log.mutationen.length} ${r.text.slice(-160)}`);
      ok(`Abbruch (${name}): Ledger trägt FEHLER`, lesLedger(cfg.ledger).get('1000000002')?.letzter?.startsWith('FEHLER'));
    }
    // 3d') Antwort sagt «gespeichert», der Laden zeigt den alten Text → die frische Stichprobe muss es merken
    {
      const { cfg } = neuerOrdner('still'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const api = attrappe(fixturen(), { nichtSpeichern: PID(1000000003) });
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('Stille Nicht-Speicherung: Stichprobe frisch zurückgelesen < alle → Exit 1', r.rc === 1 && /Stichprobe frisch zurückgelesen 9\/10/.test(r.text), r.text.slice(-250));
    }
    // 3e) Deckel, gesamt, PROBE (verteilt)
    {
      const { cfg } = neuerOrdner('deckel'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=2\n`);
      const api = attrappe(fixturen());
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      const r2 = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('Tagesdeckel: genau 2, zweiter Lauf «Deckel erreicht»', api.log.mutationen.length === 2 && r.rc === 0 && /Deckel erreicht/.test(r2.text), `${api.log.mutationen.length} ${r2.text}`);
      const { cfg: c2 } = neuerOrdner('gesamt'); exportAltern(c2); frei(c2, `bis=${heute}\ndeckel=100\ngesamt=3\n`);
      const a2 = attrappe(fixturen());
      await lauf(scharf, { ...c2, scharf: true }, a2);
      ok('gesamt=3: höchstens 3 Produkte insgesamt', a2.log.mutationen.length === 3);
      const { cfg: c3 } = neuerOrdner('probe'); exportAltern(c3); frei(c3, `bis=${heute}\ndeckel=100\n`);
      const a3 = attrappe(fixturen());
      const r3 = await lauf(scharf, { ...c3, scharf: true, probe: 4 }, a3);
      const um = new Set(a3.log.mutationen.map(m => klassifiziere(fixturen().find(p => p.id === m.gid).seo.description).id));
      ok('PROBE=4: 4 Produkte aus 4 verschiedenen Untermustern', a3.log.mutationen.length === 4 && um.size === 4, `${a3.log.mutationen.length} ${[...um]} ${r3.text.slice(-120)}`);
      ok('PROBE: Merchant-IDs gedruckt', /de~CHF_99383214465~shopify_ZZ_\d+_9\d+/.test(r3.text));
      ok('DECKEL aus der Umgebung macht enger', (await (async () => { const { cfg: c4 } = neuerOrdner('deckelenv'); exportAltern(c4); frei(c4, `bis=${heute}\ndeckel=100\n`); const a4 = attrappe(fixturen()); await lauf(scharf, { ...c4, scharf: true, deckelEnv: 1 }, a4); return a4.log.mutationen.length; })()) === 1);
    }
    // 3f) Autopilot: leere SEO-Titel warten, vorhandene werden geschrieben; Urteil rein
    {
      const { cfg } = neuerOrdner('autopilot'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const api = attrappe(fixturen());
      const r = await lauf(scharf, { ...cfg, scharf: true }, api, { autopilot: () => ({ nullErlaubt: false, text: 'Attrappe: läuft' }) });
      const g = new Set(api.log.mutationen.map(m => m.gid));
      ok('Autopilot läuft: leere SEO-Titel warten', !g.has(PID(1000000002)) && !g.has(PID(1000000005)) && /wartet-autopilot/.test(r.text), r.text.slice(-200));
      ok('Autopilot läuft: Produkte MIT SEO-Titel werden geschrieben', g.has(PID(1000000001)) && g.has(PID(1000000007)));
      // je Paket neu prüfen: ein Autopilot-Lauf kann mitten in der Welle starten (Prüfer 21.12.: Zeitplan driftet, Läufe 16.–21.12. zwischen 12:44 und 17:33 UTC)
      const { cfg: cp } = neuerOrdner('autopilot-paket'); exportAltern(cp); frei(cp, `bis=${heute}\ndeckel=100\n`);
      const ap = attrappe(fixturen());
      let aufrufe = 0;
      const rp = await lauf(scharf, { ...cp, scharf: true, paket: 2 }, ap,
        { autopilot: () => (++aufrufe <= 2 ? { nullErlaubt: true, text: 'Attrappe: frei' } : { nullErlaubt: false, text: 'Attrappe: Lauf gestartet' }) });
      const gp = new Set(ap.log.mutationen.map(m => m.gid));
      ok('Autopilot startet mitten im Lauf: leerer SEO-Titel aus Paket 1 geschrieben, aus Paket 3 wartet er', gp.has(PID(1000000002)) && !gp.has(PID(1000000005))
        && gp.has(PID(1000000006)) && /wartet-autopilot/.test(rp.text), `${aufrufe} ${rp.text.slice(-220)}`);
      ok('Autopilot: Lage wird je Paket neu gelesen (nicht nur am Start)', aufrufe >= 3, aufrufe);
      const j = new Date('2026-12-21T19:00:00Z'), j22 = new Date('2026-12-21T22:05:00Z');
      ok('Urteil: Lauf aktiv → nein', !autopilotUrteil([{ status: 'in_progress' }], j, true).nullErlaubt);
      ok('Urteil: gepatcht, kein Lauf → ja', autopilotUrteil([], j, true).nullErlaubt);
      ok('Urteil: ungepatcht, heute fertig, vor 22 → ja', autopilotUrteil([{ status: 'completed', created_at: '2026-12-21T16:10:40Z' }], j, false).nullErlaubt);
      ok('Urteil: ungepatcht, nach 22 → nein', !autopilotUrteil([{ status: 'completed', created_at: '2026-12-21T16:10:40Z' }], j22, false).nullErlaubt);
      ok('Urteil: ungepatcht, heute kein Lauf → nein', !autopilotUrteil([], j, false).nullErlaubt);
      ok('Urteil: gh unklar → nein', !autopilotUrteil(null, j, true).nullErlaubt);
      // autopilotLage mit Attrappen-gh (kein Netz): Patch-Erkennung am Inhalt von main, Läufe nur von heute, fehlende Antwort nie «gepatcht»/«frei»
      const b64 = s => Buffer.from(s).toString('base64').replace(/(.{60})/g, '$1\n');
      const lage = (runs, inhalt, t = j) => autopilotLage(t, args => (String(args[1]).includes('/runs?') ? runs : inhalt));
      const gepatchtInhalt = b64('// LX-SEO-OHNE-MARKE-2112\nconst beschreibung = (p.seo && p.seo.description) || "";'), altInhalt = b64('desc: `… sichere Zahlung. Code WELCOME10 für –10 %.`');
      const beides = b64('// LX-SEO-OHNE-MARKE-2112\nconst alt = "Code WELCOME10";');
      ok('Lage: main gepatcht, heute kein Lauf → leere SEO-Titel erlaubt', lage('[]', gepatchtInhalt).nullErlaubt === true);
      ok('Lage: Inhalt von main nicht lesbar (gh null) → nicht «gepatcht»', lage('[]', null).nullErlaubt === false);
      ok('Lage: Marke UND «Code WELCOME10» im Inhalt → nicht «gepatcht»', lage('[]', beides).nullErlaubt === false);
      ok('Lage: ohne Marke → nicht «gepatcht»', lage('[]', altInhalt).nullErlaubt === false);
      ok('Lage: Lauf heute aktiv → warten, auch gepatcht', lage(JSON.stringify([{ status: 'in_progress', created_at: '2026-12-21T16:10:00Z' }]), gepatchtInhalt).nullErlaubt === false);
      ok('Lage: Lauf von GESTERN zählt nicht als «heute fertig»', lage(JSON.stringify([{ status: 'completed', created_at: '2026-12-20T16:10:00Z' }]), altInhalt).nullErlaubt === false);
      ok('Lage: ungepatcht, heute fertig, vor 22 → erlaubt (Gegenprobe)', lage(JSON.stringify([{ status: 'completed', created_at: '2026-12-21T16:10:00Z' }]), altInhalt).nullErlaubt === true);
      ok('Lage: Läufe nicht lesbar (gh null) → unklar, nie erlaubt', lage(null, gepatchtInhalt).nullErlaubt === false);
    }
    // 3g) Schreib-Sperre: ein anderer hält sie → 12, nichts geschrieben
    {
      const { cfg } = neuerOrdner('sperre'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const halter = spawn('flock', [cfg.sperre, 'sleep', '30'], { stdio: 'ignore' });
      for (let i = 0; i < 50 && !sperreGehalten(cfg.sperre); i++) await warteStd(50);
      const api = attrappe(fixturen());
      const gehaltenVorher = sperreGehalten(cfg.sperre);
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      const z = await lauf(zurueck, { ...cfg, scharf: true }, api);
      halter.kill('SIGKILL');
      ok('Sperre belegt (Gegenprobe: ein fremder flock hält sie)', gehaltenVorher);
      ok('Sperre belegt: Exit 12, keine Mutation', r.rc === 12 && api.log.mutationen.length === 0, r.text);
      ok('Rückweg bei belegter Sperre: Exit 12', z.rc === 12 && api.log.mutationen.length === 0, z.text);
      const vorgetaeuscht = { nehmen: async () => ({ ok: true, freigeben: async () => {} }), gehalten: () => false };
      const r2 = await lauf(scharf, { ...cfg, scharf: true }, attrappe(fixturen()), { sperre: vorgetaeuscht });
      ok('Sperre «genommen», aber nicht gehalten: Exit 12', r2.rc === 12, r2.text);
    }
    // 3h) Identität, Export-Alter
    {
      const { cfg } = neuerOrdner('identitaet'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const api = attrappe(fixturen(), { shop: { ...SHOP_ECHT, myshopifyDomain: 'anderer.myshopify.com' } });
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('Fremder Shop: Exit 1, keine Mutation', r.rc === 1 && api.log.mutationen.length === 0, r.text);
      const { cfg: c2 } = neuerOrdner('alt'); frei(c2, `bis=${heute}\ndeckel=100\n`);
      const t = (jetzt.getTime() - 40 * 3600e3) / 1000; fs.utimesSync(c2.export, t, t);
      const a2 = attrappe(fixturen());
      const r2 = await lauf(scharf, { ...c2, scharf: true }, a2);
      ok('Export > 30 h: Exit 1, keine Mutation', r2.rc === 1 && a2.log.mutationen.length === 0 && /h alt/.test(r2.text), r2.text);
      const { cfg: c3 } = neuerOrdner('klein'); exportAltern(c3); frei(c3, `bis=${heute}\ndeckel=100\n`);
      const a3 = attrappe(fixturen());
      const r3 = await lauf(scharf, { ...c3, scharf: true, exportMin: 100 }, a3);
      ok('Export unplausibel klein (25 Produkte < 100): Exit 1, keine Mutation', r3.rc === 1 && a3.log.mutationen.length === 0 && /unplausibel klein/.test(r3.text), r3.text);
    }
    // 3i) E-leer und Welle 2 nur mit Freigabe UND Schalter; Rückhaltegruppe
    {
      const { cfg } = neuerOrdner('welle2'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\nwellen=1,2\nleer=ja\n`);
      const api = attrappe(fixturen());
      await lauf(scharf, { ...cfg, scharf: true }, api);
      const g = new Set(api.log.mutationen.map(m => m.gid));
      ok('Freigabe wellen=1,2 + leer=ja, aber Umgebung Standard: E/Welle 2 bleiben aus', !g.has(PID(1000000009)) && !g.has(PID(1000000010)) && !g.has(PID(1000000011)));
      const { cfg: c2 } = neuerOrdner('welle2b'); exportAltern(c2); frei(c2, `bis=${heute}\ndeckel=100\n`);
      const a2 = attrappe(fixturen());
      await lauf(scharf, { ...c2, scharf: true, welleEnv: [1, 2], leerEnv: true }, a2);
      const g2 = new Set(a2.log.mutationen.map(m => m.gid));
      ok('Umgebung WELLE=1,2 + MIT_LEER=1, aber Freigabe Standard: E/Welle 2 bleiben aus', !g2.has(PID(1000000009)) && !g2.has(PID(1000000010)) && !g2.has(PID(1000000011)));
      const { cfg: c3 } = neuerOrdner('welle2c'); exportAltern(c3); frei(c3, `bis=${heute}\ndeckel=100\nwellen=1,2\nleer=ja\n`);
      const a3 = attrappe(fixturen());
      await lauf(scharf, { ...c3, scharf: true, welleEnv: [1, 2], leerEnv: true, rueckhaltAus: true }, a3);
      const g3 = new Set(a3.log.mutationen.map(m => m.gid));
      ok('Beide erlauben: E-leer und Welle 2 werden geschrieben', g3.has(PID(1000000009)) && g3.has(PID(1000000010)) && g3.has(PID(1000000011)));
      let rh = 1000000101, nrh = 1000000101;
      while (!rueckhalt(String(rh))) rh++;
      while (rueckhalt(String(nrh))) nrh++;
      const ctx = { heute, sperrliste: new Map(), ledger: new Map(), scope: { wellen: new Set([1, 2]), leer: false }, rueckhaltAus: false, autopilot: { nullErlaubt: true } };
      ok('Rückhaltegruppe Welle 2: ausgenommen', einordnen({ ...fixturen()[9], id: PID(rh) }, ctx).grund === 'rueckhalt', rh);
      ok('Rückhaltegruppe Welle 2: Gegenprobe (pid ausserhalb) wird Kandidat', einordnen({ ...fixturen()[9], id: PID(nrh) }, ctx).grund === null, nrh);
      ok('Rückhaltegruppe gilt NICHT für Welle 1', einordnen({ ...fixturen()[0], id: PID(rh) }, ctx).grund === null);
      ok('Rückhaltegruppe: RUECKHALT=aus schaltet sie ab', einordnen({ ...fixturen()[9], id: PID(rh) }, { ...ctx, rueckhaltAus: true }).grund === null);
      // reine Einordnung: jede Ausnahme hat einen Fall, in dem NUR sie entscheidet (die Vorfilter in Trockenlauf/SCHARF würden sie sonst verdecken)
      const c1 = { ...ctx, scope: { wellen: new Set([1]), leer: false } };
      ok('einordnen: Welle 2 ohne Bereich → aus:welle2', einordnen({ ...fixturen()[9], id: PID(nrh) }, c1).grund === 'aus:welle2');
      ok('einordnen: E-leer ohne Bereich → aus:leer', einordnen(fixturen()[8], c1).grund === 'aus:leer');
      ok('einordnen: E-leer mit Bereich → Kandidat', einordnen(fixturen()[8], { ...c1, scope: { wellen: new Set([1]), leer: true } }).grund === null);
      ok('einordnen: Sperrliste bis = heute gilt noch (einschliesslich)', einordnen(fixturen()[0], { ...c1, sperrliste: new Map([['1000000001', heute]]) }).grund === 'gesperrt');
      ok('einordnen: Sperrliste bis = gestern gilt nicht mehr', einordnen(fixturen()[0], { ...c1, sperrliste: new Map([['1000000001', '2026-12-20']]) }).grund === null);
    }
    // 3j) Rückfall und Pingpong
    {
      const { cfg } = neuerOrdner('pingpong'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const api = attrappe(fixturen());
      await lauf(scharf, { ...cfg, scharf: true }, api);
      const kaputt = A_ENDE('Panda Handyhalter – süsser Schreibtisch-Ständer für Smartphones', 'A-code');
      api.store.get(PID(1000000001)).seo.description = kaputt;
      const n0 = api.log.mutationen.length;
      const r = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('Rückfall: wird zuerst wieder geheilt', api.log.mutationen.length === n0 + 1 && api.log.mutationen[n0].gid === PID(1000000001) && /Rückfall geheilt 1/.test(r.text), r.text.slice(-300));
      api.store.get(PID(1000000001)).seo.description = kaputt;
      const r2 = await lauf(scharf, { ...cfg, scharf: true }, api);
      ok('Pingpong: nach zwei Heilungen nicht mehr automatisch', api.log.mutationen.length === n0 + 1 && /pingpong/.test(r2.text), r2.text.slice(-200));
    }
    // 3k) Wächter
    {
      const { cfg } = neuerOrdner('waechter');
      const neu = '2026-12-21T12:00:00Z', alt = '2026-10-01T00:00:00Z';
      const prod = [
        { ...fixturen()[0], updatedAt: neu, dt: { updatedAt: alt } },                                                // alt kaputt, nur angefasst (google_titel) → kein Alarm
        { ...fixturen()[11], updatedAt: neu, dt: { updatedAt: neu } },                                                // F neu → nur Info
      ];
      const r = await lauf(pruefen, cfg, attrappe(prod));
      // Zeilenkopf = Name des Eintrags in tools/taegliche_pruefungen.py («SUCHTEXT-WACHE»): bewerte() nimmt genau dieses Präfix weg, sonst stünde der Name doppelt
      ok('Wächter: alte Vorlage (description_tag alt) + F neu → ok', r.rc === 0 && /^SUCHTEXT-WACHE: ok · /.test(r.text) && /F-Kürzung neu 1/.test(r.text), r.text);
      const r2 = await lauf(pruefen, cfg, attrappe([...prod, { ...fixturen()[6], updatedAt: neu, dt: { updatedAt: neu } }]));
      ok('Wächter: neue B-Vorlage → Exit 1 und «⚠️ SUCHTEXT-WACHE: 1 neue kaputte»', r2.rc === 1 && /^⚠️ SUCHTEXT-WACHE: 1 neue kaputte Beschreibungen/.test(r2.text), r2.text);
      fs.mkdirSync(cfg.ordner, { recursive: true });
      fs.writeFileSync(cfg.ledger, ['2026-12-20T10:00:00Z', 'L', '1000000001', 'A-code', 'ok', '9', 'x', 'neu'].join('\t') + '\n');
      const r3 = await lauf(pruefen, cfg, attrappe(prod));
      ok('Wächter: Rückfall (Ledger ok, wieder kaputt) → Exit 1', r3.rc === 1 && /Rückfall 1/.test(r3.text), r3.text);
      const r4 = await lauf(pruefen, cfg, attrappe(prod, { wachFehler: true }));
      ok('Wächter: Netzfehler → Exit 3 «⚠️ SUCHTEXT-WACHE: unklar», nie «ok»', r4.rc === 3 && /^⚠️ SUCHTEXT-WACHE: unklar/.test(r4.text) && !/SUCHTEXT(-WACHE)?: ok/.test(r4.text), r4.text);
      const r5 = await lauf(pruefen, cfg, attrappe(prod, { shop: { ...SHOP_ECHT, name: 'Anders' } }));
      ok('Wächter: fremder Shop → unklar', r5.rc === 3, r5.text);
    }
    // 3m) echte Schnittstelle (mkApi) gegen ein gefälschtes fetch: Anfrage-Form, Identität, Wiederholungen nur wo erlaubt
    {
      const antw = (status, body) => ({ ok: status >= 200 && status < 300, status, json: async () => body });
      const mk = folge => { const rufe = []; const fetchFn = async (url, o) => { rufe.push({ url, o, body: o.body ? JSON.parse(o.body) : null }); const x = folge.shift(); if (x instanceof Error) throw x; return x; }; return { rufe, fetchFn }; };
      const env = { SHOPIFY_ADMIN_TOKEN: 'shpat_attrappe' };
      const still = async () => {};
      { const { rufe, fetchFn } = mk([antw(200, { data: { shop: SHOP_ECHT, nodes: [fixturen()[0], null] } })]);
        const n = await mkApi({ env, fetchFn, warte: still }).lesen([PID(1000000001), PID(9)]);
        ok('mkApi.lesen: ein Aufruf an den LuxeStyle-Host mit API-Version, Token im Kopf, null-Knoten raus', rufe.length === 1 && rufe[0].url === `https://${EXPECTED_SHOP}/admin/api/${API}/graphql.json`
          && rufe[0].o.headers['X-Shopify-Access-Token'] === 'shpat_attrappe' && n.length === 1, rufe[0]?.url); }
      { const { fetchFn } = mk([antw(200, { data: { shop: { ...SHOP_ECHT, myshopifyDomain: 'x.myshopify.com' }, nodes: [] } })]);
        let fehlerGeworfen = false; try { await mkApi({ env, fetchFn, warte: still }).lesen([PID(1)]); } catch { fehlerGeworfen = true; }
        ok('mkApi.lesen: fremde Shop-Identität → Fehler (nie Daten)', fehlerGeworfen); }
      { const { rufe, fetchFn } = mk([antw(200, { errors: [{ message: 'Throttled', extensions: { code: 'THROTTLED' } }] }),
          antw(200, { data: { productUpdate: { product: { id: PID(1), title: 't', seo: { title: 'a', description: 'b' } }, userErrors: [] } } })]);
        const r = await mkApi({ env, fetchFn, warte: still }).schreiben(PID(1), { title: 'a', description: 'b' });
        ok('mkApi.schreiben: sendet seo{title, description} mit der Produkt-ID', rufe[0].body.variables.p.id === PID(1) && JSON.stringify(rufe[0].body.variables.p.seo) === '{"title":"a","description":"b"}');
        ok('mkApi.schreiben: THROTTLED (vor der Ausführung abgelehnt) wird wiederholt', rufe.length === 2 && r.product.seo.description === 'b'); }
      { const { rufe, fetchFn } = mk([antw(500, {}), antw(200, { data: { productUpdate: { product: null, userErrors: [] } } })]);
        let fehlerGeworfen = false; try { await mkApi({ env, fetchFn, warte: still }).schreiben(PID(1), { title: null, description: 'b' }); } catch { fehlerGeworfen = true; }
        ok('mkApi.schreiben: HTTP 500 wird NIE wiederholt (könnte ausgeführt sein)', fehlerGeworfen && rufe.length === 1, rufe.length); }
      { const { rufe, fetchFn } = mk([antw(500, {}), antw(200, { data: { shop: SHOP_ECHT, nodes: [] } })]);
        await mkApi({ env, fetchFn, warte: still }).lesen([PID(1)]);
        ok('mkApi.lesen: HTTP 500 wird wiederholt (Lesen ist harmlos)', rufe.length === 2); }
      { const tokDatei = path.join(tmp, 'token.txt'); fs.writeFileSync(tokDatei, 'shpat_alt');
        const envD = { SUCHTEXT_TOKEN_DATEI: tokDatei, SHOPIFY_SHOP: EXPECTED_SHOP, SHOPIFY_CLIENT_ID: 'cid', SHOPIFY_CLIENT_SECRET: 'cs' };
        const { rufe, fetchFn } = mk([antw(401, {}), antw(200, { access_token: 'shpat_neu' }), antw(200, { data: { shop: SHOP_ECHT, nodes: [] } })]);
        await mkApi({ env: envD, fetchFn, warte: still }).lesen([PID(1)]);
        ok('mkApi: Datei-Token 401 → einmal Client-Credentials, dann mit neuem Token', rufe.length === 3 && rufe[1].url.endsWith('/admin/oauth/access_token') && rufe[2].o.headers['X-Shopify-Access-Token'] === 'shpat_neu'); }
      { const { rufe, fetchFn } = mk([antw(401, {})]);
        let fehlerGeworfen = false; try { await mkApi({ env, fetchFn, warte: still }).lesen([PID(1)]); } catch { fehlerGeworfen = true; }
        ok('mkApi: Umgebungs-Token 401 → Fehler, kein zweiter Versuch', fehlerGeworfen && rufe.length === 1); }
      { let fehlerGeworfen = false; try { await mkApi({ env: { SHOPIFY_SHOP: 'fremd.myshopify.com', SHOPIFY_CLIENT_ID: 'c', SHOPIFY_CLIENT_SECRET: 's', SUCHTEXT_TOKEN_DATEI: path.join(tmp, 'fehlt.txt') }, fetchFn: async () => { throw new Error('darf nicht'); }, warte: still }).lesen([PID(1)]); } catch (e) { fehlerGeworfen = /nicht der LuxeStyle-Host/.test(e.message); }
        ok('mkApi: fremder SHOPIFY_SHOP → kein Schlüssel verschickt', fehlerGeworfen); }
    }
    // 3l) Freigabe-Parser, Sperrliste, Kanarie-Wahl rein
    {
      const d = path.join(tmp, 'f.txt');
      fs.writeFileSync(d, '# k\nbis=2026-12-23\ndeckel=20 # Kanarie\ngesamt=20\nwellen=1\n');
      const fr = lesFreigabe(d, heute);
      ok('Freigabe lesen', fr && fr.deckel === 20 && fr.gesamt === 20 && fr.wellen.has(1) && !fr.wellen.has(2) && fr.leer === false);
      ok('Freigabe abgelaufen → null', lesFreigabe(d, '2026-12-24') === null);
      fs.writeFileSync(d, 'deckel=20\n');
      ok('Freigabe ohne bis → null', lesFreigabe(d, heute) === null);
    }
    // 3n) main(): ohne SCHARF IMMER der Trockenlauf (auch wenn eine gültige Freigabe liegt), mit SCHARF=1 der Schreibweg (hier von der Export-Mindestgrösse gebremst)
    {
      const { cfg } = neuerOrdner('main'); exportAltern(cfg); frei(cfg, `bis=${heute}\ndeckel=100\n`);
      const env = { SUCHTEXT_ORDNER: cfg.ordner, SUCHTEXT_PLAN: cfg.plan, SUCHTEXT_SPERRLISTE: cfg.sperrliste, SUCHTEXT_EXPORT: cfg.export, SUCHTEXT_SPERRE: cfg.sperre };
      const zeilen = [], api = attrappe(fixturen());
      const basis = { api, jetzt, uhr: () => jetzt, log: s => zeilen.push(s), autopilot: () => ({ nullErlaubt: true, text: 'Attrappe' }), sperre: echteSperre };
      const rc0 = await main([], env, basis);
      ok('main ohne SCHARF: Trockenlauf, keine Mutation trotz gültiger Freigabe', rc0 === 0 && api.log.mutationen.length === 0 && zeilen.some(z => z.startsWith('TROCKENLAUF')), zeilen.slice(-1).join(''));
      const n0 = zeilen.length;
      const rc1 = await main([], { ...env, SCHARF: '1' }, basis);
      ok('main mit SCHARF=1: Schreibweg (Freigabe, Sperre, Export-Mindestgrösse 40000 bremst den Attrappen-Export)', rc1 === 1 && api.log.mutationen.length === 0
        && zeilen.slice(n0).some(z => /unplausibel klein/.test(z)), zeilen.slice(n0).join(' | '));
    }
  } finally {
    try { fs.rmSync(tmp, { recursive: true, force: true }); } catch { /* egal */ }
  }
  ok('echter Ledger unverändert, echter Ordner nicht angelegt', (fs.existsSync(echterLedger) ? fs.statSync(echterLedger).size : -1) === vorEcht && fs.existsSync(echteOrdner) === vorOrdner);
  const bad = f.filter(x => !x[1]);
  for (const [n, b, d] of f) if (!b || process.env.SUCHTEXT_LAUT === '1') ausgabe((b ? '  ok      ' : '  FEHLER  ') + n + (!b && d !== undefined ? ` (${String(d).slice(0, 300)})` : ''));
  ausgabe(`Selbsttest seo_beschreibung_heilen: ${f.length - bad.length}/${f.length}`);
  return !bad.length;
}

// ── Mutationsprobe: je Schutzbedingung eine Kopie OHNE sie an einem anderen Pfad; ihr Selbsttest MUSS rot werden ───────────────────
export const MUTATIONEN = [
  ['Titel nicht mitsenden (Codex-Falle)', "deps.api.schreiben(p.id, { title: seoTitel, description: e.neu })", "deps.api.schreiben(p.id, { description: e.neu })"],
  ['Rücklesen Beschreibung aus', "if (!grund && pr.seo?.description !== e.neu) grund", "if (false) grund"],
  ['Rücklesen SEO-Titel aus', "if (!grund && !(titelGleich(pr.seo?.title, seoTitel)", "if (false && !(titelGleich(pr.seo?.title, seoTitel)"],
  ['userErrors übersehen', "if (!grund && antwort?.userErrors?.length) grund", "if (false) grund"],
  ['Kein Abbruch nach Fehler', "if (grund) { fehler = { pid: t.pid, grund }; break; }", "if (grund) { continue; }"],
  ['Sicherung fehlt', "zeileAnhaengen(sicherung, JSON.stringify({ lauf,", "if (false) zeileAnhaengen(sicherung, JSON.stringify({ lauf,"],
  ['POD-Tags nicht ausgenommen', "if ((p.tags || []).some(t => POD.test(String(t)))) { r.grund = 'pod'; return r; }", "void POD;"],
  ['POD-Regel nur exakte Tags (Druck-App-Tag nicht erkannt)', "const POD = /printful|prodigi|\\bpod\\b|selbst-gestalten|editor/i;", "const POD = /^(pod|printful|selbst-gestalten)$/i;"],
  ['POD-Regel ohne Prodigi', "const POD = /printful|prodigi|\\bpod\\b|selbst-gestalten|editor/i;", "const POD = /printful|\\bpod\\b|selbst-gestalten|editor/i;"],
  ['Sperrliste nicht beachtet', "if (bis && bis >= ctx.heute) { r.grund = 'gesperrt'; return r; }", "void bis;"],
  ['Sperrliste «bis» exklusiv', "if (bis && bis >= ctx.heute)", "if (bis && bis > ctx.heute)"],
  ['DRAFT nicht ausgenommen', "if (p.status !== 'ACTIVE') { r.grund = 'nicht-aktiv'; return r; }", "void 0;"],
  ['A-Endung unscharf (jede «…»-Endung)', "for (const u of UNTERMUSTER) if (u.art === 'A-ende' && rest === u.ende) return { id: u.id, titelTeil };", "if (rest.endsWith('…')) return { id: 'A-code', titelTeil };"],
  ['B ohne Rekonstruktion', "if (clipB(voll, n) === desc) return { id: 'B-clip', titelTeil, n };", "return { id: 'B-clip', titelTeil, n };"],
  ['E-leer ohne Schalter', "if (z.id === 'E-leer' && !ctx.scope.leer) { r.grund = 'aus:leer'; return r; }", "void 0;"],
  ['Welle 2 ohne Schalter', "if (!ctx.scope.wellen.has(z.welle)) { r.grund = 'aus:welle' + z.welle; return r; }", "void 0;"],
  ['SCHARF-Bereich nur aus der Umgebung', "return { wellen: new Set([...wellen].filter(w => frei && frei.wellen.has(w))), leer: cfg.leerEnv && !!(frei && frei.leer) };", "return { wellen, leer: cfg.leerEnv };"],
  ['Rückhaltegruppe aus', "if (z.welle === 2 && !ctx.rueckhaltAus && rueckhalt(pid)) { r.grund = 'rueckhalt'; return r; }", "void 0;"],
  ['Freigabe nicht nötig', "if (!frei) { log(`KEINE FREIGABE:", "if (false) { log(`KEINE FREIGABE:"],
  ['Freigabe ohne Ablauf', "if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(f.bis || '') || f.bis < heute) return null;", "if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(f.bis || '')) return null;"],
  ['Tagesdeckel aus', "let rest = Math.max(0, deckel - heuteOk(cfg.ledger, heute));", "let rest = 1e9;"],
  ['gesamt aus', "if (frei.gesamt !== null) rest = Math.min(", "if (false) rest = Math.min("],
  ['Schreib-Sperre wirkungslos', "if (!sp.ok) { log(`LÄUFT SCHON / SPERRE: ${sp.grund} (${cfg.sperre})", "if (false) { log(`LÄUFT SCHON / SPERRE: ${sp.grund} (${cfg.sperre})"],
  ['Sperre-gehalten-Prüfung aus', "if (!deps.sperre.gehalten(cfg.sperre)) {", "if (false) {"],
  ['Autopilot: leere SEO-Titel nie warten', "if ((p.seo ? p.seo.title : null) === null && !ctx.autopilot.nullErlaubt) { r.grund = 'wartet-autopilot'; return r; }", "void 0;"],
  ['Autopilot: nach 22 Uhr erlaubt', "if (jetzt.getUTCHours() >= SCHLUSS_UTC) return", "if (false) return"],
  ['Autopilot-Lage nur am Start gelesen', "if (i > 0) {   // je Paket neu", "if (false) {   // je Paket neu"],
  ['zurueckgenommen wieder geheilt', "if (l && l.letzter === 'zurueck') { r.grund = 'zurueckgenommen'; return r; }", "void 0;"],
  ['Pingpong ohne Grenze', "if (l && l.okZahl >= PINGPONG) { r.grund = 'pingpong'; return r; }", "void 0;"],
  ['Rückweg ohne Live-Vergleich', "if (!p || (p.seo ? p.seo.description : null) !== neu) { nicht++; continue; }", "if (!p) { nicht++; continue; }"],
  ['Rückweg: TITEL_ZURUECK wirkungslos', "const seoTitel = cfg.titelZurueck ? gesichert : seoLive", "const seoTitel = seoLive"],
  ['Rückweg: SEO-Titel immer aus der Sicherung', "const seoTitel = cfg.titelZurueck ? gesichert : seoLive", "const seoTitel = gesichert"],
  ['Rückweg zählt verlorene SEO-Titel nicht', "(seoLive === null && gesichert === p.title))) titelAnders++;", "(seoLive === null && gesichert === p.title))) void 0;"],
  ['Titel leer nicht ausgenommen', "if (typeof p.title !== 'string' || !p.title.trim()) { r.grund = 'titel-leer'; return r; }", "void 0;"],
  ['neuer Text ungeprüft', "if (!neuGueltig(r.neu)) { r.grund = 'neu-ungueltig'; return r; }", "void 0;"],
  ['Identität nicht geprüft (SCHARF)', "if (!identitaetOk(await deps.api.identitaet())) { log('ABBRUCH: Shop-Identität nicht bestätigt — nichts geschrieben'); return 1; }", "void 0;"],
  ['Export-Alter nicht geprüft', "if (ex.alter_h > EXPORT_MAX_H) {", "if (false) {"],
  ['Export-Mindestgrösse aus', "if (ex.gesamt < cfg.exportMin) {", "if (false) {"],
  ['Autopilot-Patch-Erkennung: ohne Inhalt «gepatcht»', "let gepatcht = false;", "let gepatcht = true;"],
  ['Autopilot-Patch-Erkennung immer «gepatcht»', "gepatcht = t.includes('LX-SEO-OHNE-MARKE-2112') && !t.includes('Code WELCOME10');", "gepatcht = true;"],
  ['Autopilot-Patch: WELCOME10 im Inhalt übersehen', "gepatcht = t.includes('LX-SEO-OHNE-MARKE-2112') && !t.includes('Code WELCOME10');", "gepatcht = t.includes('LX-SEO-OHNE-MARKE-2112');"],
  ['Autopilot: Läufe von gestern zählen', "JSON.parse(lauf).filter(r => (r.created_at || '').startsWith(heute))", "JSON.parse(lauf)"],
  ['main: ohne SCHARF trotzdem der Schreibweg', "return cfg.scharf ? await scharf(cfg, deps) : await trocken(cfg, deps);", "return await scharf(cfg, deps);"],
  ['neuer Text ohne Längengrenze 155', "neu.trim().length >= 20 && neu.length <= 155 &&", "neu.trim().length >= 20 &&"],
  ['Wächter: Fenster ignoriert', "neu = (p.dt?.updatedAt || '') >= seit;", "neu = true;"],
  ['Wächter: Rückfall übersehen', "if (led.get(pid)?.letzter === 'ok') rueckfall.push", "if (false) rueckfall.push"],
  ['Wächter: Fehler gilt als ok', "} catch (e) { log(`⚠️ ${WACHE_NAME}: unklar (${einzeilig(e.message).slice(0, 140)})`); return 3; }", "} catch (e) { void e; }"],
  ['Wächter-Zeile mit anderem Kopf als der Eintrag im Tageslauf', "export const WACHE_NAME = 'SUCHTEXT-WACHE';", "export const WACHE_NAME = 'SUCHTEXT';"],
  ['Stichprobe nicht gezählt', "if (fehler || gut < probe.length) return 1;", "if (fehler) return 1;"],
  ['Mutation bei HTTP 500 wiederholt', "if ((r.status === 429 || r.status >= 500) && !mutation && v < 5)", "if ((r.status === 429 || r.status >= 500) && v < 5)"],
  ['Identität beim Lesen nicht geprüft', "const pruefeShop = (d, wo) => { if (!identitaetOk(d.shop)) throw", "const pruefeShop = (d, wo) => { if (false) throw"],
  ['fremder Host bekommt den Schlüssel', "if (shop !== EXPECTED_SHOP) throw new Unklar", "if (false) throw new Unklar"],
];

export function mutationsprobe({ ausgabe = console.log } = {}) {
  const quelle = fs.readFileSync(DIESE_DATEI, 'utf8');
  const marke = quelle.indexOf('export const MUTATIONEN = [');
  const kopf = quelle.slice(0, marke), fuss = quelle.slice(marke);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'suchtext-mutation-'));
  const auto = path.join(tmp, 'automation');
  fs.mkdirSync(auto, { recursive: true });
  for (const n of ['seo-optimizer.mjs', 'eimer_etikette.mjs']) fs.symlinkSync(path.join(HIER, n), path.join(auto, n));
  const ziel = path.join(auto, 'seo_beschreibung_heilen.mjs');
  const env = { ...process.env, SUCHTEXT_MUTATION_EBENE: '1', SUCHTEXT_LAUT: '0', SCHARF: '', PROBE: '', DECKEL: '', WELLE: '', MIT_LEER: '', RUECKHALT: '', NUR: '' };
  const lauf = () => spawnSync(process.execPath, [ziel, '--selbsttest-kern'], { env, encoding: 'utf8', timeout: 120000, cwd: tmp });
  let erkannt = 0, kaputt = 0;
  try {
    fs.writeFileSync(ziel, quelle);
    const roh = lauf();
    const kopieGruen = roh.status === 0;
    ausgabe(`  Kopie an anderem Pfad (${ziel}) unverändert: ${kopieGruen ? 'grün' : 'ROT — Selbsttest hängt am Ort'}`);
    if (!kopieGruen) { ausgabe((roh.stdout || '') + (roh.stderr || '')); return false; }
    for (const [name, alt, neu] of MUTATIONEN) {
      const n = kopf.split(alt).length - 1;
      if (n !== 1) { kaputt++; ausgabe(`  MUTATION UNGÜLTIG (${n}× gefunden): ${name}`); continue; }
      fs.writeFileSync(ziel, kopf.replace(alt, () => neu) + fuss);
      const chk = spawnSync(process.execPath, ['--check', ziel], { encoding: 'utf8' });
      if (chk.status !== 0) { kaputt++; ausgabe(`  MUTATION KOMPILIERT NICHT: ${name}`); continue; }
      const r = lauf();
      if (r.status !== 0) erkannt++; else ausgabe(`  NICHT ERKANNT: ${name}`);
    }
  } finally { try { fs.rmSync(tmp, { recursive: true, force: true }); } catch { /* egal */ } }
  ausgabe(`Mutationsprobe: ${erkannt}/${MUTATIONEN.length} rot${kaputt ? ` · ${kaputt} ungültig` : ''}`);
  return erkannt === MUTATIONEN.length && !kaputt;
}

const echt = f => { try { return fs.realpathSync(f); } catch { return path.resolve(f); } };
if (process.argv[1] && echt(process.argv[1]) === echt(DIESE_DATEI)) {
  main().then(code => { process.exitCode = code; }, e => { console.error('Fehler:', e?.message || 'unbekannt'); process.exitCode = 1; });
}
