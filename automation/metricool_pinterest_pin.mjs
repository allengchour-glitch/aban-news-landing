#!/usr/bin/env node
/* metricool_pinterest_pin.mjs — setzt GENAU EINEN Produkt-Pin über Metricool auf Pinterest.
 *
 * Warum (23.09.2026, Betreiber «metricool maximal nutzen»): Metricool hat Pinterest (luxestyleCH, 15 Boards)
 * verbunden, gepinnt wurde bisher nur über den Browser-Agenten auf dem Server — und der steht seit 22.09.
 * 21:03 still. Pinterest ist nach Google der zweitbeste Besucherkanal (71 Sitzungen/30 T), und ein Pin
 * verlinkt direkt aufs Produkt (anders als IG/TikTok «Link in Bio»).
 *
 * Auswahl: aktive, im Pinterest-Kanal publizierte Produkte aus den Verkaufs-Reihen (Trend, Bestbewertet,
 * Neu, Saison), ≥2 Bilder, ab CHF 19, ohne Sperr-Tag, ohne Heilversprechen-Wort, noch nie gepinnt
 * (Ledger dropship/_pinterest_pins.txt) und Hauptbild noch nirgends gepostet (post_guard seen()).
 * Seit 08.12.2026 (C2): Ware, die als Reel/Short in der Queue steht (automation/reels_seed.csv, Status ready/pending/posting/posted), wird nie gepinnt —
 * Block «Verbesserung C2-pin-reserviert» unten (Prüfung beim Start und nochmals direkt vor dem Pin); Test + Mutationsprobe: automation/pin_reserviert_test.mjs (Messgerät: automation/pin_doppel_zaehlen.mjs).
 * Board nach Warengruppe (Titel/Typ), Fallback «Geschenkideen Schweiz». Link mit UTM, damit Shopify
 * die Besuche Pinterest/Metricool zuordnet.
 * ENV: METRICOOL_USER_TOKEN (oder /tmp/metricool.env) · DRY=1 · VORLAUF_MIN (10)
 *      NUR_LISTE=n → druckt die nächsten n Kandidaten-Handles (eine Zeile je Handle) und endet, ohne zu pinnen —
 *      für `python3 automation/bild_formate.py $(NUR_LISTE=3 node automation/metricool_pinterest_pin.mjs)`.
 *      PIN_BRANCH (claude/luxestyle-status-tztnn1) = Zweig, auf dem social/pins/ öffentlich liegt.
 *
 * 23.09.2026 abends (Paket «bildformate»), GEMESSEN:
 *  - DOPPEL-PIN: «Interaktives Katzenspielzeug» steht ZWEIMAL auf Pinterest — 22.09. 14:57 vom Hetzner-Agenten
 *    (Quittung auftraege/erledigt/pinterest-pin-2026-09-22-5.json), 23.09. 18:55 von diesem Skript (Metricool
 *    380861865, PUBLISHED). Dieses Skript kannte nur sein eigenes Ledger. Jetzt zählt als «schon gepinnt»:
 *    eigenes Ledger ∪ Hetzner-Quittungen ∪ PLATTFORM (Metricool getPins 365 T + geplante Pins ±30 T).
 *    Ist die Plattform nicht lesbar, wird NICHT gepinnt (Plattform-Wahrheit schlägt jeden Ledger).
 *  - FORMAT: 138 Pins seit Juni, 0 im Pinterest-Format 2:3; Bild-Pins 1:1 → 5.1 Impressionen/Pin (76),
 *    4:5 → 14.0 (27). Jetzt nimmt der Pin die 2:3-Fassung aus automation/bild_formate.py (social/pins/<handle>.jpg),
 *    wenn (a) das Manifest social/pins/_index.tsv denselben Preis und dasselbe Hauptbild wie der Shop jetzt trägt,
 *    (b) die raw-URL HTTP 200 liefert und (c) ihre SHA-1 dem Manifest entspricht (= gepusht). Sonst Rohbild wie bisher.
 *  - BOARD: Haustier-Ware landete mangels Board in «Geschenkideen Schweiz». Zuordnung «Hund & Katze» steht bereit
 *    und greift, sobald das Board existiert (Anlegen = Betreiber-/Hauptagent-Entscheid, API kann es:
 *    POST /v2/scheduler/boards/pinterest).
 */
import fs from 'node:fs';
import { pinPreis, pinPreisBestaetigt, pinBildpreis, pinGeldImText } from './lib/pin_preis.mjs';
import { sperrTags } from './lib/kanal_sperren.mjs';
import { publishAt } from './lib/publish_at.mjs';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';   // ocrJetzt() — ohne diesen Import lief der OCR-Aufruf still in den catch (23.09. gemessen)
import { lock as postLock, seen as postSeen, mark as postMark, juryPruefen, modelSperre, produktGepostet, produktMerkenReel, produktKey } from './post_guard.mjs';
import { lesen as queueLesen } from './lib/queue_csv.mjs';
import { socialTor } from './lib/social_tor.mjs';   // 22.12.2026 Social-Tor
import { saisonGrund, bezugsDatum } from './lib/saison_sperre.mjs';   // 18.12.2026 T1: Valentin/Muttertag/Ostern nur im Saison-Fenster (automation/data/saison_fenster.json)
import { istSommerware } from './lib/sommerware.mjs';   // 16.12.2026: Okt–Feb keine Sommerware (Hawaii-/Eisseide-/Kurzarmhemden im Dezember-Planer)   // 08.12.2026 (C2): Reel-Queue nur LESEN, mit der Vollständigkeitsprüfung der Poster (halb geschriebene Datei → Fehler statt Lücke)

const NUR_LISTE = parseInt(process.env.NUR_LISTE || '0', 10);
const DRY = process.env.DRY === '1' || NUR_LISTE > 0;
const PIN_BRANCH = process.env.PIN_BRANCH || 'claude/luxestyle-status-tztnn1';
// PIN_RAW_BASE / PIN_INDEX nur für Tests (lokaler Server, Manifest-Kopie) — im Betrieb nie setzen.
const RAW_PINS = process.env.PIN_RAW_BASE || `https://raw.githubusercontent.com/allengchour-glitch/aban-news-landing/${PIN_BRANCH}/social/pins/`;
const PIN_INDEX = process.env.PIN_INDEX || 'social/pins/_index.tsv';
const HETZNER_QUITTUNGEN = 'auftraege/erledigt';
const HAUSTIER_BOARD = 'Hund & Katze';
const log = (...a) => { if (!NUR_LISTE) console.log(...a); };
const tokenLesen = () => { if (process.env.METRICOOL_USER_TOKEN) return process.env.METRICOOL_USER_TOKEN.trim();
  try { const m = /METRICOOL_USER_TOKEN=([^\s'"]+)/.exec(fs.readFileSync('/tmp/metricool.env', 'utf8')); if (m) return m[1]; } catch {} return ''; };
const TOKEN = tokenLesen();
const USER = process.env.METRICOOL_USER_ID || '4801419', BLOG = process.env.METRICOOL_BLOG_ID || '6227837';
const TZ = 'Europe/Zurich', BASE = 'https://app.metricool.com/api';
const VORLAUF = parseInt(process.env.VORLAUF_MIN || '10', 10);
const LEDGER = 'dropship/_pinterest_pins.txt';
const PINTEREST_PUB = 'gid://shopify/Publication/302994456961';
const SHOP = 'au3j0y-hq.myshopify.com';
const SHOPTOK = (process.env.SHOPIFY_ADMIN_TOKEN || (fs.existsSync('/tmp/cj_shop_token.txt') ? fs.readFileSync('/tmp/cj_shop_token.txt', 'utf8') : '')).trim();
// ---- 13.10.2026 (Richter «mehr Käufer» S4): Kostüm am TITEL + Halloween nur ab CH-Lager --------------------------------
// GEMESSEN: Die Halloween-Pins vom 04., 07. und 12.10. waren CJ-Ware (10–20 WT Lieferzeit, Ankunft nach dem 31.10.), zuletzt
// «Halloween-Kostüm: Mittelalterliches Korsett-Dress» — ohne kostuem-Tag, und die Sperre prüfte nur Tags. Halloween-Kollektion
// 13.10.: 225 aktiv, 93 CJ ohne profil-ch-lager, 113 mit; ALLE tragen den Tag «halloween».
// Wortform wie google_sperrliste.KOSTUEM_WORT, aber in JS ist \b ASCII-blind → Grenzen über [a-zäöüß]. Komposita: «Kinderkostüm»,
// «Halloween-Kostüm», «Kostümset» = Kostüm; «Kostümbildner», «Kostümjacke/-rock», Blazer/Business-Kostüm = kein Kostüm.
const KOSTUEM_TITEL = /kost(?:ü|ue|u)m(?:e|en|s)?(?![a-zäöüß])|kost(?:ü|ue|u)m(?:kleid|handschuhe?|set|zubeh(?:ö|oe|o)r|perücke)|(?<![a-zäöüß])verkleidung(?![a-zäöüß])|(?:faschings|fasnachts|karnevals|halloween|kinder)-?verkleidung|\bcosplay\b/i;
const KOSTUEM_ANZUG = /blazer|business|damenanzug|hosenanzug|kost(?:ü|ue|u)m(?:jacke|rock)/i;
const istKostuemTitel = t => KOSTUEM_TITEL.test(t || '') && !KOSTUEM_ANZUG.test(t || '');
const CH_LAGER_TAG = 'profil-ch-lager';
// Halloween-Ware (Tag, Titel oder Quelle «halloween») ohne profil-ch-lager kommt aus Übersee → nie pinnen, in JEDER Quelle.
const halloweenOhneChLager = (titel, tags, quelle) =>
  (quelle === 'halloween' || tags.includes('halloween') || /halloween/i.test(titel || '')) && !tags.includes(CH_LAGER_TAG);
if (process.env.SELBSTTEST === '1') {
  const kan = [
    ['Halloween-Kostüm: Mittelalterliches Korsett-Dress', true], ['Kinderkostüm Falbala', true], ['Kinderkostümset Pirat', true],
    ['Halloweenkostüm Hexe', true], ['Kostüme für Paare', true], ['Damen Kostüm Hexe', true], ['Kostuem Clown', true],
    ['Jedi Kostüm mit Lichtschwert', true], ['Kostümzubehör Set Pirat', true], ['Lustiges Teddy Cape Geist Kostüm', true],
    ['Faschingsverkleidung Pirat für Kinder', true], ['Verkleidung Polizist für Erwachsene', true], ['Steampunk Cosplay Maske', true],
    ['Kostümbildner-Buch', false], ['Kostümjacke aus Tweed', false], ['Kostümrock Wolle', false], ['Damen Kostüm Blazer', false],
    ['Business-Kostüm Damen zweiteilig', false], ['Wandverkleidung aus Stoff', false], ['Heizkörperverkleidung aus Holz', false],
    ['Kostenloser Versand Set', false], ['Kosmetiktasche mit Spiegel', false], ['Mittelalterliches Korsett-Dress', false],
  ];
  const hw = [
    [['Halloween-Zauberkrug Gartenlicht', ['halloween'], 'neu-eingetroffen'], true],
    [['Hexenhut Nachtlicht', ['halloween'], 'hype-jetzt'], true],
    [['Kürbis-Laterne', [], 'halloween'], true],
    [['Kinderkostüm Hexe', ['halloween', 'profil-ch-lager'], 'halloween'], false],
    [['Herbstkranz Eukalyptus', ['herbst'], 'herbst-favoriten'], false],
  ];
  let fehl = 0;
  for (const [t, soll] of kan) if (istKostuemTitel(t) !== soll) { fehl++; console.log(`✗ Kostüm «${t}»: ${!soll} statt ${soll}`); }
  for (const [[t, tg, q], soll] of hw) if (halloweenOhneChLager(t, tg, q) !== soll) { fehl++; console.log(`✗ Halloween «${t}» (${q}): ${!soll} statt ${soll}`); }
  console.log(`SELBSTTEST ${kan.length + hw.length - fehl}/${kan.length + hw.length}`);
  process.exit(fehl ? 1 : 0);
}
if (!TOKEN && !DRY) { console.log('Kein METRICOOL_USER_TOKEN → No-op.'); process.exit(0); }
if (!SHOPTOK) { console.log('Kein Shop-Token → No-op.'); process.exit(0); }

// 23.09.2026 (Halloween-Auftritt): NUR_QUELLE=<handle> beschraenkt auf EINE Kollektion; dropship/_pinterest_vorrang.txt
// (Zeilen «handle<TAB>JJJJ-MM-TT») stellt Saison-Kollektionen bis zum Datum NACH VORN — sonst kaeme Halloween erst dran,
// wenn hype-jetzt/bestseller/neu erschoepft sind (5. Stelle), also nie vor dem 31.10. Die Datei ist eine Queue, kein Post.
const VORRANG = 'dropship/_pinterest_vorrang.txt';
const STANDARD_QUELLEN = ['hype-jetzt', 'bestseller', 'neu-eingetroffen', 'weihnachten-2026', 'halloween', 'geschenke-unter-50-franken'];
const heute = new Date().toISOString().slice(0, 10);
// 13.10.2026 (Richter S4): optionale DRITTE Spalte = Pflicht-Tag — die Quelle hat nur für Ware mit diesem Tag Vorrang
// (`halloween<TAB>2026-10-26<TAB>profil-ch-lager`: nur Kostüme/Deko ab Schweizer Lager, die bis Halloween ankommen).
const vorrangZeilen = fs.existsSync(VORRANG) ? fs.readFileSync(VORRANG, 'utf8').split('\n').map(z => z.split('\t').map(s => s.trim()))
  .filter(([h, bis]) => h && !h.startsWith('#') && (!bis || bis >= heute)) : [];
const vorrangRoh = vorrangZeilen.map(([h]) => h);
const vorrangPflicht = new Map(vorrangZeilen.filter(z => z[2]).map(z => [z[0], z[2].toLowerCase()]));
// 24.09.2026 («pushe mehr herbstsachen»): mit ZWEI Saison-Quellen belegte die erste (Halloween) jeden Pin, die zweite
// kam nie dran. Die Vorrang-Quellen wechseln sich jetzt ab — Takt = Anzahl Zeilen im Pin-Ledger (jeder Pin schiebt weiter).
const pinZahl = fs.existsSync('dropship/_pinterest_pins.txt') ? fs.readFileSync('dropship/_pinterest_pins.txt', 'utf8').split('\n').filter(Boolean).length : 0;
const vorrang = vorrangRoh.length > 1 ? vorrangRoh.map((_, i) => vorrangRoh[(i + pinZahl) % vorrangRoh.length]) : vorrangRoh;
const QUELLEN = process.env.NUR_QUELLE ? [process.env.NUR_QUELLE] : [...vorrang, ...STANDARD_QUELLEN.filter(q => !vorrang.includes(q))];
// Ein Produkt, das schon als IG-/TikTok-Karussell laeuft, wird nicht zusaetzlich gepinnt (Regel 10: nie dasselbe Produkt
// zweimal, auch nicht plattformuebergreifend). Beide Ledger tragen «handle<TAB>slug<TAB>modus».
const karussellHandles = new Set(['dropship/_ig_karussell.txt', 'dropship/_tiktok_karussell.txt'].flatMap(f => fs.existsSync(f) ? fs.readFileSync(f, 'utf8').split('\n').map(z => z.split('\t')[0].trim()).filter(Boolean) : []));
const SPERR = new Set(['nicht-bewerben', 'nur-onlineshop', '18plus', 'raucher', 'erotik', 'kostuem', 'kostüm', 'refurbished',
  'medizinprodukt-pruefen', 'marken-pruefen', 'lizenz-risiko', 'lizenz-nicht-bewerben', 'adult-nicht-bewerben', 'gmc-adult-pull',
  'messer-nicht-bewerben', 'smoke-zubehoer', 'waffe-pruefen', 'verdeckte-ueberwachung', 'google-policy-flag', 'arzneimittel-ohne-zulassung']);
const HEIL = /schmerz|heil|migräne|krampfader|fettverbrenn|abnehmen|cellulite|arthr|rheuma|diabetes|entgift|detox|blutdruck|haarausfall|schnarch|inkontinenz/i;
// 24.09.2026: Lizenzfiguren nicht selbst bewerben (echte Fortura-Ware darf verkauft, aber nicht mit geschützter Figur
// gepinnt werden) — am Titel, weil Plüsch/Ballone/Perücken keinen Lizenz-Tag tragen (Gleichlauf tiktok_karussell.py).
const LIZENZ_FIGUR = /\b(?:batman|joker|superman|supergirl|spider-?man|marvel|avengers|deadpool|harley quinn|disney|mickey|minnie|pok[eé]mon|hello kitty|sanrio|kuromi|barbie|star wars|harry potter|hogwarts|gryffindor|slytherin|wednesday|addams|morticia|naruto|super mario|sonic (?:the hedgehog|classic|movie|shadow)|minecraft|paw patrol|labubu|eisk[oö]nigin|frozen|elsa|olaf|top gun|pennywise|pj masks|ninja turtles|squid game|wonder ?woman|catwoman|batgirl|pikachu|hagrid|dumbledore|voldemort|robin classic|bulbasaur|hermine|blues clues)\b/i;
// Board-Zuordnung: erstes passendes Muster gewinnt (Reihenfolge = Spezifität).
const BOARDS = [
  [/kleider(?:b[üu]e?gel|ständer|staender|schrank|stange|haken)|kleiderb(?:ü|ue)gel/i, 'Wohnen & Deko'],   // 19.10. (Prüfung): «Kleiderbügel/-ständer» sind kein Kleid → nicht aufs Sommerkleider-Board
  // Haustier zuerst (sonst «Hundekissen» → Schlaf, «Katzenspielzeug» → Geschenk). Fallen: «Katzenauge»-Brille,
  // «Hundert», Schmuck-«Halsband» (Choker) — deshalb kein nacktes /katz|hund|halsband/.
  [/\bhund(?!ert)|\bkatze(?!n?aug)|haustier|heimtier|welpe|kätzchen|kratzbaum|futterspender|napf\b|hundeleine|katzenklo/i, HAUSTIER_BOARD],
  [/herren|männer/i, 'Herrenmode Schweiz'],
  [/kette|ohrring|armband|armreif|\bring\b|schmuck|anhänger|uhr\b|uhren/i, 'Schmuck & Accessoires'],
  [/(?<!hand)schuh|sandal|sneaker|stiefel|loafer|pumps|boots?\b/i, 'Schuhe & Sandalen'],
  [/kinder/i, 'Geschenkideen Schweiz'],   // 19.10.: «Kinderkleid» ist keine Damenmode
  [/(?<!ver)kleid|bluse|\brock\b|damen|jumpsuit|top\b/i, 'Sommerkleider & Damenmode 2026'],   // 18.10.: «Verkleidung» (Kostüme) ist kein Kleid (Prüfung: Animatronic-Figur auf dem Sommerkleider-Board)
  [/(?<!f)leder|geldbörse|portemonnaie|tasche|gürtel|rucksack|wallet/i, 'Leder & Accessoires'],   // 18.10.: «Fledermaus» enthält «leder»
  [/diffuser|aroma|schlaf|kissen|kerze|duft/i, 'Schlaf & Aromatherapie'],
  [/beauty|pflege|haar|nagel|make-?up|wimper|gua|jade|kosmetik|lippen/i, 'Beauty & Pflege'],
  [/massage|wellness|yoga|entspann|sauna/i, 'Wellness & Self-Care'],
  [/küche|koch|pfanne|topf|tasse|becher|grill|messbecher|gemüse|backen|matcha|kaffee|\btee\b/i, 'Küche & Genuss'],
  [/lampe|licht|deko|vase|organizer|aufbewahrung|regal|teppich|wohn/i, 'Wohnen & Deko'],
  [/gadget|beamer|projektor|lautsprecher|kopfhörer|ladegerät|ladestation|kabel|smart|kamera|drohne|usb|bluetooth/i, 'Tech & Gadgets'],
];

async function gql(query, variables = {}) {
  for (let a = 0; a < 4; a++) {
    try {
      const r = await fetch(`https://${SHOP}/admin/api/2026-01/graphql.json`, { method: 'POST',
        headers: { 'X-Shopify-Access-Token': SHOPTOK, 'Content-Type': 'application/json' }, body: JSON.stringify({ query, variables }) });
      const d = await r.json();
      if (r.ok && d.data && !d.errors?.length) return d;
      if (!JSON.stringify(d.errors || '').includes('THROTTLED')) throw new Error("Shopify-Antwort unvollständig oder ungültig (HTTP " + r.status + ")");
    } catch (e) { if (a === 3) throw e; }
    await new Promise(r => setTimeout(r, 3000 * (a + 1)));
  }
  throw new Error('Shopify antwortet nicht');
}
const mc = async (pfad, opt = {}) => {
  const r = await fetch(`${BASE}${pfad}${pfad.includes('?') ? '&' : '?'}userId=${USER}&blogId=${BLOG}`, { ...opt, headers: { 'X-Mc-Auth': TOKEN, 'Content-Type': 'application/json', ...(opt.headers || {}) } });
  const t = await r.text(); if (!r.ok) throw new Error(`${pfad.split('?')[0]} ${r.status}: ${t.slice(0, 200)}`); try { return JSON.parse(t); } catch { return t; }
};

// ---- «schon gepinnt» aus DREI Quellen (Doppel-Pin Katzenspielzeug 22./23.09.) --------------------------
const handleAusLink = l => { const m = /\/products\/([^/?#\s]+)/.exec(String(l || '')); try { return m ? decodeURIComponent(m[1]).toLowerCase() : ''; } catch { return m ? m[1].toLowerCase() : ''; } };
const zeitStempel = d => d.toISOString().slice(0, 19);
const gepinnt = new Set(fs.existsSync(LEDGER) ? fs.readFileSync(LEDGER, 'utf8').split('\n').map(z => z.split('\t')[1]).filter(Boolean) : []);
const nLedger = gepinnt.size;
let nHetzner = 0;
try {
  for (const f of fs.readdirSync(HETZNER_QUITTUNGEN).filter(f => /^pinterest-pin-.*\.json$/.test(f))) {
    try { for (const h of (JSON.parse(fs.readFileSync(`${HETZNER_QUITTUNGEN}/${f}`, 'utf8')).ergebnis?.gepinnt || [])) { const k = typeof h === 'string' ? h : h?.handle; if (k && !gepinnt.has(k)) { gepinnt.add(k); nHetzner++; } } } catch {}
  }
} catch {}
let nPlattform = 0, plattformOk = false;
if (TOKEN) {
  try {
    const jetzt = new Date(), vor = new Date(Date.now() - 365 * 864e5), bald = new Date(Date.now() + 30 * 864e5), vorkurz = new Date(Date.now() - 30 * 864e5);
    const pins = (await mc(`/v2/analytics/posts/pinterest?from=${zeitStempel(vor)}&to=${zeitStempel(new Date(jetzt.getTime() + 864e5))}&timezone=${encodeURIComponent(TZ)}`)).data || [];
    const geplant = ((await mc(`/v2/scheduler/posts?start=${zeitStempel(vorkurz)}&end=${zeitStempel(bald)}&timezone=${encodeURIComponent(TZ)}`)).data || [])
      .filter(p => (p.providers || []).some(x => x.network === 'pinterest') && !(p.providers || []).every(x => /ERROR|FAIL/i.test(x.status || '')));
    const vorher = gepinnt.size;
    for (const l of [...pins.map(p => p.link), ...geplant.map(p => p.pinterestData?.pinLink)]) { const h = handleAusLink(l); if (h) gepinnt.add(h); }
    nPlattform = gepinnt.size - vorher; plattformOk = true;
    log(`Schon gepinnt: Ledger ${nLedger} · Hetzner-Quittungen +${nHetzner} · Plattform ${pins.length} Pins + ${geplant.length} geplant → +${nPlattform} · zusammen ${gepinnt.size} Handles`);
  } catch (e) { console.error('⚠ Pinterest-Bestand über Metricool nicht lesbar:', String(e.message || e).slice(0, 160)); }
}
if (process.env.PRUEF_HANDLE) {  // Kanarienvogel: PRUEF_HANDLE=<handle> DRY=1 → sagt, ob der Handle als gepinnt gilt
  const h = process.env.PRUEF_HANDLE.toLowerCase();
  console.log(`PRUEF_HANDLE ${h}: ${gepinnt.has(h) ? 'GILT ALS GEPINNT' : 'nicht gepinnt'} (Plattform ${plattformOk ? 'gelesen' : 'NICHT gelesen'})`);
  process.exit(0);
}
if (!plattformOk) {
  if (!DRY) { console.error('⛔ Ohne Plattform-Bestand kein Pin (Doppel-Pin-Schutz).'); process.exit(1); }
  log(`[DRY] Plattform nicht gelesen — nur Ledger ${nLedger} + Hetzner +${nHetzner}.`);
}
// ---- 08.12.2026 (Verbesserung C2-pin-reserviert): Ware, die als Reel/Short schon VORGEMERKT oder gepostet ist, wird nicht gepinnt -------------
// GEMESSEN: «weisser-kapuzen-shearling-mantel-631600» — Pin 03.12. 13:45 Z (Pin-Ledger Zeile 72); das Bild-Reel dazu stand seit dem Bau am 03.12. in der
// Reel-Queue (Status ready) und ging am 04.12. 14:06 Z als YouTube-Short raus = dieselbe Ware zweimal (Hausregel 10). Die Produkt-Prüfung in der
// Kandidatenwahl (produktGepostet) kennt nur GEPOSTETE Ware: ein Reel schreibt seinen Schlüssel erst beim Posten (produktMerkenReel); ein gebautes,
// noch nicht gepostetes Reel sieht sie nicht. Die Reel-Queue weiss es: jede Zeile mit Status ready/pending/posting*/posted* belegt ihre Ware
// (*-skip, *-fehler, archived-* nicht). Handle = Zeilen-ID «bildreel-<handle>» oder Link «…/products/<handle>» der Caption; v1-Reels tragen die
// Shopify-ID in der ID («cjreel-<12–15 Ziffern>»). Verglichen wird wie in produktGepostet über post_guard.produktKey (Handle und Shopify-ID) und
// zusätzlich über den nackten Handle (ein kurzer Slug ergibt keinen Schlüssel). Nur ein Ausschluss, nie ein Freibrief; ist die Queue nicht
// lesbar, wird nicht gepinnt (Exit 1, wie «Plattform nicht lesbar»). Test + Mutationsprobe: automation/pin_reserviert_test.mjs.
const REEL_QUEUE = 'automation/reels_seed.csv';
const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;
function reelBelegung() {
  const rows = queueLesen(REEL_QUEUE);   // fehlt die Datei → [], bleibt sie halb geschrieben → wirft
  const kopf = rows[0] || [];
  const [iId, iSt, iCap] = ['id', 'status', 'caption'].map(k => kopf.indexOf(k));
  if (rows.length < 2 || iId < 0 || iSt < 0 || iCap < 0) throw new Error(`${REEL_QUEUE} leer oder Kopf ohne id/status/caption`);
  const handles = new Set(), schluessel = new Set(); let zeilen = 0;
  for (const r of rows.slice(1)) {
    if (!REEL_BELEGT.test(String(r[iSt] ?? '').trim().toLowerCase())) continue;
    zeilen++;
    const id = String(r[iId] ?? '').trim().toLowerCase();
    const hs = [...String(r[iCap] ?? '').toLowerCase().matchAll(/\/products\/([a-z0-9-]+)/g)].map(m => m[1]);
    if (id.startsWith('bildreel-')) hs.push(id.slice('bildreel-'.length));
    for (const h of hs) { handles.add(h); const k = produktKey('', h); if (k) schluessel.add(k); }
    const v1 = /^cjreel-(\d{12,15})$/.exec(id);
    if (v1) schluessel.add(produktKey('', 'x-' + v1[1]));
  }
  return { handles, schluessel, zeilen, gesamt: rows.length - 1 };
}
let REEL;
try { REEL = reelBelegung(); }
catch (e) { console.error(`⛔ Reel-Queue nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(1); }
log(`Reel-Queue ${REEL_QUEUE}: ${REEL.zeilen} von ${REEL.gesamt} Zeilen belegen Ware (${REEL.handles.size} Handles, ${REEL.schluessel.size} Schlüssel).`);
const reelBelegt = (handle, id, R = REEL) => {   // R = Belegung, gegen die geprüft wird (Standard: der Stand vom Start; die Zweitprüfung vor dem Pin gibt ihren frisch gelesenen mit)
  const h = String(handle || '').toLowerCase();
  return R.handles.has(h) || [produktKey('', h), produktKey('', 'x-' + id)].some(k => k && R.schluessel.has(k));
};
const text = h => String(h || '').replace(/<[^>]+>/g, ' ').replace(/&amp;/g, '&').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();

// ---- 2:3-Fassung aus automation/bild_formate.py (nur wenn Preis + Hauptbild noch stimmen und gepusht) ----
const pinIndex = (() => {
  const m = new Map();
  try {
    const [kopf, ...zeilen] = fs.readFileSync(PIN_INDEX, 'utf8').split('\n').filter(Boolean);
    const sp = kopf.split('\t');
    for (const z of zeilen) { const w = z.split('\t'); const r = Object.fromEntries(sp.map((k, i) => [k, w[i] || ''])); m.set(`${r.name}\t${r.format}`, r); }
  } catch {}
  return m;
})();
// 23.09. 22:58 (Prüfer): social/pins/aufblasbarer-leuchtender-fga975036.jpg trug «LIGHT-UP AIRBLOWN INFLATABLES INDOOR & OUTDOOR
// USE». bild_formate.py misst jetzt jedes Quellbild per OCR (social/pins/_bildtext.tsv: url ohne ?v= → Wörter, Maximum aus zwei
// Lesarten) und rendert notfalls ein Ersatzbild (Manifest: `bild` = genutzte Quelle, `hauptbild` = Shop-Hauptbild damals).
// Produkte, deren Bilder ALLE Text tragen, stehen in social/pins/_uebersprungen.tsv. Hier gilt: ein Hauptbild mit ≥4 Wörtern
// wird NIE als Rohbild gepinnt — ohne nutzbare 2:3-Fassung kommt der nächste Kandidat.
const tsv = (pfad) => { try { const [kopf, ...zeilen] = fs.readFileSync(pfad, 'utf8').split('\n').filter(Boolean); const sp = kopf.split('\t'); return zeilen.map(z => { const w = z.split('\t'); return Object.fromEntries(sp.map((k, i) => [k, w[i] || ''])); }); } catch { return []; } };
const bildtext = new Map(tsv('social/pins/_bildtext.tsv').map(r => [r.url, parseInt(r.woerter, 10)]));
const textImBild = u => (bildtext.get(String(u || '').split('?')[0]) ?? -1) >= 4;
// Rohbild-Kandidat, den bild_formate.py nie gemessen hat (kein Manifest, kein Ledger): JETZT messen, sonst ginge ein Text-Bild
// als Rohbild durch — genau der Weg, auf dem der Aufblas-Pin am 23.09. 22:55 rausging. bildtext_pruefen.py --url liefert die
// Wortzahl (ZWEILESARTEN=1: Maximum aus 1× und 2×); keine Zahl = nicht messbar (kein tesseract) → nicht blockieren, melden.
function ocrJetzt(handle, url) {
  const key = String(url || '').split('?')[0];
  if (bildtext.has(key)) return bildtext.get(key);
  let n = -1;
  try {
    const out = execFileSync('python3', ['automation/bildtext_pruefen.py', '--url', url], { encoding: 'utf8', timeout: 120000, env: { ...process.env, ZWEILESARTEN: '1' } }).trim().split('\n').pop();
    if (/^-?\d+$/.test(out)) n = parseInt(out, 10);
  } catch {}
  if (n < 0) { log(`   ⚠ ${handle}: Bildtext nicht messbar (OCR) — Rohbild ungeprüft`); return n; }
  bildtext.set(key, n);
  if (!DRY) { const p = 'social/pins/_bildtext.tsv'; if (!fs.existsSync(p)) fs.writeFileSync(p, 'name\turl\twoerter\tgeprueft\n'); fs.appendFileSync(p, `${handle}\t${key}\t${n}\t${new Date().toISOString().slice(0, 19)}Z\n`); }
  return n;
}
const bildtextAlle = new Set(tsv('social/pins/_uebersprungen.tsv').map(r => r.name));
async function pinFassung(k) {
  const roh = { url: k.bild.url, art: 'Rohbild' };
  const m = pinIndex.get(`${k.handle}\tpin`);
  if (!m) return { ...roh, grund: 'keine 2:3-Fassung im Manifest' };
  if (!pinBildpreis(k.pinPreis, m)) return { ...roh, grund: `Preis im Bild ${m.preis_text} ≠ Shop ${k.pinPreis.min}/${k.pinPreis.max} → neu rendern` };
  if ((m.hauptbild || m.bild) !== k.bild.url.split('?')[0]) return { ...roh, grund: 'Hauptbild seit dem Rendern getauscht → neu rendern' };
  const url = `${RAW_PINS}${m.datei}?v=${m.sha1}`;
  try {
    const r = await fetch(url);
    if (r.status !== 200) return { ...roh, grund: `raw HTTP ${r.status} (noch nicht gepusht?)` };
    const sha = crypto.createHash('sha1').update(Buffer.from(await r.arrayBuffer())).digest('hex').slice(0, 16);
    if (sha !== m.sha1) return { ...roh, grund: 'raw-Stand ≠ Manifest (Push ausstehend)' };
    return { url, art: '2:3-Fassung', grund: `${m.preis_text}, ${m.kb} KB, ${m.erstellt}` };
  } catch (e) { return { ...roh, grund: `raw nicht erreichbar (${String(e.message || e).slice(0, 60)})` }; }
}

function pinTagGrund(p, quelle) {
  if (!Array.isArray(p.tags) || !p.tags.length || p.tags.some(t => typeof t !== 'string' || !t.trim()))
    return 'Produkt-Tags fehlen oder sind ungültig';
  const tags = p.tags.map(t => t.trim().toLowerCase());
  if (sperrTags(tags).length || tags.some(t => SPERR.has(t) || t.includes('rueckhol'))) return 'Sperr-Tag';
  if (halloweenOhneChLager(p.title, tags, quelle)) return `Halloween ohne ${CH_LAGER_TAG} (Übersee-Lieferzeit)`;
  if (vorrangPflicht.has(quelle) && !tags.includes(vorrangPflicht.get(quelle)))
    return `Vorrang «${quelle}» nur mit Tag ${vorrangPflicht.get(quelle)}`;
  return '';
}

// Nach der Normalisierung unter dem bestehenden Lock. Keine Freigabe aus der alten Kandidatenliste.
async function pinPlanen(k, body, ziel = '') {
  const d = await gql(`query($id:ID!,$pub:ID!){ product(id:$id){ id handle title tags status onlineStoreUrl
    priceRangeV2{ minVariantPrice{ amount currencyCode } maxVariantPrice{ amount currencyCode } }
    variants(first:50){ pageInfo{ hasNextPage } nodes{ id price availableForSale } }
    publishedOnPublication(publicationId:$pub) } }`, { id: k.id, pub: PINTEREST_PUB });
  const p = d.data.product;
  if (!p || p.id !== k.id || p.handle !== k.handle || p.title !== k.title || p.status !== 'ACTIVE'
      || !p.onlineStoreUrl || p.onlineStoreUrl !== k.onlineStoreUrl || p.publishedOnPublication !== true)
    throw new Error('Pin gestoppt, Produkt oder Kanal nicht mehr bestätigt');
  const grund = pinTagGrund(p, k.quelle);
  if (grund) throw new Error('Pin gestoppt, ' + grund);
  if (!pinPreisBestaetigt(k.pinPreis, p)) throw new Error('Pin gestoppt, Preis geändert oder Kaufbarkeit nicht bestätigt');
  return ziel ? mc(ziel, { method: 'PUT', body: JSON.stringify(body) }) : mc('/v2/scheduler/posts', { method: 'POST', body: JSON.stringify(body) });
}

const kandidaten = [], abgelehnt = new Map();
const ZIEL = NUR_LISTE || 80;   // 17.12.2026: 25 → 80. GEMESSEN: die ersten 25 Kandidaten der ersten Quelle (streetwear-grafik, BEST_SELLING) waren Hemden mit ausverkaufter günstigster Variante oder Jury-K.o. — bei JEDEM Lauf dieselben 25, «Kein Pin-Kandidat (25 geprüft)», die übrigen Quellen (hype-jetzt, bestseller, neu-eingetroffen …) wurden nie erreicht; 5 Pin-Slots blieben offen (Planer-Wache OHNE_BELEG pinterest). Die Schleife unten bricht beim ersten Treffer ab: ein grösseres Ziel kostet nur dann etwas, wenn die vorderen scheitern.    // 23.09.: 5 · 12.10.2026: 25 — am 11.10. lehnte die Gemini-Jury alle 5 ab (Halloween-Titel passten nicht
                                // zum Bild), der Poster meldete Erfolg und schwieg 67 h. Urteile sind gecacht (_gemini_jury.tsv): Abgelehnte kosten nichts.
for (const quelle of QUELLEN) {
  const d = await gql(`query($h:String!,$p:ID!){ collectionByHandle(handle:$h){ products(first:100, sortKey:BEST_SELLING){ nodes{
    id handle title productType tags status onlineStoreUrl descriptionHtml publishedOnPublication(publicationId:$p)
    priceRangeV2{ minVariantPrice{ amount currencyCode } maxVariantPrice{ amount currencyCode } } images(first:2){ nodes{ url width height } } } } } }`, { h: quelle, p: PINTEREST_PUB });
  const ns = d.data.collectionByHandle?.products?.nodes || [];
  for (const p of ns) {
    const tagGrund = pinTagGrund(p, quelle);
    const spanne = pinPreis(p.priceRangeV2);
    const bild = p.images.nodes[0];
    const grund = p.status !== 'ACTIVE' ? 'nicht aktiv' : !p.onlineStoreUrl ? 'nicht im Onlineshop' : !p.publishedOnPublication ? 'nicht im Pinterest-Kanal'
      : p.images.nodes.length < 2 ? '<2 Bilder' : !spanne ? 'CHF-Preis unklar' : spanne.von < 1900 ? 'unter CHF 19'
      : socialTor({ titel: p.title, handle: p.handle, tags: p.tags }) ? `Social-Tor ${socialTor({ titel: p.title, handle: p.handle, tags: p.tags })}`
      : tagGrund ? tagGrund : istKostuemTitel(p.title) ? 'Kostüm im Titel'
      : pinGeldImText(p.title) ? 'Preisangabe im Titel' : HEIL.test(p.title) ? 'Heilwort im Titel'
      : LIZENZ_FIGUR.test(p.title) ? 'Lizenzfigur im Titel'
      : istSommerware(p.title, text(p.descriptionHtml)) ? `Sommerware ausser Saison (${istSommerware(p.title, text(p.descriptionHtml))})`
      : saisonGrund({ titel: p.title, handle: p.handle, tags: (p.tags || []).join(' ') }, bezugsDatum()) ? saisonGrund({ titel: p.title, handle: p.handle, tags: (p.tags || []).join(' ') }, bezugsDatum())   // 18.12. T1
      : gepinnt.has(p.handle) ? 'schon gepinnt' : karussellHandles.has(p.handle) ? 'schon als Karussell beworben' : postSeen(bild.url) ? 'Bild schon gepostet'
      : (produktGepostet('', p.handle) || produktGepostet('', 'x-' + String(p.id).split('/').pop())) ? 'Ware schon in einem anderen Kanal beworben (Produkt-Ledger)'   // Hausregel «gleiches Produkt nie zweimal, auch nicht plattformübergreifend» (Prüfung 19.10.: drei Waren liefen als Reel UND als Pin)
      : (bild.width && Math.min(bild.width, bild.height || bild.width) < 600) ? 'Bild zu klein'
      : reelBelegt(p.handle, String(p.id).split('/').pop()) ? 'Ware als Reel/Short vorgemerkt oder gepostet (reels_seed.csv)'   // 08.12. C2: gebautes, noch nicht gepostetes Reel (ready) sieht produktGepostet nicht
      : bildtextAlle.has(p.handle) ? 'Lieferantentext in allen Bildern (OCR, _uebersprungen.tsv)'
      : kandidaten.some(k => k.handle === p.handle) ? 'doppelt in Quellen' : '';
    if (!grund) { kandidaten.push({ ...p, bild, quelle, pinPreis: spanne }); if (kandidaten.length >= ZIEL) break; }
    else { const k = `${quelle}: ${grund}`; abgelehnt.set(k, (abgelehnt.get(k) || 0) + 1); }
  }
  if (kandidaten.length >= ZIEL) break;
}
// GRUENDE=1 (Trockenlauf, 13.10.): Ablehnungsgründe je Quelle auf stderr — stört NUR_LISTE nicht (stdout bleibt Handle-Liste).
if (process.env.GRUENDE === '1') for (const [k, n] of [...abgelehnt].sort((x, y) => y[1] - x[1])) console.error(`  abgelehnt ${String(n).padStart(3)} × ${k}`);
if (NUR_LISTE) { for (const k of kandidaten) console.log(k.handle); process.exit(0); }
if (vorrang.length) log(`Vorrang-Quellen (${VORRANG}): ${vorrang.join(', ')}`);
let kandidat = null, fassung = null;
// 15.12.2026: Kaufbarkeit VOR OCR/Jury prüfen (dieselbe Prüfung wie pinPlanen). Vorher stand die Prüfung nur direkt vor dem Planen:
// ein Produkt, das sie nie besteht (günstigste Variante ausverkauft, >50 Varianten), wurde bei JEDEM Lauf wieder gewählt und scheiterte
// — 122 Fehlversuche am 15.12. 19:53–21:57 UTC, derselbe Hemd-Kandidat, und der Vorlauf verbrauchte damit sein Zeitbudget.
async function kaufbarJetzt(k) {
  try {
    const d = await gql(`query($id:ID!){ product(id:$id){ priceRangeV2{ minVariantPrice{ amount currencyCode } maxVariantPrice{ amount currencyCode } }
      variants(first:50){ pageInfo{ hasNextPage } nodes{ id price availableForSale } } } }`, { id: k.id });
    return pinPreisBestaetigt(k.pinPreis, d.data.product);
  } catch { return false; }
}
for (const k of kandidaten) {   // 23.09. 22:58: Text-Hauptbild nie als Rohbild — ohne nutzbare 2:3-Fassung der naechste
  if (!(await kaufbarJetzt(k))) { log(`   ⛔ ${k.handle}: beworbener Preis nicht kaufbar (günstigste Variante ausverkauft oder >50 Varianten) → übersprungen`); continue; }
  const f = await pinFassung(k);
  if (f.art === 'Rohbild') ocrJetzt(k.handle, k.bild.url);
  if (f.art === 'Rohbild' && textImBild(k.bild.url)) { log(`   ⛔ ${k.handle}: Hauptbild trägt Lieferantentext (OCR ${bildtext.get(k.bild.url.split('?')[0])} Wörter), 2:3-Fassung nicht nutzbar (${f.grund}) → übersprungen`); continue; }
  // 28.09.2026 Gemini-Vision-Jury («jede post ein meisterwerk»): Pin-Bild + Titel/Preis wie eine Kundin ansehen.
  // Urteile liegen im Cache (dropship/_gemini_jury.tsv) — ein abgelehntes Bild kostet beim naechsten Lauf nichts.
  { const j = juryPruefen(f.url, `${k.title}\n${k.pinPreis.text}`, 'bild');
    if (j.status !== 0) { log(`   ⛔ ${k.handle}: Gemini-Jury ${j.status === 4 ? '' : 'ohne Urteil '}${j.info} → übersprungen`); continue; }
    log(`   ✅ Gemini-Jury: ${j.info}`); }
  kandidat = k; fassung = f; break;
}
// 12.10.2026: Exit 3 statt 0 — «kein Kandidat» ist KEIN Erfolg. Mit 0 setzte social_autopilot.sh die 48-h-Marke und der
// Kanal stand still, ohne dass ein Log «fehlgeschlagen» sagte (Ampel: «still: Pinterest, letzter vor 67 h»).
if (!kandidat) { console.log(`Kein Pin-Kandidat (${kandidaten.length} geprüft, alle abgelehnt; Quellen: ${QUELLEN.join(', ')}).`); process.exit(3); }

// ---- 08.12.2026 (C2, Nachbesserung nach der unabhängigen Prüfung): ZWEITE Prüfung der Reel-Queue direkt vor dem Pin ---------------------------------
// Die Queue wird oben EINMAL gelesen; OCR und Gemini-Jury je Kandidat dauern bis zu mehreren Minuten — in dieser Zeit kann für DIESELBE Ware ein Reel gebaut
// (oder von einem Poster belegt) worden sein. Darum für den gewählten Kandidaten noch einmal lesen. Bewusst VOR dem Lock und auch im Trockenlauf: der Reel-Bau
// (cj_video_reel_engine.mjs, bild_reel_auswahl.py) schreibt die Queue ohne den Post-Lock — der Lock würde sie nicht schützen —, das Restfenster danach ist nur noch
// Board-Abruf + Normalisieren + Planen (Sekunden), und der Trockenlauf prüft dieselbe Zeile wie der echte Lauf. Wie beim ersten Lesen nur ein Ausschluss: nicht
// lesbar → Exit 1 (kein Pin); belegt → Exit 3 (social_autopilot.sh: neuer Versuch in 2 h — dann steht die Ware beim ersten Lesen schon auf der Liste).
// Test + Mutanten: automation/pin_reserviert_test.mjs.
let REEL2;
try { REEL2 = reelBelegung(); }
catch (e) { console.error(`⛔ Reel-Queue vor dem Pin nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(1); }
if (reelBelegt(kandidat.handle, String(kandidat.id).split('/').pop(), REEL2)) { console.log(`⛔ ${kandidat.handle}: inzwischen als Reel/Short vorgemerkt (Reel-Queue, zweite Prüfung vor dem Pin) → kein Pin, neuer Versuch später.`); process.exit(3); }
log(`   ✅ Reel-Queue vor dem Pin erneut gelesen: ${kandidat.handle} frei (${REEL2.zeilen} von ${REEL2.gesamt} Zeilen belegen Ware).`);

const suchtext = `${kandidat.title} ${kandidat.productType}`;
// 04.12.2026 (Betreiber «printerest top sachen in shop»): Ware aus dem Streetwear-Regal (Sammlung streetwear-grafik) bekommt ein eigenes
// Board, sobald es auf dem Konto steht. Anlegen geht nur in der Pinterest-App (Metricool kann keine Boards anlegen, der Hetzner-Agent steht
// seit 23.11.) — bis dahin das passende Mode-Board statt des Auffang-Boards «Geschenkideen Schweiz» (Hoodie/Hemd ist kein Geschenk-Pin).
const STREETWEAR_BOARD = 'Streetwear & Grafik-Looks';
const streetwear = kandidat.quelle === 'streetwear-grafik';
const boardName = streetwear ? STREETWEAR_BOARD : (BOARDS.find(([rx]) => rx.test(suchtext)) || [null, 'Geschenkideen Schweiz'])[1];
const boards = DRY && !TOKEN ? [] : (await mc('/v2/scheduler/boards/pinterest?brandId=' + BLOG)).data || [];
const board = boards.find(b => b.name === boardName)
  || (streetwear ? boards.find(b => b.name === (/damen|frauen|women/i.test(suchtext) ? 'Sommerkleider & Damenmode 2026' : 'Herrenmode Schweiz')) : null)
  || boards.find(b => b.name === 'Geschenkideen Schweiz');
const preis = kandidat.pinPreis.text;
const saetze = text(kandidat.descriptionHtml).split(/(?<=[.!?])\s+/).filter(s => s.length > 25 && !pinGeldImText(s) && !HEIL.test(s) && !/vergriffen|Sommer 2026|Premium-Liebling/i.test(s)
  && !/Warum bei LuxeStyle|Details\s*Marke|hochwertige Qualit|Schweizer Support|info@luxestyle|\?\s*$/i.test(s));   // 18.10.: Fortura-Vorlagenmüll («…Warum bei LuxeStyle kaufen?») stand in 9 von 19 geplanten Pins
const beschreibung = `${(saetze.slice(0, 2).join(' ') || kandidat.title).slice(0, 330)}\n\n${preis} · Gratis-Versand ab CHF 50 · 30 Tage Rückgabe · Kleiner Schweizer Shop 🇨🇭`.slice(0, 480);
// 30.09.2026 Betreiber «immer sie markieren und auch andere orte»: Model-Material nur mit @tatjanalarsinamoira (post_guard.modelSperre) — beim Pin steht sie im Text
const mitModel = modelSperre([kandidat.bild?.url, fassung.url], '') ? `${beschreibung.slice(0, 430)}\nModel: @tatjanalarsinamoira (Instagram)` : beschreibung;
{ const ms = modelSperre([kandidat.bild?.url, fassung.url], mitModel); if (ms) { console.error('⛔', ms); process.exit(3); } }
const link = `${kandidat.onlineStoreUrl}?utm_source=pinterest&utm_medium=social&utm_campaign=metricool_pin`;
const titel = kandidat.title.slice(0, 100);
console.log(`Pin: ${titel}\n  Quelle: ${kandidat.quelle} · Board: ${board ? board.name : boardName + ' (?)'}${board && board.name !== boardName ? ` (gewünscht «${boardName}», fehlt → Fallback)` : ''} · ${preis}\n  Link: ${link}\n  Bild: ${fassung.art} ${fassung.url.slice(0, 110)}\n        (${fassung.grund})\n  Text: ${beschreibung.slice(0, 140)}…`);
if (DRY) { console.log('[DRY] würde jetzt pinnen.'); process.exit(0); }
if (!board) { console.error('⛔ Kein Pinterest-Board lesbar'); process.exit(1); }

// 16.12.2026 ERSETZEN statt neu (Saisonfilter): ERSETZE_ID + ERSETZE_UUID + ERSETZE_ZEIT («JJJJ-MM-TTTHH:MM:SS», Zürich) = einen schon
// geplanten Pin (z. B. Sommerware im Dezember) an DEMSELBEN Termin mit diesem Kandidaten überschreiben (PUT, nicht löschen). Alle Wachen gelten wie beim Neu-Pin.
const ERSETZE = process.env.ERSETZE_ID ? { id: process.env.ERSETZE_ID, uuid: process.env.ERSETZE_UUID || '', zeit: process.env.ERSETZE_ZEIT || '' } : null;
if (ERSETZE && !/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d$/.test(ERSETZE.zeit)) { console.error('⛔ ERSETZE_ZEIT fehlt/unlesbar'); process.exit(1); }
const wann = publishAt(VORLAUF * 60000);
const f = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: TZ, hour12: false, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit' }).formatToParts(wann).filter(p => p.type !== 'literal').map(p => [p.type, p.value]));
const dateTime = `${f.year}-${f.month}-${f.day}T${f.hour === '24' ? '00' : f.hour}:${f.minute}:${f.second}`;
const release = postLock(20);
try {
  const n = await mc(`/actions/normalize/image/url?url=${encodeURIComponent(fassung.url)}`);
  const norm = typeof n === 'string' ? n.replace(/^"|"$/g, '') : (n.data?.url || n.url || (typeof n.data === 'string' ? n.data : ''));
  if (!norm) throw new Error('normalize: keine URL');
  const body = { publicationDate: { dateTime, timezone: TZ }, text: mitModel, providers: [{ network: 'pinterest' }], media: [norm],
    autoPublish: true, draft: false, shortener: false,
    pinterestData: { boardId: board.id, pinTitle: titel, pinLink: link, pinNewFormat: true } };
  if (ERSETZE) { body.publicationDate.dateTime = ERSETZE.zeit; body.id = Number(ERSETZE.id); if (ERSETZE.uuid) body.uuid = ERSETZE.uuid; }
  const r = ERSETZE ? await pinPlanen(kandidat, body, `/v2/scheduler/posts/${ERSETZE.id}`) : await pinPlanen(kandidat, body);
  const pid = String(r?.data?.id || r?.id || '');
  postMark(kandidat.bild.url);
  try { produktMerkenReel('', '', kandidat.id, kandidat.handle); } catch (e) { console.error('⚠️ Produkt-Ledger nicht geschrieben (Pin ist geplant):', String(e.message || e).slice(0, 120)); }
  fs.appendFileSync(LEDGER, `${new Date().toISOString()}\t${kandidat.handle}\t${board.name}\tmetricool:${pid}${ERSETZE ? ' ersetzt:' + ERSETZE.id : ''}\t${kandidat.quelle}\t${fassung.art === '2:3-Fassung' ? 'bild=2:3' : 'bild=roh'}\n`);
  if (ERSETZE) console.log(`♻️ ersetzt Metricool-Post ${ERSETZE.id} (Termin ${ERSETZE.zeit} bleibt)`);
  console.log(`✅ Pin geplant (${ERSETZE ? ERSETZE.zeit : dateTime} ${TZ}) auf «${board.name}», Metricool-Post ${pid || '?'}, ${fassung.art}`);
} catch (e) { console.error('✗ Pin fehlgeschlagen:', String(e.message || e)); process.exitCode = 1; }
finally { release(); }
