// 📦 Lieferumfang-Tor (22.12.2026, dropship/lieferumfang-2212/). Anlass: Der Lichtwecker versprach ein USB-Netzteil, bei CJ liegt nur ein Kabel bei.
// Regel: Ein Text darf Netzteil/Adapter, Ladegerät, Powerbank, Batterien, Akku oder Fernbedienung nur als «dabei» nennen, wenn das CJ-Datenblatt es belegt.
// Importer: lieferumfangSicher(o, name, cjText) STREICHT die unbelegte Aussage (fail-closed: die Aussage fällt, nicht der Import).
// Bestand: automation/lieferumfang_wache.py ruft dieselbe Funktion über --stdin (keine zweite Fassung). Selbsttest: lieferumfang_tor_test.mjs [--mutation]
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', ndash: '-', mdash: '-', auml: 'ä', ouml: 'ö', uuml: 'ü', Auml: 'Ä', Ouml: 'Ö', Uuml: 'Ü', szlig: 'ß', times: '×' };
export const klar = (t) => String(t || '').replace(/&([a-zA-Z]+);/g, (m, e) => ENT[e] ?? ' ').replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(Number(n)))
  .replace(/[‐‑‒–−]/g, '-').replace(/[\u00a0\u202f]/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();

// Die Teile. \b kennt keine Umlaute, darum eigene Grenzen. Zusammensetzungen («Batteriefach», «Akkuschrauber», «Fernbedienungshalter», «Adapterkabel») sind nicht das Teil.
const G = '(?![A-Za-zÄÖÜäöüß-])';
export const TEILE = {
  netzteil: new RegExp(`(?:(?:USB|DC|AC|Strom|Lade|Steckdosen|Wand)[- ]?)?(?:Netzteil(?:e|en|s)?|Netzadapter[ns]?|Stromadapter[ns]?|Ladeadapter[ns]?)${G}|(?<![\\wÄÖÜäöüß-])Adapter[ns]?${G}`, 'i'),
  ladegeraet: new RegExp(`Lade(?:ger[äa]t(?:e|en|s)?|station|schale|dock)${G}`, 'i'),
  powerbank: new RegExp(`Power[- ]?banks?${G}`, 'i'),
  batterie: new RegExp(`(?:(?:Knopf(?:zellen)?|AAA?|9-?V)[- ]?)?(?<![A-Za-zÄÖÜäöüß])Batterien?${G}|Knopfzellen?${G}`, 'i'),
  akku: new RegExp(`(?<![A-Za-zÄÖÜäöüß])(?:Ersatz|Wechsel|Zusatz)?[Aa]kkus?${G}`),
  fernbedienung: new RegExp(`Fernbedienung(?:en)?${G}`, 'i'),
};
export const TEILNAME = { netzteil: 'Netzteil', ladegeraet: 'Ladegerät', powerbank: 'Powerbank', batterie: 'Batterien', akku: 'Akku', fernbedienung: 'Fernbedienung' };

// Verneinung/Bedingung im selben Teilsatz → keine Zusage.
const NEIN = /\b(?:nicht|kein(?:e|en|em|er)?|ohne|exklusive)\b|benötig|brauchst|erforderlich|separat|extra erhältlich|zusätzlich|optional|selbst besorgen|bitte (?:beachte|selbst)|nur (?:das|die|der|den) /i;
const UMFANG = /Lieferumfang|im Set\b|Set enth[äa]lt|Set besteht|Lieferung (?:umfasst|enth[äa]lt|inklusive|erfolgt mit|mit)|Im Paket|Paket(?:inhalt| enth[äa]lt)|geh[öo]r(?:t|en)\b[^.]{0,80}\bdazu|Du erh[äa]ltst|erh[äa]ltst du|findest du/i;

/** Ein Teilsatz verspricht Teil k? */
export function verspricht(satz, k, imUmfangBlock = false) {
  const t = satz, m = TEILE[k].exec(t);
  if (!m) return false;
  const w = m[0].replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  if (k === 'netzteil' && /^adapter/i.test(m[0]) && /montage|befestig|halterung|gewinde|objektiv|stativ|armband/i.test(t)) return false;   // mechanischer Adapter
  if (NEIN.test(t) || /\?\s*$/.test(t)) return false;   // Frage (FAQ-Zeile) ist keine Zusage
  if (imUmfangBlock || UMFANG.test(t)) return true;
  if (new RegExp(`(?:\\binklusive|\\binkl\\.|\\bsamt)\\s+(?:[\\wÄÖÜäöüß×.,«»'-]+\\s+){0,3}?${w}`, 'i').test(t)) return true;
  if (new RegExp(`\\b(?:mitgeliefert|beiliegend|beigelegt)(?:e|en|er|es|em)?\\s+(?:[\\wÄÖÜäöüß-]+\\s+){0,1}?${w}`, 'i').test(t)) return true;
  if (new RegExp(`${w}(?:\\s*\\([^)]*\\))?\\s+(?:(?:ist|sind|wird|werden|liegt|liegen)\\s+)?(?:(?:bereits|auch|gleich|direkt|schon)\\s+)?(?:inklusive|inkl\\.|enthalten|dabei|mitgeliefert|inbegriffen|beiliegend|bei\\b)`, 'i').test(t)) return true;
  if (new RegExp(`(?:wird|werden)\\s+mit\\s+(?:[\\wÄÖÜäöüß-]+\\s+){0,4}?${w}(?:(?!betrieben|versorgt|gespeist)[^.!?;]){0,160}?\\bgeliefert|(?:kommt|kommen)\\s+mit\\s+(?:[\\wÄÖÜäöüß-]+\\s+){0,4}?${w}(?:\\s+[\\wÄÖÜäöüß-]+){0,4}?\\s*(?:geliefert|$|[.,!])`, 'i').test(t)) return true;   // «wird mit Batterien betrieben» ist Stromversorgung, keine Zusage
  if (/^(?:netzteil|ladegeraet|powerbank)$/.test(k) && new RegExp(`^mit\\s+(?:[\\wÄÖÜäöüß-]+\\s+){0,2}?${w}(?:\\s+und\\s+[\\wÄÖÜäöüß-]+)?\\s*[.!]?$`, 'i').test(t.trim())) return true;   // Stichpunkt «Mit Netzteil»
  if (k === 'fernbedienung' && new RegExp(`\\bmit\\s+(?:[\\wÄÖÜäöüß-]+\\s+){0,2}?${w}`, 'i').test(t)) return true;
  return false;
}

/** Ist das Produkt selbst dieses Teil? Dann ist seine Nennung keine Zubehör-Zusage. */
export function istWare(titel, k) {
  const t = klar(titel).split(/\b(?:mit|inklusive|inkl\.|und|für)\b|&|\+/i)[0];
  if (k === 'ladegeraet') return /lade(?:ger[äa]t|station|schale|dock)|netzteil|charger/i.test(t);
  if (k === 'netzteil') return /netzteil|adapter|stromversorgung/i.test(t);
  if (k === 'powerbank') return /power[- ]?bank/i.test(t);
  if (k === 'batterie') return /batterien?(?![a-zäöü-])|knopfzelle/i.test(t);
  if (k === 'akku') return /akkus?(?![a-zäöü-])|batterie/i.test(t);
  if (k === 'fernbedienung') return /fernbedienung(?![a-zäöü-])/i.test(t);
  return false;
}

// ---- Beleg im CJ-Datenblatt (englisch/chinesisch) ----
const BELEG = {
  netzteil: /power\s*(?:adapter|supply|cord adapter|plug)|\badapters?\b(?!\s*(?:cable|ring|plate|board))|charging\s*(?:head|plug|adapter)|\bchargers?\b(?!\s*(?:cable|cord|line))|transformer|plug\s*\*|适配器|充电头|电源(?!线)/i,
  ladegeraet: /\bchargers?\b(?!\s*(?:cable|cord|line))|charging\s*(?:dock|base|station|stand|seat|cradle|box|case|head|adapter|pile)|充电器|充电座/i,
  powerbank: /power\s*bank|mobile power|portable power|充电宝|移动电源/i,
  batterie: /batter(?:y|ies)|button cells?|电池/i,
  akku: /batter(?:y|ies)|mah\b|rechargeable|电池/i,
  fernbedienung: /remote|\bcontroller\b|遥控/i,
};
const OHNE = {
  netzteil: /(?:adapter|power supply|charger|plug)s?\s*(?:is|are)?\s*not\s+includ|(?:without|no|excluding|does not include)\s+(?:an?\s+|the\s+)?(?:power\s+|usb\s+)?(?:adapter|power supply|charger|charging (?:head|plug))|不含(?:充电头|适配器|电源)/i,
  ladegeraet: /charger\s*(?:is\s*)?not\s+includ|(?:without|excluding|no)\s+(?:a\s+|the\s+)?charger|不含充电器/i,
  powerbank: /power\s*bank\s*(?:is\s*)?(?:not\s+includ|excluded)|(?:without|excluding|no|not include[sd]?)\s+(?:a\s+|the\s+)?power\s*bank|不含(?:充电宝|移动电源)/i,
  batterie: /batter(?:y|ies)\s*(?:is|are)?\s*(?:\(?\s*)?not\s+(?:includ|provid|suppli|contain)|(?:without|excluding|no|not includ(?:e|ing|ed))\s+(?:the\s+)?batter(?:y|ies)|batter(?:y|ies)\s*:?\s*(?:excluded|not included)|不含电池|不带电池/i,
  akku: /(?:without|excluding|no)\s+(?:the\s+)?(?:rechargeable\s+)?batter(?:y|ies)|batter(?:y|ies)\s*(?:is|are)?\s*not\s+includ|不含电池|不带电池|裸机/i,
  fernbedienung: /remote(?:\s*control(?:ler)?)?\s*(?:is\s*)?not\s+includ|(?:without|excluding|no)\s+(?:a\s+|the\s+)?remote|不含遥控/i,
};
// Packliste: ab «Packing list / Package included / Package contents / 包装清单» bis zum Ende.
const PACK = /(?:pack(?:ing|age)\s*(?:list|content|include|contain|quantity)\w*|pack(?:ing|age)\s*:|what'?s in the box|in the box|包装清单|包装内容|(?:standard\s+)?accessories\s*[:：]|configuration\s*[:：]|package includes?)\s*[:：]?\s*/i;
export function packliste(quelle) {
  const q = String(quelle || '').replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/([a-z])[x×*](\d)/gi, '$1 x $2').replace(/\s+/g, ' ');   // «adapterx1pc»
  const alle = new RegExp(PACK.source, 'gi'); let m, aus = [];
  while ((m = alle.exec(q))) aus.push(q.slice(alle.lastIndex, alle.lastIndex + 300).trim());   // ALLE Listen: «Configuration: host + adapter … Package Content: host»
  return aus.join(' | ').slice(0, 900);
}
/** 'belegt' | 'widerspruch' | 'unklar' für ein Teil. */
export function urteil(k, name, quelle) {
  const q = `${name || ''} | ${String(quelle || '').replace(/<[^>]+>/g, ' ').replace(/([a-z])[x×*](\d)/gi, '$1 x $2')}`;
  if (OHNE[k].test(q)) return /\b(?:optional|with or without|option)\b/i.test(q) ? 'unklar' : 'widerspruch';
  const p = packliste(quelle);
  if (p && BELEG[k].test(p)) return 'belegt';
  // Fest eingebauter Akku steht nie in der Packliste; Funkfernbedienung steht oft nur im Namen («with remote control»).
  if ((k === 'akku' || k === 'fernbedienung') && BELEG[k].test(q)) return 'belegt';
  if (!p || BELEG[k].test(q) || k === 'akku') return 'unklar';
  if (k === 'netzteil' && /\b(?:regulations|plug type|plug specification)\b/i.test(q)) return 'unklar';   // Steckervarianten sprechen für ein beiliegendes Kabel/Netzteil
  if ((k === 'netzteil' || k === 'ladegeraet') && /output voltage/i.test(q)) return 'unklar';   // Angaben zum Ladeausgang: ein Ladeteil kann im «Set» stecken (Nagelfräse)
  return 'widerspruch';
}

const BLOCK = /(<(p|li|h[1-6])\b[^>]*>)([\s\S]*?)(<\/\2>)/gi;
// Kein Satzende nach Abkürzung («für ca. 20 Minuten», «Nr. 7») und nach einer HTML-Entität («Stecker &amp; Netzteil») – sonst bleibt ein halber Satz stehen.
const saetze = (t) => String(t).split(/(?<=[.!?;])(?<!(?:^|[\s(])(?:ca|inkl|exkl|bzw|max|min|mind|Nr|evtl|ggf|zzgl|z|z\.\s?B)\.)(?<!&#?\w{1,8};)\s+/);
/** Alle Zusagen eines Textes: [{teil, satz}] */
export function zusagen(titel, html) {
  const out = [];
  let umfang = false;
  const bloecke = [...String(html || '').matchAll(BLOCK)].map(m => ({ tag: m[2].toLowerCase(), t: klar(m[3]) }));
  if (!bloecke.length) bloecke.push({ tag: 'p', t: klar(html) });
  for (const b of bloecke) {
    if (b.tag.startsWith('h')) { umfang = /lieferumfang|im set|paketinhalt/i.test(b.t); continue; }
    for (const s of saetze(b.t)) for (const k of Object.keys(TEILE)) {
      if (verspricht(s, k, (umfang && b.tag === 'li') || /^lieferumfang\s*:/i.test(b.t)) && !istWare(titel, k)) out.push({ teil: k, satz: s });
    }
  }
  return out;
}

/** Importer: unbelegte Zusagen streichen. o = {title, html}; quelle = CJ-Beschreibung, name = CJ-Name. Gibt o zurück, o.lieferumfang = Protokoll. */
export function lieferumfangSicher(o, name = '', quelle = '') {
  if (!o || !o.html) return o;
  const unbelegt = (s, umfang) => Object.keys(TEILE).filter(k => verspricht(s, k, umfang) && !istWare(o.title || '', k) && urteil(k, name, quelle) !== 'belegt');
  const raus = [];
  // In Aufzählungen («Kamera, Netzteil, Kabel und Anleitung») nur das Teil nehmen, sonst den ganzen Satz.
  const ausSatz = (s, umfang) => {
    const ks = unbelegt(s, umfang);
    if (!ks.length) return s;
    let n = s;
    for (const k of ks) {
      raus.push({ teil: k, satz: s });
      const glied = `(?:(?:ein(?:e|en|em|er)?|der|die|das|\\d+\\s*[×x]?|zwei|drei)\\s+)?(?:(?:USB(?:-C)?|passende[sn]?|passende)[- ]?)?(?:${TEILE[k].source})`;
      const ohne = n.replace(new RegExp(`\\s*,\\s*${glied}(?=\\s*(?:,|\\bund\\b|\\bsowie\\b))`, 'i'), '')
        .replace(new RegExp(`\\s*,\\s*${glied}(?=\\s*[.!]?\\s*$)`, 'i'), '')
        .replace(new RegExp(`\\s+(?:und|sowie)\\s+${glied}(?=\\s*(?:[.!]|enthalten|$))`, 'i'), '')
        .replace(new RegExp(`(?<=(?::|\\bsind|\\bist)\\s+)${glied}\\s*(?:,|\\bund\\b|\\bsowie\\b)\\s*`, 'i'), '');
      n = (ohne !== n && !TEILE[k].test(ohne)) ? ohne : '';
      if (!n) break;
    }
    return n.replace(/\bsind (ein(?:e|en)?\s+[\wÄÖÜäöüß-]+ (?:enthalten|dabei))/i, 'ist $1');   // nur ein Glied übrig
  };
  let umfang = false;
  const html = String(o.html).replace(BLOCK, (m, auf, tag, inner, zu) => {
    if (/^h/i.test(tag)) { umfang = /lieferumfang|im set|paketinhalt/i.test(klar(inner)); return m; }
    const li = tag.toLowerCase() === 'li', u = (umfang && li) || /^lieferumfang\s*:/i.test(klar(inner));
    if (!saetze(klar(inner)).some(s => unbelegt(s, u).length)) return m;
    if (/<[a-z]/i.test(inner)) {   // Auszeichnung im Block: nur ganze Sätze mit geschlossenen Tags entfernen, sonst den Block – nie halb
      const roh = saetze(inner), ganz = (x) => (x.match(/<[a-z][^>]*(?<!\/)>/gi) || []).filter(y => !/^<(?:br|img)\b/i.test(y)).length === (x.match(/<\//g) || []).length;
      if (roh.length > 1 && roh.every(ganz) && !roh.some(x => /^<br/i.test(x))) {
        const rest = roh.filter(x => { const ks = unbelegt(klar(x), u); for (const k of ks) raus.push({ teil: k, satz: klar(x) }); return !ks.length; }).join(' ').trim();
        return klar(rest) ? auf + rest + zu : '';
      }
      for (const s of saetze(klar(inner))) for (const k of unbelegt(s, u)) raus.push({ teil: k, satz: s });
      return '';
    }
    const neu = saetze(inner).map(s => ausSatz(s, u)).filter(Boolean).join(' ').trim();
    return neu ? auf + neu + zu : '';
  });
  if (raus.length) {
    const fehlt = [...new Set(raus.map(x => x.teil))].filter(k => OHNE[k].test(`${name} | ${quelle}`) && urteil(k, name, quelle) === 'widerspruch');
    const satz = fehlt.map(k => k === 'batterie' ? '<p>Batterien sind nicht dabei.</p>' : `<p>${k === 'fernbedienung' || k === 'powerbank' ? 'Eine' : 'Ein'} ${TEILNAME[k]} ist nicht dabei.</p>`).join('');
    o.html = html.replace(/<(ul|ol)\b[^>]*>\s*<\/\1>/gi, '').replace(/<h3>[^<]*Lieferumfang[^<]*<\/h3>\s*(?=<h|<div|$)/gi, '') + satz;
    o.lieferumfang = raus;
  }
  // Titel: «… mit Netzteil/Fernbedienung/Akku …» ohne Beleg → Zusatz weg
  for (const k of Object.keys(TEILE)) {
    if (!o.title || istWare(o.title, k) || urteil(k, name, quelle) !== 'widerspruch') continue;
    const t = o.title.replace(new RegExp(`\\s*(?:,\\s*)?\\b(?:mit|inkl\\.|inklusive)\\s+(?:${TEILE[k].source})\\s*$`, 'i'), '').trim();
    if (t.length >= 8 && t !== o.title) { (o.lieferumfang ||= []).push({ teil: k, satz: o.title }); o.title = t; }
  }
  // Belegt = was im FERTIGEN Text steht (auch der Rest eines gekürzten Satzes), sonst meldet die Wache ihn als «am Tor vorbei»
  melden(o.title, raus, zusagen(o.title, o.html).filter(x => urteil(x.teil, name, quelle) === 'belegt').map(x => x.satz));
  return o;
}

// Protokoll für lieferumfang_wache.py: je geprüfte Zusage eine Zeile (Zeit, Ergebnis, Titel, Satz). Ein Fehler hier stört den Import nie.
function melden(titel, raus, behalten) {
  const z = [...raus.map(x => ['gestrichen', x.satz]), ...[...new Set(behalten)].map(s => ['belegt', s])];
  if (!z.length) return;
  try {
    const datei = process.env.LIEFERUMFANG_LEDGER || fileURLToPath(new URL('../../dropship/_lieferumfang_tor.tsv', import.meta.url));
    const s = (x) => klar(x).slice(0, 300);
    fs.appendFileSync(datei, z.map(([u, satz]) => [new Date().toISOString(), u, s(titel), klar(satz)].join('\t') + '\n').join(''));
  } catch { /* nur Protokoll */ }
}

// Leser für lieferumfang_wache.py: JSONL {id,titel,html,name?,quelle?} → JSONL {id,zusagen:[{teil,satz,urteil}],pack}
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url) && process.argv.includes('--stdin')) {
  let n = 0;
  for (const z of fs.readFileSync(0, 'utf8').split('\n')) {
    if (!z.trim()) continue;
    const r = JSON.parse(z); n++;
    const zs = zusagen(r.titel, r.html);
    if (zs.length) process.stdout.write(JSON.stringify({ id: r.id, zusagen: zs.map(x => ({ ...x, urteil: r.quelle === undefined ? 'offen' : urteil(x.teil, r.name, r.quelle) })), pack: packliste(r.quelle) }) + '\n');
  }
  process.stdout.write(JSON.stringify({ geprueft: n }) + '\n');
}
