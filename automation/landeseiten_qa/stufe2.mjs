export const meta = {
  name: 'landeseiten-qa-0312-stufe2',
  description: 'Landeseiten-QA Stufe 2 (Daten aus Dateien): Befunde bündeln, je Bündel Reproduktion bzw. Ursache/Absicht prüfen, Abschlussbericht schreiben',
  phases: [
    { title: 'Bündeln', detail: 'Befunde aller Prüfer zu Ursachen-Bündeln zusammenfassen' },
    { title: 'Reproduktion', detail: 'je Bündel im frischen Browser nachstellen' },
    { title: 'Ursache', detail: 'je Bündel Ursache im Code/Content finden, Absicht/Bekanntes prüfen' },
    { title: 'Bericht', detail: 'bestätigte Mängel mit Fix-Plan, Betreiber-Entscheide, verworfene Funde' },
  ],
}

// args: { basis, modus: 'buendeln' | 'repro' | 'ursache' | 'bericht', ids?: string[], befundeZahl?: number }
const BASIS = args.basis
const KONTEXT = BASIS + '/AGENT_KONTEXT.md'
const KATEGORIEN = ['kaufweg', 'layout', 'text', 'preis-liefer', 'sprache', 'bild', 'skript-fehler', 'kollektion-inhalt', 'leistung', 'barrierefreiheit', 'vertrauen', 'sonstiges']
const GRADE = ['hoch', 'mittel', 'niedrig']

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

const clusterPrompt = (n) => `Du bündelst Befunde einer Landeseiten-QA (Schweizer Onlineshop). Lies zuerst ${KONTEXT}. Die Befunde aller Prüfer stehen in der Datei ${BASIS}/befunde_alle.json: eingerücktes JSON-Array mit ${n} Befunden (lies die GANZE Datei, bei Bedarf in Abschnitten mit offset/limit — Felder je Befund: id, url, viewport, schweregrad, kategorie, titel, beleg, vermutete_ursache, vorschlag, chunk). Die Urteile je Seite stehen in ${BASIS}/seiten_urteile.json (nur zur Orientierung).
Fasse Befunde mit derselben Ursache oder demselben Erscheinungsbild zu Bündeln zusammen (z. B. «Hilfe-Knopf überdeckt Text auf Produktseiten», «FR-Startseite deutsche Texte», «Doppelte Versprechen-Listen auf Info-Seiten»). Einzelne, unverwandte Befunde bleiben eigene Bündel. Regeln: jedes Bündel nennt alle befund_ids und alle betroffenen URLs (vollständig, nicht gekürzt); schweregrad = der höchste der Mitglieder, ausser du begründest eine Abstufung im Beleg; wähle 1–3 repraesentative_urls (verschiedene Seitentypen, wenn möglich) für die spätere Wiederholungsprüfung; keine Befunde erfinden, keine weglassen (jede der ${n} Befund-IDs muss in genau einem Bündel stehen; zähle am Ende nach). IDs der Bündel: B01, B02, … Der Beleg eines Bündels fasst die Belege der Mitglieder zusammen (Dateiname/Messwert/Zitat bleiben erhalten). Nur lesen, nichts schreiben.`

const verifyPrompt = (id, linse) => {
  const kopf = `Du verifizierst ein gebündeltes Prüfergebnis einer Landeseiten-QA von luxestyle.ch (Schweizer Onlineshop; Ziel des Betreibers: Kundinnen, die kaufen). Lies zuerst ${KONTEXT}. Nur lesen: nichts im Shop/Theme/Repo ändern, nichts bestellen, keine Admin-Mutationen; schreibe nur in deinen eigenen Ordner ${BASIS}/ver/${id}/.

BÜNDEL ${id}: Lies seine vollständigen Daten aus ${BASIS}/buendel/${id}.json (Titel, Schweregrad, Kategorie, Beleg der Prüfer, vermutete Ursache, betroffene und repräsentative URLs, Befund-IDs und die vollständigen Einzelbefunde der Mitglieder). Die ursprünglichen Messdaten/Bilder liegen unter ${BASIS}/out/<batch>/<slug>/ (siehe Kontext; der Ordner steht in den Einzelbefunden unter «dateien» oder ergibt sich aus der URL: out/<batch>/<slug> mit slug = Pfad mit «-» statt «/», ohne führenden Schrägstrich).
`
  if (linse === 'reproduktion') {
    return kopf + `
DEINE LINSE: REPRODUKTION. Versuche, den Befund unabhängig nachzustellen. Lies zuerst die vorhandenen Messdaten/Bilder zu den repräsentativen URLs. Dann prüfe frisch im Browser: \`/opt/node22/bin/node ${BASIS}/seite_qa.mjs "<url>" ${BASIS}/ver/${id} [--kaufweg bei Produkten]\` (eigener Ordner, höchstens 2 Läufe, nie parallel, ≈ 50 s je Lauf; Ausgabedateien wie im Kontext). Bei Befunden der Kategorie skript-fehler oder wenn ein Fehler nach einem Artefakt der Analytik-Blockade aussieht, wiederhole EINMAL mit \`QA_NOBLOCK=1\` davor (dann zählt der Lauf als Besuch — sparsam). Rechne mit der Möglichkeit eines Fehlalarms: Headless-Browser, Test-Kontext, Cache-Kopie unserer IP, absichtliche Merkmale aus dem Kontext. Befunde, die sich ohne Browser prüfen lassen (Textinhalt einer Seite, Tabelle, Widerspruch zwischen zwei Seiten), prüfst du an den gespeicherten Daten (textAnfang in m.json/d.json) bzw. am Bild. Urteil: echt = der Mangel ist im frischen Lauf bzw. an den Daten wieder sichtbar UND kein absichtliches Merkmal. Begründe mit Messwert/Sichtbefund. Setze buendel_id = ${id} und linse = reproduktion.`
  }
  return kopf + `
DEINE LINSE: URSACHE UND ABSICHT. Finde die Ursache im Code/Content und prüfe, ob der Befund bekannt, absichtlich oder eine Betreiber-Entscheidung ist. Werkzeuge: Projektgedächtnis \`cd /home/user/aban-news-landing && python3 tools/gedaechtnis.py "<stichwort>"\` (durchsucht CLAUDE.md, Journal, Vault); Repo-Dateien lesen (z. B. automation/*.py, dropship/*.md, theme_backup/); das LIVE-Theme lesen (nur Lesen!):
python3 - <<'EOF'
import sys; sys.path.insert(0,'/home/user/aban-news-landing/automation')
from kaufwille_zeile import gql; from main_theme import gid
d=gql('query($t:ID!,$f:[String!]!){theme(id:$t){files(filenames:$f,first:5){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}',{"t":gid(),"f":["sections/header-group.json"]})
print(d['theme']['files']['nodes'][0]['body']['content'][:3000])
EOF
Produkt-/Kollektions-/Seitendaten lesen: gql('{productByHandle(handle:"…"){title status tags descriptionHtml variants(first:20){nodes{title price}}}}') bzw. collectionByHandle / pages. Wenn der Mangel echt ist: nenne die konkrete Ursache (Datei + Stelle bzw. Datensatz) und den kleinsten sicheren Fix (datei, aenderung, risiko; automatisch_sicher = true nur, wenn die Änderung rein, klein und rückbaubar ist und weder Preise, Versandzusagen noch den Rizinus-Wickel berührt). Wenn bekannt/absichtlich: absichtlich_oder_bekannt = true und sage wo es steht. Setze buendel_id = ${id} und linse = ursache.`
}

const reportPrompt = () => `Du schreibst den Abschlussbericht der Landeseiten-QA von luxestyle.ch (Schweizer Onlineshop; Ziel: Kundinnen, die kaufen). Lies zuerst ${KONTEXT}. Die Daten stehen in Dateien (lies jede GANZ, bei Bedarf in Abschnitten): ${BASIS}/buendel_pruefen.json (JSON-Array der Bündel, die verifiziert wurden; je Bündel mit Einzelbefunden), ${BASIS}/verdikte.json (JSON-Array der Verdikte der unabhängigen Verifizierer, je Bündel zwei Linsen reproduktion/ursache; ein fehlendes Verdikt = Verifizierer ausgefallen), ${BASIS}/buendel_ungeprueft.json (nicht verifizierte niedrige/seltene Bündel), ${BASIS}/seiten_urteile.json (Urteil je Seite aus der Sichtung).

Regeln: Ein Bündel ist «bestätigt», wenn mindestens eine Linse echt=true mit Sicherheit mittel/hoch meldet UND keine Linse belegt, dass es absichtlich/bekannt ist; widersprechen sich die Linsen, entscheide mit Begründung (im Zweifel: verworfen oder Betreiber-Entscheid, nicht bestätigt). Priorität 1 = zuerst beheben (höchster Kaufeinfluss × Seiten mit Verkehr × geringes Risiko). Fixes nur so, wie die Verifizierer sie belegt haben — erfinde keine. Nichts, was Preise, Versandzusagen, Bewertungen oder die Rizinus-Wickel-Seite verändert, ist «automatisch_sicher». Betreiber-Entscheide: nur echte Entscheidungen (Preis, Versandkosten, Texte mit rechtlichem Gewicht, Design), mit Standardvorschlag.
Schreibe zusätzlich einen lesbaren Bericht (Markdown, deutsch, Schweizer Schreibweise ohne ß) in die Datei ${BASIS}/BERICHT.md (Tabelle bestätigter Mängel mit URL-Beispielen, Fix-Plan nach Priorität, verworfene Funde mit Grund, unverifizierte niedrige Funde als Liste, Seiten ohne Befund) und nenne den Pfad in berichtsdatei. Das ist die einzige Datei, die du schreibst.`

const modus = args.modus
if (modus === 'buendeln') {
  phase('Bündeln')
  const g = await agent(clusterPrompt(args.befundeZahl), { label: 'buendeln', phase: 'Bündeln', schema: BUENDEL })
  return { buendel: (g && g.buendel) || [] }
}
if (modus === 'repro' || modus === 'ursache') {
  const linse = modus === 'repro' ? 'reproduktion' : 'ursache'
  const titel = modus === 'repro' ? 'Reproduktion' : 'Ursache'
  phase(titel)
  const v = (await parallel(args.ids.map((id) => () => agent(verifyPrompt(id, linse), { label: `ver:${modus}:${id}`, phase: titel, schema: VERDIKT })))).filter(Boolean)
  log(`${v.length}/${args.ids.length} Verdikte (${linse})`)
  return { verdikte: v }
}
if (modus === 'bericht') {
  phase('Bericht')
  const b = await agent(reportPrompt(), { label: 'bericht', phase: 'Bericht', schema: BERICHT })
  return { bericht: b }
}
throw new Error('args.modus fehlt oder unbekannt: ' + modus)
