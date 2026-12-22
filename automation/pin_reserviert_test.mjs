#!/usr/bin/env node
/* pin_reserviert_test.mjs — Pin-Poster: Ware mit Reel/Short in der Queue wird nicht gepinnt (Verbesserung C2-pin-reserviert, 08.12.2026)
 *
 * KLASSE: Der Pin-Poster prüfte nur GEPOSTETE Ware (produktGepostet → dropship/_posted_produkte.txt). Ein Bild-Reel schreibt seinen Schlüssel erst beim
 * Posten; gebaut (Status ready) war es für den Pin unsichtbar. GEMESSEN: «weisser-kapuzen-shearling-mantel-631600» — Pin 03.12. 13:45 Z, Reel am
 * 03.12. gebaut, 04.12. 14:06 Z als YouTube-Short gepostet. Jetzt schliesst der Pin-Poster jede Ware aus, die in automation/reels_seed.csv mit Status
 * ready/pending/posting…/posted… steht; ist die Queue nicht lesbar, wird nicht gepinnt (Exit 1).
 *
 * Der Poster läuft hier ECHT (Kindprozess) in einem Wegwerf-Ordner (Attrappen-Repo: Kopien von Poster, post_guard, ganzer lib/ + data/saison_fenster.json + eine
 * Attrappen-Queue), Shopify wird per lib/fake_fetch_preload.mjs gefälscht (kein echtes Netz, env nur mit PATH), NUR_LISTE=50 → nur die Kandidatenliste,
 * nichts wird geplant. Die echten Ledger und Queues werden nie berührt. Dazu das Messgerät automation/pin_doppel_zaehlen.mjs (Eichprobe: Köder + echter Fall).
 *
 * PRÜFUMGEBUNG (Nachbesserung 08.12. nach der unabhängigen Prüfung): Der Poster liest den Metricool-Token ersatzweise aus /tmp/metricool.env. Läge die Datei auf dem
 * Rechner, fragte er Metricool (der Fake weist es ab, aber 4 Prüfungen würden rot — gemessen mit einer Attrappe). Darum: (1) der Kindprozess bekommt die Datei per
 * Preload MIT Attrappen-Token VORGESPIELT (in /tmp wird nichts geschrieben — dort liegt im Betrieb der echte Token), (2) die Poster-KOPIE liest stattdessen einen leeren Pfad im
 * Wegwerf-Ordner (die Austausch-Stelle muss genau 1× im Poster stehen, sonst «KAPUTT»), (3) der Test beweist beides: ohne Austausch fragt der Poster Metricool (Köder wirkt),
 * mit Austausch geht jeder Netzaufruf nur an Shopify. Alle Läufe laufen unter dem Köder — das Ergebnis hängt nicht davon ab, was auf dem Rechner liegt.
 *
 * ZWEITPRÜFUNG vor dem Pin: die Queue-Änderung zwischen erstem und zweitem Lesen kommt aus einer Attrappe der OCR-Prüfung (automation/bildtext_pruefen.py im Wegwerf-Ordner;
 * der Poster ruft sie je Rohbild-Kandidat VOR der Jury auf) — der Poster selbst bleibt unverändert.
 *
 *   node automation/pin_reserviert_test.mjs               → Test (Exit 1 bei Fehler)
 *   node automation/pin_reserviert_test.mjs --mutationen  → jede Schutzbedingung einzeln ausgebaut (Poster, Messgerät, Prüfumgebung); der Test MUSS jedes Mal rot werden
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { serialisieren } from './lib/queue_csv.mjs';
import { lauf as fakeLauf } from './lib/fake_fetch_lauf.mjs';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const ECHTER_POSTER = path.join(HIER, 'metricool_pinterest_pin.mjs');
const ECHTES_ZAEHLGERAET = path.join(HIER, 'pin_doppel_zaehlen.mjs');
const SHOP = 'au3j0y-hq.myshopify.com';
const WARN = '⚠️';
const GRUND = 'Ware als Reel/Short vorgemerkt oder gepostet (reels_seed.csv)';
const TOKEN_PFAD = '/tmp/metricool.env';                                  // hier liest der Poster (tokenLesen) den Metricool-Token, wenn METRICOOL_USER_TOKEN fehlt
const KOEDER_TOKEN = ['attrappe', 'kein', 'echter', 'token'].join('-');   // aus Teilen gebaut: nie ein Token-Muster im Repo
// Preload für den Kindprozess: tut so, als läge TOKEN_PFAD mit einem Token auf dem Rechner (nur im Kindprozess, auf der Platte entsteht nichts)
const KOEDER_HOOK = [
  "import fs from 'node:fs';",
  `const PFAD = ${JSON.stringify(TOKEN_PFAD)}, INHALT = ${JSON.stringify('METRICOOL_USER_TOKEN=' + KOEDER_TOKEN + '\n')};`,
  'const echt = fs.readFileSync;',
  'fs.readFileSync = function (p, ...a) { return String(p) === PFAD ? INHALT : echt.call(this, p, ...a); };',
].join('\n') + '\n';

// ------------------------------------------------------------------------------------------------ Attrappen
const KOPF = ['id', 'scheduled_date', 'video_url', 'caption', 'hashtags', 'platforms', 'status', 'posted_at', 'post_url'];
const zeile = (id, status, caption = '', postedAt = '') => [id, '2026-12-03', `https://cdn.example/${id}.mp4`, caption, '#luxestyle', 'instagram', status, postedAt, ''];
const mitLink = h => `Titel ${h}\n\n🔗 luxestyle.ch/products/${h} (Link in Bio)`;
const csv = rows => serialisieren([KOPF, ...rows]);
const produkt = (handle, id) => ({
  id: `gid://shopify/Product/${id}`, handle, title: handle.replace(/-\d+$/, '').replace(/-/g, ' '), productType: 'Test', tags: ['hype-jetzt'], status: 'ACTIVE',
  onlineStoreUrl: `https://luxestyle.ch/products/${handle}`, descriptionHtml: '<p>Beschreibung.</p>', publishedOnPublication: true,
  priceRangeV2: { minVariantPrice: { amount: '29.90', currencyCode: 'CHF' }, maxVariantPrice: { amount: '29.90', currencyCode: 'CHF' } },
  images: { nodes: [1, 2].map(i => ({ url: `https://cdn.example/${handle}-${i}.jpg`, width: 1200, height: 1200 })) },
});
// Jede Schutzbedingung des Posters hat EINEN eigenen Handle (so zeigt eine Mutation genau, welche Bedingung fehlt).
const H = {
  FALL: 'weisser-kapuzen-shearling-mantel-631600',            // der gemessene Fall: bildreel-<handle>, Status ready (gebaut, nicht gepostet)
  B: 'gartenlampe-solar-bewegungsmelder-100001',              // cjreel-…, posted-youtube, nur Link in der Caption
  C: 'kuechenwaage-digital-edelstahl-100002',                 // Status pending
  D: 'handyhalter-auto-magnet-100003',                        // Status posting (Claim läuft)
  D2: 'fahrradklingel-retro-messing-100004',                  // Status posting-unklar-pruefen
  E: 'faltbare-yogamatte-rutschfest-100005',                  // jury-skip → frei
  F: 'ladekabel-textil-dreifach-100006',                      // archived-deadurl → frei
  G: 'lunchbox-edelstahl-auslaufsicher-100007',               // v1-Reel cjreel-<Shopify-ID> ohne Link
  Hh: 'schreibtischlampe-led-dimmbar-100008',                 // bildreel-<handle> ohne Link in der Caption
  S: 'gartenlampe-solar-bewegungsmelder-999999',              // gleicher Name wie B, andere Nummer → produktKey-Gleichheit
  K: 'ring-100200',                                           // Slug «ring» < 6 Zeichen → produktKey leer, nur der nackte Handle greift
  FREI1: 'wandregal-eiche-schwebend-100009', FREI2: 'trinkflasche-edelstahl-750ml-100010',
  // Nachbesserung (Prüfer, Mangel 3): die zwei Schutzbedingungen, die kein Fall abdeckte, und die Klein-Schreibung der Zeilen-ID
  Z1: 'doppel-link-ware-eins-100011', Z2: 'doppel-link-ware-zwei-100012',   // EINE Caption mit ZWEI Produktlinks (in der echten Queue: promo-hoodie-herbst-a) — beide Waren sind belegt
  N1: 'skip-mit-posted-100013',                               // Status «skip-posted-x»: «posted» steht nur in der Mitte → belegt nichts (Anker ^ im Statusfilter)
  N2: 'skip-mit-ready-100014',                                // Status «jury-skip-ready»: «ready» steht am Ende → belegt nichts
  U: 'grossbuchstaben-id-ware-100015',                        // Zeilen-ID «Bildreel-<handle>» mit grossem B: die ID wird klein gelesen
};
const G_ID = '15449432916353';
const ALLE = [H.FALL, H.B, H.C, H.D, H.D2, H.E, H.F, H.G, H.Hh, H.S, H.K, H.FREI1, H.FREI2, H.Z1, H.Z2, H.N1, H.N2, H.U];
const knoten = (liste = ALLE) => liste.map((h, i) => produkt(h, h === H.G ? G_ID : String(15440000000001 + i)));
const REIHEN = [
  zeile(`bildreel-${H.FALL}`, 'ready', mitLink(H.FALL)),
  zeile('cjreel-1111111111111111111', 'posted-youtube', mitLink(H.B), '2026-12-04T10:00:00.000Z'),
  zeile('5', 'pending', mitLink(H.C)),
  zeile('cjreel-2222222222222222222', 'posting', mitLink(H.D)),
  zeile('cjreel-3333333333333333333', 'posting-unklar-pruefen', mitLink(H.D2).toUpperCase()),   // Link in Grossschreibung: die Caption wird klein gelesen
  zeile('cjreel-4444444444444444444', 'jury-skip', mitLink(H.E)),
  zeile('cjreel-5555555555555555555', 'archived-deadurl', mitLink(H.F)),
  zeile(`cjreel-${G_ID}`, 'posted-ig-fb', 'Titel Lunchbox, ohne Link'),
  zeile(`bildreel-${H.Hh}`, 'ready', 'Titel Schreibtischlampe, ohne Link'),
  zeile('cjreel-6666666666666666666', ' Posted-TikTok ', `Ring-Reel https://luxestyle.ch/products/${H.K}?utm_source=x)`),   // Grossschreibung, Leerzeichen, Link endet an «?»
  zeile('montage-ohne-produkt', 'ready', 'Sammelvideo ohne Produktlink'),                                                    // belegt kein Produkt, darf nichts kaputt machen
  zeile('cjreel-7777777777777777777', 'dup-produkt-skip', mitLink(H.FREI1)),                                                 // Skip belegt nichts
  // Nachbesserung (Prüfer, Mangel 3) — hinten angehängt, damit die Zeilen-Nummern oben stehen bleiben
  zeile('cjreel-8888888888888888888', 'posted-youtube', `Zwei Waren in einem Video: https://luxestyle.ch/products/${H.Z1} und https://luxestyle.ch/products/${H.Z2}`, '2026-12-04T10:00:00.000Z'),   // 12: beide Links belegen
  zeile('cjreel-9999999999999999999', 'skip-posted-x', mitLink(H.N1)),                                                       // 13: «posted» in der Mitte → kein Beleg
  zeile('cjreel-1010101010101010101', 'jury-skip-ready', mitLink(H.N2)),                                                     // 14: «ready» am Ende → kein Beleg
  zeile(`Bildreel-${H.U}`, 'ready', 'Titel Grossbuchstaben-ID, ohne Link'),                                                  // 15: ID mit grossem B → belegt trotzdem
];
// Start-Queue der Zweitprüfung: nur ein Skip-Eintrag (belegt nichts, der Kopf zählt) plus die Zeilen, die «inzwischen» dazukommen
const mitReel = (...zeilen) => csv([zeile('cjreel-4444444444444444444', 'jury-skip', mitLink(H.E)), ...zeilen]);

/** Attrappen-Repo + echter Lauf des Posters (Pfad `poster`) → {rc, handles, out, err, aufrufe, hosts, gemerkt}. csvText === null: keine Queue-Datei.
 *  ohnePatch / ohneKoeder: nur für die Eichprobe und die Prüfstand-Mutanten (siehe «PRÜFUMGEBUNG» oben). dateien: {relativer Pfad: Text} zusätzlich ins Wegwerf-Repo;
 *  merken: relative Pfade, deren Vorhandensein nach dem Lauf gemeldet wird (gemerkt). */
function laufeRoh(poster, { csvText, nodes = knoten(), env = {}, ohnePatch = false, ohneKoeder = false, dateien = {}, merken = [] }) {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'pin_res_'));
  try {
    fs.mkdirSync(path.join(d, 'automation', 'lib'), { recursive: true });
    fs.mkdirSync(path.join(d, 'dropship'), { recursive: true });
    // Poster-Kopie: der Token-Pfad zeigt auf eine NICHT vorhandene Datei im Wegwerf-Ordner — nie auf eine Datei des Rechners.
    let quelle = fs.readFileSync(poster, 'utf8');
    if (!ohnePatch) {
      const anzahl = quelle.split(`'${TOKEN_PFAD}'`).length - 1;
      if (anzahl !== 1) throw new Error(`KAPUTT: «${TOKEN_PFAD}» steht ${anzahl}× im Poster (muss genau 1× stehen — sonst biegt die Prüfumgebung den Token-Pfad nicht um und der Test hängt vom Rechner ab)`);
      quelle = quelle.replace(`'${TOKEN_PFAD}'`, () => `'${path.join(d, 'metricool.env.nicht-vorhanden')}'`);
    }
    fs.writeFileSync(path.join(d, 'automation', 'metricool_pinterest_pin.mjs'), quelle);
    // Auch die Poster-Sperre in die Kopie biegen: der Volllauf nahm sonst das ECHTE /tmp/ig_post.lock — er blockierte damit kurz die laufenden Poster und fiel selbst durch, wenn einer die Sperre hielt.
    const wache = fs.readFileSync(path.join(HIER, 'post_guard.mjs'), 'utf8');
    if (wache.split("'/tmp/ig_post.lock'").length !== 2) throw new Error('KAPUTT: «/tmp/ig_post.lock» steht nicht genau 1× in post_guard.mjs');
    fs.writeFileSync(path.join(d, 'automation', 'post_guard.mjs'), wache.replace("'/tmp/ig_post.lock'", () => `'${path.join(d, 'ig_post.lock')}'`));
    // Die ganze lib/ (Module + Regel-JSON) und die Saison-Daten: eine feste Dateiliste veraltete bei jedem neuen Import des Posters (saison_sperre/sommerware, 16./18.12.) und
    // liess jeden Lauf mit ERR_MODULE_NOT_FOUND scheitern.
    for (const e of fs.readdirSync(path.join(HIER, 'lib'), { withFileTypes: true })) if (e.isFile() && /\.(mjs|json)$/.test(e.name)) fs.copyFileSync(path.join(HIER, 'lib', e.name), path.join(d, 'automation', 'lib', e.name));
    fs.mkdirSync(path.join(d, 'automation', 'data'), { recursive: true });
    fs.copyFileSync(path.join(HIER, 'data', 'saison_fenster.json'), path.join(d, 'automation', 'data', 'saison_fenster.json'));
    for (const n of ['klingenregel.mjs', 'klingenregel.json', 'data/social_tor.json']) fs.copyFileSync(path.join(HIER, n), path.join(d, 'automation', n));   // 22.12.2026 Social-Tor
    if (csvText !== null) fs.writeFileSync(path.join(d, 'automation', 'reels_seed.csv'), csvText);
    for (const [rel, inhalt] of Object.entries(dateien)) { fs.mkdirSync(path.dirname(path.join(d, rel)), { recursive: true }); fs.writeFileSync(path.join(d, rel), inhalt); }
    const koeder = {};
    if (!ohneKoeder) { const hook = path.join(d, 'koeder_hook.mjs'); fs.writeFileSync(hook, KOEDER_HOOK); koeder.NODE_OPTIONS = `--import=${pathToFileURL(hook).href}`; }
    const szenario = { hosts: [SHOP], routes: [{ name: 'kollektion', match: { method: 'POST', host: SHOP, pathRegex: 'graphql\\.json$', queryRegex: 'collectionByHandle' },
      respond: { json: { data: { collectionByHandle: { products: { nodes } } } } } },
      // 15.12.2026: der Poster prüft die Kaufbarkeit jetzt schon in der Auswahl (kaufbarJetzt) — alle Attrappen kosten 29.90, eine kaufbare Variante
      { name: 'kaufbar', match: { method: 'POST', host: SHOP, pathRegex: 'graphql\\.json$', queryRegex: 'variants\\(first:50\\)' },
        respond: { json: { data: { product: { priceRangeV2: { minVariantPrice: { amount: '29.90', currencyCode: 'CHF' }, maxVariantPrice: { amount: '29.90', currencyCode: 'CHF' } },
          variants: { pageInfo: { hasNextPage: false }, nodes: [{ id: 'gid://shopify/ProductVariant/1', price: '29.90', availableForSale: true }] } } } } } }] };
    const r = fakeLauf({ dir: d, skript: path.join(d, 'automation', 'metricool_pinterest_pin.mjs'), szenario,
      env: { NUR_LISTE: '50', GRUENDE: '1', NUR_QUELLE: 'hype-jetzt', SHOPIFY_ADMIN_TOKEN: 'attrappe', QUEUE_CSV_STABIL_MS: '30', QUEUE_CSV_LESEN_MAX_MS: '600', ...koeder, ...env } });
    return { rc: r.status, handles: r.stdout.split('\n').map(s => s.trim()).filter(Boolean), out: r.stdout, err: r.stderr, aufrufe: r.aufrufe.length,
      hosts: r.aufrufe.map(a => a.host), gemerkt: Object.fromEntries(merken.map(m => [m, fs.existsSync(path.join(d, m))])) };
  } finally { fs.rmSync(d, { recursive: true, force: true }); }
}

// ------------------------------------------------------------------------------------------------ Test des Posters
function pruefenPoster(poster, opt = {}) {   // opt = Prüfstand-Mutation ({ohnePatch}/{ohneKoeder}), wirkt auf JEDEN Lauf; leer im echten Test
  const fehler = []; let n = 0;
  const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };
  const sortiert = a => [...a].sort();
  const laufe = (p, o) => laufeRoh(p, { ...o, ...opt });

  // 0. Prüfumgebung (siehe Kopfkommentar): der Köder muss WIRKEN, sonst beweist «grün» nichts — OHNE den Pfad-Austausch liest der Poster die vorgespielte
  //    /tmp/metricool.env und fragt Metricool (der Fake weist den Host ab; hier zählt nur, DASS er fragt). Der Hauptlauf unten beweist das Gegenstück.
  const k0 = laufeRoh(poster, { csvText: csv(REIHEN), ohnePatch: true, ohneKoeder: opt.ohneKoeder });
  gleich('Köder wirkt: OHNE Pfad-Austausch fragt der Poster Metricool (vorgespielte /tmp/metricool.env wird gelesen)', k0.hosts.includes('app.metricool.com'), true);

  // 1. Hauptlauf: jede belegende Zeile sperrt GENAU ihre Ware, frei bleibt alles andere
  const a = laufe(poster, { csvText: csv(REIHEN) });
  gleich('Hauptlauf: Exit 0 (nur Kandidatenliste)', a.rc, 0);
  gleich('Hauptlauf: Shopify-Abfrage kam an (Attrappe, kein anderes Netz)', a.aufrufe, 1);
  gleich('Hauptlauf: alle Netzaufrufe gehen an Shopify (kein Metricool, obwohl /tmp/metricool.env vorgespielt wird)', a.hosts, [SHOP]);
  gleich('Hauptlauf: gelistet wird nur freie Ware (E jury-skip, F archived, FREI1 dup-skip, FREI2 ohne Zeile, N1 skip-posted-x, N2 jury-skip-ready)', sortiert(a.handles), sortiert([H.E, H.F, H.FREI1, H.FREI2, H.N1, H.N2]));
  gleich('Fall (ready, bildreel-Zeile): gesperrt', a.handles.includes(H.FALL), false);
  gleich('Status posted-youtube, nur Link: gesperrt', a.handles.includes(H.B), false);
  gleich('Status pending: gesperrt', a.handles.includes(H.C), false);
  gleich('Status posting: gesperrt', a.handles.includes(H.D), false);
  gleich('Status posting-unklar-pruefen: gesperrt', a.handles.includes(H.D2), false);
  gleich('v1-Reel cjreel-<Shopify-ID> ohne Link: gesperrt über die Shopify-ID', a.handles.includes(H.G), false);
  gleich('bildreel-<handle> ohne Link in der Caption: gesperrt über die ID', a.handles.includes(H.Hh), false);
  gleich('gleicher Name, andere Nummer: gesperrt (produktKey wie produktGepostet)', a.handles.includes(H.S), false);
  gleich('kurzer Handle (kein produktKey), Status « Posted-TikTok », Link endet an «?»: gesperrt über den nackten Handle', a.handles.includes(H.K), false);
  gleich('Gegenprobe jury-skip: NICHT gesperrt (keine Überblockade)', a.handles.includes(H.E), true);
  gleich('Gegenprobe archived-deadurl: NICHT gesperrt', a.handles.includes(H.F), true);
  gleich('Gegenprobe dup-produkt-skip: NICHT gesperrt', a.handles.includes(H.FREI1), true);
  gleich('Gegenprobe ohne Queue-Zeile: NICHT gesperrt', a.handles.includes(H.FREI2), true);
  gleich('Caption mit ZWEI Produktlinks: der erste Link sperrt seine Ware', a.handles.includes(H.Z1), false);
  gleich('Caption mit ZWEI Produktlinks: der ZWEITE Link sperrt seine Ware (nicht nur der erste)', a.handles.includes(H.Z2), false);
  gleich('Zeilen-ID «Bildreel-<handle>» (grosses B): gesperrt, die ID wird klein gelesen', a.handles.includes(H.U), false);
  gleich('Gegenprobe Status «skip-posted-x» («posted» nur in der Mitte): NICHT gesperrt (Anker ^)', a.handles.includes(H.N1), true);
  gleich('Gegenprobe Status «jury-skip-ready» («ready» am Ende): NICHT gesperrt (Anker ^)', a.handles.includes(H.N2), true);
  gleich('Grund steht im Log (GRUENDE=1): 12 × «…vorgemerkt oder gepostet»', new RegExp(`abgelehnt\\s+12 × hype-jetzt: ${GRUND.replace(/[()/]/g, '\\$&')}`).test(a.err), true);

  // 2. Echter Fall als Wiederholung des 03.12.: Queue-Stand «ready», Shopify liefert den Handle + eine freie Ware → der Pin darf den Fall nicht wählen
  const b = laufe(poster, { csvText: csv([zeile(`bildreel-${H.FALL}`, 'ready', mitLink(H.FALL))]), nodes: knoten([H.FALL, H.FREI2]) });
  gleich('Wiederholung 03.12.: gelistet wird nur die freie Ware', b.handles, [H.FREI2]);
  // … und nach dem Posten (Stand 04.12.) bleibt er gesperrt
  const b2 = laufe(poster, { csvText: csv([zeile(`bildreel-${H.FALL}`, 'posted-youtube', mitLink(H.FALL), '2026-12-04T14:06:42.370Z')]), nodes: knoten([H.FALL, H.FREI2]) });
  gleich('Stand 04.12. (posted-youtube): weiter gesperrt', b2.handles, [H.FREI2]);

  // 2b. Volllauf im Trockenmodus (DRY=1, Jury aus, Netz gefälscht, kein Metricool): WELCHE Ware würde der Poster wirklich pinnen? Nicht den Fall, sondern die freie.
  const v = laufe(poster, { csvText: csv([zeile(`bildreel-${H.FALL}`, 'ready', mitLink(H.FALL))]), nodes: knoten([H.FALL, H.FREI2]), env: { NUR_LISTE: '', DRY: '1', JURY: '0' } });
  gleich('Volllauf (Trockenmodus): Exit 0 und «würde jetzt pinnen»', [v.rc, /\[DRY\] würde jetzt pinnen\./.test(v.out)], [0, true]);
  gleich('Volllauf: gepinnt würde die freie Ware (nicht der Fall mit Reel)', /^Pin: trinkflasche edelstahl 750ml$/m.test(v.out) && !/weisser kapuzen shearling mantel/.test(v.out), true);
  gleich('Volllauf: das Log nennt die Reel-Queue mit Zahlen (1 von 1 Zeilen)', /Reel-Queue automation\/reels_seed\.csv: 1 von 1 Zeilen belegen Ware \(1 Handles, 1 Schlüssel\)/.test(v.out), true);
  gleich('Volllauf: die Zweitprüfung vor dem Pin lief und fand die freie Ware frei (Log)', /Reel-Queue vor dem Pin erneut gelesen: trinkflasche-edelstahl-750ml-100010 frei \(1 von 1 Zeilen belegen Ware\)/.test(v.out), true);

  // 3. Keine Überblockade: nur Zeilen, die nichts belegen → alles wird gelistet
  const c = laufe(poster, { csvText: csv(REIHEN.filter((_, i) => [5, 6, 10, 11, 13, 14].includes(i))) });
  gleich(`nur jury-skip/archived/montage-ohne-Link/dup-skip/skip-posted-x/jury-skip-ready in der Queue: alle ${ALLE.length} Waren gelistet`, sortiert(c.handles), sortiert(ALLE));
  gleich('… und kein Grund «Reel» im Log', /Reel\/Short vorgemerkt/.test(c.err), false);

  // 4. Fail-closed: Queue nicht lesbar → kein Pin, Exit 1, nichts gelistet
  const f1 = laufe(poster, { csvText: null });
  gleich('Queue-Datei fehlt: Exit 1', f1.rc, 1);
  gleich('Queue-Datei fehlt: keine Kandidaten', f1.handles, []);
  gleich('Queue-Datei fehlt: Meldung «Reel-Queue nicht lesbar»', /Reel-Queue nicht lesbar/.test(f1.err), true);
  gleich('Queue-Datei fehlt: Shopify wird gar nicht erst gefragt', f1.aufrufe, 0);
  const f2 = laufe(poster, { csvText: serialisieren([KOPF]) });
  gleich('Queue nur Kopf: Exit 1, keine Kandidaten', [f2.rc, f2.handles.length], [1, 0]);
  const f3 = laufe(poster, { csvText: serialisieren([['id', 'caption'], ['x', 'y']]) });
  gleich('Queue ohne Spalte status: Exit 1, keine Kandidaten', [f3.rc, f3.handles.length], [1, 0]);
  gleich('Queue ohne Spalte status: Meldung nennt die Spalten', /id\/status\/caption/.test(f3.err), true);
  const f5 = laufe(poster, { csvText: serialisieren([['status', 'caption'], ['ready', 'x']]) });
  gleich('Queue ohne Spalte id: Exit 1, keine Kandidaten', [f5.rc, f5.handles.length], [1, 0]);
  const f6 = laufe(poster, { csvText: serialisieren([['id', 'status'], ['x', 'ready']]) });
  gleich('Queue ohne Spalte caption: Exit 1, keine Kandidaten', [f6.rc, f6.handles.length], [1, 0]);
  const f4 = laufe(poster, { csvText: csv(REIHEN) + 'halbe-zeile,2026-12-08,https://cdn.example/x.mp4,"Titel ohne Ende' });
  gleich('Queue halb geschrieben (offenes Feld): Exit 1, keine Kandidaten', [f4.rc, f4.handles.length], [1, 0]);

  // 5. ZWEITE Prüfung direkt vor dem Pin (Mangel 4 der Prüfung): die Queue ändert sich ZWISCHEN erstem und zweitem Lesen. Volllauf im Trockenmodus (Jury aus), der Poster ruft je
  //    Rohbild-Kandidat die OCR-Prüfung `python3 automation/bildtext_pruefen.py` auf (VOR der Jury) — im Wegwerf-Ordner steht dort eine Attrappe, die die Queue ändert (oder nicht).
  //    Start-Queue: nur ein Skip-Eintrag (nichts belegt, der Kopf zählt). Die Attrappe legt einen Ordner «hook_lief» an: so ist belegt, dass der Poster sie wirklich aufgerufen hat.
  const START = mitReel();
  const KOPIE = "shutil.copyfile('automation/queue_nachher.csv', 'automation/reels_seed.csv')";
  const ocrAttrappe = aenderung => `import os, shutil\n${aenderung}\nos.makedirs('automation/hook_lief', exist_ok=True)\nprint(0)\n`;
  const zweit = (aenderung, nachher, waren = [H.FREI2]) => laufe(poster, { csvText: START, nodes: knoten(waren), env: { NUR_LISTE: '', DRY: '1', JURY: '0' },
    dateien: { 'automation/bildtext_pruefen.py': ocrAttrappe(aenderung), ...(nachher === undefined ? {} : { 'automation/queue_nachher.csv': nachher }) }, merken: ['automation/hook_lief'] });
  const lief = r => r.gemerkt['automation/hook_lief'];
  const pinnt = r => /\[DRY\] würde jetzt pinnen\./.test(r.out);
  const kopfAusgabe = r => /^Pin: /m.test(r.out);
  const z0 = zweit('pass');
  gleich('Zweitprüfung, Queue bleibt unverändert (Köder): Attrappe lief, Exit 0, Pin würde gesetzt, Log nennt die zweite Prüfung',
    [lief(z0), z0.rc, pinnt(z0), /Reel-Queue vor dem Pin erneut gelesen: trinkflasche-edelstahl-750ml-100010 frei \(0 von 1 Zeilen belegen Ware\)/.test(z0.out)], [true, 0, true, true]);
  const z1 = zweit(KOPIE, mitReel(zeile(`bildreel-${H.FREI2}`, 'ready', mitLink(H.FREI2))));
  gleich('Zweitprüfung: Reel für die GEWÄHLTE Ware erscheint nach dem ersten Lesen (Link in der Caption): Exit 3, kein Pin, Meldung',
    [lief(z1), z1.rc, pinnt(z1), kopfAusgabe(z1), /trinkflasche-edelstahl-750ml-100010: inzwischen als Reel\/Short vorgemerkt/.test(z1.out)], [true, 3, false, false, true]);
  const z2 = zweit(KOPIE, mitReel(zeile(`bildreel-${H.FREI1}`, 'ready', mitLink(H.FREI1))));
  gleich('Zweitprüfung, Köder: Reel für eine ANDERE Ware erscheint → die gewählte Ware wird weiter gepinnt (keine Überblockade)',
    [lief(z2), z2.rc, pinnt(z2), /erneut gelesen: trinkflasche-edelstahl-750ml-100010 frei \(1 von 2 Zeilen belegen Ware\)/.test(z2.out)], [true, 0, true, true]);
  const z3 = zweit(KOPIE, mitReel(zeile(`bildreel-${H.FREI2}`, 'ready', mitLink(H.FREI2))) + 'halbe-zeile,2026-12-08,https://cdn.example/x.mp4,"Titel ohne Ende');
  gleich('Zweitprüfung fail-closed: Queue beim zweiten Lesen halb geschrieben: Exit 1, kein Pin, Meldung «vor dem Pin nicht lesbar»',
    [lief(z3), z3.rc, pinnt(z3), kopfAusgabe(z3), /Reel-Queue vor dem Pin nicht lesbar/.test(z3.err)], [true, 1, false, false, true]);
  const z4 = zweit("os.remove('automation/reels_seed.csv')");
  gleich('Zweitprüfung fail-closed: Queue verschwindet zwischen den Lesungen: Exit 1, kein Pin, Meldung «vor dem Pin nicht lesbar»',
    [lief(z4), z4.rc, pinnt(z4), /Reel-Queue vor dem Pin nicht lesbar/.test(z4.err)], [true, 1, false, true]);
  const z5 = zweit(KOPIE, mitReel(zeile(`cjreel-${G_ID}`, 'ready', 'Titel Lunchbox, ohne Link')), [H.G]);
  gleich('Zweitprüfung: v1-Reel cjreel-<Shopify-ID> ohne Link erscheint nach dem ersten Lesen: Exit 3 über die Shopify-ID der gewählten Ware',
    [lief(z5), z5.rc, pinnt(z5)], [true, 3, false]);
  const z6 = zweit(KOPIE, mitReel(zeile('cjreel-6666666666666666666', 'posted-tiktok', `Ring-Reel https://luxestyle.ch/products/${H.K}?utm_source=x)`, '2026-12-04T10:00:00.000Z')), [H.K]);
  gleich('Zweitprüfung: kurzer Handle (kein produktKey) erscheint nach dem ersten Lesen: Exit 3 über den nackten Handle',
    [lief(z6), z6.rc, pinnt(z6)], [true, 3, false]);
  return { fehler, n };
}

// ------------------------------------------------------------------------------------------------ Test des Messgeräts
const BIS = '2026-12-08T08:00:00Z';
let importZaehler = 0;
const PIN = (h, ts) => `${ts}\t${h}\tBoard\tmetricool:1\thype-jetzt\tbild=roh\n`;
async function pruefenZaehler(datei) {
  const fehler = []; let n = 0;
  const gleich = (name, ist, soll) => { n++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`); };
  const { doppelZaehlen } = await import(pathToFileURL(datei).href + '?v=' + (++importZaehler));   // jede Mutante ist ein neues Modul (sonst bliebe die erste im Cache)
  const z = (o) => doppelZaehlen({ bis: new Date(BIS), ...o });
  const fall = zeile(`bildreel-${H.FALL}`, 'posted-youtube', mitLink(H.FALL), '2026-12-04T14:06:42.370Z');
  const pinFall = PIN(H.FALL, '2026-12-03T13:45:00.043Z');
  const e = z({ pinsText: pinFall, csvText: csv([fall]) });
  gleich('echter Fall (Pin 03.12. + Short 04.12.): 1 Doppel', [e.n, e.doppel[0]?.handle], [1, H.FALL]);
  gleich('echter Fall: beide Einträge benannt', e.doppel[0]?.eintraege.map(x => x.art), ['pin', 'reel']);
  gleich('Köder: Reel-Zeile jury-skip: kein Doppel', z({ pinsText: pinFall, csvText: csv([zeile(`bildreel-${H.FALL}`, 'jury-skip', mitLink(H.FALL), '2026-12-04T14:06:42.370Z')]) }).n, 0);
  gleich('Köder: Reel vor 20 Tagen (ausserhalb des Fensters): kein Doppel', z({ pinsText: pinFall, csvText: csv([zeile(`bildreel-${H.FALL}`, 'posted-youtube', mitLink(H.FALL), '2026-11-18T10:00:00.000Z')]) }).n, 0);
  gleich('Köder: Pin vor 20 Tagen, Reel im Fenster: kein Doppel', z({ pinsText: PIN(H.FALL, '2026-11-18T13:45:00.043Z'), csvText: csv([fall]) }).n, 0);
  gleich('Köder: Reel nach dem Fensterende (geplant für morgen): kein Doppel', z({ pinsText: pinFall, csvText: csv([zeile(`bildreel-${H.FALL}`, 'ready', mitLink(H.FALL), '2026-12-09T10:00:00.000Z')]) }).n, 0);
  gleich('Köder: zwei verschiedene Waren, je ein Eintrag: kein Doppel', z({ pinsText: PIN(H.B, '2026-12-03T13:45:00Z'), csvText: csv([fall]) }).n, 0);
  gleich('Köder: Reel-Zeile ohne Produkt (Montage) neben einem Pin: kein Doppel', z({ pinsText: pinFall, csvText: csv([zeile('montage-x', 'posted-youtube', 'Sammelvideo', '2026-12-04T10:00:00.000Z')]) }).n, 0);
  gleich('ready zählt über scheduled_date (Wiederholung 03.12., Reel noch nicht gepostet): 1 Doppel', z({ pinsText: pinFall, csvText: csv([zeile(`bildreel-${H.FALL}`, 'ready', mitLink(H.FALL))]) }).n, 1);
  gleich('Handle nur über den Link der Caption (cjreel): 1 Doppel', z({ pinsText: PIN(H.B, '2026-12-03T13:45:00Z'), csvText: csv([zeile('cjreel-1111111111111111111', 'posted-tiktok', mitLink(H.B), '2026-12-04T10:00:00.000Z')]) }).n, 1);
  gleich('Handle nur über die ID bildreel-<handle> (Caption ohne Link): 1 Doppel', z({ pinsText: PIN(H.Hh, '2026-12-03T13:45:00Z'), csvText: csv([zeile(`bildreel-${H.Hh}`, 'posted-tiktok', 'ohne Link', '2026-12-04T10:00:00.000Z')]) }).n, 1);
  gleich('--nach nach beiden Einträgen: 0 (nur NEUE Fälle zählen)', z({ pinsText: pinFall, csvText: csv([fall]), nach: '2026-12-05T00:00:00Z' }).n, 0);
  gleich('--nach vor dem jüngeren Eintrag: 1', z({ pinsText: pinFall, csvText: csv([fall]), nach: '2026-12-04T00:00:00Z' }).n, 1);
  gleich('Medium bildreel_<handle>.mp4 OHNE Queue-Zeile + Pin im Fenster: 1 Doppel', z({ pinsText: pinFall, csvText: csv([]), mediaText: `bildreel_${H.FALL}.mp4\n` }).n, 1);
  gleich('Medium MIT Queue-Zeile (ausserhalb des Fensters) + Pin: kein Doppel (Zeile ist der Beleg, Medium zählt nicht doppelt)',
    z({ pinsText: pinFall, csvText: csv([zeile(`bildreel-${H.FALL}`, 'posted-youtube', mitLink(H.FALL), '2026-11-18T10:00:00.000Z')]), mediaText: `bildreel_${H.FALL}.mp4\n` }).n, 0);
  gleich('Medium ohne Queue-Zeile, aber auch kein Eintrag im Fenster: kein Doppel', z({ pinsText: '', csvText: csv([]), mediaText: `bildreel_${H.FALL}.mp4\n` }).n, 0);

  // Kommandozeile (echter Prozess, Attrappen-Wurzel)
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'pin_zaehl_'));
  try {
    fs.mkdirSync(path.join(d, 'dropship'), { recursive: true }); fs.mkdirSync(path.join(d, 'automation'), { recursive: true });
    const schreibe = (pins, c, m = '') => { fs.writeFileSync(path.join(d, 'dropship/_pinterest_pins.txt'), pins); fs.writeFileSync(path.join(d, 'automation/reels_seed.csv'), c); fs.writeFileSync(path.join(d, 'dropship/_posted_media.txt'), m); };
    const cli = (...a) => { const r = spawnSync(process.execPath, [datei, '--wurzel', d, '--bis', BIS, ...a], { encoding: 'utf8' }); return { rc: r.status, out: r.stdout + r.stderr }; };
    schreibe(pinFall, csv([fall]));
    const p1 = cli('--pruefen');
    gleich('CLI --pruefen mit Doppel: Exit 1 und Zeile beginnt mit ⚠️', [p1.rc, p1.out.startsWith(`${WARN} PIN-DOPPEL: 1 `)], [1, true]);
    gleich('CLI ohne --pruefen: Exit 0 (nur Zahl)', cli().rc, 0);
    const p2 = cli('--pruefen', '--nach', '2026-12-08T09:00:00Z');
    gleich('CLI --pruefen --nach (nichts Neues): Exit 0, keine ⚠️-Zeile', [p2.rc, p2.out.includes(WARN), /^PIN-DOPPEL: 0 /.test(p2.out)], [0, false, true]);
    fs.rmSync(path.join(d, 'dropship/_pinterest_pins.txt'));
    const p3 = cli('--pruefen');
    gleich('CLI Ledger fehlt: Exit 2 und ⚠️ — kein «0» aus Unwissen', [p3.rc, p3.out.startsWith(WARN)], [2, true]);
    schreibe(pinFall, serialisieren([KOPF]));
    gleich('CLI Queue nur Kopf: Exit 2', cli('--pruefen').rc, 2);
  } finally { fs.rmSync(d, { recursive: true, force: true }); }
  return { fehler, n };
}

// ------------------------------------------------------------------------------------------------ Mutationsprobe
// Jede Schutzbedingung einzeln ausgebaut (Skill messgeraet-zuerst). Die Ersetzungsstelle muss GENAU 1× im Quelltext stehen.
const POSTER_MUT = [
  ['Verdrahtung: die Ausschlusszeile in der Kandidatenkette fehlt (= alter Poster)', ": reelBelegt(p.handle, String(p.id).split('/').pop()) ? ", ': false ? '],
  ['Grundtext der Ablehnung fehlt', `? '${GRUND}'`, "? 'abgelehnt'"],
  ['Statusfilter: jeder Status belegt (auch jury-skip, archived, dup-skip)', 'const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;', 'const REEL_BELEGT = /^/;'],
  ['Statusfilter ohne ready (gebautes, nicht gepostetes Reel — der Fall)', 'const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;', 'const REEL_BELEGT = /^(?:pending|posting|posted)/;'],
  ['Statusfilter ohne pending', 'const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;', 'const REEL_BELEGT = /^(?:ready|posting|posted)/;'],
  ['Statusfilter ohne posting (Claim läuft / posting-unklar)', 'const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;', 'const REEL_BELEGT = /^(?:ready|pending|posted)/;'],
  ['Statusfilter ohne posted', 'const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;', 'const REEL_BELEGT = /^(?:ready|pending|posting)/;'],
  ['Status nicht normalisiert (trim/toLowerCase)', "String(r[iSt] ?? '').trim().toLowerCase()", "String(r[iSt] ?? '')"],
  ['Handle aus dem Caption-Link fehlt', 'matchAll(/\\/products\\/([a-z0-9-]+)/g)', 'matchAll(/\\/produkte\\/([a-z0-9-]+)/g)'],
  ['Handle aus der Zeilen-ID bildreel-<handle> fehlt', "if (id.startsWith('bildreel-')) hs.push(", "if (id.startsWith('bildreel-x')) hs.push("],
  ['v1-Reel cjreel-<Shopify-ID> fehlt', 'const v1 = /^cjreel-(\\d{12,15})$/.exec(id);', 'const v1 = /^cjreel-(\\d{99})$/.exec(id);'],
  ['nackter Handle nicht gemerkt (kurze Slugs)', "for (const h of hs) { handles.add(h); const k", "for (const h of hs) { const k"],
  ['produktKey der Reel-Zeile nicht gebildet (gleicher Name, andere Nummer)', "const k = produktKey('', h); if (k) schluessel.add(k); }", '}'],
  ['Kandidat: Shopify-ID-Schlüssel fehlt', "produktKey('', 'x-' + id)].some(", "produktKey('', 'x-0')].some("],
  ['Kandidat: Handle-Schlüssel fehlt', "[produktKey('', h), produktKey('', 'x-' + id)]", "[produktKey('', 'x-' + id)]"],
  ['Kopfprüfung ganz ohne', 'if (rows.length < 2 || iId < 0 || iSt < 0 || iCap < 0) throw new Error(', 'if (false) throw new Error('],
  ['Kopfprüfung ohne «Queue hat Datenzeilen» (nur Kopf)', 'if (rows.length < 2 || iId < 0', 'if (iId < 0'],
  ['Kopfprüfung ohne Spalte id', '|| iId < 0 ||', '||'],
  ['Kopfprüfung ohne Spalte status', '|| iSt < 0 ||', '||'],
  ['Kopfprüfung ohne Spalte caption', '|| iCap < 0) throw', ') throw'],
  ['Caption nicht klein gelesen (Link in Grossschreibung)', "String(r[iCap] ?? '').toLowerCase().matchAll(", "String(r[iCap] ?? '').matchAll("],
  ['fail-closed fehlt: unlesbare Queue → Poster macht mit leerer Belegung weiter', 'Reel-Queue nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(1); }', 'Reel-Queue nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); REEL = { handles: new Set(), schluessel: new Set(), zeilen: 0, gesamt: 0 }; }'],
  ['fail-closed mit Exit 0 statt 1 (Autopilot setzt die 48-h-Marke)', 'Reel-Queue nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(1); }', 'Reel-Queue nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(0); }'],
  // Nachbesserung (Prüfer, Mangel 3): die zwei Schutzbedingungen ohne Fall und die Klein-Schreibung der ID
  ['Statusfilter ohne Anker ^ («skip-posted-x», «jury-skip-ready» belegten dann)', 'const REEL_BELEGT = /^(?:ready|pending|posting|posted)/;', 'const REEL_BELEGT = /(?:ready|pending|posting|posted)/;'],
  ['nur der ERSTE /products/-Link einer Caption zählt', 'matchAll(/\\/products\\/([a-z0-9-]+)/g)].map(m => m[1]);', 'matchAll(/\\/products\\/([a-z0-9-]+)/g)].map(m => m[1]).slice(0, 1);'],
  ['Zeilen-ID nicht klein gelesen («Bildreel-<handle>»)', "const id = String(r[iId] ?? '').trim().toLowerCase();", "const id = String(r[iId] ?? '').trim();"],
  // Nachbesserung (Prüfer, Mangel 4): die Zweitprüfung direkt vor dem Pin
  ['Zweitprüfung liest nicht neu (nimmt den alten Stand)', 'REEL2 = reelBelegung();', 'REEL2 = REEL;'],
  ['Zweitprüfung: Ausschluss fehlt (Bedingung immer falsch)', "if (reelBelegt(kandidat.handle, String(kandidat.id).split('/').pop(), REEL2)) {", 'if (false) {'],
  ['Zweitprüfung: falscher Handle', 'if (reelBelegt(kandidat.handle, String(kandidat.id)', "if (reelBelegt('x', String(kandidat.id)"],
  ['Zweitprüfung: Shopify-ID der Ware nicht übergeben', "String(kandidat.id).split('/').pop(), REEL2)", "'0', REEL2)"],
  ['Zweitprüfung: belegt endet mit Exit 0 statt 3 (Autopilot setzt die 48-h-Marke)', 'zweite Prüfung vor dem Pin) → kein Pin, neuer Versuch später.`); process.exit(3); }', 'zweite Prüfung vor dem Pin) → kein Pin, neuer Versuch später.`); process.exit(0); }'],
  ['Zweitprüfung fail-closed fehlt: unlesbare Queue → weiter mit leerer Belegung', 'Reel-Queue vor dem Pin nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(1); }', 'Reel-Queue vor dem Pin nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); REEL2 = { handles: new Set(), schluessel: new Set(), zeilen: 0, gesamt: 0 }; }'],
  ['Zweitprüfung fail-closed mit Exit 0 statt 1', 'Reel-Queue vor dem Pin nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(1); }', 'Reel-Queue vor dem Pin nicht lesbar (${String(e.message || e).slice(0, 160)}) → kein Pin (Doppelpost-Schutz Pin ↔ Reel).`); process.exit(0); }'],
  ['reelBelegt prüft die mitgegebene Belegung nicht (Handles: immer der Stand vom Start)', 'return R.handles.has(h) ||', 'return REEL.handles.has(h) ||'],
  ['reelBelegt prüft die mitgegebene Belegung nicht (Schlüssel: immer der Stand vom Start)', 'k && R.schluessel.has(k)', 'k && REEL.schluessel.has(k)'],
];
// Prüfstand-Mutanten: nicht der Poster, sondern die Prüfumgebung wird beschädigt — der Test muss auch dann rot werden
const PRUEFSTAND_MUT = [
  ['Pfad-Austausch fehlt: die Poster-Kopie liest die vorgespielte /tmp/metricool.env (= der Zustand, den der Prüfer mit einer Attrappe gemessen hat)', { ohnePatch: true }],
  ['Köder fehlt: /tmp/metricool.env wird nicht vorgespielt (der Hermetik-Beweis wäre wertlos)', { ohneKoeder: true }],
];
const ZAEHLER_MUT = [
  ['Statusfilter fehlt (jede Zeile zählt)', 'if (!/^(?:ready|pending|posting|posted)/.test(st)) continue;', 'if (false) continue;'],
  ['Fenster der Reel-Zeilen fehlt', 'if (imFenster(t)) { add(h, { art: \'reel\'', "if (true) { add(h, { art: 'reel'"],
  ['Fenster der Pins fehlt', 'if (w[1] && w[1].trim() && imFenster(t))', 'if (w[1] && w[1].trim())'],
  ['Fensterende fehlt (Zukunft zählt)', 't !== null && t >= vonMs && t <= bisMs;', 't !== null && t >= vonMs;'],
  ['scheduled_date als Ersatzzeit fehlt (ready-Zeilen)', 'zeitMs(r[iPost]) ?? zeitMs(r[iDat])', 'zeitMs(r[iPost])'],
  ['Handle aus dem Caption-Link fehlt', 'matchAll(/\\/products\\/([a-z0-9-]+)/g)', 'matchAll(/\\/produkte\\/([a-z0-9-]+)/g)'],
  ['Handle aus der ID bildreel-<handle> fehlt', "if (id.startsWith('bildreel-')) hs.add(", "if (id.startsWith('bildreel-x')) hs.add("],
  ['--nach wird ignoriert', 'const nachMs = nach ? zeitMs(nach) : null;', 'const nachMs = null;'],
  ['Medium-Waisen: jedes Medium zählt (auch mit Queue-Zeile)', '&& !reelHandles.has(m[1])', ''],
  ['Medium-Waisen zählen nie', "for (const h of waisen) if (eintraege.has(h)) { add(h, { art: 'medium'", "for (const h of []) if (eintraege.has(h)) { add(h, { art: 'medium'"],
  ['--pruefen meldet ohne ⚠️-Zeile', "(pruefen && e.n ? WARN + ' ' : '')", "''"],
  ['--pruefen endet mit Exit 0 bei Doppel', 'return pruefen && e.n ? 1 : 0;', 'return 0;'],
  ['unlesbares Ledger: Exit 0 statt 2 (Zahl aus Unwissen)', 'kein «0» aus Unwissen.`);\n    return 2;', 'kein «0» aus Unwissen.`);\n    return 0;'],
];

async function mutationen() {
  const origP = fs.readFileSync(ECHTER_POSTER, 'utf8'), origZ = fs.readFileSync(ECHTES_ZAEHLGERAET, 'utf8');
  const ungefangen = []; let gesamt = 0;
  const wegwerf = fs.mkdtempSync(path.join(os.tmpdir(), 'pin_mut_'));
  try {
    fs.mkdirSync(path.join(wegwerf, 'automation'), { recursive: true });
    fs.symlinkSync(path.join(HIER, 'lib'), path.join(wegwerf, 'automation', 'lib'));
    const durch = async (art, liste, orig, datei, pruefer) => {
      for (const [name, alt, neu] of liste) {
        gesamt++;
        const anzahl = orig.split(alt).length - 1;
        if (anzahl !== 1) { ungefangen.push(`${art}: ${name}: Ersetzungsstelle kommt ${anzahl}× vor (muss genau 1× stehen — die Probe ist selbst kaputt)`); console.log(`  KAPUTT     ${art}: ${name}`); continue; }
        const kopie = path.join(wegwerf, 'automation', datei);
        fs.writeFileSync(kopie, orig.replace(alt, () => neu));
        let fehler;
        try { ({ fehler } = await pruefer(kopie)); }
        catch (e) { ungefangen.push(`${art}: ${name}: Prüfer abgestürzt (${String(e.message || e).slice(0, 120)})`); console.log(`  KAPUTT     ${art}: ${name}`); continue; }
        console.log((fehler.length ? '  gefangen   ' : '  UNGEFANGEN ') + `${art}: ${name}` + (fehler.length ? `  (${fehler[0].slice(0, 90)})` : ''));
        if (!fehler.length) ungefangen.push(`${art}: ${name}`);
      }
    };
    await durch('Poster', POSTER_MUT, origP, 'metricool_pinterest_pin.mjs', async k => pruefenPoster(k));
    await durch('Messgerät', ZAEHLER_MUT, origZ, 'pin_doppel_zaehlen.mjs', pruefenZaehler);
    for (const [name, opt] of PRUEFSTAND_MUT) {   // der ECHTE Poster, aber die Prüfumgebung beschädigt
      gesamt++;
      let fehler;
      try { ({ fehler } = pruefenPoster(ECHTER_POSTER, opt)); }
      catch (e) { ungefangen.push(`Prüfstand: ${name}: Prüfer abgestürzt (${String(e.message || e).slice(0, 120)})`); console.log(`  KAPUTT     Prüfstand: ${name}`); continue; }
      console.log((fehler.length ? '  gefangen   ' : '  UNGEFANGEN ') + `Prüfstand: ${name}` + (fehler.length ? `  (${fehler.length} Prüfungen rot, z. B. ${fehler[0].slice(0, 80)})` : ''));
      if (!fehler.length) ungefangen.push(`Prüfstand: ${name}`);
    }
    console.log(`MUTATIONEN: ${gesamt - ungefangen.length}/${gesamt} gefangen` + (ungefangen.length ? ' — UNGEFANGEN/KAPUTT: ' + ungefangen.join('; ') : ''));
    return ungefangen.length ? 1 : 0;
  } finally { fs.rmSync(wegwerf, { recursive: true, force: true }); }
}

if (process.argv.includes('--mutationen')) process.exit(await mutationen());
let p, z;
try { p = pruefenPoster(ECHTER_POSTER); z = await pruefenZaehler(ECHTES_ZAEHLGERAET); }
catch (e) { console.log(`TEST KAPUTT (die Prüfung selbst ist nicht lauffähig): ${String(e.message || e)}`); process.exit(1); }
const fehler = [...p.fehler.map(f => 'Poster: ' + f), ...z.fehler.map(f => 'Messgerät: ' + f)], n = p.n + z.n;
console.log(fehler.length ? `TEST FEHLER (${n} Prüfungen):\n  ` + fehler.join('\n  ') : `TEST BESTANDEN (${n} Prüfungen: Poster ${p.n}, Messgerät ${z.n})`);
process.exit(fehler.length ? 1 : 0);
