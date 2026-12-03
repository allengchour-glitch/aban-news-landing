export const meta = {
  name: 'landeseiten-qa-0312',
  description: 'Landeseiten-QA luxestyle.ch: Prüfer sichten Echtbrowser-Messungen und Kontaktbögen, Befunde bündeln, unabhängig verifizieren, priorisierter Fix-Plan',
  phases: [
    { title: 'Sichtung', detail: 'je Seitenbatch ein Prüfer: Messwerte + Kontaktbögen lesen, belegte Befunde melden' },
    { title: 'Bündeln', detail: 'gleiche Ursachen über Seiten hinweg zusammenfassen' },
    { title: 'Verifizieren', detail: 'je Bündel zwei Linsen: Reproduktion im frischen Browser, Ursache/Absicht im Code und Gedächtnis' },
    { title: 'Bericht', detail: 'bestätigte Mängel mit Fix-Plan, Betreiber-Entscheide, verworfene Funde' },
  ],
}

const BASIS = args.basis
const KONTEXT = BASIS + '/AGENT_KONTEXT.md'
const KATEGORIEN = ['kaufweg', 'layout', 'text', 'preis-liefer', 'sprache', 'bild', 'skript-fehler', 'kollektion-inhalt', 'leistung', 'barrierefreiheit', 'vertrauen', 'sonstiges']
const GRADE = ['hoch', 'mittel', 'niedrig']

const BEFUND = {
  type: 'object',
  properties: {
    id: { type: 'string' }, url: { type: 'string' },
    viewport: { type: 'string', enum: ['handy', 'desktop', 'beide'] },
    schweregrad: { type: 'string', enum: GRADE }, kategorie: { type: 'string', enum: KATEGORIEN },
    titel: { type: 'string' }, beleg: { type: 'string' },
    dateien: { type: 'array', items: { type: 'string' } },
    vermutete_ursache: { type: 'string' }, vorschlag: { type: 'string' }, cache_verdacht: { type: 'boolean' },
  },
  required: ['id', 'url', 'viewport', 'schweregrad', 'kategorie', 'titel', 'beleg', 'vorschlag'],
}
const SICHTUNG = {
  type: 'object',
  properties: {
    chunk: { type: 'string' },
    seiten: { type: 'array', items: { type: 'object', properties: { url: { type: 'string' }, urteil: { type: 'string', enum: ['sauber', 'kleine maengel', 'maengel', 'kaputt'] }, kurz: { type: 'string' } }, required: ['url', 'urteil', 'kurz'] } },
    befunde: { type: 'array', items: BEFUND },
  },
  required: ['chunk', 'seiten', 'befunde'],
}
const BUENDEL = {
  type: 'object',
  properties: {
    buendel: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' }, titel: { type: 'string' }, schweregrad: { type: 'string', enum: GRADE }, kategorie: { type: 'string', enum: KATEGORIEN },
          befund_ids: { type: 'array', items: { type: 'string' } }, betroffene_urls: { type: 'array', items: { type: 'string' } },
          beleg: { type: 'string' }, vermutete_ursache: { type: 'string' }, repraesentative_urls: { type: 'array', items: { type: 'string' } },
        },
        required: ['id', 'titel', 'schweregrad', 'kategorie', 'befund_ids', 'betroffene_urls', 'beleg', 'repraesentative_urls'],
      },
    },
  },
  required: ['buendel'],
}
const VERDIKT = {
  type: 'object',
  properties: {
    buendel_id: { type: 'string' }, linse: { type: 'string', enum: ['reproduktion', 'ursache'] },
    echt: { type: 'boolean' }, sicherheit: { type: 'string', enum: ['hoch', 'mittel', 'niedrig'] },
    begruendung: { type: 'string' }, ursache: { type: 'string' }, absichtlich_oder_bekannt: { type: 'boolean' },
    fix: { type: 'object', properties: { datei: { type: 'string' }, aenderung: { type: 'string' }, risiko: { type: 'string' }, automatisch_sicher: { type: 'boolean' } }, required: ['aenderung'] },
    hinweise: { type: 'string' },
  },
  required: ['buendel_id', 'linse', 'echt', 'sicherheit', 'begruendung'],
}
const BERICHT = {
  type: 'object',
  properties: {
    zusammenfassung: { type: 'string' },
    bestaetigt: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          buendel_id: { type: 'string' }, titel: { type: 'string' }, schweregrad: { type: 'string', enum: GRADE }, betroffene_urls: { type: 'array', items: { type: 'string' } },
          ursache: { type: 'string' }, fix_datei: { type: 'string' }, fix_aenderung: { type: 'string' }, risiko: { type: 'string' },
          automatisch_sicher: { type: 'boolean' }, prioritaet: { type: 'integer' },
        },
        required: ['buendel_id', 'titel', 'schweregrad', 'betroffene_urls', 'ursache', 'fix_aenderung', 'prioritaet'],
      },
    },
    betreiber_entscheide: { type: 'array', items: { type: 'object', properties: { frage: { type: 'string' }, hintergrund: { type: 'string' }, standard: { type: 'string' } }, required: ['frage', 'hintergrund', 'standard'] } },
    verworfen: { type: 'array', items: { type: 'object', properties: { titel: { type: 'string' }, grund: { type: 'string' } }, required: ['titel', 'grund'] } },
    berichtsdatei: { type: 'string' },
  },
  required: ['zusammenfassung', 'bestaetigt', 'betreiber_entscheide', 'verworfen', 'berichtsdatei'],
}

const sichtPrompt = (c) => `Du bist Prüferin/Prüfer für Kunden-Landeseiten eines Schweizer Onlineshops. Lies ZUERST vollständig ${KONTEXT} (Regeln, Datenformat, absichtliche Merkmale, Schweregrade, Prüfliste) und halte dich strikt daran: nur lesen, Befunde nur mit Beleg.

Dein Auftrag «${c.chunk}» — diese Seiten, Ordner relativ zu ${BASIS}/:
${c.seiten.map((s) => `- ${s.url}  →  ${s.ordner}/${s.kaufweg ? '   (Produktseite: kaufweg.json + c_*.png vorhanden)' : ''}`).join('\n')}

Vorgehen je Seite: (1) m.json und d.json lesen (bei Produkten auch kaufweg.json). (2) Bilder mit dem Read-Werkzeug ansehen: m_bogen.jpg immer; bei Produkten zusätzlich c_warenkorb.png; d_atf.png für Startseite, Warenkorb, Produkte und die erste Kollektion/Seite deines Auftrags, sonst nur wenn d.json Auffälligkeiten zeigt; d_bogen.jpg bei Bedarf. (3) Prüfliste aus dem Kontext anwenden. Seiten mit status ≠ 200 oder fehlenden Dateien: als Befund melden (kategorie sonstiges), falls nicht absichtlich (z. B. Weiterleitung eines Entwurfs).

Antworte NUR mit dem strukturierten Ergebnis. Jede Seite bekommt ein Urteil (sauber / kleine maengel / maengel / kaputt) und einen Satz. Befund-IDs: «${c.chunk}-1», «${c.chunk}-2», … Lieber wenige belegte Befunde als viele vermutete; wiederkehrende Mängel auf mehreren Seiten melde je Seite einmal (die Bündelung macht ein anderer Schritt). Im Beleg: Dateiname + Messwert, wörtliches Zitat oder genau, was auf welchem Screenshot-Abschnitt zu sehen ist.`

const clusterPrompt = (alle) => `Du bündelst Befunde einer Landeseiten-QA (Schweizer Onlineshop). Lies zuerst ${KONTEXT}. Unten stehen ALLE Befunde der Prüfer als JSON. Fasse Befunde mit derselben Ursache oder demselben Erscheinungsbild zu Bündeln zusammen (z. B. «Hilfe-Knopf überdeckt Text auf Produktseiten», «FR-Startseite deutsche Texte»). Einzelne, unverwandte Befunde bleiben eigene Bündel. Regeln: jedes Bündel nennt alle befund_ids und alle betroffenen URLs; schweregrad = der höchste der Mitglieder, ausser du begründest eine Abstufung; wähle 1–3 repraesentative_urls (verschiedene Seitentypen, wenn möglich) für die spätere Wiederholungsprüfung; keine Befunde erfinden, keine weglassen (kein Befund darf in keinem Bündel fehlen). IDs der Bündel: B01, B02, …

BEFUNDE (${alle.length}):
${JSON.stringify(alle)}`

const verifyPrompt = (b, linse) => {
  const kopf = `Du verifizierst ein gebündeltes Prüfergebnis einer Landeseiten-QA von luxestyle.ch (Schweizer Onlineshop; Ziel des Betreibers: Kundinnen, die kaufen). Lies zuerst ${KONTEXT}. Nur lesen: nichts im Shop/Theme/Repo ändern, nichts bestellen, keine Admin-Mutationen.

BÜNDEL ${b.id} (${b.schweregrad}, ${b.kategorie}): ${b.titel}
Beleg der Prüfer: ${b.beleg}
Vermutete Ursache: ${b.vermutete_ursache || '—'}
Betroffene URLs (${b.betroffene_urls.length}): ${b.betroffene_urls.slice(0, 12).join(' · ')}
Repräsentative URLs: ${b.repraesentative_urls.join(' · ')}
Die ursprünglichen Messdaten/Bilder liegen unter ${BASIS}/out/<batch>/<slug>/ (siehe Kontext).
`
  if (linse === 'reproduktion') {
    return kopf + `
DEINE LINSE: REPRODUKTION. Versuche, den Befund unabhängig nachzustellen. Lies zuerst die vorhandenen Messdaten/Bilder zu den repräsentativen URLs. Dann prüfe frisch im Browser: \`/opt/node22/bin/node ${BASIS}/seite_qa.mjs "<url>" ${BASIS}/ver/${b.id} [--kaufweg bei Produkten]\` (eigener Ordner, höchstens 2 Läufe, nie parallel). Bei Befunden der Kategorie skript-fehler oder wenn ein Fehler nach einem Artefakt der Analytik-Blockade aussieht, wiederhole EINMAL mit \`QA_NOBLOCK=1\` davor (dann zählt der Lauf als Besuch — sparsam). Rechne mit der Möglichkeit eines Fehlalarms: Headless-Browser, Test-Kontext, Cache-Kopie unserer IP, absichtliche Merkmale aus dem Kontext. Urteil: echt = der Mangel ist im frischen Lauf wieder sichtbar UND kein absichtliches Merkmal. Begründe mit Messwert/Sichtbefund.`
  }
  return kopf + `
DEINE LINSE: URSACHE UND ABSICHT. Finde die Ursache im Code/Content und prüfe, ob der Befund bekannt, absichtlich oder eine Betreiber-Entscheidung ist. Werkzeuge: Projektgedächtnis \`cd /home/user/aban-news-landing && python3 tools/gedaechtnis.py "<stichwort>"\` (durchsucht CLAUDE.md, Journal, Vault); Repo-Dateien lesen (z. B. automation/*.py, dropship/*.md, theme_backup/); das LIVE-Theme lesen (nur Lesen!):
python3 - <<'EOF'
import sys; sys.path.insert(0,'/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql; from main_theme import gid
d=gql('query($t:ID!,$f:[String!]!){theme(id:$t){files(filenames:$f,first:5){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}',{"t":gid(),"f":["sections/header-group.json"]})
print(d['theme']['files']['nodes'][0]['body']['content'][:3000])
EOF
Produkt-/Kollektionsdaten lesen: gql('{productByHandle(handle:"…"){title status tags descriptionHtml variants(first:20){nodes{title price}}}}') bzw. collectionByHandle. Wenn der Mangel echt ist: nenne die konkrete Ursache (Datei + Stelle bzw. Datensatz) und den kleinsten sicheren Fix (datei, aenderung, risiko; automatisch_sicher = true nur, wenn die Änderung rein, klein und rückbaubar ist und weder Preise, Versandzusagen noch den Rizinus-Wickel berührt). Wenn bekannt/absichtlich: absichtlich_oder_bekannt = true und sage wo es steht.`
}

const reportPrompt = (buendel, verdikte, ungeprueft) => `Du schreibst den Abschlussbericht der Landeseiten-QA von luxestyle.ch (Schweizer Onlineshop; Ziel: Kundinnen, die kaufen). Lies zuerst ${KONTEXT}. Unten: die Bündel (Befunde der Prüfer), die Verdikte der unabhängigen Verifizierer (je Bündel zwei Linsen: reproduktion / ursache) und die nicht verifizierten niedrigen Bündel.

Regeln: Ein Bündel ist «bestätigt», wenn mindestens eine Linse echt=true mit Sicherheit mittel/hoch meldet UND keine Linse belegt, dass es absichtlich/bekannt ist; widersprechen sich die Linsen, entscheide mit Begründung (im Zweifel: verworfen oder Betreiber-Entscheid, nicht bestätigt). Priorität 1 = zuerst beheben (höchster Kaufeinfluss × Seiten mit Verkehr × geringes Risiko). Fixes nur so, wie die Verifizierer sie belegt haben — erfinde keine. Nichts, was Preise, Versandzusagen, Bewertungen oder die Rizinus-Wickel-Seite verändert, ist «automatisch_sicher». Betreiber-Entscheide: nur echte Entscheidungen (Preis, Versandkosten, Texte mit rechtlichem Gewicht, Design), mit Standardvorschlag.
Schreibe zusätzlich einen lesbaren Bericht (Markdown, deutsch, Schweizer Schreibweise ohne ß) in die Datei ${BASIS}/BERICHT.md (Tabelle bestätigter Mängel mit URL-Beispielen, Fix-Plan, verworfene Funde mit Grund, Seiten ohne Befund) und nenne den Pfad in berichtsdatei. Das ist die einzige Datei, die du schreibst.

BÜNDEL:
${JSON.stringify(buendel)}

VERDIKTE:
${JSON.stringify(verdikte)}

NICHT VERIFIZIERTE (niedrig, selten):
${JSON.stringify(ungeprueft)}`

// ---------------- Ablauf ----------------
phase('Sichtung')
const sichtungen = (await parallel(args.chunks.map((c) => () => agent(sichtPrompt(c), { label: 'sicht:' + c.chunk, phase: 'Sichtung', schema: SICHTUNG })))).filter(Boolean)
const alle = sichtungen.flatMap((s) => (s.befunde || []).map((b) => ({ ...b, chunk: s.chunk })))
const zaehl = (g) => alle.filter((b) => b.schweregrad === g).length
log(`${sichtungen.length}/${args.chunks.length} Sichtungen, ${alle.length} Befunde (hoch ${zaehl('hoch')} · mittel ${zaehl('mittel')} · niedrig ${zaehl('niedrig')})`)
if (sichtungen.length < args.chunks.length) log('ACHTUNG: ' + (args.chunks.length - sichtungen.length) + ' Sichtung(en) ohne Ergebnis — Chunks: ' + args.chunks.filter((c) => !sichtungen.find((s) => s.chunk === c.chunk)).map((c) => c.chunk).join(', '))
if (args.nurSichtung) return { nurSichtung: true, sichtungen: sichtungen.map((s) => ({ chunk: s.chunk, seiten: s.seiten })), befunde: alle }

phase('Bündeln')
let buendel = []
if (alle.length) {
  const g = await agent(clusterPrompt(alle), { label: 'buendeln', phase: 'Bündeln', schema: BUENDEL })
  buendel = (g && g.buendel) || []
  const abgedeckt = new Set(buendel.flatMap((b) => b.befund_ids))
  const fehlend = alle.filter((b) => !abgedeckt.has(b.id))
  if (fehlend.length) {
    log(`${fehlend.length} Befunde nicht gebündelt — als Einzelbündel angehängt`)
    fehlend.forEach((b, i) => buendel.push({ id: 'X' + String(i + 1).padStart(2, '0'), titel: b.titel, schweregrad: b.schweregrad, kategorie: b.kategorie, befund_ids: [b.id], betroffene_urls: [b.url], beleg: b.beleg, vermutete_ursache: b.vermutete_ursache || '', repraesentative_urls: [b.url] }))
  }
}
const RANG = { hoch: 0, mittel: 1, niedrig: 2 }
const pruefenAlle = buendel.filter((b) => b.schweregrad !== 'niedrig' || b.betroffene_urls.length >= 3)
  .sort((a, b) => RANG[a.schweregrad] - RANG[b.schweregrad] || b.betroffene_urls.length - a.betroffene_urls.length)
const MAXP = args.maxPruefen || 24
const pruefen = pruefenAlle.slice(0, MAXP)
const ungeprueft = buendel.filter((b) => !pruefen.includes(b))
if (pruefenAlle.length > MAXP) log(`Deckel ${MAXP}: ${pruefenAlle.length - MAXP} Bündel mit niedrigster Priorität bleiben ungeprüft`)
log(`${buendel.length} Bündel, davon ${pruefen.length} zu verifizieren (${ungeprueft.length} niedrig/selten/über dem Deckel bleiben ungeprüft)`)

phase('Verifizieren')
const verdikte = (await parallel(pruefen.flatMap((b) => ['reproduktion', 'ursache'].map((linse) => () => agent(verifyPrompt(b, linse), { label: `ver:${linse}:${b.id}`, phase: 'Verifizieren', schema: VERDIKT }))))).filter(Boolean)
log(`${verdikte.length}/${pruefen.length * 2} Verdikte`)

phase('Bericht')
const bericht = await agent(reportPrompt(pruefen, verdikte, ungeprueft), { label: 'bericht', phase: 'Bericht', schema: BERICHT })
return { sichtungen: sichtungen.map((s) => ({ chunk: s.chunk, seiten: s.seiten })), buendelZahl: buendel.length, buendel, verdikte, bericht }
