export const meta = {
  name: 'index-runde',
  description: 'Index-Runde des Tages: Kandidaten sammeln, bei Google prüfen, 10 Adressen wählen und unabhängig gegenprüfen (liest nur, schreibt ins Scratch-Verzeichnis)',
  whenToUse: 'Einmal je Tag durch die Routine «Index-Runde täglich» oder wenn der Betreiber «noch 10 index» will. args: {datum: "JJJJ-MM-TT", scratch: "/abs/pfad", runde?: "Index-Runde TT.MM.", hinweise?: "was zuletzt geändert wurde", saison?: "Text statt Automatik", probe?: true}. Danach schreibt die Sitzung mit tools/index_runde.py --schreiben (Skill betreiber-seite, Abschnitt A0).',
  phases: [
    { title: 'Kandidaten', detail: '3 Finder: Bestand/Reserve, neu oder geändert, Saison und Umsatz' },
    { title: 'Google-Status', detail: 'inspect_urls in 4er-Paketen' },
    { title: 'Auswahl', detail: 'Adressen + Reserve als auswahl.json' },
    { title: 'Prüfen', detail: 'unabhängige Gegenprüfung der Auswahl' },
  ],
}

// ---------------------------------------------------------------------------------------------------------------------
// Parameter (alles kommt über args; das Skript darf weder Date.now() noch Math.random() benutzen)
// ---------------------------------------------------------------------------------------------------------------------
const A = (args && typeof args === 'object') ? args : {}
const DATUM = String(A.datum || '')
if (!/^\d{4}-\d{2}-\d{2}$/.test(DATUM)) return { fehler: 'args.datum fehlt oder ist nicht JJJJ-MM-TT' }
const [JJ, MM, TT] = DATUM.split('-').map(Number)
const TAG0 = Date.UTC(JJ, MM - 1, TT)
const KALENDER = new Date(TAG0)   // 2026-02-30 würde sonst still zum 02.03. (tools/index_ausschluss.py lehnt es ab)
if (KALENDER.getUTCFullYear() !== JJ || KALENDER.getUTCMonth() !== MM - 1 || KALENDER.getUTCDate() !== TT) return { fehler: `args.datum ${DATUM} ist kein Kalendertag` }
const SCRATCH = String(A.scratch || '').replace(/\/+$/, '')
if (!SCRATCH.startsWith('/')) return { fehler: 'args.scratch fehlt (absoluter Pfad eines Arbeitsordners)' }
if (A.probe !== undefined && A.probe !== null && typeof A.probe !== 'boolean') return { fehler: 'args.probe muss true oder false sein (JSON-Wahrheitswert, kein Text)' }
const PROBE = A.probe === true
const RUNDE = String(A.runde || ('Index-Runde ' + String(TT).padStart(2, '0') + '.' + String(MM).padStart(2, '0') + '.'))
const SEIT = new Date(TAG0 - 14 * 86400000).toISOString().slice(0, 10)
const ZAHL = PROBE ? 2 : 10
const RESERVE = PROBE ? 1 : 5
const JE_FINDER = PROBE ? 3 : 10
const DECKEL = PROBE ? 4 : 24
const DATEI = SCRATCH + (PROBE ? '/auswahl_probe.json' : '/auswahl.json')
const LISTE = SCRATCH + '/ausschluss.tsv'

// Saison aus dem Datum (ein Antrag wirkt erst nach Tagen: es zählt, was in den NÄCHSTEN 2–4 Wochen gekauft wird)
const md = MM * 100 + TT
const SAISON_AUTO =
  md >= 1221 ? 'Silvester/Neujahr (Party-Outfit, Pailletten, Abendkleid, Partydeko OHNE Kostüme), Neujahrsvorsätze (Fitness zu Hause, Fitness-Tracker, Planer/Organizer, Ordnung), Winter (Jacken, Mützen, Handschuhe, Thermo, Decken), die digitale Geschenkkarte (/products/luxestyle-gutschein, kommt sofort per E-Mail); ab ~10.01. Valentinstag' :
  md >= 1201 ? 'Advent, Weihnachtsgeschenke (Lieferzeit CN→CH 10–20 Tage: ab ~10.12. zählen vor allem Geschenkkarte, Winter und Silvester), Winter' :
  md >= 1101 ? 'Black Friday/Cyber Monday (nur solange sie bevorstehen), Advent-Vorlauf, Weihnachtsgeschenke, Winter' :
  md >= 916 ? 'Herbst, Halloween-Deko OHNE Kostüme, Winter-Vorlauf (Jacken, Decken, Thermo), Weihnachts-Vorlauf (Geschenkideen)' :
  md >= 802 ? 'Schulanfang, Spätsommer, Herbst-Vorlauf' :
  md >= 621 ? 'Sommerferien, Reise, Bademode, Balkon/Garten, 1. August (Schweiz)' :
  md >= 511 ? 'Sommer, Bademode, Reisen, Garten/Balkon, Vatertag (CH: 1. Sonntag im Juni; nur solange er bevorsteht)' :
  md >= 321 ? 'Frühling, Garten/Balkon, Ostern (beweglicher Feiertag: nur solange er bevorsteht), Muttertag (2. Sonntag im Mai; wegen der Lieferzeit CN→CH zählen Anträge vor allem bis Ende April)' :
  md >= 211 ? 'Frühling, Ostern-Vorlauf, Muttertag-Vorlauf, Fasnacht nur OHNE Kostüme' :
  md >= 110 ? 'Valentinstag (Schmuck, Geschenke für sie und ihn, Satin, Ewige Rose; Lieferzeit CN→CH 10–20 Tage, darum zählen Anträge bis ~25.01. am meisten), Winter, Neujahrsvorsätze' :
  'Neujahrsvorsätze (Fitness zu Hause, Planer/Organizer, Ordnung), Winter (Jacken, Mützen, Handschuhe, Thermo), Valentinstag-Vorlauf (ab ~10.01. Schwerpunkt)'
const SAISON = String(A.saison || SAISON_AUTO)
const HINWEISE = A.hinweise ? `\n- Hinweise der Sitzung zu dieser Runde (zuletzt geändert, Wünsche des Betreibers): ${String(A.hinweise)}` : ''

const K = `LuxeStyle CH (Shopify-Shop luxestyle.ch; Repo /home/user/aban-news-landing). NICHTS committen oder pushen und NICHTS am Shop ändern — dieser Auftrag liest nur (Ausnahme: Dateien unter ${SCRATCH}/).
Datum der Runde: ${DATUM} («${RUNDE}»). Der Betreiber klickt je Adresse in der Google Search Console «Indexierung beantragen» (geht nur von Hand, ~10 je Tag). Wir wählen die Adressen${PROBE ? ' — DIES IST EIN PROBELAUF der Automatik: wenige Adressen genügen, es wird nichts veröffentlicht' : ''}.
Verfahren = Skill .claude/skills/betreiber-seite/SKILL.md, Abschnitt A (lesen). Kurz:
- Kandidaten: (1) nie beantragt und nicht indexiert, (2) NEU oder geändert in den letzten 14 Tagen (seit ${SEIT}) und veröffentlicht (Kollektionen nur mit >= 15 Produkten und >= 400 Zeichen Text), (3) Saison/Umsatz. Saison JETZT: ${SAISON}.
- AUSSCHLIESSEN: alles in ${LISTE} (Spalte 1 = Pfad ohne führenden Schrägstrich; das sind alle in den letzten 14 Tagen angebotenen und alle je beantragten Adressen). Fehlt die Datei, zuerst bauen: cd /home/user/aban-news-landing && python3 tools/index_ausschluss.py --datum ${DATUM} --aus ${LISTE}
  Abgleich exakt auf Spalte 1: cut -f1 ${LISTE} | grep -Fx '<pfad>' (ein blosses grep -F trifft auch längere Pfade, z. B. «uhren» in «uhren-auswahl»; die harte Prüfung macht --pruefen).
  Ausserdem ausschliessen: schon indexierte Seiten; Sperrklassen (Klingen/Messer, Erotik, Kostüme und Lizenzware, Tabak/Rauchzubehör, Waffenzubehör, Silber-Feingehalt-Schmuck auf Entwurf); unveröffentlichte Seiten und Entwürfe; Ware ab Schweizer Lager (Plüsch, Bruder-Spielzeug, Kostüme; Tags profil-ch-lager/ch-lager/fortura, Kollektionen *-ch-lager — der Betreiber will sie nicht bewerben). Alte Kollektionen mit «Crawled - currently not indexed» NUR, wenn Text oder Produkte NACH dem letzten Abruf geändert wurden (sonst ist der Antrag wirkungslos).${HINWEISE}
Werkzeuge: Shopify-Admin per MCP mcp__Shopify__graphql_query (mit ToolSearch laden: "select:mcp__Shopify__graphql_query") oder Python-Helfer im Repo (automation/kaufwille_zeile.py: gql(query, variablen)); Google-Status per OpenSEO mcp__OpenSEO__inspect_urls (ToolSearch "select:mcp__OpenSEO__inspect_urls"; projectId 443c940c-93c9-4feb-9d0c-1e4d1d88c6cf; HÖCHSTENS 4 Adressen je Aufruf, ~10 s je Paket; gelesen wird indexStatusResult.coverageState, lastCrawlTime und der Direktlink der Search Console (Feld link bzw. inspectionResultLink)). Die öffentliche Seite ist von unserer IP nicht verlässlich prüfbar — Veröffentlichung über die Admin-API prüfen.`

const KAND = { type: 'object', properties: { kandidaten: { type: 'array', items: { type: 'object', properties: { url: { type: 'string' }, art: { type: 'string' }, titel: { type: 'string' }, grund: { type: 'string' }, geaendert_am: { type: 'string' } }, required: ['url', 'art', 'grund'] } }, notiz: { type: 'string' } }, required: ['kandidaten'] }
const INSP = { type: 'object', properties: { ergebnisse: { type: 'array', items: { type: 'object', properties: { url: { type: 'string' }, coverageState: { type: 'string' }, lastCrawlTime: { type: 'string' }, link: { type: 'string' }, fehler: { type: 'string' } }, required: ['url'] } } }, required: ['ergebnisse'] }
const AUSW = { type: 'object', properties: { pfad: { type: 'string' }, top10: { type: 'array', items: { type: 'object', properties: { url: { type: 'string' }, label: { type: 'string' }, google_status: { type: 'string' }, grund: { type: 'string' } }, required: ['url', 'label'] } }, reserve: { type: 'array', items: { type: 'string' } }, hinweise: { type: 'string' } }, required: ['pfad', 'top10'] }
const PRUEF = { type: 'object', properties: { ok: { type: 'boolean' }, pfad: { type: 'string' }, top10: { type: 'array', items: { type: 'string' } }, aenderungen: { type: 'string' }, befunde: { type: 'string' }, nebenbefunde: { type: 'string' } }, required: ['ok', 'pfad', 'top10'] }

const ALLE_FINDER = [
  { key: 'bestand', prompt: `${K}

AUFTRAG Finder BESTAND: Liefere bis zu ${JE_FINDER} Kandidaten aus dem vorhandenen Wissen:
1) Zeilen in dropship/_gsc_index_angefragt.tsv der letzten 14 Tage mit Status «Kandidat (Reserve …)» oder «wieder anbietbar», die NICHT im Ausschluss stehen (jüngste zuerst);
2) \`python3 tools/index_probe.py --antraege\` (Abschnitt «NICHT INDEXIERT, NIE BEANTRAGT»; der Stand kann Wochen alt sein, also nur als Hinweis) — POD-Seiten «zum Selbstgestalten» sind zulässig;
3) Seiten aus dropship/_index_stand.tsv mit indexiert=0, die nicht im Ausschluss stehen und zu Saison/Umsatz passen.
Prüfe jeden Kandidaten gegen ${LISTE} (exakt, siehe oben) und per Admin-API auf «veröffentlicht/aktiv» (Kollektion: im Online-Shop publiziert; Produkt: status ACTIVE; Artikel/Seite: veröffentlicht). Gib volle URLs (https://luxestyle.ch/…), art (kollektion/produkt/artikel/seite), titel, grund.` },
  { key: 'neu', prompt: `${K}

AUFTRAG Finder NEU/GEÄNDERT: Liefere bis zu ${JE_FINDER} Kandidaten, die seit ${SEIT} NEU angelegt oder inhaltlich geändert wurden und veröffentlicht sind:
- Kollektionen: collections(first: 80, sortKey: UPDATED_AT, reverse: true) { handle title updatedAt productsCount{count} descriptionHtml } — nur >= 15 Produkte und >= 400 Zeichen Text; Vorsicht: updatedAt ändert sich bei Smart-Kollektionen auch durch neue Produkte — bevorzuge Kollektionen, deren TEXT nachweislich neu ist (Berichte seit ${SEIT} laut git, nicht laut Dateidatum — das kippt nach einem Container-Rückfall: \`git log --since=${SEIT} --name-only --format= -- 'dropship/*.md' | sort -u\`; Journal, neueste Überschriften zuerst: \`grep -n '^## ' GEDAECHTNIS-JOURNAL.md | grep -iE 'kollektion|ratgeber|text|seo|landeseite' | head -80\`, lies bis zu den Einträgen vor ${SEIT});
- Blog-Artikel: articles(first: 40, sortKey: UPDATED_AT, reverse: true) { handle title publishedAt updatedAt blog{handle} } (Adresse /blogs/<blog>/<handle>);
- Seiten: pages(first: 40, sortKey: UPDATED_AT, reverse: true) { handle title publishedAt updatedAt };
- neue Produkte nur, wenn sie zur Saison passen und schon Nachfrage zeigen (dropship/_gsc_seiten.json, falls vorhanden).
Prüfe jeden gegen ${LISTE} und die Sperrklassen. Gib volle URLs, art, titel, grund (was ist neu), geaendert_am.` },
  { key: 'saison', prompt: `${K}

AUFTRAG Finder SAISON/UMSATZ: Liefere bis zu ${JE_FINDER} Kandidaten mit dem grössten Kaufbezug für die nächsten 2–4 Wochen:
- Kollektionen, Ratgeber und einzelne starke Produkte zur Saison (siehe oben) — dazu die jüngste Hype-Liste (\`ls -t dropship/HYPE-*.md | head -2\`) und die Kollektion hype-jetzt;
- Landeseiten, über die zuletzt wirklich gekauft wurde oder Warenkörbe entstanden (jüngste Berichte: \`ls -t dropship/MEHR-VERKAEUFE-*.md dropship/CHATGPT-LANDESEITEN*.md dropship/LANDESEITEN-GOOGLE-*.md 2>/dev/null | head -4\`) sowie Nachfrage laut dropship/_gsc_seiten.json (Seiten mit Impressionen, aber schlechter Position), falls vorhanden;
- /products/luxestyle-gutschein (digitale Geschenkkarte), solange sie nicht im Ausschluss steht.
Suche die passenden Handles per Admin-API (collections(query: "title:*begriff*") usw. — Achtung: die Shopify-Suche findet deutsche Komposita schlecht, darum mehrere Begriffe probieren und die Trefferliste lesen). Prüfe jeden gegen ${LISTE}, die Sperrklassen und «veröffentlicht». Gib volle URLs, art, titel, grund.` },
]
const FINDER = PROBE ? ALLE_FINDER.slice(0, 1) : ALLE_FINDER

phase('Kandidaten')
const roh = await parallel(FINDER.map(f => () => agent(f.prompt, { label: 'finder-' + f.key, phase: 'Kandidaten', schema: KAND })))
const norm = u => {   // jede Schreibweise einer Seite von luxestyle.ch (mit/ohne Schema, www, http, Grossbuchstaben) → https://luxestyle.ch/<typ>/…; fremde Hosts bleiben, wie sie sind
  let s = String(u || '').trim().split('#')[0].split('?')[0].replace(/\/+$/, '')
  s = s.replace(/^(?:https?:)?\/\/(?:www\.)?luxestyle\.ch(?=\/|$)/i, '').replace(/^(?:www\.)?luxestyle\.ch(?=\/|$)/i, '')
  if (!s) return ''
  if (/^[a-z][a-z0-9+.-]*:|^\/\//i.test(s)) return s
  return 'https://luxestyle.ch/' + s.replace(/^\/+/, '').replace(/^(collections|products|blogs|pages)\//i, m => m.toLowerCase())
}
const gesehen = new Map()
roh.forEach((r, i) => {
  if (!r || !Array.isArray(r.kandidaten)) { log(`Finder ${FINDER[i].key}: kein Ergebnis`); return }
  r.kandidaten.forEach(k => {
    const u = norm(k.url)
    if (!u || !/^https:\/\/luxestyle\.ch\/(collections|products|blogs|pages)\//.test(u)) { log(`Finder ${FINDER[i].key}: Adresse verworfen (keine Inhaltsseite von luxestyle.ch): ${String(k.url).slice(0, 160)}`); return }
    if (!gesehen.has(u)) gesehen.set(u, { url: u, art: k.art || '', titel: k.titel || '', grund: k.grund || '', geaendert_am: k.geaendert_am || '', quelle: FINDER[i].key })
    else gesehen.get(u).grund += ' | ' + FINDER[i].key + ': ' + (k.grund || '')
  })
})
let kandidaten = Array.from(gesehen.values())
log(`Kandidaten nach Zusammenführen: ${kandidaten.length}`)
if (kandidaten.length > DECKEL) {
  // je Finder abwechselnd nehmen, damit keiner verdrängt wird
  const nach = {}
  kandidaten.forEach(k => { (nach[k.quelle] = nach[k.quelle] || []).push(k) })
  const gemischt = []
  let weiter = true
  while (weiter && gemischt.length < DECKEL) {
    weiter = false
    for (const q of Object.keys(nach)) {
      if (nach[q].length && gemischt.length < DECKEL) { gemischt.push(nach[q].shift()); weiter = true }
    }
  }
  log(`Deckel ${DECKEL}: ${kandidaten.length - gemischt.length} Kandidaten nicht bei Google geprüft (nur die ersten je Finder)`)
  kandidaten = gemischt
}
if (!kandidaten.length) return { fehler: 'keine Kandidaten gefunden', datum: DATUM, runde: RUNDE, probe: PROBE }

phase('Google-Status')
const pakete = []
for (let i = 0; i < kandidaten.length; i += 8) pakete.push(kandidaten.slice(i, i + 8))
const inspiziert = await parallel(pakete.map((p, i) => () => agent(`${K}

AUFTRAG Google-Status (Paket ${i + 1} von ${pakete.length}): Frage für JEDE der folgenden Adressen den Index-Status ab — mcp__OpenSEO__inspect_urls, projectId 443c940c-93c9-4feb-9d0c-1e4d1d88c6cf, HÖCHSTENS 4 Adressen je Aufruf (also mehrere Aufrufe nacheinander). Bei Zeitüberschreitung das Paket einmal wiederholen, dann einzeln. Gib je Adresse zurück: url (unverändert), coverageState (wörtlich, z. B. «Submitted and indexed», «Crawled - currently not indexed», «Discovered - currently not indexed», «URL is unknown to Google»), lastCrawlTime (falls vorhanden), link (der Direktlink der Search Console aus der Antwort, mit «&» und NICHT «&amp;»), fehler (falls die Abfrage scheiterte). Nichts erfinden: ohne Antwort bleibt coverageState leer und fehler nennt den Grund.
Adressen:\n${p.map(k => k.url).join('\n')}`, { label: 'google-' + (i + 1), phase: 'Google-Status', schema: INSP })))
const status = new Map()
inspiziert.forEach(r => { if (r && Array.isArray(r.ergebnisse)) r.ergebnisse.forEach(e => { const u = norm(e.url); if (u) status.set(u, e) }) })
if (!status.size) return { fehler: 'Google-Status: kein Paket lieferte ein Ergebnis (OpenSEO inspect_urls?) — ohne Google-Status keine Auswahl', kandidatenZahl: kandidaten.length, datum: DATUM, runde: RUNDE, probe: PROBE }
const geprueft = kandidaten.map(k => Object.assign({}, k, { google: status.get(k.url) || { fehler: 'kein Ergebnis' } }))
const offen = geprueft.filter(k => k.google && k.google.coverageState && !/^(Submitted and indexed|Indexed, not submitted in sitemap)/i.test(k.google.coverageState) && k.google.link)
log(`Bei Google geprüft: ${geprueft.length}, nicht indexiert mit Direktlink: ${offen.length}`)

phase('Auswahl')
const auswahl = await agent(`${K}

Geprüfte Kandidaten (JSON, Feld google = Antwort von inspect_urls):\n${JSON.stringify(geprueft)}\n
AUFTRAG Auswahl: Wähle GENAU ${ZAHL} Adressen (falls weniger als ${ZAHL} zulässig sind: so viele wie zulässig, und sag es) plus bis zu ${RESERVE} Reserve. Regeln: nur nicht indexierte mit Direktlink; nichts aus ${LISTE}; Umsatzbezug zuerst (Saison, Geschenkkarte, Seiten mit Käufen/Warenkörben), dann Neuheit; höchstens DREI Adressen desselben Themas; «Crawled - currently not indexed» bei alten Kollektionen nur, wenn Text/Produkte nach lastCrawlTime geändert wurden (Begründung nennen); keine Sperrklassen, keine CH-Lager-Werbung. Falls zu wenige Kandidaten übrig sind, darfst du selbst nachsuchen (Admin-API) und die neuen Adressen mit inspect_urls prüfen (max. 4 je Aufruf).
Schreibe die Datei ${DATEI} im Format von tools/index_runde.py (Kopf der Datei lesen): {"top10": [E…], "reserve": [E…], "verworfen": [{"url","grund"}…]} mit E = {"url", "link" (Direktlink, mit & statt &amp;), "google_status" (coverageState wörtlich), "letzter_crawl" (falls vorhanden), "art", "titel", "label" (kurzer deutscher Linkname, höchstens 40 Zeichen, ohne Nummer, z. B. «Silvester-Outfits»), "begruendung": ["umsatz: …" oder "neu: …"]}. In «verworfen» alle geprüften, nicht gewählten Adressen mit Grund (schon indexiert, Ausschluss, Thema voll …).
Prüfe die Datei mit:
  cd /home/user/aban-news-landing && python3 tools/index_ausschluss.py --pruefen ${DATEI} --liste ${LISTE}     (Exit 0 = keine Adresse steht im Ausschluss)
  cd /home/user/aban-news-landing && python3 tools/index_runde.py ${DATEI} ${DATUM} "${RUNDE}"     (OHNE --schreiben; zeigt nur an)
Gib zurück: pfad, top10 (url, label, google_status, grund), reserve (URLs), hinweise.`, { label: 'auswahl', phase: 'Auswahl', schema: AUSW })
if (!auswahl || !auswahl.pfad) return { fehler: 'Auswahl ohne Ergebnis', geprueft, datum: DATUM, runde: RUNDE, probe: PROBE }
if (auswahl.pfad !== DATEI) return { fehler: `Auswahl schrieb ${auswahl.pfad} statt ${DATEI}`, auswahl, datum: DATUM, runde: RUNDE, probe: PROBE }

phase('Prüfen')
const pruef = await agent(`${K}

Eine andere Instanz hat die Auswahl dieser Index-Runde geschrieben: ${DATEI}. Ihre Meldung: ${JSON.stringify(auswahl)}
AUFTRAG unabhängiger Prüfer (glaube nichts, prüfe selbst):
a) Datei lesen: genau ${ZAHL} Einträge in top10 (oder begründet weniger), jeder mit url, link (beginnt mit https://search.google.com/search-console/inspect, enthält «&» und kein «&amp;»), google_status, label (<= 40 Zeichen, deutsch, ohne Nummer).
b) Jede gewählte Adresse NEU bei Google abfragen (mcp__OpenSEO__inspect_urls, max. 4 je Aufruf): keine darf «Submitted and indexed»/indexiert sein; der Direktlink muss zur Adresse gehören (aus DEINER Abfrage übernehmen, falls er abweicht).
c) \`python3 tools/index_ausschluss.py --pruefen ${DATEI} --liste ${LISTE}\` endet mit Exit 0 (keine Adresse im Ausschluss); dazu selbst: keine doppelt, höchstens drei je Thema.
d) Per Admin-API: jede Adresse ist veröffentlicht/aktiv (Kollektion im Online-Shop publiziert und nicht leer; Produkt ACTIVE; Artikel/Seite veröffentlicht) und keine Sperrklasse (Klingen, Erotik, Kostüme/Lizenz, Tabak, Waffenzubehör, Silber-Feingehalt) und keine CH-Lager-Werbung (Tags profil-ch-lager/ch-lager/fortura, Kollektionen *-ch-lager).
e) \`python3 tools/index_runde.py --selbsttest\`, \`python3 tools/index_ausschluss.py --selbsttest\` und der Anzeigelauf \`python3 tools/index_runde.py ${DATEI} ${DATUM} "${RUNDE}"\` (ohne --schreiben) laufen fehlerfrei.
Fällt eine Adresse durch: aus der Reserve nachrücken lassen (dieselben Prüfungen), Datei ${DATEI} entsprechend korrigieren (durchgefallene nach «verworfen» mit Grund) und erneut prüfen. NICHT --schreiben aufrufen. Gib zurück: ok (true nur wenn a–e für die Endfassung bestehen), pfad, top10 (die URLs der Endfassung), aenderungen, befunde, nebenbefunde (Mängel an den Seiten selbst, die dir beim Prüfen auffielen: abgeschnittene SEO-Titel, falsche Sprache, Fremdartikel in einer Kollektion … — je Mangel eine Zeile mit Adresse; leer, wenn nichts auffiel).`, { label: 'pruefer', phase: 'Prüfen', schema: PRUEF })
if (!pruef || pruef.pfad !== DATEI) return { fehler: pruef ? `Prüfer prüfte ${pruef.pfad} statt ${DATEI}` : 'Prüfer ohne Ergebnis', datei: DATEI, auswahl, pruef, datum: DATUM, runde: RUNDE, probe: PROBE }

return { datum: DATUM, runde: RUNDE, probe: PROBE, datei: DATEI, auswahl, pruef, kandidatenZahl: kandidaten.length, nichtIndexiert: offen.length }
