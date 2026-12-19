/**
 * Google-Schaufenster: welche Produkte bleiben auf dem Vertriebskanal «Google & YouTube»?
 *
 * WARUM (Besitzer-Screenshot 28.10.2026, Merchant Center «Needs attention»):
 *   «Shopping ads quota limit reached (outside of CSS program)» und «Over capacity for Shopping ads
 *   (in CSS program)», je 236 000 Produkte (60 %). Produkte darüber sind «Limited» und laufen nicht in
 *   Anzeigen. QUELLE Google Merchant Center Help «Understanding quotas» (abgerufen 28.10.2026):
 *   Standardgrenze 150 000 Artikel je Bereich (Anzeigen in CSS-Ländern, Anzeigen ausserhalb, kostenlose
 *   Einträge); Erhöhung nur bei mindestens 80 % Auslastung, unter 20 % abgelehnten/ausstehenden
 *   Artikeln und ausreichender Leistung; Google nennt als Weg «remove products you no longer intend to
 *   sell or advertise». Ein Artikel ist eine VARIANTE.
 * GEMESSEN 28.10.2026 (Bulk-Abfrage, 56 618 aktive Produkte): 54 745 liegen auf dem Kanal «Google & YouTube»
 *   mit zusammen 514 931 Varianten; 20 433 davon tragen `excluded_destination = ["Shopping_ads"]` (207 114
 *   Varianten), 778 sind Fortura/CH-Lager. Die Auswahl-Läufe fügen jede Nacht Varianten hinzu: die Zahl
 *   wächst, ohne dass ein Produkt dazukommt.
 *
 * DIE REGEL: bleiben darf, was Google zeigen soll, bis die Zahl der Varianten unter dem Budget liegt.
 *   nie      zuerst (auch vor Fortura und vor «bewährt»): Sperrtag (`kanal_sperren.mjs`), keine Google-Kategorie, Lieferbarkeit/Bild negativ
 *            getaggt, offene Prüf-Tags (`PRUEF_TAGS`), schwach bewertet (höchstens 3,8 Sterne bei mindestens 3 Stimmen, wie rating_guard.mjs),
 *            Lizenzname im Titel (`LIZENZ` aus gmc_feed_item.mjs plus `LIZENZ_PLUS`), Variantenzahl unbekannt (Unbekannt ist kein Befund)
 *   Stufe 1  Fortura/CH-Lager (Schweizer Lager, Kostüme): immer, auch mit Ausschlussfeld
 *   Stufe 0  «bewährt»: bestellt (bezahlt oder teilerstattet, nicht storniert, kein Test) ODER mindestens BEWAEHRT_MIN_RATING Sterne bei
 *            mindestens BEWAEHRT_MIN_ANZAHL Bewertungen: immer, auch mit Ausschlussfeld, ohne Kategorie-Deckel (Prüfer 28.10.: ohne diese
 *            Stufe gingen 7 von 14 verkauften Produkten und 904 von 971 gut bewerteten allein wegen des Ausschlussfelds vom Kanal).
 *            ACHTUNG: die Bewertungen sind importierte CJ-Käuferbewertungen (verified_buyer überall false), kein Beleg für LuxeStyle-Nachfrage.
 *   Stufe 0  «Nachfrage/Anlass» (04.12.2026): eines der Tags NACHFRAGE_TAGS, nämlich `nachfrage-liebling` (Warenkorb oder Kasse in den letzten 90 Tagen,
 *            `automation/nachfrage_liebling.py`) oder `google-behalten` (Google brachte Besucher oder ein Anlass läuft; setzt ein eigener Schreiber): ebenfalls
 *            immer, auch mit Ausschlussfeld und ohne Kategorie-Deckel, aber allein über ein solches Tag höchstens NACHFRAGE_MAX_VARIANTEN Varianten; darüber gilt
 *            das Produkt, als trüge es das Tag nicht. Die «nie»-Gründe schlagen auch diese Tags.
 *   Stufe 0  «Markt-Schutz» (17.12.2026): Tag aus MARKT_SCHUTZ_TAGS (`markt-de-test`): wie «bewährt», ohne Obergrenze; die «nie»-Gründe schlagen es.
 *   Stufe 2  Marge A oder B (Tags `mengenrabatt-a`/`-b`) ohne Ausschlussfeld: immer (GEMESSEN 28.10.: 4 424 Marge-Produkte tragen das Ausschlussfeld und gehen mit)
 *   Stufe 3  der Rest ohne Ausschlussfeld, bis das Budget voll ist; wenige Varianten zuerst (jede Variante
 *            kostet einen Platz), je Google-Kategorie (zwei Ebenen) höchstens KATEGORIE_DECKEL des Budgets
 *
 * GRENZEN: Das Werkzeug arbeitet NUR innerhalb dessen, was schon auf Google liegt, und nimmt ausschliesslich
 *   zurück, was es selbst abgewählt hat (Manifest). Ein Produkt, das nie auf Google war (Sperrtag, Policy),
 *   wird nie hinzugefügt. WER das Ausschlussfeld schreibt, ist unbekannt (siehe gmc_ausschluss.mjs); ob die
 *   Google-App es beachtet, ist unbelegt: die Regel hängt nicht davon ab, sie entfernt die Produkte vom Kanal.
 */
import { sperrTags } from './kanal_sperren.mjs';
import { LIZENZ } from './gmc_feed_item.mjs';

export const GOOGLE_PUBLICATION = 'gid://shopify/Publication/302872297857';
/**
 * Wunschgrösse des Schaufensters in Varianten (SETZUNG). Bis 15.11.2026 stand hier 90 000 (Platz unter der Grenze von 150 000 für das Wachstum der
 * nächtlichen Auswahl-Läufe). Merchant-Export 08.11.2026: 3 838 Varianten «Over capacity for Shopping ads (CSS)» bei 89 575 Varianten auf Google;
 * darum lief der Zeitplan seit 08.11. mit BUDGET=78000, aber nur im Schritt «Schaufenster» des Workflows. Die Nachprüfung und jeder lokale Lauf
 * rechneten weiter mit 90 000 (Nachprüfung 15.11.: «AUFNEHMEN 1 410»; ein lokales PHASE=aufnehmen hätte sie zurückgeholt). Seit 16.11. gilt 78 000
 * hier, für alle Läufe gleich. Zurück auf 90 000 nur hier ändern (und den Export «Probleme mit Artikeln» danach neu ziehen).
 */
export const BUDGET_VARIANTEN = 78_000;
/** Darüber bricht ein Lauf ab (SETZUNG). */
export const HARTE_GRENZE = 140_000;
/** Darunter ist die Datenlage verdächtig (zum Beispiel fehlende Tags) und der Lauf bricht ab (SETZUNG). */
export const MIN_PRODUKTE = 500;
export const MIN_ZEILEN = 1000;
export const KATEGORIE_DECKEL = 0.15;
/** Unter diesem Budget (Varianten) schreibt das Werkzeug nie (SETZUNG; ein Tippfehler wie BUDGET=9000 würde fast alles abwählen). */
export const MIN_BUDGET = 40_000;
/** Mehr als dieser Anteil der Produkte auf Google soll abgewählt werden: der Plan ist verdächtig (SETZUNG; Erstlauf 28.10.: 51 %). */
export const MAX_ABWAHL_ANTEIL = 0.70;
/** Mehr als dieser Anteil ohne Google-Kategorie: die Lesung war lückenhaft (SETZUNG; gemessen 28.10.: 0,08 %). */
export const MAX_OHNE_KATEGORIE = 0.05;
/** Mehr als dieser Anteil unlesbarer Zeilen: der Lesevorgang war unvollständig, nichts schreiben. */
export const MAX_UNKLAR = 0.02;
/** Zusätzlich zu den Sperrtags (`cj-nicht-versendbar-ch` trifft schon das Muster `nicht-versendbar` in kanal_sperren.mjs). */
/** `google-bild-abgelehnt`: Merchant Center lehnt ein Bild des Produkts ab («Promotional overlay on image», Export 08.11.2026); bleibt draussen, bis das Tag entfernt ist. */
export const NEGATIV_TAGS = /^(cj-ausgelistet|bild-zu-klein|google-bild-abgelehnt)$/;
export const PRODUKT_GID = /^gid:\/\/shopify\/Product\/\d+$/;
/**
 * Offene Prüf- und Policy-Tags des Katalogs, die NICHT schon unter die Sperrtags von kanal_sperren.mjs fallen (Prüfer 28.10.: 59 Produkte mit
 * `stecker-unklar`, `versand-pruefen`, `lieferumfang-unklar`, `preis-pruefen-cj-spanne` blieben sonst auf Google). NICHT dabei: `auto-entwurf-0926`, die
 * Charge vom 26.09. ist die einzige Entwurfs-Familie OHNE harten Grund (dropship/BEWERTUNGEN-SICHTBARKEIT-1710.md); ihre 30 aktiven Produkte sind bewusst
 * freigegeben und verkaufen (GEMESSEN 28.10.: Hängematte, Midikleid und Blumenkleid aus Bestellungen #1011/#1013 tragen das Tag).
 * Quelle der Liste: AUSSCHLUSS_TAGS in lib/mengenrabatt.mjs; der Test prüft beide Richtungen (ausser `fortura`/`kostuem`, die hier Stufe 1 bzw. normale Ware sind).
 */
export const PRUEF_TAGS = /^(waffenzubehoer-nicht-verkaufen|stecker-nicht-ch|stecker-unklar|marken-pruefen|waffe-pruefen|versand-pruefen|google-policy-waffen|heilversprechen-risiko|google-kanal-markenware-unklar|lieferumfang-unklar|preis-pruefen-cj-spanne)$/;
/** Schwach bewertet (wie rating_guard.mjs: RATING_MAX 3.8, MIN_COUNT 3): geht vom Kanal, auch wenn es sonst bewährt wäre. */
export const SCHWACH_MAX_RATING = 3.8;
export const SCHWACH_MIN_ANZAHL = 3;
/**
 * Lizenzfiguren, die LIZENZ aus dem Feed nicht kennt (Prüfer 28.10., an allen 56 618 Titeln ohne Fehltreffer gemessen: pikachu 2, garfield 1,
 * pingu 1, wednesday 14, morticia 4, patrick star 1, zelda 1). Der Feed bleibt unverändert; das Schaufenster liest nur Titel, nicht Beschreibungen.
 */
export const LIZENZ_PLUS = /\b(pikachu|garfield|pingu|wednesday|morticia|patrick star|zelda)\b/i;
/** «Bewährt» (SETZUNG): mindestens so viele Sterne bei mindestens so vielen Bewertungen. */
export const BEWAEHRT_MIN_RATING = 4;
export const BEWAEHRT_MIN_ANZAHL = 3;
/**
 * Stufe «Nachfrage/Anlass» (04.12.2026). WARUM (GEMESSEN 04.12.2026 am Kanal «Google & YouTube», `productsCount` mit `publication_ids`): von den 16 meistbesuchten
 * Produkt-Landeseiten (echte Besucher, 30 Tage) lagen 6 auf Google, bei der Kollektion «Weihnachtspyjamas für die ganze Familie» (meistbesuchte Such-Landeseite)
 * 1 von 30 Produkten; die Nachfrage-Wache (`google_nachfrage_wache.py`, 01:13 UTC) zählte 221 Produkte mit Google-Besuch in 120 Tagen, 112 davon nicht mehr auf
 * dem Kanal. Besuche und Anlass kamen in der Rangfolge nicht vor: viele Grössen-Varianten und das Ausschlussfeld schoben solche Produkte hinaus, obwohl die
 * Google-Suche der Kanal mit den meisten Käufen ist (5 Käufe in 337 Sitzungen). Das Schaufenster liest nur Tags und kennt weder Besuche noch Kalender.
 *   `nachfrage-liebling`  Warenkorb- oder Kassen-Sitzungen (ShopifyQL, 90 Tage, nur Menschen); setzt und entfernt `automation/nachfrage_liebling.py`
 *   `google-behalten`     Google brachte Besucher (120 Tage) oder ein Anlass-Fenster läuft (zum Beispiel Valentinstag); setzt und entfernt der Schreiber
 *                         `automation/google_behalten.py` (auch ein Mensch darf es setzen)
 * Nur kleingeschrieben und genau so: «Google-Behalten» zählt nicht.
 */
export const NACHFRAGE_TAGS = ['nachfrage-liebling', 'google-behalten'];
/**
 * Obergrenze (SETZUNG, rund 10 % des Budgets) der Varianten, die ALLEIN über ein Nachfrage-Tag in Stufe 0 kommen dürfen. GEMESSEN 04.12.2026: der heutige Bedarf liegt bei
 * rund 1 800 Varianten (16 Lieblinge, 202 aktive Produkte mit Google-Besuch, davon 93 nicht mehr auf dem Kanal); ein Anlass-Fenster braucht Platz dazu. Die Stufen 0 bis 2
 * sind immer drin, ein Schreiber, der zu viel markiert, könnte das Budget sonst leeren. Darüber behandelt `waehle` das Produkt, als trüge es das Tag nicht;
 * `plan` nennt die Zahl als Hinweis.
 */
export const NACHFRAGE_MAX_VARIANTEN = 8_000;
/**
 * Markt-Schutz (17.12.2026): Produkte mit einem dieser Tags gehören zum Sortiment eines eigenen Markts (heute nur `markt-de-test`, 50 Produkte,
 * Markt «Deutschland (Test)», dropship/DE-SICHTBARKEIT-1712.md). Der Google-Kanal ist für alle Märkte derselbe: wählt das Schaufenster ein solches
 * Produkt ab, fehlt es in DE UND in CH. Darum Stufe 0 wie «bewährt»: auch mit Ausschlussfeld, ohne Kategorie-Deckel, ohne Obergrenze (die Liste ist klein
 * und wird von Hand gepflegt). Die «nie»-Gründe (Sperrtag, Negativ-/Prüf-Tag, schwach bewertet, Lizenz, keine Kategorie) schlagen auch dieses Tag.
 * Nur kleingeschrieben und genau so.
 */
export const MARKT_SCHUTZ_TAGS = ['markt-de-test'];
/** Bestellungen in diesen Zuständen zählen als verkauft (nicht storniert, nicht Test). Vollständig erstattete und nicht bezahlte nicht. */
const BEZAHLT = new Set(['PAID', 'PARTIALLY_REFUNDED']);

/** `reviews.rating` ist JSON (`{"value":"4.5",…}`) oder eine Zahl; `reviews.rating_count` eine ganze Zahl als Text. Unlesbar → null. */
export function ratingAus(ratingWert, anzahlWert) {
  let r = ratingWert;
  if (typeof r === 'string' && r.trim().startsWith('{')) { try { r = JSON.parse(r).value; } catch { return null; } }
  const rating = Number.parseFloat(String(r ?? '')), anzahl = Number.parseInt(String(anzahlWert ?? ''), 10);
  if (!Number.isFinite(rating) || !Number.isFinite(anzahl) || rating <= 0 || anzahl < 1) return null;
  return { rating, anzahl };
}
/** Ist das Produkt bewährt? `p.bestellt` (true/false) und `p.rating`/`p.bewertungen` (Zahl oder null). */
export function bewaehrt(p) {
  if (p.bestellt === true) return true;
  return Number.isFinite(p.rating) && Number.isFinite(p.bewertungen) && p.rating >= BEWAEHRT_MIN_RATING && p.bewertungen >= BEWAEHRT_MIN_ANZAHL;
}
/**
 * Produkt-IDs aus bezahlten Bestellungen. `bestellungen`: [{test, cancelledAt, displayFinancialStatus, lineItems:{nodes:[{product:{id}}], pageInfo:{hasNextPage}}}].
 * Hat eine Bestellung mehr Positionen als gelesen, ist die Liste unvollständig (`vollstaendig:false`): wer sich darauf verlässt, schreibt nicht.
 */
export function bestellteIds(bestellungen) {
  const ids = new Set(); let vollstaendig = true;
  for (const b of bestellungen || []) {
    if (!b || b.test || b.cancelledAt || !BEZAHLT.has(b.displayFinancialStatus)) continue;
    if (b.lineItems?.pageInfo?.hasNextPage) vollstaendig = false;
    for (const n of b.lineItems?.nodes || []) { const id = n?.product?.id; if (PRODUKT_GID.test(String(id))) ids.add(id); }
  }
  return { ids, vollstaendig };
}

const hatTag = (p, t) => Array.isArray(p.tags) && p.tags.includes(t);

/**
 * Schliesst das Feld `excluded_destination` Shopping-Anzeigen aus? Nur eine Liste MIT «Shopping_ads» zählt; leer, «[]» und
 * andere Ziele (Local_inventory_ads, Free_listings) schliessen sie nicht aus (Prüfer 28.10., heute 0 Fälle). Ein unlesbarer
 * Wert gilt vorsichtshalber als Ausschluss (das Produkt bleibt dann vom Kanal, rückholbar).
 */
export function ausschlussGilt(wert) {
  if (wert === null || wert === undefined || String(wert).trim() === '') return false;
  try { const v = JSON.parse(String(wert)); return Array.isArray(v) ? v.includes('Shopping_ads') : true; } catch { return true; }
}
const katSchluessel = p => String(p.kategorie || '').split(' > ').slice(0, 2).join(' > ');

/**
 * Stufe 0 bis 3 oder null (mit Grund). Reihenfolge ist Absicht: Sperren zuerst (auch vor Fortura, vor «bewährt» und vor den Nachfrage-Tags), dann Fortura,
 * dann bewährt, dann ein Nachfrage-Tag (Stufe 0 mit `nachfrage: true`, weil `waehle` sie mit einer Obergrenze zählt), dann das Ausschlussfeld.
 */
export function stufe(p) {
  const tags = Array.isArray(p.tags) ? p.tags : [];
  if (!p.kategorie) return { stufe: null, grund: 'keine-google-kategorie' };
  if (sperrTags(tags).length) return { stufe: null, grund: 'sperrtag' };
  if (tags.some(t => NEGATIV_TAGS.test(t))) return { stufe: null, grund: 'nicht-lieferbar-oder-bild' };
  if (tags.some(t => PRUEF_TAGS.test(t))) return { stufe: null, grund: 'pruef-tag' };
  if (Number.isFinite(p.rating) && Number.isFinite(p.bewertungen) && p.rating <= SCHWACH_MAX_RATING && p.bewertungen >= SCHWACH_MIN_ANZAHL) return { stufe: null, grund: 'schwach-bewertet' };
  if (p.titel && (LIZENZ.test(String(p.titel)) || LIZENZ_PLUS.test(String(p.titel)))) return { stufe: null, grund: 'lizenz-titel' };
  if (hatTag(p, 'fortura') || hatTag(p, 'ch-lager')) return { stufe: 1 };
  if (bewaehrt(p)) return { stufe: 0 };
  if (MARKT_SCHUTZ_TAGS.some(t => hatTag(p, t))) return { stufe: 0 };
  if (NACHFRAGE_TAGS.some(t => hatTag(p, t))) return { stufe: 0, nachfrage: true };
  if (ausschlussGilt(p.ausschluss)) return { stufe: null, grund: 'ausschluss-shopping-ads' };
  if (hatTag(p, 'mengenrabatt-a') || hatTag(p, 'mengenrabatt-b')) return { stufe: 2 };
  return { stufe: 3 };
}

/**
 * Wählt das Schaufenster. `zeilen`: [{id, handle, titel, tags, varianten, kategorie, ausschluss, bestellt, rating, bewertungen}].
 * @returns {{drin: Map<string, number>, draussen: Array<{id:string, grund:string}>, zahlen: object}}
 */
export function waehle(zeilen, opt = {}) {
  const budget = opt.budget ?? BUDGET_VARIANTEN;
  const deckel = Math.ceil((opt.katDeckel ?? KATEGORIE_DECKEL) * budget);
  const nachfrageMax = opt.nachfrageMax ?? NACHFRAGE_MAX_VARIANTEN;
  const stufen = { 0: [], 1: [], 2: [], 3: [] };
  const nachfrage = [];   // nur über ein Tag in Stufe 0: mit Obergrenze (unten)
  const draussen = [];
  /** Wenige Varianten zuerst (jede kostet einen Platz), bei Gleichstand der Handle, dann die ID: unabhängig von der Eingabereihenfolge. */
  const reihe = (a, b) => a.v - b.v || String(a.handle).localeCompare(String(b.handle)) || String(a.id).localeCompare(String(b.id));
  for (const p of zeilen) {
    const v = Number(p.varianten);
    if (!Number.isFinite(v) || v < 1) { draussen.push({ id: p.id, grund: 'varianten-unbekannt' }); continue; }
    const s = stufe(p);
    if (s.stufe === null) { draussen.push({ id: p.id, grund: s.grund }); continue; }   // Stufe 0 ist gültig (und falsy)
    if (s.nachfrage) { nachfrage.push({ ...p, v }); continue; }
    stufen[s.stufe].push({ ...p, v });
  }
  // Nachfrage/Anlass (ein Tag aus NACHFRAGE_TAGS): bis zur Obergrenze Stufe 0. Was darüber liegt, gilt als trüge es das Tag nicht: es bleibt, was die übrigen Stufen ihm zugestehen
  // (mit Ausschlussfeld geht es vom Kanal, ohne kommt es in Stufe 2 oder 3 und konkurriert um das Budget).
  const nachfrageIds = new Set();
  let nachfrageVarianten = 0, ueber = 0, ueberVarianten = 0;
  for (const p of nachfrage.sort(reihe)) {
    if (nachfrageVarianten + p.v <= nachfrageMax) { stufen[0].push(p); nachfrageIds.add(p.id); nachfrageVarianten += p.v; continue; }
    ueber++; ueberVarianten += p.v;
    const ohne = stufe({ ...p, tags: p.tags.filter(t => !NACHFRAGE_TAGS.includes(t)) });
    if (ohne.stufe === null) draussen.push({ id: p.id, grund: ohne.grund }); else stufen[ohne.stufe].push(p);
  }
  const drin = new Map();
  const proKat = new Map();
  const summen = { 0: 0, 1: 0, 2: 0, 3: 0 };
  const nimm = (p, s) => {
    drin.set(p.id, s); summen[s] += p.v;
    const k = katSchluessel(p); proKat.set(k, (proKat.get(k) || 0) + p.v);
  };
  for (const s of [0, 1, 2]) for (const p of stufen[s]) nimm(p, s);
  const rest = stufen[3].sort(reihe);
  let gesamt = summen[0] + summen[1] + summen[2];
  for (const p of rest) {
    if (gesamt + p.v > budget) { draussen.push({ id: p.id, grund: 'budget' }); continue; }
    if ((proKat.get(katSchluessel(p)) || 0) + p.v > deckel) { draussen.push({ id: p.id, grund: 'kategorie-deckel' }); continue; }
    nimm(p, 3); gesamt += p.v;
  }
  return {
    drin, draussen, nachfrageDrin: nachfrageIds,
    zahlen: {
      budget, katDeckel: deckel,
      produkte: { 0: stufen[0].length, 1: stufen[1].length, 2: stufen[2].length, 3: stufen[3].length },
      drin: { 0: [...drin.values()].filter(s => s === 0).length, 1: [...drin.values()].filter(s => s === 1).length, 2: [...drin.values()].filter(s => s === 2).length, 3: [...drin.values()].filter(s => s === 3).length },
      varianten: { 0: summen[0], 1: summen[1], 2: summen[2], 3: summen[3], gesamt },
      // Die Tags «Nachfrage/Anlass» (Teil von Stufe 0): zulässig, davon bis zur Obergrenze drin, darüber (zählt nicht als Tag)
      nachfrage: { tags: NACHFRAGE_TAGS, produkte: nachfrage.length, drin: nachfrageIds.size, varianten: nachfrageVarianten, max: nachfrageMax, ueber, ueberVarianten },
    },
  };
}

/** Erste Zeilen einer Liste je Grund, damit eine Zahl nie ohne Beispiele steht. */
export function zaehleGruende(liste) {
  const m = {};
  for (const x of liste) m[x.grund] = (m[x.grund] || 0) + 1;
  return m;
}

/**
 * Der Plan: wer geht vom Kanal, wer darf zurück, und ob der Lauf überhaupt erlaubt ist.
 * `aufGoogle` muss true oder false sein; alles andere (null, undefined) ist «unklar» und wird nie angefasst.
 * `manifest`: Set der Produkt-IDs, die dieses Werkzeug früher abgewählt hat.
 */
export function plan(zeilen, manifest = new Set(), opt = {}) {
  const fehler = [];
  // Ins Budget zählt nur, was das Werkzeug beeinflussen kann: was auf Google liegt (oder unklar ist, vorsichtshalber) und was es selbst abgewählt hat.
  // Ein Produkt, das nicht auf Google liegt und nie von hier abgewählt wurde, kommt nie dazu (siehe GRENZEN) und darf keinen Platz belegen
  // (Gegenprüfer 15.11.2026: 86 solche Produkte mit 175 Varianten belegten Budget).
  const erreichbar = p => p.aufGoogle !== false || manifest.has(p.id);
  const ausserhalb = zeilen.filter(p => !erreichbar(p));
  const { drin, draussen, zahlen, nachfrageDrin } = waehle(zeilen.filter(erreichbar), opt);
  const gruende = new Map(draussen.map(d => [d.id, d.grund]));
  // «Unklar» = nie anfassen: Kanalstatus nicht true/false, fremde ID oder unbekannte Variantenzahl (Unbekannt ist kein Befund, Prüfer 28.10.: 701 Zeilen ohne variantsCount wurden abgewählt)
  const klar = p => typeof p.aufGoogle === 'boolean' && PRODUKT_GID.test(String(p.id)) && Number.isFinite(Number(p.varianten)) && Number(p.varianten) >= 1;
  const unklar = zeilen.filter(p => !klar(p));
  const abwaehlen = [];
  const aufnehmen = [];
  const zuruecksetzen = [];
  for (const p of zeilen) {
    if (!klar(p)) continue;
    // Volle Rücknahme: alles, was wir (laut Manifest) abgewählt haben und das nicht mehr auf Google liegt, ausser mit Sperrtag oder Negativ-Tag
    // (seit 16.11.2026 auch nicht: von CJ ausgelistet, Bild zu klein, Bild von Google abgelehnt; Gegenprüfer: sonst kämen abgelehnte Bilder zurück)
    if (p.aufGoogle === false && manifest.has(p.id) && !sperrTags(p.tags || []).length && !(p.tags || []).some(t => NEGATIV_TAGS.test(t))) zuruecksetzen.push({ id: p.id, handle: p.handle, varianten: Number(p.varianten) });
    if (p.aufGoogle === true && !drin.has(p.id)) abwaehlen.push({ id: p.id, handle: p.handle, grund: gruende.get(p.id) || 'unbekannt', varianten: Number(p.varianten) || 0 });
    if (p.aufGoogle === false && manifest.has(p.id) && drin.has(p.id)) aufnehmen.push({ id: p.id, handle: p.handle, stufe: drin.get(p.id), varianten: Number(p.varianten), nachfrage: nachfrageDrin.has(p.id) });
  }
  // Wie viele Varianten liegen NACH dem Lauf auf Google? (nur Produkte mit bekannter Variantenzahl)
  const nachher = zeilen.reduce((s, p) => {
    const v = Number(p.varianten);
    if (!Number.isFinite(v)) return s;
    const bleibt = p.aufGoogle === true && drin.has(p.id);
    const kommt = p.aufGoogle === false && manifest.has(p.id) && drin.has(p.id);
    return s + (bleibt || kommt ? v : 0);
  }, 0);
  const vorher = zeilen.reduce((s, p) => s + (p.aufGoogle === true && Number.isFinite(Number(p.varianten)) ? Number(p.varianten) : 0), 0);
  if (zeilen.length < MIN_ZEILEN) fehler.push(`zu-wenige-zeilen: ${zeilen.length} (Lesevorgang unvollständig?)`);
  if (zeilen.length && unklar.length / zeilen.length > MAX_UNKLAR) fehler.push(`zu-viele-unklare-zeilen: ${unklar.length} von ${zeilen.length}`);
  if (drin.size < MIN_PRODUKTE) fehler.push(`schaufenster-zu-klein: ${drin.size} Produkte (Mindestens ${MIN_PRODUKTE}; fehlen Tags?)`);
  if (nachher > HARTE_GRENZE) fehler.push(`schaufenster-zu-gross: ${nachher} Varianten nach dem Lauf (Grenze ${HARTE_GRENZE})`);
  const aufGoogleJetzt = zeilen.filter(p => klar(p) && p.aufGoogle === true).length;
  if (aufGoogleJetzt && abwaehlen.length / aufGoogleJetzt > MAX_ABWAHL_ANTEIL) fehler.push(`zu-viele-abwaehlen: ${abwaehlen.length} von ${aufGoogleJetzt} Produkten auf Google (Grenze ${Math.round(MAX_ABWAHL_ANTEIL * 100)} %; lückenhafte Lesung oder falsches BUDGET?)`);
  if (zeilen.length && zeilen.filter(p => !p.kategorie).length / zeilen.length > MAX_OHNE_KATEGORIE) fehler.push(`zu-viele-ohne-kategorie: ${zeilen.filter(p => !p.kategorie).length} von ${zeilen.length} Zeilen (Metafeld nicht gelesen?)`);
  // Hinweise sind keine Fehler: der Lauf geht weiter, der Bericht nennt sie. Zu viel Nachfrage-Tag heisst meist: der Schreiber markiert zu viel.
  const hinweise = [];
  if (zahlen.nachfrage.ueber) hinweise.push(`nachfrage-obergrenze: ${zahlen.nachfrage.ueber} Produkte (${zahlen.nachfrage.ueberVarianten} Varianten) über der Obergrenze von ${zahlen.nachfrage.max} Varianten für ${NACHFRAGE_TAGS.join('/')}; für sie zählt das Tag nicht (Schreiber prüfen)`);
  return {
    ok: fehler.length === 0, fehler, hinweise, abwaehlen, aufnehmen, zuruecksetzen, zahlen,
    varianten: { vorher, nachher },
    ausserhalb: { produkte: ausserhalb.length, varianten: ausserhalb.reduce((s, p) => s + (Number.isFinite(Number(p.varianten)) ? Number(p.varianten) : 0), 0) },
    // Varianten in Zeilen mit unklarem Kanalstatus: sie könnten auf Google liegen (die Schranke vor dem Zurücklegen rechnet sie mit)
    unklarVarianten: unklar.reduce((s, p) => s + (Number.isFinite(Number(p.varianten)) ? Number(p.varianten) : 0), 0),
    // Varianten auf Google, wenn nur abgewählt wird (der Zeitplan fährt nur «abwaehlen»; «nachher» rechnet die Aufnahmen mit)
    nurAbwahl: vorher - abwaehlen.reduce((s, x) => s + x.varianten, 0),
    gruende: zaehleGruende(abwaehlen), unklar: unklar.length, drin, draussen, nachfrageDrin,
  };
}

/** Teilt in Stücke zu n. */
export function stuecke(liste, n) {
  if (!Number.isInteger(n) || n < 1) throw new Error('n muss eine ganze Zahl >= 1 sein');
  const aus = [];
  for (let i = 0; i < liste.length; i += n) aus.push(liste.slice(i, i + n));
  return aus;
}

/** Mutation für ein Stück Produkte. Jede ID wird geprüft: sie landet im Text der Abfrage. */
export function mutation(ids, art) {
  if (art !== 'abwaehlen' && art !== 'aufnehmen') throw new Error(`unbekannte Art: ${art}`);
  const name = art === 'abwaehlen' ? 'publishableUnpublish' : 'publishablePublish';
  return 'mutation{ ' + ids.map((id, i) => {
    if (!PRODUKT_GID.test(String(id))) throw new Error(`ungültige Produkt-ID: ${id}`);
    return `a${i}: ${name}(id:"${id}", input:[{publicationId:"${GOOGLE_PUBLICATION}"}]){ userErrors{ field message } }`;
  }).join(' ') + ' }';
}

/** Antwort einer Mutation lesen: nur ein belegter Erfolg zählt (keine userErrors, Alias da). */
export function auswerten(antwort, ids, art) {
  const name = art === 'abwaehlen' ? 'publishableUnpublish' : 'publishablePublish';
  const ok = []; const fehlgeschlagen = [];
  ids.forEach((id, i) => {
    const e = antwort?.[`a${i}`];
    const ue = e?.userErrors;
    if (!e || !Array.isArray(ue)) fehlgeschlagen.push({ id, meldung: `${name}: keine Antwort` });
    else if (ue.length) fehlgeschlagen.push({ id, meldung: ue.map(u => u.message).join('; ').slice(0, 160) });
    else ok.push(id);
  });
  return { ok, fehlgeschlagen };
}

/**
 * Manifest lesen: eine JSON-Zeile je Aktion («ab-versucht» = Absicht VOR dem Aufruf, «ab» = belegt abgewählt,
 * «auf» = wieder aufgenommen). Die LETZTE Aktion je Produkt gilt; `ids` sind alle, deren letzte Aktion nicht «auf»
 * ist, also auch Produkte, bei denen ein Aufruf mitten im Stück abbrach (die Absicht steht vor dem Aufruf, nie danach;
 * ein Produkt, das trotzdem noch auf Google liegt, nimmt `plan` ohnehin nicht an). Kaputte Zeilen werden gezählt.
 */
export function parseManifest(text) {
  const letzte = new Map(); let kaputt = 0;
  for (const z of String(text || '').replace(/^\uFEFF/, '').split('\n')) {
    if (!z.trim()) continue;
    try {
      const o = JSON.parse(z);
      const aktion = o?.aktion ?? 'ab';
      if (o && PRODUKT_GID.test(String(o.id)) && (aktion === 'ab' || aktion === 'auf' || aktion === 'ab-versucht')) letzte.set(o.id, aktion); else kaputt++;
    } catch { kaputt++; }
  }
  return { ids: new Set([...letzte].filter(([, a]) => a !== 'auf').map(([id]) => id)), kaputt };
}
export const manifestZeile = (id, handle, datum, aktion = 'ab') => JSON.stringify({ id, handle, am: datum, aktion });
